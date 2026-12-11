"""Same-origin browser login using the device's existing Ed25519 identity."""

import base64
import binascii
import hashlib
import re
import secrets
import sqlite3
import threading
import time
from contextlib import closing, contextmanager
from http.cookies import CookieError, SimpleCookie

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from v2.relay.relay import ApiError


class BrowserAuth:
    def __init__(self, db_path, legacy_origin, port):
        self.path = db_path
        self.legacy_origin = legacy_origin
        self.cookie_name = "__Host-ecnu-lan-" + str(port)
        self.lock = threading.Lock()
        self.attempts = {}
        self.slots = threading.BoundedSemaphore(4)
        with closing(sqlite3.connect(self.path)) as db, db:
            # A migration commit must wait for the read transactions guarding
            # active relay requests, including requests in another process.
            if db.execute("PRAGMA journal_mode=DELETE").fetchone()[0] != "delete":
                raise RuntimeError("The LAN access database needs rollback-journal locking")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS browser_keys (device TEXT PRIMARY KEY, pub TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS login_challenges (
                    digest BLOB PRIMARY KEY, user TEXT, device TEXT, expected_key TEXT, expires INTEGER);
                CREATE TABLE IF NOT EXISTS browser_sessions (
                    digest BLOB PRIMARY KEY, user TEXT, device TEXT, expires INTEGER);
                CREATE TABLE IF NOT EXISTS device_sites (device TEXT PRIMARY KEY, origin TEXT NOT NULL);
            """)

    def limit(self, ip):
        minute = int(time.monotonic()) // 60
        with self.lock:
            if self.attempts.get("minute") != minute:
                self.attempts = {"minute": minute}
            count = self.attempts.get(ip, 0)
            if count >= 24:
                raise ApiError(429, "TOO_MANY_ATTEMPTS", "Try again in a minute")
            self.attempts[ip] = count + 1

    def cookie(self, token):
        value = f"{self.cookie_name}={token}; Path=/; HttpOnly; Secure; SameSite=Strict"
        return value if token else value + "; Max-Age=0"

    def token(self, header):
        jar = SimpleCookie()
        try:
            jar.load(header)
        except CookieError:
            return ""
        item = jar.get(self.cookie_name)
        return item.value if item and len(item.value) == 43 else ""

    @staticmethod
    def require_site(db, device, origin):
        row = db.execute("SELECT origin FROM device_sites WHERE device=?", (device,)).fetchone()
        if row and row[0] != origin:
            raise ApiError(403, "DEVICE_MOVED", "This device now uses its fixed site")

    @contextmanager
    def device_access(self, device, origin):
        # Hold a read transaction until the relay operation completes. In the
        # access database's rollback-journal mode, migration cannot commit
        # its new origin while an old-origin operation is still in flight.
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN")
            self.require_site(db, device, origin)
            yield db

    def session(self, token, origin, *, hide_moved=False):
        if not token:
            return None
        scoped, legacy = self.candidate_digests(token, origin)
        with closing(sqlite3.connect(self.path)) as db, db:
            query = ("SELECT s.user,s.device,p.origin FROM browser_sessions AS s "
                     "LEFT JOIN device_sites AS p ON p.device=s.device WHERE s.digest=? AND s.expires>?")
            row = db.execute(query, (scoped, time.time())).fetchone()
            if row is None and legacy != scoped:
                # A pre-upgrade host-only IP cookie has no origin in its row.
                # Bind it to the original address upon its browser's first use.
                if db.execute("SELECT 1 FROM browser_sessions WHERE digest=?", (legacy,)).fetchone():
                    db.execute("UPDATE browser_sessions SET digest=? WHERE digest=?", (scoped, legacy))
                row = db.execute(query, (scoped, time.time())).fetchone()
            if row and (not hide_moved or row[2] in (None, origin)):
                return row[:2]
            return None

    @staticmethod
    def digest(token, origin, move_from=None):
        return hashlib.sha256("\n".join((origin, move_from or "", token)).encode()).digest()

    def candidate_digests(self, token, origin, move_from=None):
        scoped = self.digest(token, origin, move_from)
        if origin == self.legacy_origin and move_from is None:
            return scoped, hashlib.sha256(token.encode()).digest()
        return scoped, scoped

    @staticmethod
    def message(user, device, challenge, origin, move_from):
        message = "\n".join(("ECNUchat-LAN device login v1", origin, user, device, challenge))
        return message if move_from is None else message + "\nmove-from\n" + move_from

    def begin(self, user, device, previous_key, origin, move_from=None):
        challenge = secrets.token_urlsafe(32)
        now = int(time.time())
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM login_challenges WHERE expires<=?", (now,))
            self.require_site(db, device, origin)
            db.execute("DELETE FROM browser_sessions WHERE expires<=?", (now,))
            expected = self.public_key(db, device) or previous_key
            if move_from and expected is None:
                raise ApiError(403, "DEVICE_KEY_MISMATCH", "Move a device with an existing signing key")
            db.execute("INSERT INTO login_challenges VALUES (?,?,?,?,?)",
                       (self.digest(challenge, origin, move_from), user, device, expected, now + 120))
        return {"username": user, "device": device, "publicKey": expected, "challenge": challenge,
                "message": self.message(user, device, challenge, origin, move_from)}

    def finish(self, body, old_token, origin, move_from=None):
        challenge, pub, signature = (body.get(k) for k in ("challenge", "publicKey", "signature"))
        if not all(isinstance(x, str) for x in (challenge, pub, signature)) or not re.fullmatch(r"[A-Za-z0-9_-]{43}", challenge):
            raise ApiError(400, "INVALID_PROOF", "Invalid device proof")
        now = int(time.time())
        candidates = self.candidate_digests(challenge, origin, move_from)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT user,device,expected_key,digest FROM login_challenges "
                             "WHERE digest IN (?,?) AND expires>?", (*candidates, now)).fetchone()
            if not row:
                raise ApiError(401, "EXPIRED_CHALLENGE", "Sign in again")
            user, device, expected, digest = row
            db.execute("DELETE FROM login_challenges WHERE digest=?", (digest,))
            self.require_site(db, device, origin)
            if move_from and old_token:
                signed_in = db.execute("SELECT device FROM browser_sessions WHERE digest=? AND expires>?",
                                       (self.digest(old_token, origin), now)).fetchone()
                if signed_in and signed_in[0] != device:
                    raise ApiError(409, "SESSION_CHANGED", "Another device is signed in on the fixed site")
            # A concurrent first login may have bound a key since begin().
            bound = self.public_key(db, device)
            try:
                if (bound is not None and bound != pub) or (expected is not None and expected != pub):
                    raise InvalidSignature
                key = Ed25519PublicKey.from_public_bytes(base64.b64decode(pub, validate=True))
                message = self.message(user, device, challenge, origin, move_from)
                key.verify(base64.b64decode(signature, validate=True), message.encode())
            except (InvalidSignature, ValueError, binascii.Error):
                db.commit()  # Consume this challenge even if verification fails.
                raise ApiError(403, "DEVICE_KEY_MISMATCH", "This login belongs to a different device")
            db.execute("INSERT OR IGNORE INTO browser_keys VALUES (?,?)", (device, pub))
            if move_from:
                db.execute("INSERT OR IGNORE INTO device_sites VALUES (?,?)", (device, origin))
            token = secrets.token_urlsafe(32)
            if old_token:
                db.execute("DELETE FROM browser_sessions WHERE digest IN (?,?)", self.candidate_digests(old_token, origin))
            db.execute("INSERT INTO browser_sessions VALUES (?,?,?,?)",
                       (self.digest(token, origin), user, device, now + 12 * 3600))
            return token

    @staticmethod
    def public_key(db, device):
        row = db.execute("SELECT pub FROM browser_keys WHERE device=?", (device,)).fetchone()
        return row[0] if row else None

    def logout(self, token, origin):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM browser_sessions WHERE digest IN (?,?)", self.candidate_digests(token, origin))
