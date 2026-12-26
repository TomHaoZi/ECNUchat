"""WebSocket transport. A single reader matches responses and forwards push events."""

from __future__ import annotations

import asyncio
import ssl
import uuid
from collections.abc import Awaitable, Callable
from typing import Any
from urllib.parse import urlsplit

import websockets

from src.shared.frames import unpack_call_frame
from src.shared.wire import (
    MAX_BLOB_FRAME, PUSH_TYPES, ProtocolError, check_size, dumps, loads, pack_blob_frame, unpack_blob_frame,
)

BLOB_TIMEOUT = 120.0


class DirectConnect(websockets.connect):
    """Stay on the configured endpoint even during the HTTP upgrade."""

    def process_redirect(self, exc: Exception) -> Exception:
        return exc


def open_socket(uri: str, *, authenticated_device: bool, tls: ssl.SSLContext | None) -> DirectConnect:
    target = urlsplit(uri)
    if target.scheme == "wss":
        if not authenticated_device or tls is None or not tls.check_hostname or tls.verify_mode != ssl.CERT_REQUIRED:
            raise ProtocolError("公网连接需要已验证的服务器和本机设备密钥")
    elif (target.scheme != "ws" or target.hostname not in ("localhost", "127.0.0.1", "::1")
          or target.username is not None or tls is not None):
        raise ProtocolError("远程服务只允许加密连接")
    return DirectConnect(uri, max_size=MAX_BLOB_FRAME, compression=None, proxy=None,
                         open_timeout=10, close_timeout=3, **({"ssl": tls} if tls is not None else {}))


class RequestChannel:
    """Serialize writes without holding the lock while waiting for a reply."""

    def __init__(self) -> None:
        self.ws = None
        self._send_lock = asyncio.Lock()
        self._waiters: dict[str, asyncio.Future] = {}

    async def send(self, raw: str | bytes) -> None:
        async with self._send_lock:
            if self.ws is None:
                raise ProtocolError("连接已断开")
            await self.ws.send(raw)

    async def _exchange(self, request_id: str, raw: str | bytes, timeout: float) -> dict[str, Any]:
        pending = asyncio.get_running_loop().create_future()
        self._waiters[request_id] = pending
        try:
            await self.send(raw)
            reply = await asyncio.wait_for(pending, timeout=timeout)
        finally:
            self._waiters.pop(request_id, None)
        if reply.get("type") == "error":
            raise ProtocolError(reply.get("message") or "服务器错误")
        return reply

    async def request(self, obj: dict[str, Any], *expect: str,
                      timeout: float | None = None, blob: bool | None = None) -> dict[str, Any]:
        request_id = uuid.uuid4().hex
        kind = str(obj.get("type") or "")
        if blob is None:
            blob = kind == "blob_chunk"
        if timeout is None:
            timeout = BLOB_TIMEOUT if kind.startswith("blob_") else 15
        raw = dumps({**obj, "request_id": request_id})
        check_size(raw, MAX_BLOB_FRAME if blob else None)
        reply = await self._exchange(request_id, raw, timeout)
        if expect and reply.get("type") not in expect:
            raise ProtocolError(f"响应类型错误：{reply.get('type')}")
        return reply

    async def upload(self, blob_id: str, index: int, ciphertext: bytes) -> None:
        request_id = uuid.uuid4().hex
        frame = pack_blob_frame("U", request_id, blob_id, index, ciphertext)
        check_size(frame, MAX_BLOB_FRAME)
        reply = await self._exchange(request_id, frame, BLOB_TIMEOUT)
        if reply.get("type") != "blob_chunk_ok" or reply.get("idx") != index or reply.get("id") != blob_id:
            raise ProtocolError("分片编号对不上")

    def _deliver(self, msg: dict[str, Any]) -> bool:
        request_id = msg.get("request_id")
        waiter = self._waiters.get(request_id) if isinstance(request_id, str) else None
        if waiter is None or waiter.done():
            return False
        waiter.set_result(msg)
        return True

    async def listen(self, incoming: asyncio.Queue, on_audio: Callable[..., Awaitable[None]]) -> None:
        try:
            async for raw in self.ws:
                if isinstance(raw, str):
                    try:
                        msg = loads(raw)
                    except (ValueError, ProtocolError):
                        continue
                    kind = msg.get("type")
                    if not isinstance(kind, str):
                        continue
                    # A group update is also the acknowledgement for its author.
                    if kind in PUSH_TYPES:
                        await incoming.put(msg)
                        continue
                    delivered = self._deliver(msg)
                    if kind == "group_update" or (kind == "error" and not delivered):
                        await incoming.put(msg)
                    continue
                data = raw if isinstance(raw, (bytes, bytearray)) else bytes(raw)
                frame = unpack_blob_frame(data)
                if frame is not None:
                    direction, request_id, file_id, index, chunk = frame
                    if direction == "D":
                        self._deliver({"type": "blob_fetch_ok", "id": file_id, "idx": index,
                                       "_bin": chunk, "request_id": request_id})
                    continue
                audio = unpack_call_frame(data)
                if audio is not None:
                    await on_audio(audio)
        finally:
            for future in tuple(self._waiters.values()):
                if not future.done():
                    future.set_exception(ProtocolError("连接断开"))
