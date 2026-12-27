"""WebSocket transport and message dispatch for the native relay."""

from __future__ import annotations

import argparse
import asyncio
import contextvars
import logging
import sys
from typing import Any

import websockets
from websockets.exceptions import ConnectionClosed

from src.shared.frames import unpack_call_frame
from src import PROJECT_NAME
from src.shared.wire import (
    PUSH_TYPES as UNSOLICITED_TYPES,
    MAX_BLOB_FRAME,
    ProtocolError,
    check_size,
    dumps,
    error_msg,
    loads,
    unpack_blob_frame,
    validate_username,
)
from src.backend.accounts import MAX_PQ_OPK_UPLOAD, AccountService, _decode_pq_opks
from src.backend.blobs import BlobService
from src.backend.groups import GroupService
from src.social_api import handle_social
from src.backend.store import ServerStore

# 日志里禁止明文、私钥、SK、RK、CK、MK。聊天内容只允许 base64。
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("e2ee-server")


class RequestSocket:
    """给响应透明附加 request_id，同时保持推送消息不带关联 ID。"""

    def __init__(self, raw: Any) -> None:
        self.raw = raw
        self._request_id: contextvars.ContextVar[str | None] = contextvars.ContextVar(
            f"request_id_{id(self)}", default=None
        )

    async def send(self, raw: str | bytes) -> None:
        request_id = self._request_id.get()
        if request_id and isinstance(raw, str):
            # 大分片不再整段解析再序列化，避免在 JSON 回退路径上额外复制分片。
            if (
                len(raw) > 2048
                and raw.startswith('{"type":"blob_fetch_ok",')
                and raw.endswith("}")
                and request_id.isalnum()
                and '"request_id"' not in raw[:160]
            ):
                raw = raw[:-1] + f',"request_id":"{request_id}"' + "}"
            else:
                try:
                    message = loads(raw)
                except Exception:
                    message = None
                if (
                    isinstance(message, dict)
                    and message.get("type") not in UNSOLICITED_TYPES
                    and "request_id" not in message
                ):
                    message["request_id"] = request_id
                    raw = dumps(message)
        await self.raw.send(raw)

    def begin_request(self, request_id: str | None) -> contextvars.Token:
        if request_id is not None and (not isinstance(request_id, str) or len(request_id) > 128):
            raise ProtocolError("请求编号无效")
        return self._request_id.set(request_id)

    def end_request(self, token: contextvars.Token) -> None:
        self._request_id.reset(token)

    def __getattr__(self, name: str) -> Any:
        return getattr(self.raw, name)


