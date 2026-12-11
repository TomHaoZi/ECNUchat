"""Authenticated same-origin HTTPS adapter for the v2 PWA and Python relay."""

import argparse
import getpass
import hashlib
import hmac
import ipaddress
import json
import mimetypes
import os
import re
import secrets
import sqlite3
import ssl
from contextlib import closing, contextmanager
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from v2.lan.auth import BrowserAuth
from v2.lan.attachments import CHUNK
from v2.lan.discovery import is_site_name, serve_site
from v2.lan.group_heads import reset_groups
from v2.lan.pairing import LanMailbox
from v2.lan.tls import certificate_directory, certificates
from v2.lan.typing import Typing
from v2.relay.relay import ApiError, DIRECTORY_HEADER, Relay, USERNAME_RE

PWA = Path(__file__).resolve().parents[1] / "pwa"
LAN_WEB = Path(__file__).resolve().with_name("web")
DEFAULT_STATE = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "ECNUchat-LAN"


class Devices:
    """Each credential identifies one device. Only the host can add one to an existing name."""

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

    def issue(self, user, password=None, *, new_user=False):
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
                if new_user and db.execute("SELECT 1 FROM logins WHERE user=? UNION ALL "
                                           "SELECT 1 FROM chosen_logins WHERE user=? LIMIT 1", (user, user)).fetchone():
                    raise ApiError(409, "NAME_TAKEN", "Username already registered")
                legacy = db.execute("SELECT 1 FROM logins WHERE user=? AND digest=?",
                                    (user, hashlib.sha256(password.encode()).digest())).fetchone()
                if legacy or self._chosen_device(db, user, password):
                    raise ValueError("That username and password already belong to a device")
                salt = secrets.token_bytes(16)
                verifier = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)
                db.execute("INSERT INTO chosen_logins VALUES (?,?,?,?)", (user, device, salt, verifier))
        return device, password

    def authenticate(self, user, password):
        with closing(sqlite3.connect(self.path)) as db:
            legacy = db.execute("SELECT user,device FROM logins WHERE digest=? AND user=?",
                                (hashlib.sha256(password.encode()).digest(), user)).fetchone()
            return legacy or self._chosen_device(db, user, password)


