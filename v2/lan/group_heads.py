"""Serialize concurrent roster changes using opaque identifiers and commitments."""

import re

from v2.relay.relay import ApiError


class GroupHeads:
    def __init__(self, store):
        self.store = store
        with store._lock, store.conn:
            store.conn.execute("CREATE TABLE IF NOT EXISTS group_heads ("
                               "id TEXT, parent TEXT, head TEXT, PRIMARY KEY(id,parent), UNIQUE(id,head))")
            store.conn.execute("CREATE TABLE IF NOT EXISTS group_owners (id TEXT PRIMARY KEY, device TEXT NOT NULL)")

    def advance(self, body, sender):
        group, parent, head = (body.get(k) for k in ("id", "parent", "head"))
        if (not isinstance(group, str) or not re.fullmatch(r"[0-9a-f]{32}", group)
                or not isinstance(head, str) or not re.fullmatch(r"[0-9a-f]{64}", head)
                or not isinstance(parent, str) or (parent and not re.fullmatch(r"[0-9a-f]{64}", parent))):
            raise ApiError(400, "INVALID_GROUP_HEAD", "Invalid group commitment")
        db = self.store.conn
        with self.store._lock, db:
            db.execute("BEGIN IMMEDIATE")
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