class ChatServer:
    def __init__(self, store: ServerStore, *, require_device: bool = False, min_free_bytes: int = 0) -> None:
        self.store = store
        self.accounts = AccountService(store, require_device=require_device)
        self.online = self.accounts.online
        self.groups = GroupService(store, self._forward)
        self.blobs = BlobService(store, min_free_bytes=min_free_bytes)
        # Only explicitly registered handlers are accessible over the network.
        self._authenticated = {
            "upload_prekeys": self.accounts.on_upload_prekeys,
            "fetch_bundle": self.accounts.on_fetch_bundle,
            "fetch_user": self.accounts.on_fetch_user,
            "list_users": self.accounts.on_list_users,
            "group_create": self.groups.on_group_create,
            "group_add": self.groups.on_group_add,
            "group_leave": self.groups.on_group_exit,
            "group_rename": self.groups.on_group_rename,
            "group_dissolve": self.groups.on_group_exit,
            "group_invite": self.groups.on_group_invite,
            "group_respond": self.groups.on_group_respond,
            "group_join_request": self.groups.on_group_join_request,
            "group_approve": self.groups.on_group_approve,
            "group_invite_sync": self.groups.on_group_invite_sync,
            "group_search": self.groups.on_group_search,
            "group_info": self.groups.on_group_info,
            "group_sync": self.groups.on_group_sync,
            "blob_plan": self.blobs.on_blob_plan,
            "blob_begin": self.blobs.on_blob_begin,
            "blob_chunk": self.blobs.on_blob_chunk,
            "blob_finish": self.blobs.on_blob_finish,
            "blob_fetch": self.blobs.on_blob_fetch,
            "blob_done": self.blobs.on_blob_done,
        }

    async def handler(self, ws: Any) -> None:
        if not self.accounts.require_device and ws.remote_address[0] not in ("127.0.0.1", "::1"):
            await ws.close(1008, "Local development only")
            return
        socket = RequestSocket(ws)
        username: str | None = None
        try:
            async for raw in ws:
                token = None
                try:
                    if username is not None and self.online.get(username) is not socket:
                        await socket.close(1008, "Session replaced")
                        break
                    if isinstance(raw, str):
                        check_size(raw, MAX_BLOB_FRAME)
                        msg = loads(raw)
                        token = socket.begin_request(msg.get("request_id"))
                        if msg["type"] != "blob_chunk":
                            check_size(raw)
                        username = await self.dispatch(socket, username, msg)
                    else:
                        check_size(raw, MAX_BLOB_FRAME)
                        if username is None:
                            raise ProtocolError("请先注册或登录")
                        frame = unpack_blob_frame(raw)
                        if frame is not None:
                            kind, request_id, file_id, index, data = frame
                            if kind != "U":
                                raise ProtocolError("分片帧无效")
                            token = socket.begin_request(request_id)
                            await self.blobs.on_blob_chunk_raw(socket, username, file_id, index, data)
                        else:
                            call = unpack_call_frame(raw)
                            if call is None:
                                raise ProtocolError("分片帧无效")
                            await self.on_call_frame(socket, username, bytes(raw), call)
                except ConnectionClosed:
                    raise
                except ProtocolError as exc:
                    await socket.send(dumps(error_msg(exc.message)))
                except (ValueError, KeyError, TypeError):
                    await socket.send(dumps(error_msg("请求格式无效")))
                except Exception as exc:
                    # Do not include a payload, filesystem path or database error in a reply.
                    log.warning("request failed: %s", type(exc).__name__)
                    await socket.send(dumps(error_msg("服务器暂时无法处理请求")))
                finally:
                    if token is not None:
                        socket.end_request(token)
        except ConnectionClosed:
            pass
        finally:
            await self.accounts.disconnect(socket, username)

    async def dispatch(self, ws: Any, username: str | None, msg: dict[str, Any]) -> str | None:
        typ = msg.get("type")
        if username is not None and typ in {"register", "login", "device_nonce"}:
            raise ProtocolError("请先断开已登录的会话")
        if username is None:
            return await self.accounts.authenticate(ws, msg)
        if typ == "envelope":
            await self.on_envelope(ws, username, msg)
        elif handler := self._authenticated.get(typ):
            await handler(ws, username, msg)
        elif not await handle_social(self.accounts, ws, username, msg):
            raise ProtocolError("未知请求类型")
        return username

    async def on_envelope(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        src = msg.get("from") or username
        dst = msg.get("to")
        if src != username:
            raise ProtocolError("信封发送方必须是自己")
        validate_username(dst)
        payload = msg.get("payload")
        if not isinstance(payload, dict):
            raise ProtocolError("信封缺少 payload")
        if "ciphertext" not in payload:
            raise ProtocolError("信封缺少密文")
        group = payload.get("group")
        if group:
            members = self.store.group_members(group)
            if username not in members or dst not in members:
                raise ProtocolError("发送方或收件人不在该群")
        elif not self.store.are_friends(username, dst):
            raise ProtocolError("需要对方同意好友申请后才能发消息")
        outgoing = dumps(
            {"type": "envelope", "from": src, "to": dst, "payload": payload}
        )
        check_size(outgoing)
        ct_b64 = payload.get("ciphertext") or ""
        log.info(
            "envelope %s -> %s ciphertext_b64_len=%s",
            src,
            dst,
            len(ct_b64) if isinstance(ct_b64, str) else 0,
        )
        await self._forward(dst, outgoing)
        await ws.send(dumps({"type": "envelope_ok", "to": dst}))

    async def on_call_frame(
        self,
        ws: Any,
        username: str,
        raw: bytes,
        frame: tuple[str, str, bytes, int, int, bytes],
    ) -> None:
        """在线好友之间转发通话密文。不排队，日志只记双方和字节数。"""
        sender, recipient, _call_id, _direction, _seq, _ciphertext = frame
        if sender != username:
            raise ProtocolError("信封发送方必须是自己")
        validate_username(recipient)
        if not self.store.are_friends(username, recipient):
            raise ProtocolError("需要对方同意好友申请后才能发消息")
        log.info("call %s -> %s bytes=%s", username, recipient, len(raw))
        await self._forward(recipient, raw)

    async def _forward(self, recipient: str, frame: str | bytes) -> None:
        """Queue undelivered envelopes and group notifications, never live audio."""
        failed = None
        # A replacement socket may have logged in while the previous send was pending.
        for _ in range(2):
            peer = self.online.get(recipient)
            if peer is None or peer is failed:
                break
            try:
                await peer.send(frame)
                return
            except Exception:
                failed = peer
        if isinstance(frame, str):
            self.store.enqueue_offline(recipient, frame)
            log.info("offline_queue recipient=%s", recipient)
        if failed is not None:
            await self.accounts.disconnect(failed, recipient)


async def run_server(host: str, port: int, db_path: str) -> None:
    if host not in ("localhost", "127.0.0.1", "::1"):
        raise ValueError("开发服务器仅限本机，公网部署请使用 src.native_service")
    store = ServerStore(db_path)
    server = ChatServer(store)
    log.info("%s 监听 %s:%s db=%s", PROJECT_NAME, host, port, db_path)
    async with websockets.serve(
        server.handler, host, port, max_size=MAX_BLOB_FRAME, compression=None
    ):
        await asyncio.Future()


def main() -> None:
    parser = argparse.ArgumentParser(description=PROJECT_NAME)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--db", default="data/server.db")
    args = parser.parse_args()
    try:
        asyncio.run(run_server(args.host, args.port, args.db))
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