class LanHandler(BaseHTTPRequestHandler):
    # Close after each response, including requests rejected before reading the body.
    timeout = 12

    def log_message(self, *args):
        pass

    def reply(self, status, data, mime="application/json", cookie=None):
        if isinstance(data, dict):
            data = json.dumps(data).encode()
        self.send_response(status)
        if cookie is not None:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; connect-src 'self'; "
                         "style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; form-action 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def handle_request(self):
        try:
            hosts = self.headers.get_all("Host", [])
            route = self.server.sites.get(hosts[0]) if len(hosts) == 1 else None
            if route is None or self.connection.context is not route[0]:
                raise ApiError(400, "BAD_HOST", "Use the printed address")
            self.origin = route[1]
            path = urlsplit(self.path)
            origins = self.headers.get_all("Origin", [])
            if (origins not in ([], [self.origin])
                    or (path.path.startswith("/v1/") and self.headers.get("Sec-Fetch-Site") == "cross-site")):
                raise ApiError(403, "BAD_ORIGIN", "Use the host's chat page")
            auth = self.server.auth
            if self.command == "GET" and path.path == "/lan-site.json":
                self.reply(200, {"origin": self.server.site_origin, "legacy_origin": self.server.legacy_origin})
                return
            if self.command == "GET" and path.path == "/fixed-ca.cer" and self.server.fixed_ca_der is not None:
                self.reply(200, self.server.fixed_ca_der, "application/pkix-cert")
                return
            if self.command == "GET" and path.path == "/help":
                self.reply(200, (LAN_WEB / "help.html").read_bytes(), "text/html; charset=utf-8")
                return
            token = auth.token(self.headers.get("Cookie", ""))
            if path.path.startswith("/auth/") and self.command == "POST":
                if origins != [self.origin]:
                    raise ApiError(403, "BAD_ORIGIN", "Use the host's login page")
                self.auth_action(path.path, token)
                return
            identity = auth.session(token, self.origin, hide_moved=not path.path.startswith("/v1/"))
            if not identity:
                if self.command == "GET" and path.path in ("/", "/index.html"):
                    self.reply(200, (LAN_WEB / "login.html").read_bytes(), "text/html; charset=utf-8")
                elif self.command == "GET" and path.path in ("/login.js", "/chat.css", "/icon-192.png", "/move.html",
                                                             "/move.js", "/origin-guard.js",
                                                             "/vendor/nacl-fast.min.js", "/crypto.js"):
                    self.asset(path.path, None)
                else:
                    self.reply(401, {"error": "DEVICE_LOGIN_REQUIRED"})
                return
            if not path.path.startswith("/v1/") and self.command == "GET":
                self.asset(path.path, identity)
                return
            if self.headers.get("X-ECNU-Device") != identity[1]:
                raise ApiError(401, "SESSION_CHANGED", "Sign in with this device")
            if self.server.relay.store.is_revoked(*identity):
                auth.logout(token, self.origin)
                self.reply(401, {"error": "DEVICE_REVOKED"}, cookie=auth.cookie(""))
                return
            epoch = self.server.relay.store.group_heads.epoch()
            if self.headers.get("X-ECNU-Group-Epoch", "0") != str(epoch):
                # Even previously deployed pages reload their authenticated HTML
                # on 401. Keep the cookie so the new page can clean local history.
                raise ApiError(401, "GROUP_RESET_REQUIRED", "请刷新页面同步群聊")
            with auth.device_access(identity[1], self.origin) as access:
                status, result = self.api(path, identity, access)
            self.reply(status, result, "application/octet-stream" if isinstance(result, bytes) else "application/json")
        except ApiError as e:
            self.reply(e.status, {"error": e.code, "message": e.message})
        except sqlite3.OperationalError as error:
            if getattr(error, "sqlite_errorcode", None) not in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                raise
            self.reply(503, {"error": "RETRY", "message": "Please retry shortly"})
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    do_GET = do_POST = handle_request

    def json_body(self, limit):
        if self.headers.get_content_type() != "application/json":
            raise ApiError(415, "INVALID_MEDIA_TYPE", "Expected application/json")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= limit:
                raise ApiError(413, "INVALID_SIZE", "Body outside allowed size")
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict):
                raise ValueError
            return body
        except (ValueError, UnicodeError, RecursionError):
            raise ApiError(400, "INVALID_JSON", "Invalid request body")

    def auth_action(self, path, token):
        auth = self.server.auth
        body = self.json_body(8192)
        move_from = body.get("moveFrom")
        if "moveFrom" in body and (path not in ("/auth/login", "/auth/finish")
                or self.origin != self.server.site_origin or self.origin == self.server.legacy_origin
                or move_from not in self.server.legacy_origins):
            raise ApiError(403, "BAD_ORIGIN", "Choose the original site for this LAN")
        if path == "/auth/logout":
            auth.logout(token, self.origin)
            self.reply(200, {"ok": True}, cookie=auth.cookie(""))
            return
        if path == "/auth/finish":
            session = auth.finish(body, token, self.origin, move_from)
            self.reply(200, {"ok": True}, cookie=auth.cookie(session))
            return
        if path not in ("/auth/register", "/auth/login"):
            raise ApiError(404, "NOT_FOUND", "Unknown route")
        user, password = body.get("username"), body.get("password")
        if (not isinstance(user, str) or not USERNAME_RE.fullmatch(user) or not isinstance(password, str)
                or not password or not password.isprintable()):
            raise ApiError(400, "INVALID_CREDENTIALS", "Invalid username or password")
        auth.limit(self.client_address[0])
        if not auth.slots.acquire(blocking=False):
            raise ApiError(429, "TOO_MANY_ATTEMPTS", "Try again shortly")
        try:
            if path == "/auth/register":
                if not re.fullmatch(r"[A-Za-z0-9_]{3,20}", user) or not 6 <= len(password) <= 128:
                    raise ApiError(400, "INVALID_SIGNUP", "Invalid username or password length")
                device, _ = self.server.devices.issue(user, password, new_user=True)
            else:
                identity = self.server.devices.authenticate(user, password)
                if not identity:
                    raise ApiError(401, "LOGIN_FAILED", "Incorrect username or password")
                _, device = identity
            record = self.server.relay.store.get_device(user, device)
            if not record and self.server.relay.store.is_revoked(user, device):
                raise ApiError(403, "DEVICE_REVOKED", "This device has been revoked")
            previous_key = None
            if record:
                previous_key = record.get("identity_key") or (record.get("public_keys") or {}).get("ik_sign_pub")
                if not isinstance(previous_key, str) or not previous_key:
                    raise ApiError(403, "DEVICE_KEY_MISMATCH", "Previously registered signing key is unavailable")
            challenge = auth.begin(user, device, previous_key, self.origin, move_from)
            challenge["needsBundle"] = record is None
            self.reply(200, challenge)
        finally:
            auth.slots.release()

    def asset(self, path, identity):
        name = "index.html" if path == "/" else path.lstrip("/")
        file = (PWA / name).resolve()
        if not file.is_relative_to(PWA):
            raise ApiError(404, "NOT_FOUND", "Unknown asset")
        if file.relative_to(PWA).as_posix() in {"index.html", "chat.css", "chat.js", "login.js", "move.html", "move.js", "origin-guard.js", "pairing.js", "media.js", "composer.js", "delivery.js", "groups.js", "group-invites.js", "social.js", "social.css", "privacy.js", "threads.js", "message-actions.js", "typing.js", "video-stream.js", "video-worker.js"}:
            file = LAN_WEB / file.name
        if file.suffix not in {".js", ".css", ".png", ".json"} and file not in (LAN_WEB / "index.html", LAN_WEB / "move.html"):
            raise ApiError(404, "NOT_FOUND", "Unknown asset")
        if not file.is_file():
            raise ApiError(404, "NOT_FOUND", "Unknown asset")
        data = file.read_bytes()
        if identity and file in (LAN_WEB / "index.html", LAN_WEB / "move.html"):
            user, device = identity
            epoch = self.server.relay.store.group_heads.epoch()
            sites = ""
            if self.server.site_origin != self.server.legacy_origin:
                sites = (f' data-site-origin="{self.server.site_origin}"'
                         f' data-legacy-origins="{" ".join(self.server.legacy_origins)}"')
            meta = f'<meta name="ecnu-lan-device" data-user="{user}" data-device="{device}" data-group-epoch="{epoch}"{sites}>'
            data = data.replace(b"</head>", meta.encode() + b"</head>")
        self.reply(200, data, mimetypes.guess_type(name)[0] or "application/octet-stream")

    def api(self, path, identity, access):
        user, device = identity
        address = user + ":" + device
        relay = self.server.relay
        query = parse_qs(path.query)
        if path.path == "/v1/typing" and self.command == "POST":
            self.server.typing.update(address,self.json_body(49152))
            return 200, {"ok":True}
        if path.path.startswith("/v1/social/"):
            body = self.json_body(32768) if self.command == "POST" else {k:v[0] for k,v in query.items()}
            return 200, relay.store.social.request(self.command, path.path.removeprefix("/v1/social/"), identity, body)
        if path.path == "/v1/files" and self.command == "POST":
            data = self.json_body(256)
            return 200, relay.store.attachments.begin(data.get("id"), address, data.get("size"),
                                                      group=data.get("group") is True)
        chunk = re.fullmatch(r"/v1/files/([0-9a-f]{32})/([0-9]{1,3})", path.path)
        if chunk:
            blob, index = chunk[1], int(chunk[2])
            if self.command == "GET":
                return 200, relay.store.attachments.read(blob, address, index)
            if self.headers.get_content_type() != "application/octet-stream":
                raise ApiError(415, "INVALID_MEDIA_TYPE", "Expected ciphertext")
            length = self.headers.get("Content-Length", "")
            if not re.fullmatch(r"[0-9]{1,7}", length) or not 28 <= int(length) <= CHUNK+28:
                raise ApiError(413, "INVALID_SIZE", "Invalid chunk size")
            data = self.rfile.read(int(length))
            if len(data) != int(length):
                raise ApiError(400, "INVALID_CHUNK", "Incomplete request")
            relay.store.attachments.put(blob, address, index, data)
            return 200, {"ok": True}
        if self.command == "GET":
            target = query.get("username", [""])[0]
            if path.path in ("/v1/devices", "/v1/directory", "/v1/pair/bundle"):
                relay.store.social.require_directory(identity, target)
            if path.path == "/v1/devices":
                return 200, relay.list_devices(target)
            if path.path == "/v1/directory":
                return 200, relay.directory(target)
            if path.path == "/v1/pair/active":
                return 200, {"ids": relay.store.active_ids(identity)}
            if path.path == "/v1/pair/bundle":
                peer_device = query.get("device", [""])[0]
                record = relay.store.get_device(target, peer_device)
                if not record:
                    raise ApiError(404, "DEVICE_NOT_READY", "Device is unavailable")
                # Pairing uses only the signed prekey; no ratchet or KEM
                # one-time prekeys are needed or consumed by this request.
                keys = record.get("public_keys") or {}
                return 200, {key: keys.get(key) for key in ("ik_sign_pub", "ik_dh_pub", "spk_pub", "spk_signature")}
            if path.path == "/v1/inbox":
                if query.get("recipient") != [address]:
                    raise ApiError(403, "WRONG_DEVICE", "Inbox belongs to a different device")
                reader = relay.store.peek_mail if query.get("delivery") == ["ack"] else None
                relay.store.social.presence(user)
                directory_user = query.get("directory_user", [None])[0]
                if directory_user:
                    try:
                        relay.store.social.require_directory(identity, directory_user)
                    except ApiError:
                        directory_user = None
                read_mail = partial(reader or relay.store.pop_all, allow_groups=self.headers.get("X-ECNU-Group-Consent") == "2")
                inbox = relay.fetch_inbox(user, device, directory_user=directory_user, read_mail=read_mail)
                if reader:
                    inbox["delivery"] = "ack"
                    hints = self.server.typing.inbox(address)
                    if hints:
                        inbox["typing"] = hints
                removed = relay.store.social.disconnected(identity)
                if removed:
                    inbox["removed_contacts"] = removed
                events = relay.store.pending(user, device)
                if events:
                    inbox["pairings"] = events
                return 200, inbox
        elif self.command == "POST":
            if path.path == "/v1/groups/advance":
                if self.headers.get("X-ECNU-Group-Consent") != "2":
                    raise ApiError(426, "GROUP_UPGRADE_REQUIRED", "请刷新页面后使用入群审批")
                return 200, relay.store.group_heads.advance(self.json_body(256), address)
            if path.path == "/v1/inbox/ack":
                return 200, relay.store.acknowledge_mail(identity, self.json_body(12288).get("ids"))
            if path.path in ("/v1/pair/create", "/v1/pair/resolve", "/v1/pair/claim", "/v1/pair/ack"):
                return 200, relay.store.pairing(path.path.rsplit("/", 1)[1], identity, self.json_body(2048))
            body = self.json_body(2 * 1024 * 1024)
            if path.path == "/v1/devices/register":
                if (body.get("username"), body.get("device")) != identity:
                    raise ApiError(403, "WRONG_DEVICE", "Registration belongs to a different device")
                pub = self.server.auth.public_key(access, device)
                bundle = body.get("public_keys")
                if not pub or body.get("identity_key") != pub or not isinstance(bundle, dict) or bundle.get("ik_sign_pub") != pub:
                    raise ApiError(403, "DEVICE_KEY_MISMATCH", "Use the identity that signed in")
                return 200, relay.register_device(body)
            if path.path == "/v1/bundles/fetch":
                if not all(isinstance(body.get(key), str) for key in ("username", "device")):
                    raise ApiError(400, "INVALID_ADDRESS", "Expected username and device")
                relay.store.social.require_directory(identity, body["username"])
                return 200, relay.fetch_bundle(body["username"], body["device"])
            if path.path in ("/v1/directory/envelopes", "/v1/envelopes"):
                if body.get("kind") == "retired_group_ratchet":
                    raise ApiError(400, "INVALID_KIND", "Reserved envelope type")
                if body.get("kind") == "group_meta" and self.headers.get("X-ECNU-Group-Consent") != "2":
                    raise ApiError(426, "GROUP_UPGRADE_REQUIRED", "请刷新页面后使用入群审批")
                if body.get("kind") == "group_meta":
                    epoch = body.get("group_epoch", 0)
                    if type(epoch) is not int or epoch != relay.store.group_heads.epoch():
                        raise ApiError(409, "GROUP_DISSOLVED", "群消息已过期")
                if body.get("sender") != address:
                    raise ApiError(403, "WRONG_DEVICE", "Sender must match login")
                guarded = path.path == "/v1/directory/envelopes"
                version = self.headers.get(DIRECTORY_HEADER)
                if guarded and not version:
                    raise ApiError(400, "MISSING_VERSION", "Directory version required")
                if not guarded and body.get("message_type") != "pq_ack_v1":
                    raise ApiError(400, "EXPECTED_RECEIPT", "Data requires a verified directory")
                body.pop("envelope_id", None)
                if guarded and body.get("kind") in ("chat", "group_meta", "thread_init") and "attachment_id" not in body and all(isinstance(body.get(k), str) for k in ("recipient","ciphertext")):
                    # A retry sends the original ratchet ciphertext. Hash it within this
                    # authenticated device pair so no extra delivery token crosses the wire.
                    identity_input = json.dumps([address,body["recipient"],body["ciphertext"]]).encode()
                    body["envelope_id"] = "t-" + hashlib.sha256(identity_input).hexdigest()[:32]
                result = relay.send_envelope(body, version)
                if guarded and body.get("kind") in ("chat","file","group_meta"):
                    self.server.typing.clear(address)
                return 201, result
        raise ApiError(404, "NOT_FOUND", "Unknown route")


