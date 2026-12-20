"""Create a real sparse file so size-limit tests don't allocate 8 GiB on NTFS."""
from pathlib import Path
import sys


def large_test_file(path: Path, size: int):
    with path.open("wb") as handle:
        if sys.platform == "win32":
            import ctypes
            import msvcrt
            written = ctypes.c_ulong()
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            if not kernel.DeviceIoControl(
                ctypes.c_void_p(msvcrt.get_osfhandle(handle.fileno())),
                0x900C4,  # FSCTL_SET_SPARSE
                None, 0, None, 0, ctypes.byref(written), None,
            ):
                raise ctypes.WinError(ctypes.get_last_error())
        handle.seek(size - 1)
        handle.write(b"x")
    assert path.stat().st_size == size
