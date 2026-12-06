"""Durable, device-scoped LAN invitation delivery alongside the encrypted mailbox."""

import base64
import hashlib
import json
import re
import time
from datetime import datetime, timezone

from v2.relay.relay import ApiError, SQLiteStore
from v2.lan.attachments import Attachments
from v2.lan.social import Social
from v2.lan.group_heads import GroupHeads


class LanMailbox(SQLiteStore):
    def __init__(self, path):
        super().__init__(path)
        self.attachments = Attachments(self)
        self.group_heads = GroupHeads(self)
        with self._lock, self.conn:
            self.conn.executescript("""
                CREATE TABLE IF NOT EXISTS pair_invites (
                    id TEXT PRIMARY KEY, owner TEXT NOT NULL, offer TEXT NOT NULL, expires INTEGER NOT NULL,
                    target TEXT NOT NULL, target_key TEXT NOT NULL,
                    guest TEXT, claim TEXT, claimed_at INTEGER, owner_ack INTEGER DEFAULT 0, guest_ack INTEGER DEFAULT 0);
                CREATE INDEX IF NOT EXISTS pair_owner ON pair_invites(owner, owner_ack);
                CREATE INDEX IF NOT EXISTS pair_guest ON pair_invites(guest, guest_ack);
                CREATE TABLE IF NOT EXISTS accepted_text (id TEXT PRIMARY KEY, expires INTEGER NOT NULL);
                CREATE INDEX IF NOT EXISTS accepted_expiry ON accepted_text(expires);
            """)
        self.social = Social(self)

    def enqueue(self, envelope):
        with self._lock:
            recipient = envelope["recipient_username"] + ":" + envelope["recipient_device"]
            self.social.require_delivery(envelope["sender"], recipient)
            return self._enqueue_allowed(envelope)

    def _enqueue_allowed(self, envelope):
        if envelope["envelope_id"].startswith("t-") and envelope.get("kind") in ("chat", "group_meta", "thread_init") and "attachment_id" not in envelope:
            with self._lock, self.conn:
                now = int(time.time())
                self.conn.execute("DELETE FROM accepted_text WHERE expires<=?", (now,))
                added = self.conn.execute("INSERT OR IGNORE INTO accepted_text VALUES (?,?)",
                                          (envelope["envelope_id"], now+8*86400)).rowcount
                if added and not self.conn.execute("SELECT 1 FROM envelopes WHERE id=?", (envelope["envelope_id"],)).fetchone():
                    super().enqueue(envelope)
            return
        if "attachment_id" not in envelope:
            return super().enqueue(envelope)
        if envelope.get("kind") not in ("file", "group_meta"):
            raise ApiError(400, "INVALID_FILE", "Expected a file envelope")
        with self._lock, self.conn:
            if self.attachments.grant(envelope["attachment_id"], envelope["sender"], envelope["recipient"],
                                      group=envelope["kind"] == "group_meta"):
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
                self.social.require_directory(identity, target.split(":")[0])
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
                if self.conn.execute("SELECT 1 FROM pair_invites WHERE owner_ack=1 AND guest_ack=1 AND "
                                     "((owner=? AND guest=?) OR (owner=? AND guest=?))",
                                     (address,other,other,address)).fetchone():
                    self.social.paired(address,other)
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

    def available_mail(self, username, device, limit):
        address = username + ":" + device
        return self.conn.execute("""
            SELECT e.id,e.data,e.created_at FROM envelopes e WHERE e.username=? AND e.device=?
            AND NOT EXISTS (SELECT 1 FROM pair_invites p WHERE p.owner=? AND p.owner_ack=0
                AND p.guest=json_extract(e.data,'$.sender'))
            AND NOT EXISTS (SELECT 1 FROM pair_invites p WHERE p.guest=? AND p.guest_ack=0
                AND p.owner=json_extract(e.data,'$.sender'))
            ORDER BY e.created_at,e.rowid LIMIT ?
        """, (username, device, address, address, limit)).fetchall()

    @staticmethod
    def check_group_version(envelopes, allow_groups):
        if not allow_groups and any(env.get("kind") in ("group_meta","retired_group_ratchet") for env in envelopes):
            raise ApiError(426, "GROUP_UPGRADE_REQUIRED", "请刷新页面后使用入群审批")

    def peek_mail(self, username, device, *, allow_groups=True):
        with self._lock:
            batch = []
            for row in self.available_mail(username, device, 64):
                env = json.loads(row["data"])
                env["timestamp"] = datetime.fromtimestamp(row["created_at"],timezone.utc).isoformat(timespec="milliseconds")
                batch.append(env)
            self.check_group_version(batch, allow_groups)
            return batch

    def acknowledge_mail(self, identity, ids):
        if not isinstance(ids, list) or len(ids) > 64 or any(not isinstance(k, str) or not 0 < len(k) <= 128 for k in ids):
            raise ApiError(400, "INVALID_ACK", "Invalid delivery identifiers")
        with self._lock, self.conn:
            self.conn.executemany("DELETE FROM envelopes WHERE username=? AND device=? AND id=?",
                                  ((*identity, k) for k in ids))
        return {"ok": True}

    def pop_all(self, username, device, *, allow_groups=True):
        # The claim and this snapshot share SQLite's write lock. A first
        # message cannot race past the pairing that made sending it possible.
        with self._lock, self.conn:
            self.conn.execute("BEGIN IMMEDIATE")
            rows = self.available_mail(username, device, -1)
            envelopes = [json.loads(r["data"]) for r in rows]
            self.check_group_version(envelopes, allow_groups)
            self.conn.executemany("DELETE FROM envelopes WHERE id=?", ((r["id"],) for r in rows))
            return envelopes
