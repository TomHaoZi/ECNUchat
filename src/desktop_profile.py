"""Native per-user key storage, trusted endpoints and isolated account vaults."""
from __future__ import annotations

import base64
import hashlib
import ipaddress
import json
import os
from dataclasses import dataclass
from pathlib import Path
import re
import ssl
import sys
import tempfile
from urllib.parse import urlsplit

from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src.protocol import validate_username

KEY_NAME = "ECNUchat.Native.Device.v1"
PROFILE_NAME = "connection.ecnuchat"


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


def check_hostname(host: str) -> str:
    try:
        return str(ipaddress.ip_address(host))
    except ValueError:
        if len(host) > 253 or not all(
            re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
            for label in host.split(".")
        ):
            raise ValueError("服务地址不正确") from None
        return host


def write_atomic(path: Path, data: bytes) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp.write(data)
        temp.flush()
        os.fsync(temp.fileno())
    try:
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


@dataclass(frozen=True)
class Endpoint:
    server: str
    ca: str

    @classmethod
    def read(cls, path: Path) -> Endpoint:
        if not path.is_file() or path.stat().st_size > 16384:
            raise ValueError("请选择有效的 ECNUchat 连接文件")
        info = json.loads(path.read_text(encoding="utf-8-sig"))
        if (not isinstance(info, dict) or set(info) != {"version", "server", "ca"}
                or info["version"] != 1 or not isinstance(info["server"], str)
                or not isinstance(info["ca"], str)):
            raise ValueError("连接文件格式不正确")
        addr = info["server"]
        url = urlsplit(addr)
        if url.scheme != "wss" or not url.hostname or url.port == 0:
            raise ValueError("仅支持加密的桌面服务地址")
        host = check_hostname(url.hostname)
        netloc = f"[{host}]" if ":" in host else host
        if addr != "wss://" + netloc + (f":{url.port}" if url.port else ""):
            raise ValueError("连接文件不能包含用户信息、路径或其他参数")
        ca = info["ca"]
        if not re.fullmatch(r"-----BEGIN CERTIFICATE-----\n[A-Za-z0-9+/=\n]+-----END CERTIFICATE-----\n?", ca):
            raise ValueError("连接文件缺少有效的公钥证书")
        cert = x509.load_pem_x509_certificate(ca.encode("ascii"))
        if not cert.extensions.get_extension_for_class(x509.BasicConstraints).value.ca:
            raise ValueError("连接文件缺少可信根证书")
        return cls(addr, ca)

    @property
    def fingerprint(self) -> str:
        return x509.load_pem_x509_certificate(self.ca.encode()).fingerprint(hashes.SHA256()).hex()

    def context(self) -> ssl.SSLContext:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        context.load_verify_locations(cadata=self.ca)
        return context

    def save(self, path: Path) -> None:
        write_atomic(path, json.dumps({"version": 1, "server": self.server, "ca": self.ca}).encode())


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
