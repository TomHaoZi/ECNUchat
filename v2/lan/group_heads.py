"""Serialize concurrent roster changes using opaque identifiers and commitments."""

import hashlib
import re

from v2.lan.attachments import ensure_file_scopes
from v2.relay.relay import ApiError


def _schema(db):
    db.execute("CREATE TABLE IF NOT EXISTS group_heads ("
               "id TEXT, parent TEXT, head TEXT, PRIMARY KEY(id,parent), UNIQUE(id,head))")
    db.execute("CREATE TABLE IF NOT EXISTS group_owners (id TEXT PRIMARY KEY, device TEXT NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS group_reset (singleton INTEGER PRIMARY KEY CHECK(singleton=1), epoch INTEGER NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS retired_group_ids (digest BLOB PRIMARY KEY)")


def _epoch(db):
    row = db.execute("SELECT epoch FROM group_reset WHERE singleton=1").fetchone()
    return row[0] if row else 0


def _digest(group):
    return hashlib.sha256(group.encode("ascii")).digest()


def reset_groups(db):
    """Reset a stopped LAN mailbox in one transaction; retain queued ratchet steps until ACK."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        _schema(db)
        ensure_file_scopes(db)
        groups = [row[0] for row in db.execute("SELECT id FROM group_heads UNION SELECT id FROM group_owners")]
        db.executemany("INSERT OR IGNORE INTO retired_group_ids VALUES (?)", ((_digest(g),) for g in groups))
        db.execute("DELETE FROM group_heads")
        db.execute("DELETE FROM group_owners")
        # Legacy uploads have no durable audience after acknowledgment. A pending
        # envelope can prove a grant's original kind because each (file, reader)
        # can only be enqueued once. Preserve every file with an ambiguous grant.
        db.execute("""CREATE TEMP TABLE reset_files AS
            SELECT id FROM file_scopes WHERE scope='group'
            UNION
            SELECT f.id FROM files f WHERE NOT EXISTS (SELECT 1 FROM file_scopes s WHERE s.id=f.id)
            AND EXISTS (SELECT 1 FROM file_readers r WHERE r.id=f.id)
            AND NOT EXISTS (SELECT 1 FROM file_readers r WHERE r.id=f.id AND NOT EXISTS
                (SELECT 1 FROM envelopes e WHERE json_extract(e.data,'$.kind')='group_meta'
                 AND json_extract(e.data,'$.attachment_id')=r.id AND json_extract(e.data,'$.recipient')=r.device))""")
        files = db.execute("SELECT COUNT(*) FROM reset_files").fetchone()[0]
        for table in ("file_readers", "file_chunks", "file_scopes", "files"):
            db.execute(f"DELETE FROM {table} WHERE id IN (SELECT id FROM reset_files)")
        db.execute("DROP TABLE reset_files")
        db.execute("""DELETE FROM accepted_text WHERE id IN
            (SELECT id FROM envelopes WHERE json_extract(data,'$.kind')='group_meta')""")
        # Retain delivery order and ciphertext to authenticate the shared DM
        # ratchet steps. Remove the obsolete attachment handle. Legacy readers
        # cannot pop these, even before anyone has created a new group.
        retired = db.execute("""UPDATE envelopes SET data=json_remove(
            json_set(data,'$.kind','retired_group_ratchet'),'$.attachment_id','$.group_epoch')
            WHERE json_extract(data,'$.kind')='group_meta'""").rowcount
        epoch = _epoch(db) + 1
        db.execute("INSERT OR REPLACE INTO group_reset VALUES (1,?)", (epoch,))
    return dict(epoch=epoch, groups=len(groups), retired_envelopes=retired, removed_files=files)


class GroupHeads:
    def __init__(self, store):
        self.store = store
        with store._lock, store.conn:
            _schema(store.conn)

    def epoch(self):
        with self.store._lock:
            return _epoch(self.store.conn)

    def advance(self, body, sender):
        group, parent, head = (body.get(k) for k in ("id", "parent", "head"))
        if (not isinstance(group, str) or not re.fullmatch(r"[0-9a-f]{32}", group)
                or not isinstance(head, str) or not re.fullmatch(r"[0-9a-f]{64}", head)
                or not isinstance(parent, str) or (parent and not re.fullmatch(r"[0-9a-f]{64}", parent))):
            raise ApiError(400, "INVALID_GROUP_HEAD", "Invalid group commitment")
        db = self.store.conn
        with self.store._lock, db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM retired_group_ids WHERE digest=?", (_digest(group),)).fetchone():
                raise ApiError(410, "GROUP_DISSOLVED", "这个群已解散")
            owner = db.execute("SELECT device FROM group_owners WHERE id=?", (group,)).fetchone()
            if owner and owner[0] != sender:
                raise ApiError(403, "GROUP_OWNER_REQUIRED", "需要创建群的设备批准")
            old = db.execute("SELECT head FROM group_heads WHERE id=? AND parent=?", (group, parent)).fetchone()
            if old and old[0] == head:
                return {"ok": True}
            existing_head = "SELECT 1 FROM group_heads WHERE id=? AND head=?"
            if (old or (parent and not db.execute(existing_head, (group, parent)).fetchone())
                    or db.execute(existing_head, (group, head)).fetchone()):
                raise ApiError(409, "GROUP_HEAD_CHANGED", "Group membership changed")
            db.execute("INSERT INTO group_heads VALUES (?,?,?)", (group, parent, head))
            # Older commitments carry no creator address. Their original owner
            # and every new acceptance are checked against signed client history.
            if not parent:
                db.execute("INSERT INTO group_owners VALUES (?,?)", (group, sender))
        return {"ok": True}
