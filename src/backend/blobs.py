"""Authenticated relay of encrypted attachment chunks."""

from __future__ import annotations

import logging
import re
import shutil
from typing import Any

from src.shared.frames import AttachmentError, cipher_len, expected_chunks
from src.shared.wire import (
    MAX_BLOB_FRAME,
    MAX_GROUP_MEMBERS,
    ProtocolError,
    b64d,
    b64e,
    check_size,
    dumps,
    pack_blob_frame,
    validate_username,
)
from src.backend.store import ServerStore


log = logging.getLogger("e2ee-server")


class BlobService:
    def __init__(self, store: ServerStore, *, min_free_bytes: int) -> None:
        self.store = store
        self.min_free_bytes = min_free_bytes

    def _require_space(self) -> None:
        if self.min_free_bytes and shutil.disk_usage(self.store.path.parent).free < self.min_free_bytes:
            raise ProtocolError("服务器剩余空间不足")

    @staticmethod
    def _blob_id(value: object) -> str:
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{32}", value):
            raise ProtocolError("文件编号无效")
        return value

    def _recipients(self, msg: dict[str, Any]) -> list[str]:
        recipients = msg.get("recipients")
        if (
            not isinstance(recipients, list)
            or not recipients
            or len(recipients) > MAX_GROUP_MEMBERS
        ):
            raise ProtocolError("收件人无效")
        clean: list[str] = []
        for name in recipients:
            if not isinstance(name, str):
                raise ProtocolError("收件人无效")
            try:
                validate_username(name)
            except ProtocolError:
                raise ProtocolError("收件人无效")
            if not self.store.user_exists(name):
                raise ProtocolError(f"收件人 {name} 未注册")
            clean.append(name)
        return sorted(set(clean))

    async def on_blob_plan(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        recipients = self._recipients(msg)
        supported = self.store.supports_video_stream([username, *recipients])
        await ws.send(dumps({"type": "blob_plan_ok", "video_stream_v1": supported}))

    async def on_blob_begin(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        self._require_space()
        blob_id = self._blob_id(msg.get("id"))
        size = msg.get("size")
        chunks = msg.get("chunks")
        if isinstance(chunks, bool) or not isinstance(chunks, int):
            raise ProtocolError("文件大小无效")
        streaming = msg.get("video_stream_v1") is True
        try:
            expect = expected_chunks(size, streaming=streaming)
        except AttachmentError as exc:
            raise ProtocolError(exc.message) from exc
        if chunks != expect:
            raise ProtocolError("分片数量不对")
        clean = self._recipients(msg)
        if streaming and not self.store.supports_video_stream([username, *clean]):
            raise ProtocolError("收件端版本已变化，请重新选择视频发送")
        current = self.store.blob_get(blob_id)
        if current is not None:
            if (
                current["owner"] != username
                or current["size"] != size
                or current["chunks"] != chunks
                or set(current["recipients"]) != set(clean)
            ):
                raise ProtocolError("文件参数不一致")
        else:
            self.store.blob_begin(blob_id, username, size, chunks, clean)
        log.info(
            "blob_begin user=%s id=%s bytes=%s chunks=%s",
            username,
            blob_id,
            size,
            chunks,
        )
        await ws.send(dumps({"type": "blob_begin_ok", "id": blob_id}))

    def _store_chunk(self, username: str, blob_id: str, index: object, data: bytes | None) -> None:
        self._require_space()
        info = self.store.blob_get(blob_id)
        if info is None or info["owner"] != username:
            raise ProtocolError("无权上传")
        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < info["chunks"]:
            raise ProtocolError("分片序号无效")
        if data is None:
            raise ProtocolError("分片无效")
        try:
            expect = cipher_len(info["size"], info["chunks"], index)
        except AttachmentError:
            raise ProtocolError("分片无效")
        if len(data) != expect:
            raise ProtocolError("分片长度不对")
        if info["complete"]:
            old = self.store.blob_chunk(blob_id, index)
            if old != data:
                raise ProtocolError("文件已完成，不能改分片")
            return
        self.store.blob_put_chunk(blob_id, index, data)

    async def on_blob_chunk_raw(
        self, ws: Any, username: str, blob_id: object, index: object, data: bytes | None
    ) -> None:
        blob_id = self._blob_id(blob_id)
        self._store_chunk(username, blob_id, index, data)
        await ws.send(dumps({"type": "blob_chunk_ok", "id": blob_id, "idx": index}))

    async def on_blob_chunk(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        encoded = msg.get("data")
        data = b64d(encoded) if isinstance(encoded, str) else None
        await self.on_blob_chunk_raw(ws, username, msg.get("id"), msg.get("idx"), data)

    async def on_blob_finish(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        blob_id = self._blob_id(msg.get("id"))
        info = self.store.blob_get(blob_id)
        if info is None or info["owner"] != username:
            raise ProtocolError("无权上传")
        if not info["complete"]:
            if self.store.blob_chunk_count(blob_id) != info["chunks"]:
                raise ProtocolError("分片不齐")
            self.store.blob_mark_complete(blob_id)
        log.info("blob_finish user=%s id=%s bytes=%s", username, blob_id, info["size"])
        await ws.send(dumps({"type": "blob_finish_ok", "id": blob_id}))

    async def on_blob_fetch(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        blob_id = self._blob_id(msg.get("id"))
        info = self.store.blob_get(blob_id)
        if info is None or not info["complete"]:
            raise ProtocolError("文件尚未传完")
        if username not in info["recipients"]:
            raise ProtocolError("无权下载")
        index = msg.get("idx")
        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < info["chunks"]:
            raise ProtocolError("分片序号无效")
        data = self.store.blob_chunk(blob_id, index)
        if data is None:
            raise ProtocolError("分片缺失")
        request_id = msg.get("request_id")
        if isinstance(request_id, str) and len(request_id) == 32 and request_id.isalnum():
            frame_bin = pack_blob_frame("D", request_id, blob_id, index, data)
            if len(frame_bin) > MAX_BLOB_FRAME:
                raise ProtocolError("单条 WebSocket 消息超过 8MiB")
            await ws.send(frame_bin)
            return
        frame = dumps(
            {
                "type": "blob_fetch_ok",
                "id": blob_id,
                "idx": index,
                "data": b64e(data),
            }
        )
        check_size(frame, MAX_BLOB_FRAME)
        await ws.send(frame)

    async def on_blob_done(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        blob_id = self._blob_id(msg.get("id"))
        info = self.store.blob_get(blob_id)
        if info is not None and username not in info["recipients"]:
            raise ProtocolError("无权下载")
        if info is not None:
            self.store.blob_mark_download(blob_id, username)
        log.info("blob_done user=%s id=%s", username, blob_id)
        await ws.send(dumps({"type": "blob_done_ok", "id": blob_id}))
