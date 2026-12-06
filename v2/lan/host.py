"""Authenticated same-origin HTTPS adapter for the v2 PWA and Python relay."""

import argparse
import base64
import binascii
import getpass
import hashlib
import hmac
import ipaddress
import json
import mimetypes
import os
import secrets
import sqlite3
import ssl
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from v2.lan.tls import certificates
from v2.relay.relay import ApiError, DIRECTORY_HEADER, Relay, SQLiteStore, USERNAME_RE

PWA = Path(__file__).resolve().parents[1] / "pwa"
LAN_WEB = Path(__file__).resolve().with_name("web")
DEFAULT_STATE = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "ECNUchat-LAN"


class Devices:
    """Only the host operator issues credentials. One credential identifies one device."""

    def __init__(self, state):
        state.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.path = state / "access.sqlite3"
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS logins (digest BLOB PRIMARY KEY, user TEXT, device TEXT UNIQUE)")
            db.execute("CREATE TABLE IF NOT EXISTS chosen_logins (user TEXT NOT NULL, device TEXT PRIMARY KEY, "
                       "salt BLOB NOT NULL, verifier BLOB NOT NULL)")

    @staticmethod
    def _chosen_device(db, user, password):
        for device, salt, verifier in db.execute("SELECT device,salt,verifier FROM chosen_logins WHERE user=?", (user,)):
            candidate = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)
            if hmac.compare_digest(candidate, verifier):
                return user, device
        return None

    def issue(self, user, password=None):
        if not USERNAME_RE.fullmatch(user):
            raise ValueError("Use 3-20 letters, digits or underscores for the username")
        device = "dev-" + secrets.token_hex(8)
        with closing(sqlite3.connect(self.path)) as db, db:
            if password is None:
                password = secrets.token_urlsafe(18)
                db.execute("INSERT INTO logins VALUES (?,?,?)",
                           (hashlib.sha256(password.encode()).digest(), user, device))
            else:
                if not password or not password.isprintable():
                    raise ValueError("Enter a nonempty password without control characters")
                db.execute("BEGIN IMMEDIATE")
                legacy = db.execute("SELECT 1 FROM logins WHERE user=? AND digest=?",
                                    (user, hashlib.sha256(password.encode()).digest())).fetchone()
                if legacy or self._chosen_device(db, user, password):
                    raise ValueError("That username and password already belong to a device")
                salt = secrets.token_bytes(16)
                verifier = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)
                db.execute("INSERT INTO chosen_logins VALUES (?,?,?,?)", (user, device, salt, verifier))
        return device, password

    def authenticate(self, header):
        try:
            scheme, encoded = header.split(" ", 1)
            if scheme.lower() != "basic":
                return None
            user, password = base64.b64decode(encoded, validate=True).decode("utf-8").split(":", 1)
        except (ValueError, UnicodeError, binascii.Error):
            return None
        with closing(sqlite3.connect(self.path)) as db:
            legacy = db.execute("SELECT user,device FROM logins WHERE digest=? AND user=?",
                                (hashlib.sha256(password.encode()).digest(), user)).fetchone()
            return legacy or self._chosen_device(db, user, password)


