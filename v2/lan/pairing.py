"""Durable, device-scoped LAN invitation delivery alongside the encrypted mailbox."""

import base64
import hashlib
import json
import re
import time

from v2.relay.relay import ApiError, SQLiteStore
from v2.lan.attachments import Attachments


class LanMailbox(SQLiteStore):
    def __init__(self, path):
        super().__init__(path)
        self.attachments = Attachments(self)
        with self._lock, self.conn:
            self.conn.executescript("""
                CREATE TABLE IF NOT EXISTS pair_invites (
                    id TEXT PRIMARY KEY, owner TEXT NOT NULL, offer TEXT NOT NULL, expires INTEGER NOT NULL,
                    target TEXT NOT NULL, target_key TEXT NOT NULL,
                    guest TEXT, claim TEXT, claimed_at INTEGER, owner_ack INTEGER DEFAULT 0, guest_ack INTEGER DEFAULT 0);
                CREATE INDEX IF NOT EXISTS pair_owner ON pair_invites(owner, owner_ack);
                CREATE INDEX IF NOT EXISTS pair_guest ON pair_invites(guest, guest_ack);
            """)

    def enqueue(self, envelope):
        if "attachment_id" not in envelope:
            return super().enqueue(envelope)
        if envelope.get("kind") != "file":
            raise ApiError(400, "INVALID_FILE", "Expected a file envelope")
        with self._lock, self.conn:
            if self.attachments.grant(envelope["attachment_id"], envelope["sender"], envelope["recipient"]):
                super().enqueue(envelope)

    def _card(self, identity, proof):
        record = self.get_device(*identity)
        if not record or self.is_revoked(*identity):
            raise ApiError(403, "DEVICE_NOT_READY", "Register this device first")
        key = base64.b64decode(record["identity_key"], validate=True)
        fingerprint = " ".join(re.findall(".{4}", hashlib.sha256(key).hexdigest().upper()))
        return dict(username=identity[0], device=identity[1], fingerprint=fingerprint, proof=proof)

    @staticmethod
    def _event(pair_id, role, card):
        return dict(id=pair_id, role=role, peer=json.loads(card))

    def pairing(self, action, identity, body):
        pair_id, proof = body.get("id"), body.get("proof")
        if not isinstance(pair_id, str) or not re.fullmatch(r"[0-9a-f]{64}", pair_id):
            raise ApiError(400, "INVALID_INVITE", "Invalid invitation identifier")
        if action in ("create", "claim") and (not isinstance(proof, str) or not re.fullmatch(r"[A-Za-z0-9_-]{180,1800}", proof)):
            raise ApiError(400, "INVALID_INVITE", "Invalid invitation proof")
        address = ":".join(identity)
        now = int(time.time())
        with self._lock, self.conn:
            self.conn.execute("BEGIN IMMEDIATE")
            row = self.conn.execute("SELECT rowid AS seq,* FROM pair_invites WHERE id=?", (pair_id,)).fetchone()
            if action == "create":
                target = body.get("target")
                if not isinstance(target, str) or target.count(":") != 1 or target == address:
                    raise ApiError(400, "INVALID_TARGET", "Choose a different registered device")
                target_key = self._card(tuple(target.split(":")), "")["fingerprint"]
                if body.get("targetKey") != target_key:
                    raise ApiError(409, "TARGET_CHANGED", "Recheck the intended device")
                card = json.dumps(self._card(identity, proof))
                if row:
                    if (row["owner"] == address and row["offer"] == card and row["target"] == target
                            and row["target_key"] == target_key and not row["guest"] and row["expires"] > now):
                        return {"expires": row["expires"]}
                    raise ApiError(409, "INVITE_USED", "Generate another code")
                self.conn.execute("DELETE FROM pair_invites WHERE (guest IS NULL AND expires<=?) OR "
                                  "(owner_ack=1 AND guest_ack=1 AND claimed_at<?)",
                                  (now, now - 30 * 86400))
                count = self.conn.execute("SELECT count(*) FROM pair_invites WHERE owner=? AND guest IS NULL",
                                          (address,)).fetchone()[0]
                if count >= 16:
                    raise ApiError(429, "INVITE_LIMIT", "Too many outstanding codes")
                expires = now + 600
                self.conn.execute("INSERT INTO pair_invites(id,owner,offer,expires,target,target_key) VALUES (?,?,?,?,?,?)",
                                  (pair_id, address, card, expires, target, target_key))
                return {"expires": expires}
            if not row:
                raise ApiError(404, "INVITE_UNAVAILABLE", "Unknown or expired code")
            if action in ("resolve", "claim"):
                if row["owner"] == address:
                    raise ApiError(400, "OWN_INVITE", "Use the other device's code")
                if row["target"] != address or self._card(identity, "")["fingerprint"] != row["target_key"]:
                    raise ApiError(403, "INVITE_NOT_FOR_DEVICE", "Invitation belongs to another device")
                if self.is_revoked(*row["owner"].split(":")):
                    raise ApiError(410, "INVITE_UNAVAILABLE", "Inviting device was revoked")
                card = json.dumps(self._card(identity, proof)) if action == "claim" else None
                if row["guest"]:
                    if row["guest"] != address or (card and row["claim"] != card) or row["guest_ack"]:
                        raise ApiError(409, "INVITE_USED", "Code has already been used")
                elif row["expires"] <= now:
                    raise ApiError(410, "INVITE_UNAVAILABLE", "Code expired")
                elif action == "claim":
                    self.conn.execute("UPDATE pair_invites SET guest=?,claim=?,claimed_at=? WHERE id=?",
                                      (address, card, now, pair_id))
                return self._event(pair_id, "guest", row["offer"])
            if action == "ack" and row["guest"]:
                if address not in (row["owner"], row["guest"]):
                    raise ApiError(403, "WRONG_DEVICE", "Not your pairing")
                if row["owner_ack" if address == row["owner"] else "guest_ack"]:
                    return {"ok": True}
                other = row["guest"] if address == row["owner"] else row["owner"]
                # A new, successfully verified pairing also releases mail
                # held by an older interrupted pairing of these same devices.
                self.conn.execute("UPDATE pair_invites SET owner_ack=1 WHERE owner=? AND guest=? AND owner_ack=0 AND rowid<=?",
                                  (address, other, row["seq"]))
                self.conn.execute("UPDATE pair_invites SET guest_ack=1 WHERE guest=? AND owner=? AND guest_ack=0 AND rowid<=?",
                                  (address, other, row["seq"]))
                return {"ok": True}
            raise ApiError(400, "INVALID_INVITE", "Unknown pairing operation")

    def pending(self, username, device):
        address = username + ":" + device
        with self._lock:
            rows = self.conn.execute("""
                SELECT id,'owner',claim FROM pair_invites WHERE owner=? AND guest IS NOT NULL AND owner_ack=0
                UNION ALL
                SELECT id,'guest',offer FROM pair_invites WHERE guest=? AND guest_ack=0
            """, (address, address)).fetchall()
        return [self._event(*row) for row in rows]

    def active_ids(self, identity):
        address = ":".join(identity)
        with self._lock:
            rows = self.conn.execute("""
                SELECT id FROM pair_invites WHERE owner=? AND owner_ack=0 AND (guest IS NOT NULL OR expires>?)
                UNION ALL SELECT id FROM pair_invites WHERE guest=? AND guest_ack=0
            """, (address, int(time.time()), address)).fetchall()
        return [row[0] for row in rows]

    def pop_all(self, username, device):
        # The claim and this snapshot share SQLite's write lock. A first
        # message cannot race past the pairing that made sending it possible.
        with self._lock, self.conn:
            self.conn.execute("BEGIN IMMEDIATE")
            events = self.pending(username, device)
            if not events:
                return super().pop_all(username, device)
            held = {event["peer"]["username"] + ":" + event["peer"]["device"] for event in events}
            rows = self.conn.execute("SELECT id,data FROM envelopes WHERE username=? AND device=? ORDER BY created_at",
                                     (username, device)).fetchall()
            ready = [(row["id"], json.loads(row["data"])) for row in rows]
            ready = [(key, env) for key, env in ready if env["sender"] not in held]
            self.conn.executemany("DELETE FROM envelopes WHERE id=?", ((key,) for key, _ in ready))
            return [env for _, env in ready]