def lock_host_state(state, *, exclusive=False):
    lock = sqlite3.connect(state / "host-lock.sqlite3", timeout=0, check_same_thread=False)
    try:
        if exclusive:
            lock.execute("BEGIN EXCLUSIVE")
        else:
            # Other listening addresses can share this state. An offline
            # maintenance command needs every serving process to release it.
            lock.execute("BEGIN")
            lock.execute("SELECT count(*) FROM sqlite_master").fetchone()
    except sqlite3.OperationalError as error:
        lock.close()
        raise ValueError("Stop the LAN host before changing this mailbox") from error
    return lock


class LanServer(ThreadingHTTPServer):
    # Finish requests on the old interface before closing its mailbox or
    # releasing the maintenance lock during an address change.
    daemon_threads = False

    def server_close(self):
        try:
            super().server_close()
        finally:
            if getattr(self, "relay", None):
                self.relay.store.conn.close()
            if getattr(self, "state_lock", None):
                self.state_lock.close()
                self.state_lock = None


def tls_context(state, host):
    ca, certificate, key = certificates(state, host)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(certificate, key)
    return ca, context


def site_authority(host, port):
    return host if port == 443 else f"{host}:{port}"


def known_ip_origins(state, port):
    origins = []
    for directory in state.iterdir():
        try:
            ip = ipaddress.IPv4Address(directory.name)
        except ValueError:
            continue
        if (any(ip in network for network in PRIVATE_NETWORKS)
                and (directory / "ECNUchat-LAN.cer").is_file() and (directory / "server.pem").is_file()):
            origins.append("https://" + site_authority(str(ip), port))
    return tuple(sorted(origins))


