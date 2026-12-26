"""Read and write the public connection profile shared by service and desktop."""

from __future__ import annotations

import ipaddress
import json
import os
from dataclasses import dataclass
from pathlib import Path
import re
import ssl
import tempfile
from urllib.parse import urlsplit

from cryptography import x509
from cryptography.hazmat.primitives import hashes


PROFILE_NAME = "connection.ecnuchat"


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
