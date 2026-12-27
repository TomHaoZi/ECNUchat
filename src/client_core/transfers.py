"""Bounded concurrent transfer of encrypted chunks, independent of UI and SQLite."""

from __future__ import annotations

import asyncio
import hashlib
import os
import shutil
from collections.abc import Awaitable, Callable
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from src.client_core.transport import RequestChannel
from src.client_core.video_stream import VideoSource
from src.attachments import (
    FileMeta,
    chunk_span,
    expected_chunks,
    media_kind,
    AttachmentError,
    atomic_output,
    attachment_root,
    cached_chunks,
    verify_chunks,
    cipher_len,
    decrypt_chunk,
    encrypt_chunk,
    hash_file,
    plaintext_len,
    meta_from_dict,
    read_plain_chunk,
    resolve_rel,
)
from src.pio import BINARY, write_at
from src.shared.wire import ProtocolError, b64d, b64e

CHUNK_WINDOW = 8


async def _file_io(func: Callable, *args):
    """An asyncio cancellation cannot interrupt a running disk write. Drain it before closing."""
    job = asyncio.create_task(asyncio.to_thread(func, *args))
    try:
        return await asyncio.shield(job)
    except asyncio.CancelledError:
        await asyncio.gather(job, return_exceptions=True)
        raise


async def _run_indexed(count: int, apply: Callable[[int], Awaitable[None]],
                       video: VideoSource | None = None) -> None:
    """Take one index at a time. Drain active writes before closing their file."""
    indices = video.indices() if video is not None else iter(range(count))
    failed: list[Exception] = []

    async def worker() -> None:
        for index in indices:
            if failed:
                return
            try:
                await apply(index)
            except Exception as exc:
                failed.append(exc)
                return

    window = 4 if video is not None else CHUNK_WINDOW
    await asyncio.gather(*(worker() for _ in range(min(window, count))))
    if failed:
        raise failed[0]