class LanHandler(BaseHTTPRequestHandler):
    # Close after each response, including requests rejected before reading the body.
    timeout = 12

    def log_message(self, *args):
        pass

    def reply(self, status, data, mime="application/json", challenge=False):
        if isinstance(data, dict):
            data = json.dumps(data).encode()
        self.send_response(status)
        if challenge:
            self.send_header("WWW-Authenticate", 'Basic realm="ECNUchat LAN", charset="UTF-8"')
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; connect-src 'self'; "
                         "style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def handle_request(self):
        try:
            if self.headers.get("Host") != self.server.authority:
                raise ApiError(400, "BAD_HOST", "Use the printed address")
            path = urlsplit(self.path)
            if (self.headers.get("Origin") not in (None, "https://" + self.server.authority)
                    or (path.path.startswith("/v1/") and self.headers.get("Sec-Fetch-Site") == "cross-site")):
                raise ApiError(403, "BAD_ORIGIN", "Use the host's chat page")
            identity = self.server.devices.authenticate(self.headers.get("Authorization", ""))
            if not identity:
                self.reply(401, {"error": "DEVICE_LOGIN_REQUIRED"}, challenge=True)
                return
            if not path.path.startswith("/v1/") and self.command == "GET":
                self.asset(path.path, identity)
                return
            status, result = self.api(path, identity)
            self.reply(status, result)
        except ApiError as e:
            self.reply(e.status, {"error": e.code, "message": e.message})
        except (BrokenPipeError, ConnectionResetError):
            pass

    do_GET = do_POST = handle_request

    def asset(self, path, identity):
        name = "index.html" if path == "/" else path.lstrip("/")
        file = (PWA / name).resolve()
        if not file.is_relative_to(PWA):
            raise ApiError(404, "NOT_FOUND", "Unknown asset")
        if file.relative_to(PWA).as_posix() in {"index.html", "chat.css", "chat.js"}:
            file = LAN_WEB / file.name
        if file.suffix not in {".js", ".css", ".png", ".json"} and file != LAN_WEB / "index.html":
            raise ApiError(404, "NOT_FOUND", "Unknown asset")
        if not file.is_file():
            raise ApiError(404, "NOT_FOUND", "Unknown asset")
        data = file.read_bytes()
        if file == LAN_WEB / "index.html":
            user, device = identity
            meta = f'<meta name="ecnu-lan-device" data-user="{user}" data-device="{device}">'
            data = data.replace(b"</head>", meta.encode() + b"</head>")
        self.reply(200, data, mimetypes.guess_type(name)[0] or "application/octet-stream")

    def api(self, path, identity):
        user, device = identity
        address = user + ":" + device
        relay = self.server.relay
        query = parse_qs(path.query)
        if self.command == "GET":
            target = query.get("username", [""])[0]
            if path.path == "/v1/devices":
                return 200, relay.list_devices(target)
            if path.path == "/v1/directory":
                return 200, relay.directory(target)
            if path.path == "/v1/inbox":
                if query.get("recipient") != [address]:
                    raise ApiError(403, "WRONG_DEVICE", "Inbox belongs to a different device")
                return 200, relay.fetch_inbox(user, device, directory_user=query.get("directory_user", [None])[0])
        elif self.command == "POST":
            if self.headers.get_content_type() != "application/json":
                raise ApiError(415, "INVALID_MEDIA_TYPE", "Expected application/json")
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 2 * 1024 * 1024:
                    raise ApiError(413, "INVALID_SIZE", "Body outside allowed size")
                body = json.loads(self.rfile.read(length))
                if not isinstance(body, dict):
                    raise ValueError
            except (ValueError, UnicodeError):
                raise ApiError(400, "INVALID_JSON", "Invalid request body")
            if path.path == "/v1/devices/register":
                if (body.get("username"), body.get("device")) != identity:
                    raise ApiError(403, "WRONG_DEVICE", "Registration belongs to a different device")
                return 200, relay.register_device(body)
            if path.path == "/v1/bundles/fetch":
                if not all(isinstance(body.get(key), str) for key in ("username", "device")):
                    raise ApiError(400, "INVALID_ADDRESS", "Expected username and device")
                return 200, relay.fetch_bundle(body["username"], body["device"])
            if path.path in ("/v1/directory/envelopes", "/v1/envelopes"):
                if body.get("sender") != address:
                    raise ApiError(403, "WRONG_DEVICE", "Sender must match login")
                guarded = path.path == "/v1/directory/envelopes"
                version = self.headers.get(DIRECTORY_HEADER)
                if guarded and not version:
                    raise ApiError(400, "MISSING_VERSION", "Directory version required")
                if not guarded and body.get("message_type") != "pq_ack_v1":
                    raise ApiError(400, "EXPECTED_RECEIPT", "Data requires a verified directory")
                return 201, relay.send_envelope(body, version)
        raise ApiError(404, "NOT_FOUND", "Unknown route")


def make_server(host, port, state):
    ip = ipaddress.IPv4Address(host)
    if not any(ip in net for net in PRIVATE_NETWORKS):
        raise ValueError("Choose the host's private Wi-Fi IPv4 address")
    devices = Devices(state)
    ca, certificate, key = certificates(state, host)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(certificate, key)
    server = ThreadingHTTPServer((host, port), LanHandler)
    server.authority = f"{host}:{server.server_port}"
    server.devices = devices
    server.relay = Relay(SQLiteStore(str(state / "mailbox.sqlite3")))
    server.socket = context.wrap_socket(server.socket, server_side=True, do_handshake_on_connect=False)
    return server, ca


PRIVATE_NETWORKS = tuple(map(ipaddress.IPv4Network, ["10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE)
    commands = parser.add_subparsers(dest="command", required=True)
    invite = commands.add_parser("invite")
    invite.add_argument("username")
    invite.add_argument("--choose-password", action="store_true", help="prompt for your own device password")
    for name in ("serve", "stop"):
        command = commands.add_parser(name)
        command.add_argument("--host", required=True, type=ipaddress.IPv4Address)
        command.add_argument("--port", type=int, default=8443)
    args = parser.parse_args()
    if args.command == "invite":
        chosen = getpass.getpass("Device password: ") if args.choose_password else None
        try:
            device, password = Devices(args.state).issue(args.username, chosen)
        except ValueError as e:
            parser.error(str(e))
        print(f"Username: {args.username}\nDevice: {device}")
        if chosen is None:
            print(f"Password: {password}")
        return
    host = str(args.host)
    stop_file = args.state / host / f"stop-{args.port}"
    if args.command == "stop":
        stop_file.touch()
        return
    server, ca = make_server(host, args.port, args.state)
    stop_file.unlink(missing_ok=True)
    print(f"https://{server.authority}/\nCertificate: {ca}\nSHA-256: {hashlib.sha256(ca.read_bytes()).hexdigest()}", flush=True)
    with server:
        try:
            server.timeout = 0.5
            while not stop_file.exists():
                server.handle_request()
        except KeyboardInterrupt:
            pass
        finally:
            stop_file.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
