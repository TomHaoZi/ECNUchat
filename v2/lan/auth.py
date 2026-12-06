"""Same-origin browser login using the device's existing Ed25519 identity."""

import base64
import binascii
import hashlib
import re
import secrets
import sqlite3
import threading
import time
from contextlib import closing
from http.cookies import CookieError, SimpleCookie

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from v2.relay.relay import ApiError


class BrowserAuth:
    def __init__(self, db_path, authority):
        self.path = db_path
        self.origin = "https://" + authority
        self.cookie_name = "__Host-ecnu-lan-" + authority.rsplit(":", 1)[1]
        self.lock = threading.Lock()
        self.attempts = {}
        self.slots = threading.BoundedSemaphore(4)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS browser_keys (device TEXT PRIMARY KEY, pub TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS login_challenges (
                    digest BLOB PRIMARY KEY, user TEXT, device TEXT, expected_key TEXT, expires INTEGER);
                CREATE TABLE IF NOT EXISTS browser_sessions (
                    digest BLOB PRIMARY KEY, user TEXT, device TEXT, expires INTEGER);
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

    def session(self, token):
        if not token:
            return None
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("SELECT user,device FROM browser_sessions WHERE digest=? AND expires>?",
                              (self.digest(token), time.time())).fetchone()

    @staticmethod
    def digest(token):
        return hashlib.sha256(token.encode()).digest()

    def message(self, user, device, challenge):
        return "\n".join(("ECNUchat-LAN device login v1", self.origin, user, device, challenge))

    def begin(self, user, device, previous_key):
        challenge = secrets.token_urlsafe(32)
        now = int(time.time())
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM login_challenges WHERE expires<=?", (now,))
            db.execute("DELETE FROM browser_sessions WHERE expires<=?", (now,))
            key = db.execute("SELECT pub FROM browser_keys WHERE device=?", (device,)).fetchone()
            expected = key[0] if key else previous_key
            db.execute("INSERT INTO login_challenges VALUES (?,?,?,?,?)",
                       (self.digest(challenge), user, device, expected, now + 120))
        return {"username": user, "device": device, "publicKey": expected, "challenge": challenge,
                "message": self.message(user, device, challenge)}

    def finish(self, body, old_token):
        challenge, pub, signature = (body.get(k) for k in ("challenge", "publicKey", "signature"))
        if not all(isinstance(x, str) for x in (challenge, pub, signature)) or not re.fullmatch(r"[A-Za-z0-9_-]{43}", challenge):
            raise ApiError(400, "INVALID_PROOF", "Invalid device proof")
        now = int(time.time())
        digest = self.digest(challenge)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT user,device,expected_key FROM login_challenges WHERE digest=? AND expires>?",
                             (digest, now)).fetchone()
            if not row:
                raise ApiError(401, "EXPIRED_CHALLENGE", "Sign in again")
            db.execute("DELETE FROM login_challenges WHERE digest=?", (digest,))
            user, device, expected = row
            # A concurrent first login may have bound a key since begin().
            bound = db.execute("SELECT pub FROM browser_keys WHERE device=?", (device,)).fetchone()
            try:
                if (bound and bound[0] != pub) or (expected is not None and expected != pub):
                    raise InvalidSignature
                key = Ed25519PublicKey.from_public_bytes(base64.b64decode(pub, validate=True))
                key.verify(base64.b64decode(signature, validate=True), self.message(user, device, challenge).encode())
            except (InvalidSignature, ValueError, binascii.Error):
                db.commit()  # Consume this challenge even if verification fails.
                raise ApiError(403, "DEVICE_KEY_MISMATCH", "This login belongs to a different device")
            db.execute("INSERT OR IGNORE INTO browser_keys VALUES (?,?)", (device, pub))
            token = secrets.token_urlsafe(32)
            if old_token:
                db.execute("DELETE FROM browser_sessions WHERE digest=?", (self.digest(old_token),))
            db.execute("INSERT INTO browser_sessions VALUES (?,?,?,?)",
                       (self.digest(token), user, device, now + 12 * 3600))
            return token

    def public_key(self, device):
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute("SELECT pub FROM browser_keys WHERE device=?", (device,)).fetchone()
            return row[0] if row else None

    def logout(self, token):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM browser_sessions WHERE digest=?", (self.digest(token),))