class FileTransfers:
    def __init__(self, path: Path, channel: RequestChannel, request: Callable[..., Awaitable[dict]],
                 progress: Callable[[str, int, int], None]) -> None:
        self.path = path
        self._channel = channel
        self.request = request
        self._progress = progress
        self.stream_supported = False
        self.receiving_videos: dict[str, VideoSource] = {}

    async def upload(self, record: dict[str, Any]) -> None:
        meta = meta_from_dict(record["meta"])
        blob_id = meta.file_id.hex()
        await self.request(
            {
                "type": "blob_begin",
                "id": blob_id,
                "size": meta.size,
                "chunks": meta.chunks,
                "recipients": list(record["recipients"]),
                **({"video_stream_v1": True} if meta.chunks != expected_chunks(meta.size) else {}),
            },
            "blob_begin_ok",
        )
        if record.get("sealed"):
            await self._upload_sealed(record, meta)
        else:
            await self._upload_source(record, meta)
        await self.request({"type": "blob_finish", "id": blob_id}, "blob_finish_ok")

    async def _upload_source(self, record: dict[str, Any], meta: FileMeta) -> None:
        # Hash in source order, even when the encrypted chunks finish out of order.
        blob_id = meta.file_id.hex()
        src = resolve_rel(self.path, str(record["rel"]))
        if not src.is_file():
            raise ProtocolError("文件不存在")
        total = max(meta.size, 1)
        sent = 0
        failed: list[BaseException] = []
        slots = asyncio.Semaphore(CHUNK_WINDOW)
        hasher = hashlib.sha256()
        fd = os.open(src, os.O_RDONLY | BINARY)
        in_flight: set[asyncio.Task] = set()

        def read_and_hash(index: int) -> bytes:
            piece = read_plain_chunk(fd, meta, index)
            hasher.update(piece)
            return piece

        async def send_one(index: int, piece: bytes) -> None:
            nonlocal sent
            try:
                ciphertext = await asyncio.to_thread(encrypt_chunk, meta, index, piece)
                await self._channel.upload(blob_id, index, ciphertext)
                sent += len(piece)
                self._progress(str(record["local_id"]), sent, total)
            except Exception as exc:
                failed.append(exc)
            finally:
                slots.release()

        try:
            for index in range(meta.chunks):
                if failed:
                    break
                piece = await _file_io(read_and_hash, index)
                await slots.acquire()
                if failed:
                    slots.release()
                    break
                task = asyncio.create_task(send_one(index, piece))
                in_flight.add(task)
                task.add_done_callback(in_flight.discard)
        finally:
            try:
                await asyncio.gather(*in_flight)
            finally:
                os.close(fd)
        if failed:
            raise failed[0]
        record["meta"]["sha256"] = b64e(hasher.digest())

    async def _upload_sealed(self, record: dict[str, Any], meta: FileMeta) -> None:
        """视频缓存已经是分片密文，上传时直接发送这些分片。"""
        folder = resolve_rel(self.path, str(record["rel"]))
        blob_id = meta.file_id.hex()
        total = max(meta.size, 1)
        sent = 0

        async def one(index: int) -> None:
            nonlocal sent

            def read() -> bytes:
                blob = (folder / str(index)).read_bytes()
                if len(blob) != cipher_len(meta.size, meta.chunks, index):
                    raise ProtocolError("加密缓存损坏")
                return blob

            ciphertext = await asyncio.to_thread(read)
            await self._channel.upload(blob_id, index, ciphertext)
            sent += plaintext_len(meta.size, meta.chunks, index)
            self._progress(str(record["local_id"]), sent, total)

        await _run_indexed(meta.chunks, one)

    async def _download(self, meta: FileMeta, local_id: str,
                        store_chunk: Callable[[int, bytes], int],
                        video: VideoSource | None = None) -> None:
        blob_id = meta.file_id.hex()
        got = 0

        async def one(index: int) -> None:
            nonlocal got
            resp = await self.request(
                {"type": "blob_fetch", "id": blob_id, "idx": index},
                "blob_fetch_ok",
            )
            if resp.get("id") != blob_id or resp.get("idx") != index:
                raise ProtocolError("分片编号对不上")
            data = resp.get("_bin")
            if not isinstance(data, (bytes, bytearray)):
                encoded = resp.get("data")
                data = b64d(encoded) if isinstance(encoded, str) else None
            if data is None:
                raise ProtocolError("分片缺失")
            written = await _file_io(store_chunk, index, bytes(data))
            if video is not None:
                video.written(index)
            got += written
            self._progress(local_id, got, max(meta.size, 1))

        await _run_indexed(meta.chunks, one, video)

    async def download_to_cache(self, meta: FileMeta, local_id: str) -> None:
        """Stage ciphertext only. Publish the folder after authenticating the ordered data."""
        root = attachment_root(self.path) / "cipher"
        root.mkdir(parents=True, exist_ok=True)
        target = root / meta.file_id.hex()
        with TemporaryDirectory(dir=root, prefix=".incoming-") as temporary:
            stage = Path(temporary)

            def store_chunk(index: int, ciphertext: bytes) -> int:
                if len(ciphertext) != cipher_len(meta.size, meta.chunks, index):
                    raise AttachmentError("分片长度不对")
                (stage / str(index)).write_bytes(ciphertext)
                return plaintext_len(meta.size, meta.chunks, index)

            video = VideoSource(meta, stage, incoming=True) if media_kind(meta.mime) == "video" else None
            if video is not None:
                self.receiving_videos[target.name] = video
            try:
                await self._download(meta, local_id, store_chunk, video)
                await _file_io(verify_chunks, meta, cached_chunks(meta, stage))
                if target.exists():
                    shutil.rmtree(target)
                if video is None:
                    stage.replace(target)
                else:
                    video.publish(target)
            finally:
                if video is not None:
                    self.receiving_videos.pop(target.name, None)
                    if not video.complete:
                        video.abort()

    async def download_file(self, meta: FileMeta, dest: Path, local_id: str) -> None:
        with atomic_output(dest) as handle:
            handle.truncate(meta.size)
            out = handle.fileno()

            def write_piece(index: int, ciphertext: bytes) -> int:
                piece = decrypt_chunk(meta, index, ciphertext)
                write_at(out, piece, index * chunk_span(meta.size, meta.chunks))
                return len(piece)

            await self._download(meta, local_id, write_piece)
            path = Path(handle.name)
            digest = await _file_io(hash_file, path)
            if digest != meta.sha256 or path.stat().st_size != meta.size:
                raise AttachmentError("摘要不一致")
