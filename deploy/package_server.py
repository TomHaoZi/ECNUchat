"""Build an allowlisted server archive. Never walk a checkout containing account data."""
from __future__ import annotations

import hashlib
from pathlib import Path
import tarfile

MODULES = (
    "__init__", "native_service", "server", "groups", "pio", "social", "social_api",
    "backend/__init__", "backend/accounts", "backend/blobs", "backend/devices",
    "backend/groups", "backend/schema", "backend/store",
    "shared/__init__", "shared/device", "shared/endpoint", "shared/frames",
    "shared/verification", "shared/wire",
)
ROOT = Path(__file__).resolve().parents[1]


def package(output: Path) -> str:
    members = [f"src/{module}.py" for module in MODULES]
    members.extend(["LICENSE", "deploy/ecnuchat-native.service", "deploy/requirements.txt",
                    "deploy/ecnuchat-allow-extra"])
    output.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(output, "w:gz") as archive:
        for member in members:
            src = ROOT / member
            if src.is_symlink() or not src.is_file() or not src.resolve().is_relative_to(ROOT):
                raise RuntimeError(member)
            if member.startswith("deploy/"):
                from io import BytesIO
                data = src.read_bytes().replace(b"\r\n", b"\n")
                info = tarfile.TarInfo(member)
                info.size = len(data)
                archive.addfile(info, BytesIO(data))
            else:
                archive.add(src, arcname=member, recursive=False)
    return hashlib.sha256(output.read_bytes()).hexdigest()


if __name__ == "__main__":
    print(package(ROOT / "dist" / "ECNUchat-Native-Server.tar.gz"))
