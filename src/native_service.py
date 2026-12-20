"""Private ECNUchat desktop relay. No HTML, HTTP file server or browser login."""
from __future__ import annotations

import argparse
import asyncio
from collections import OrderedDict
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
import ipaddress
import os
from pathlib import Path
import shutil
import sqlite3
import ssl
import time

import websockets
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

from src.desktop_profile import Endpoint, PROFILE_NAME, check_hostname
from src.device import issue_extra_code
from src.protocol import MAX_BLOB_FRAME, ProtocolError
from src.server import ChatServer
from src.store import ServerStore


def initialize(state: Path, host: str, port: int) -> Path:
    host = check_hostname(host.lower())
    if not 1 <= port <= 65535:
        raise ValueError("Invalid port")
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    if any(state.iterdir()):
        raise FileExistsError("Use an empty state directory. Existing keys will not be replaced.")
    # The issuer private key is ephemeral. Only the server's TLS key stays on disk.
    root = ec.generate_private_key(ec.SECP256R1())
    key = ec.generate_private_key(ec.SECP256R1())
    issuer = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "ECNUchat Desktop Root")])
    now = datetime.now(timezone.utc)
    try:
        san = x509.IPAddress(ipaddress.ip_address(host))
    except ValueError:
        san = x509.DNSName(host)
    def certificate(pub, subject, *, ca):
        builder = (x509.CertificateBuilder().subject_name(subject).issuer_name(issuer)
                   .public_key(pub).serial_number(x509.random_serial_number())
                   .not_valid_before(now - timedelta(minutes=10))
                   .not_valid_after(now + timedelta(days=365))
                   .add_extension(x509.BasicConstraints(ca=ca, path_length=0 if ca else None), True)
                   .add_extension(x509.KeyUsage(not ca, False, False, False, False, ca, ca, False, False), True)
                   .add_extension(x509.SubjectKeyIdentifier.from_public_key(pub), False)
                   .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(root.public_key()), False))
        if not ca:
            builder = (builder.add_extension(x509.SubjectAlternativeName([san]), False)
                       .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), False))
        return builder.sign(root, hashes.SHA256()).public_bytes(serialization.Encoding.PEM)
    ca_pem = certificate(root.public_key(), issuer, ca=True)
    leaf = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "ECNUchat Desktop")])
    with os.fdopen(os.open(state / "tls.key", os.O_CREAT | os.O_EXCL | os.O_WRONLY |
                            getattr(os, "O_BINARY", 0), 0o600), "wb") as stream:
        stream.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                       serialization.NoEncryption()))
    (state / "tls.pem").write_bytes(certificate(key.public_key(), leaf, ca=False))
    addr = f"[{host}]" if ":" in host else host
    file = state / PROFILE_NAME
    Endpoint(f"wss://{addr}:{port}", ca_pem.decode("ascii")).save(file)
    return file


class NativeRelay(ChatServer):
    def __init__(self, store):
        super().__init__(store, require_device=True)
        self.attempts = OrderedDict()
        self.clients = 0

    async def handler(self, ws):
        if self.clients >= 96:
            await ws.close(1013, "Busy")
            return
        self.clients += 1
        try:
            await super().handler(ws)
        finally:
            self.clients -= 1

    async def dispatch(self, ws, username, msg):
        if username is None:
            host = ws.remote_address[0]
            now = time.monotonic()
            start, count = self.attempts.pop(host, (now, 0))
            if now - start >= 60:
                start, count = now, 0
            self.attempts[host] = (start, count + 1)
            if len(self.attempts) > 4096:
                self.attempts.popitem(last=False)
            if count >= 60:
                raise ProtocolError("请求较多，请稍后重试")
        return await super().dispatch(ws, username, msg)

    async def on_blob_begin(self, ws, username, msg):
        if shutil.disk_usage(self.store.path.parent).free < 1024**3:
            raise ProtocolError("服务器剩余空间不足")
        return await super().on_blob_begin(ws, username, msg)

    async def on_blob_chunk_raw(self, ws, username, *args):
        if shutil.disk_usage(self.store.path.parent).free < 1024**3:
            raise ProtocolError("服务器剩余空间不足")
        return await super().on_blob_chunk_raw(ws, username, *args)


@asynccontextmanager
async def listener(state: Path, host: str, port: int):
    config = Endpoint.read(state / PROFILE_NAME)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.minimum_version = ssl.TLSVersion.TLSv1_2
    tls.load_cert_chain(state / "tls.pem", state / "tls.key")
    store = ServerStore(state / "native.db")
    try:
        server = NativeRelay(store)
        async with websockets.serve(
            server.handler, host, port, ssl=tls, origins=[None], compression=None,
            max_size=MAX_BLOB_FRAME, max_queue=4, server_header=None,
            open_timeout=8, close_timeout=3, ssl_handshake_timeout=8,
        ) as service:
            print("ECNUchat native relay ready", config.fingerprint[:12], flush=True)
            yield service
    finally:
        store.conn.close()


async def run(state: Path, host: str, port: int):
    async with listener(state, host, port):
        await asyncio.Future()


def main():
    os.umask(0o077)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--state", required=True, type=Path)
    tasks = cli.add_subparsers(dest="task", required=True)
    setup = tasks.add_parser("init")
    setup.add_argument("--host", required=True)
    setup.add_argument("--port", type=int, default=443)
    serve = tasks.add_parser("serve")
    serve.add_argument("--bind", default="0.0.0.0")
    serve.add_argument("--port", type=int, default=443)
    code = tasks.add_parser("allow-extra")
    code.add_argument("--device", required=True)
    code.add_argument("--username", required=True)
    args = cli.parse_args()
    if args.task == "init":
        print(initialize(args.state, args.host, args.port))
    elif args.task == "serve":
        asyncio.run(run(args.state, args.bind, args.port))
    else:
        db = sqlite3.connect((args.state / "native.db").resolve().as_uri() + "?mode=rw", uri=True)
        try:
            print(issue_extra_code(db, args.device.lower(), args.username))
        finally:
            db.close()


if __name__ == "__main__":
    main()
