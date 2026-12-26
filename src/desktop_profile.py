"""Native per-user key storage, trusted endpoints and isolated account vaults."""
from __future__ import annotations

import base64
import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src.shared.endpoint import Endpoint, PROFILE_NAME, check_hostname, write_atomic
from src.shared.wire import validate_username

KEY_NAME = "ECNUchat.Native.Device.v1"


def application_dir() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ["LOCALAPPDATA"])
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path.home() / ".local" / "share"
    return base / "ECNUchat" / "Native"


def _system_store():
    if sys.platform == "win32":
        from keyring.backends.Windows import WinVaultKeyring
        store = WinVaultKeyring()
        store.persist = "local machine"
        return store
    if sys.platform == "darwin":
        from keyring.backends.macOS import Keyring
        return Keyring()
    raise RuntimeError("此客户端需要 Windows 凭据管理器或 macOS 钥匙串")


def installation_key(store=None, *, create=True) -> Ed25519PrivateKey:
    """Run under the desktop single-instance lock. Never fall back to a plaintext key."""
    if store is None:
        store = _system_store()
    encoded = store.get_password(KEY_NAME, "device")
    if encoded is None:
        if not create:
            raise ValueError("系统中缺少原设备密钥，请勿覆盖账号数据。")
        raw = Ed25519PrivateKey.generate().private_bytes_raw()
        encoded = base64.b64encode(raw).decode("ascii")
        store.set_password(KEY_NAME, "device", encoded)
        if store.get_password(KEY_NAME, "device") != encoded:
            raise RuntimeError("设备密钥没有成功保存")
    try:
        return Ed25519PrivateKey.from_private_bytes(base64.b64decode(encoded, validate=True))
    except ValueError as exc:
        raise ValueError("该系统用户的设备密钥损坏，已停止登录。") from exc


@dataclass(frozen=True)
class Profiles:
    root: Path
    endpoint: Endpoint
    device: str

    @property
    def index(self) -> Path:
        # Keep headroom for SQLite's -wal/-shm files and nested attachment
        # paths on Windows. Compare the complete trust root in the index.
        return self.root / self.endpoint.fingerprint[:32] / "accounts.json"

    def accounts(self) -> list[str]:
        if not self.index.exists():
            return []
        state = json.loads(self.index.read_text(encoding="utf-8"))
        if (not isinstance(state, dict) or state.get("device") != self.device
                or state.get("service") != self.endpoint.fingerprint):
            raise ValueError("本机设备密钥与已有账号不符，已保留原有数据。")
        names = state.get("accounts")
        if not isinstance(names, list):
            raise ValueError("本机账号清单已损坏")
        for name in names:
            validate_username(name)
        return names

    def remember(self, username: str) -> None:
        validate_username(username)
        names = [username] + [other for other in self.accounts() if other != username]
        write_atomic(self.index, json.dumps({"device": self.device, "service": self.endpoint.fingerprint,
                                             "accounts": names}).encode())

    def db(self, username: str) -> Path:
        validate_username(username)
        return self.index.parent / (hashlib.sha256(username.encode()).hexdigest()[:32] + ".db")
