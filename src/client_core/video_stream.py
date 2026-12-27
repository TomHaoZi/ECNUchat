"""Seekable authenticated video reads shared by the downloader and the decoder.

The event loop chooses chunk order. The decoder only reads the local encrypted
cache, never the WebSocket, the account database or a plaintext temporary file.
"""

from __future__ import annotations

import threading
from collections import OrderedDict
from pathlib import Path
from typing import Iterator

from src.attachments import AttachmentError, FileMeta, decrypt_chunk
from src.shared.frames import chunk_span, cipher_len, plaintext_len


class VideoSource:
    """One active download or an already verified local attachment."""

    def __init__(self, meta: FileMeta, folder: Path, *, incoming: bool = False) -> None:
        self.meta = meta
        self.span = chunk_span(meta.size, meta.chunks)
        self._folder = folder
        self._changed = threading.Condition()
        self._ready: set[int] = set()
        self._pending = OrderedDict.fromkeys(range(meta.chunks) if incoming else ())
        if len(self._pending) > 1:
            # MP4 metadata (moov) may follow the media data.
            self._pending.move_to_end(meta.chunks - 1, last=False)
            self._pending.move_to_end(0, last=False)
        self.received = 0 if incoming else meta.size
        self.complete = not incoming
        self.error = ""

    def reader(self) -> VideoReader:
        return VideoReader(self)

    def indices(self) -> Iterator[int]:
        while True:
            with self._changed:
                if not self._pending:
                    return
                index, _ = self._pending.popitem(last=False)
            yield index

    def written(self, index: int) -> None:
        # Notify only once the entire ciphertext and tag are on disk.
        with self._changed:
            self._ready.add(index)
            self.received += plaintext_len(self.meta.size, self.meta.chunks, index)
            self._changed.notify_all()

    def publish(self, target: Path) -> None:
        # Serialize directory rename with open/read/close, including on Windows.
        with self._changed:
            self._folder.replace(target)
            self._folder = target
            self.complete = True
            self._ready.clear()
            self._changed.notify_all()

    def abort(self) -> None:
        with self._changed:
            self.error = "视频接收中断或校验失败，已停止播放"
            self._changed.notify_all()

    def read_chunk(self, index: int, reader: VideoReader) -> bytes:
        with self._changed:
            if not self.complete and index not in self._ready:
                # A seek promotes the desired chunk and its immediate successor.
                for candidate in (index + 1, index):
                    if candidate in self._pending:
                        self._pending.move_to_end(candidate, last=False)
                reader.buffering = True
                try:
                    arrived = self._changed.wait_for(
                        lambda: reader.closed or self.error or self.complete or index in self._ready,
                        timeout=60,
                    )
                finally:
                    reader.buffering = False
                if not arrived:
                    raise AttachmentError("等待视频分片超时，请稍后重试")
            if reader.closed:
                return b""
            if self.error:
                raise AttachmentError(self.error)
            length = cipher_len(self.meta.size, self.meta.chunks, index)
            with (self._folder / str(index)).open("rb") as handle:
                ciphertext = handle.read(length + 1)
        # No byte reaches the decoder until the complete chunk passes AEAD.
        return decrypt_chunk(self.meta, index, ciphertext)


class VideoReader:
    """Single decoder cursor. Keep at most one decrypted chunk across reads."""

    def __init__(self, source: VideoSource) -> None:
        self._source = source
        self.size = source.meta.size
        self._index = -1
        self._plain = b""
        self.closed = False
        self.buffering = False

    @property
    def received(self) -> int:
        return self._source.received

    @property
    def complete(self) -> bool:
        return self._source.complete

    @property
    def error(self) -> str:
        return self._source.error

    def read_at(self, offset: int, count: int) -> bytes:
        if self.closed or count <= 0 or offset >= self.size:
            return b""
        if self.error or offset < 0:
            raise AttachmentError(self.error or "视频位置无效")
        # A short read at the chunk boundary lets the decoder consume the first
        # verified bytes without waiting for an unrelated later chunk.
        index, start = divmod(offset, self._source.span)
        if index != self._index:
            chunk = self._source.read_chunk(index, self)
            with self._source._changed:
                if self.closed:
                    return b""
                if self.error:
                    raise AttachmentError(self.error)
                self._index, self._plain = index, chunk
        return self._plain[start:start + count]

    def close(self) -> None:
        with self._source._changed:
            self.closed = True
            self._plain = b""
            self._source._changed.notify_all()
