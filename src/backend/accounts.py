"""Account authentication, public prekeys and connected devices."""

from __future__ import annotations

import logging
import os
import time
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from src.shared.device import verify_proof
from src.shared.verification import MLKEM768_PUB_LEN, verify_pq, verify_pq_opk, verify_spk
from src.shared.wire import (
    ProtocolError,
    b64d,
    b64e,
    dumps,
    error_msg,
    validate_username,
)
from src.backend.store import ServerStore


log = logging.getLogger("e2ee-server")


# 一次性 KEM 公钥 1184 字节。16 把加签名仍低于单帧 64KB。
MAX_PQ_OPK_UPLOAD = 16


def _decode_pq_opks(
    raw: Any, ik_sign_pub: bytes, username: str
) -> tuple[list[tuple[bytes, bytes]] | None, str | None]:
    """解析并验签一次性 PQ 预密钥。失败时返回错误文案，不入库。"""
    if raw is None:
        return [], None
    if not isinstance(raw, list):
        return None, "一次性 PQ 预密钥格式无效"
    if len(raw) > MAX_PQ_OPK_UPLOAD:
        return None, "一次性 PQ 预密钥一次最多 16 把"
    items: list[tuple[bytes, bytes]] = []
    for item in raw:
        if not isinstance(item, dict):
            return None, "一次性 PQ 预密钥格式无效"
        pub = b64d(item.get("pub"))
        sig = b64d(item.get("sig"))
        if (
            pub is None
            or len(pub) != MLKEM768_PUB_LEN
            or sig is None
            or len(sig) != 64
        ):
            return None, "一次性 PQ 预密钥长度无效"
        try:
            verify_pq_opk(ik_sign_pub, pub, username, sig)
        except Exception:
            return None, "一次性 PQ 预密钥签名无效，拒绝入库"
        items.append((pub, sig))
    return items, None


def _uploaded_prekeys(
    msg: dict[str, Any], signing_key: bytes, username: str
) -> tuple[list[bytes], list[tuple[bytes, bytes]]]:
    """Registration and replenishment accept the same public key batches."""
    raw = msg.get("opks")
    raw = [] if raw is None else raw
    if not isinstance(raw, list) or len(raw) > 100:
        raise ProtocolError("OPK 必须是最多 100 把 32 字节公钥")
    opks = [b64d(item) or b"" for item in raw]
    if any(len(key) != 32 for key in opks):
        raise ProtocolError("OPK 必须是最多 100 把 32 字节公钥")
    pq_opks, error = _decode_pq_opks(msg.get("pq_opks"), signing_key, username)
    if error or pq_opks is None:
        raise ProtocolError(error or "一次性 PQ 预密钥无效")
    return opks, pq_opks


