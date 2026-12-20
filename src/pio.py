"""Positioned I/O for the binary file descriptors used by attachment workers."""

import os
from contextlib import contextmanager
from threading import Lock


BINARY = getattr(os, "O_BINARY", 0)
_position_lock = Lock()


@contextmanager
def _at_offset(fd: int, offset: int):
    # Windows lacks pread/pwrite. Workers may share this descriptor, so
    # seeking, transferring and restoring the cursor must be one operation.
    with _position_lock:
        previous = os.lseek(fd, 0, os.SEEK_CUR)
        os.lseek(fd, offset, os.SEEK_SET)
        try:
            yield
        finally:
            os.lseek(fd, previous, os.SEEK_SET)


def read_at(fd: int, size: int, offset: int) -> bytes:
    if hasattr(os, "pread"):
        return os.pread(fd, size, offset)
    with _at_offset(fd, offset):
        return os.read(fd, size)


def write_at(fd: int, data: bytes, offset: int) -> None:
    remaining = memoryview(data)
    while remaining:
        if hasattr(os, "pwrite"):
            written = os.pwrite(fd, remaining, offset)
        else:
            with _at_offset(fd, offset):
                written = os.write(fd, remaining)
        if not written:
            raise OSError("Incomplete attachment write")
        offset += written
        remaining = remaining[written:]
