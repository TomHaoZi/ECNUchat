"""The fallback must preserve binary data and the shared descriptor's cursor."""

import os
from concurrent.futures import ThreadPoolExecutor

from src.pio import read_at, write_at


def test_positioned_io_without_native_calls(tmp_path, monkeypatch):
    monkeypatch.delattr(os, "pread", raising=False)
    monkeypatch.delattr(os, "pwrite", raising=False)
    real_write = os.write
    # A short OS write is legal and must not truncate a chunk.
    monkeypatch.setattr(os, "write", lambda fd, data: real_write(fd, data[:5]))
    blocks = [bytes([i, 0x1A, 0x0D, 0x0A]) * 16 for i in range(32)]
    with (tmp_path / "chunks").open("w+b", buffering=0) as handle:
        handle.seek(7)
        fd = handle.fileno()

        def transfer(index):
            block = blocks[index]
            offset = index * len(block)
            write_at(fd, block, offset)
            return read_at(fd, len(block), offset)

        with ThreadPoolExecutor(max_workers=4) as workers:
            assert list(workers.map(transfer, range(len(blocks)))) == blocks
        assert handle.tell() == 7
        handle.seek(0)
        assert handle.read() == b"".join(blocks)