class AccountService:
    def __init__(self, store: ServerStore, *, require_device: bool) -> None:
        self.store = store
        self.require_device = require_device
        if require_device:
            store.enable_devices()
        self.online: dict[str, Any] = {}
        self.pending_challenge: dict[int, tuple[str, bytes, float]] = {}

    async def disconnect(self, socket: Any, username: str | None) -> None:
        self.pending_challenge.pop(id(socket), None)
        if username is None:
            # The connection can fail after binding but before the login reply.
            username = next((key for key, value in self.online.items() if value is socket), None)
        if username and self.online.get(username) is socket:
            del self.online[username]
            log.info("offline user=%s", username)
            await self.broadcast_presence()

    async def authenticate(self, ws: Any, msg: dict[str, Any]) -> str | None:
        typ = msg.get("type")
        if typ == "device_nonce" and self.require_device:
            name = msg.get("username", "")
            validate_username(name)
            nonce = os.urandom(32)
            self.pending_challenge[id(ws)] = ("register:" + name, nonce, time.monotonic() + 45)
            await ws.send(dumps({"type": "device_nonce_ok", "nonce": b64e(nonce)}))
            return None
        if typ == "register":
            return await self.on_register(ws, msg)
        if typ == "login":
            return await self.on_login(ws, msg)
        raise ProtocolError("请先注册或登录")

    async def on_register(self, ws: Any, msg: dict[str, Any]) -> str | None:
        username = msg.get("username", "")
        validate_username(username)
        device = None
        if self.require_device:
            pending = self.pending_challenge.pop(id(ws), None)
            if not pending or pending[0] != "register:" + username or pending[2] <= time.monotonic():
                raise ProtocolError("请先完成设备验证")
            device = verify_proof(msg, pending[1], b64d(msg.get("ik_sign_pub")) or b"")
        if self.store.user_exists(username):
            raise ProtocolError("用户名已存在")
        ik_sign_pub = b64d(msg["ik_sign_pub"])
        ik_dh_pub = b64d(msg["ik_dh_pub"])
        spk_pub = b64d(msg["spk_pub"])
        spk_sig = b64d(msg["spk_sig"])
        pq_pub = b64d(msg.get("pq_pub"))
        pq_sig = b64d(msg.get("pq_sig"))
        if (
            ik_sign_pub is None
            or len(ik_sign_pub) != 32
            or ik_dh_pub is None
            or len(ik_dh_pub) != 32
            or spk_pub is None
            or len(spk_pub) != 32
            or spk_sig is None
            or len(spk_sig) != 64
        ):
            raise ProtocolError("注册公钥不完整")
        try:
            verify_spk(ik_sign_pub, spk_pub, username, spk_sig)
        except Exception:
            raise ProtocolError("SPK 签名无效，拒绝入库")
        if (pq_pub is None) != (pq_sig is None):
            raise ProtocolError("PQK 公钥与签名必须同时提供")
        if pq_pub is not None:
            if len(pq_pub) != MLKEM768_PUB_LEN or pq_sig is None or len(pq_sig) != 64:
                raise ProtocolError("PQK 公钥或签名长度无效")
            try:
                verify_pq(ik_sign_pub, pq_pub, username, pq_sig)
            except Exception:
                raise ProtocolError("PQK 签名无效，拒绝入库")
        opk_bytes, pq_opks = _uploaded_prekeys(msg, ik_sign_pub, username)
        self.store.create_user(
            username,
            ik_sign_pub,
            ik_dh_pub,
            spk_pub,
            spk_sig,
            float(msg.get("spk_created") or 0),
            pq_pub,
            pq_sig,
            opk_bytes,
            pq_opks,
            device=device,
            extra_code=msg.get("extra_code", ""),
        )
        await self._bind(ws, username, msg.get("video_stream_v1") is True)
        reply = {"type": "register_ok", "username": username}
        if msg.get("video_stream_v1") is True:
            reply["video_stream_v1"] = True
        await ws.send(dumps(reply))
        log.info(
            "register user=%s opk_count=%s pq_opk_count=%s",
            username,
            len(opk_bytes),
            len(pq_opks),
        )
        return username

    async def on_login(self, ws: Any, msg: dict[str, Any]) -> str | None:
        name = msg.get("username", "")
        validate_username(name)
        user = self.store.get_user(name)
        if not user:
            raise ProtocolError("用户不存在")
        sig = msg.get("signature")
        if not sig:
            challenge = os.urandom(32)
            self.pending_challenge[id(ws)] = (name, challenge, time.monotonic() + 45)
            await ws.send(
                dumps({"type": "login_challenge", "challenge": b64e(challenge)})
            )
            log.info("login_challenge user=%s", name)
            return None
        pending = self.pending_challenge.pop(id(ws), None)
        if not pending or pending[0] != name or pending[2] <= time.monotonic():
            raise ProtocolError("没有对应的登录挑战")
        try:
            signature = b64d(sig)
            if signature is None or len(signature) != 64:
                raise InvalidSignature
            Ed25519PublicKey.from_public_bytes(user[0]).verify(
                signature, pending[1]
            )
        except (InvalidSignature, ProtocolError):
            raise ProtocolError("登录验签失败")
        if self.require_device:
            device = verify_proof(msg, pending[1], user[0])
            if not self.store.has_device(name, device):
                raise ProtocolError("此账号已绑定另一台设备")
        await self._bind(ws, name, msg.get("video_stream_v1") is True)
        reply = {"type": "login_ok", "username": name}
        if msg.get("video_stream_v1") is True:
            reply["video_stream_v1"] = True
        if msg.get("group_epochs_v1") is True:
            reply["group_epochs"] = self.store.group_epochs(name)
            reply["title_versions"] = self.store.group_title_versions(name)
        await ws.send(dumps(reply))
        log.info("login user=%s", name)
        await self._push_offline(ws, name)
        return name

    async def _bind(self, ws: Any, username: str, video_stream: bool = False) -> None:
        self.store.set_video_stream_support(username, video_stream)
        old = self.online.get(username)
        self.online[username] = ws
        if old is not None and old is not ws:
            try:
                await old.send(dumps(error_msg("账号在其他终端登录")))
                await old.close()
            except Exception:
                pass
        await self.broadcast_presence()

    async def broadcast_presence(self) -> None:
        hidden = self.store.hidden_online_users()
        visible = sorted(name for name in self.online if name not in hidden)
        for username, sock in list(self.online.items()):
            online = visible
            if username in hidden:
                online = sorted(set(visible) | {username})
            raw = dumps({"type": "presence", "online": online})
            try:
                await sock.send(raw)
            except Exception:
                pass
        log.info("presence count=%s", len(self.online))

    async def _push_offline(self, ws: Any, username: str) -> None:
        delivered = 0
        for envelope_id, raw in self.store.list_offline(username):
            if self.online.get(username) is not ws:
                break
            try:
                await ws.send(raw)
            except Exception:
                break
            self.store.delete_offline(envelope_id)
            delivered += 1
        if delivered:
            log.info("offline_push user=%s count=%s", username, delivered)

    async def on_upload_prekeys(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        user = self.store.get_user(username)
        if not user:
            raise ProtocolError("用户不存在")
        opk_bytes, pq_opks = _uploaded_prekeys(msg, user[0], username)
        spk = None
        if msg.get("spk_pub"):
            spk_pub = b64d(msg["spk_pub"]) or b""
            spk_sig = b64d(msg["spk_sig"]) or b""
            if len(spk_pub) != 32 or len(spk_sig) != 64:
                raise ProtocolError("SPK 长度无效")
            try:
                verify_spk(user[0], spk_pub, username, spk_sig)
            except InvalidSignature as exc:
                raise ProtocolError("SPK 签名无效，拒绝入库") from exc
            spk = (spk_pub, spk_sig, float(msg.get("spk_created") or 0))
        self.store.upload_prekeys(username, opk_bytes, spk, pq_opks)
        await ws.send(
            dumps(
                {
                    "type": "upload_prekeys_ok",
                    "count": len(opk_bytes),
                    "pq_count": len(pq_opks),
                }
            )
        )
        log.info(
            "upload_prekeys user=%s count=%s pq_count=%s",
            username,
            len(opk_bytes),
            len(pq_opks),
        )

    async def on_fetch_bundle(self, ws: Any, _username: str, msg: dict[str, Any]) -> None:
        name = msg.get("username", "")
        validate_username(name)
        # 只有发起新会话才消耗一次性 PQ 预密钥。补拉长期 PQK 不能把池子烧掉。
        consume_pq = msg.get("consume_pq_opk") is True
        bundle = self.store.fetch_bundle(name, consume_pq_opk=consume_pq)
        if not bundle:
            raise ProtocolError("找不到该用户的预密钥")
        await ws.send(
            dumps(
                {
                    "type": "bundle",
                    "username": name,
                    "ik_sign_pub": b64e(bundle["ik_sign_pub"]),
                    "ik_dh_pub": b64e(bundle["ik_dh_pub"]),
                    "spk_pub": b64e(bundle["spk_pub"]),
                    "spk_sig": b64e(bundle["spk_sig"]),
                    "spk_created": bundle["spk_created"],
                    "opk": b64e(bundle["opk_pub"]) if bundle["opk_pub"] else None,
                    "pq_pub": b64e(bundle["pq_pub"]) if bundle["pq_pub"] else None,
                    "pq_sig": b64e(bundle["pq_sig"]) if bundle["pq_sig"] else None,
                    "pq_opk": b64e(bundle["pq_opk_pub"]) if bundle["pq_opk_pub"] else None,
                    "pq_opk_sig": (
                        b64e(bundle["pq_opk_sig"]) if bundle["pq_opk_sig"] else None
                    ),
                }
            )
        )
        log.info(
            "fetch_bundle user=%s opk=%s pq_opk=%s",
            name,
            "yes" if bundle["opk_pub"] else "no",
            "yes" if bundle["pq_opk_pub"] else "no",
        )

    async def on_fetch_user(self, ws: Any, _username: str, msg: dict[str, Any]) -> None:
        name = msg.get("username", "")
        validate_username(name)
        user = self.store.get_user(name)
        if not user:
            raise ProtocolError("用户不存在")
        await ws.send(
            dumps(
                {
                    "type": "user",
                    "username": name,
                    "ik_sign_pub": b64e(user[0]),
                    "ik_dh_pub": b64e(user[1]),
                    "ik_pq_pub": b64e(user[2]) if user[2] else None,
                }
            )
        )

    async def on_list_users(self, ws: Any, username: str, _msg: dict[str, Any]) -> None:
        users = sorted(set(self.store.directory_for(username)) | {username})
        hidden = self.store.hidden_online_users()
        online = sorted(name for name in self.online if name == username or name not in hidden)
        await ws.send(dumps({"type": "users", "users": users, "online": online}))