def make_server(host, port, state, *, site_name=None):
    ip = ipaddress.IPv4Address(host)
    if not any(ip in net for net in PRIVATE_NETWORKS):
        raise ValueError("Choose the host's private Wi-Fi IPv4 address")
    if site_name is not None and not is_site_name(site_name):
        raise ValueError("Choose one lowercase DNS label followed by .local")
    host = str(ip)
    devices = Devices(state)
    ca, context = tls_context(state, host)
    named_context = context
    if site_name:
        ca, named_context = tls_context(state, site_name)

        def select_certificate(connection, name, initial_context):
            if name == site_name:
                connection.context = named_context
            elif name not in (None, host):
                return ssl.ALERT_DESCRIPTION_UNRECOGNIZED_NAME

        context.sni_callback = select_certificate
    server = LanServer((host, port), LanHandler)
    try:
        server.state_lock = lock_host_state(state)
        port = server.server_port
        server.legacy_authority = site_authority(host, port)
        server.authority = site_authority(site_name or host, port)
        server.legacy_origin = "https://" + server.legacy_authority
        server.site_origin = "https://" + server.authority
        server.fixed_ca_der = ca.read_bytes() if site_name else None
        server.sites = {server.legacy_authority: (context, server.legacy_origin),
                        server.authority: (named_context, server.site_origin)}
        if port == 443:
            server.sites.update({name + ":443": rule for name, rule in server.sites.items()})
        server.legacy_origins = known_ip_origins(state, port) if site_name else ()
        server.devices = devices
        server.auth = BrowserAuth(devices.path, server.legacy_origin, port)
        server.relay = Relay(LanMailbox(str(state / "mailbox.sqlite3")))
        server.typing = Typing(server.relay.store)
        server.socket = context.wrap_socket(server.socket, server_side=True, do_handshake_on_connect=False)
    except BaseException:
        server.server_close()
        raise
    return server, ca


PRIVATE_NETWORKS = tuple(map(ipaddress.IPv4Network, ["10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, default=DEFAULT_STATE)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("reset-groups", help="dissolve every group in the stopped LAN mailbox")
    invite = commands.add_parser("invite")
    invite.add_argument("username")
    invite.add_argument("--choose-password", action="store_true", help="prompt for your own device password")
    for name in ("serve", "stop"):
        command = commands.add_parser(name)
        command.add_argument("--host", required=name == "serve", type=ipaddress.IPv4Address)
        command.add_argument("--port", type=int, default=8443)
        command.add_argument("--site-name", help="fixed HTTPS hostname, such as study-room.local")
        if name == "serve":
            command.add_argument("--interface", type=int, help="track address changes on this adapter index")
    args = parser.parse_args()
    if args.command == "reset-groups":
        mailbox = args.state / "mailbox.sqlite3"
        if not mailbox.is_file():
            parser.error("No existing LAN mailbox at " + str(mailbox))
        try:
            uri = mailbox.resolve().as_uri() + "?mode=rw"
            with closing(lock_host_state(args.state, exclusive=True)), closing(sqlite3.connect(uri, uri=True)) as db:
                print(json.dumps(reset_groups(db)))
        except (ValueError, sqlite3.Error) as error:
            parser.error(str(error))
        return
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
    if args.site_name is not None and not is_site_name(args.site_name):
        parser.error("Choose one lowercase DNS label followed by .local")
    if not args.host and not args.site_name:
        parser.error("Choose --host or --site-name")
    stop_name = f"stop-{args.port}"
    if args.command == "stop":
        folder = certificate_directory(args.state, args.site_name or str(args.host))
        if not folder.is_dir():
            parser.error("No LAN host state at " + str(folder))
        (folder / stop_name).touch()
        return
    if args.interface is not None and (not args.site_name or args.interface < 1):
        parser.error("--interface requires a positive adapter index and --site-name")
    host = str(args.host)
    named_stop = (certificate_directory(args.state, args.site_name) / stop_name) if args.site_name else None
    ip_stop = args.state / host / stop_name
    ip_stop.unlink(missing_ok=True)
    if named_stop:
        named_stop.unlink(missing_ok=True)

    @contextmanager
    def open_server(address):
        server, ca = make_server(address, args.port, args.state, site_name=args.site_name)
        with server:
            print(f"{server.site_origin}/\nCertificate: {ca}\nSHA-256: {hashlib.sha256(ca.read_bytes()).hexdigest()}", flush=True)
            yield server

    def stop_requested(address):
        for path in (args.state / address / stop_name, named_stop):
            if path and path.exists():
                path.unlink(missing_ok=True)
                return True
        return False

    if args.site_name:
        serve_site(args.site_name, host, args.interface, open_server, stop_requested)
    else:
        with open_server(host) as server:
            server.timeout = 0.5
            try:
                while not stop_requested(host):
                    server.handle_request()
            except KeyboardInterrupt:
                pass


if __name__ == "__main__":
    main()
