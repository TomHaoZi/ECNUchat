"""Relay account records, offline envelopes, group state, blobs and social data."""

from __future__ import annotations

import json
import os
import re
import shutil
import sqlite3
import time
import uuid
from pathlib import Path
from typing import Any

from src.backend.devices import bind_device, prepare_devices
from src.backend.schema import initialize
from src.groups import GroupState
from src.pio import BINARY, read_at, write_at
from src.shared.frames import GCM_TAG_LEN, chunk_span, cipher_len
from src.shared.wire import decode_group_state, encode_group_state
from src.social import portrait_id

_BLOB_ID = re.compile(r"^[0-9a-f]{32}$")


class ServerStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path, check_same_thread=False)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA synchronous=NORMAL")
        self.conn.execute("PRAGMA cache_size=-65536")
        initialize(self.conn)

    def enable_devices(self) -> None:
        prepare_devices(self.conn)

    def has_device(self, username: str, device: str) -> bool:
        return self.conn.execute(
            "SELECT 1 FROM device_accounts WHERE username=? AND device=?", (username, device)
        ).fetchone() is not None

    def user_exists(self, username: str) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM users WHERE username=?", (username,)
        ).fetchone()
        return row is not None

    def create_user(
        self,
        username: str,
        ik_sign_pub: bytes,
        ik_dh_pub: bytes,
        spk_pub: bytes,
        spk_sig: bytes,
        spk_created: float,
        pq_pub: bytes | None,
        pq_sig: bytes | None,
        opks: list[bytes],
        pq_opks: list[tuple[bytes, bytes]] | None = None,
        *,
        device: str | None = None,
        extra_code: str = "",
    ) -> None:
        with self.conn:
            if device is not None:
                bind_device(self.conn, device, username, extra_code)
            self.conn.execute(
                "INSERT INTO users(username, ik_sign_pub, ik_dh_pub, pq_pub, pq_sig) VALUES(?,?,?,?,?)",
                (username, ik_sign_pub, ik_dh_pub, pq_pub, pq_sig),
            )
            self.conn.execute(
                "INSERT INTO signed_prekeys(username, spk_pub, spk_sig, created) VALUES(?,?,?,?)",
                (username, spk_pub, spk_sig, spk_created),
            )
            for pub in opks:
                self.conn.execute(
                    "INSERT INTO one_time_prekeys(username, opk_pub) VALUES(?,?)",
                    (username, pub),
                )
            self._insert_pq_opks(username, pq_opks or [])

            now = time.time()
            self.conn.execute(
                """INSERT INTO profiles(username, display_name, bio, avatar, updated)
                   VALUES(?,?,?,?,?)""",
                (username, username, "", "", now),
            )
            self.conn.execute(
                """INSERT INTO privacy(
                       username, require_approval, moments_visibility,
                       show_online, searchable, updated
                   ) VALUES(?,?,?,?,?,?)""",
                (username, 1, "friends", 1, 1, now),
            )

    def get_user(self, username: str) -> tuple[bytes, bytes, bytes | None, bytes | None] | None:
        row = self.conn.execute(
            "SELECT ik_sign_pub, ik_dh_pub, pq_pub, pq_sig FROM users WHERE username=?",
            (username,),
        ).fetchone()
        if not row:
            return None
        return row[0], row[1], row[2], row[3]

    def list_users(self) -> list[str]:
        rows = self.conn.execute("SELECT username FROM users ORDER BY username").fetchall()
        return [r[0] for r in rows]

    def _insert_pq_opks(self, username: str, items: list[tuple[bytes, bytes]]) -> None:
        for pub, sig in items:
            try:
                self.conn.execute(
                    "INSERT INTO pq_one_time_prekeys(username, pq_opk_pub, pq_opk_sig) VALUES(?,?,?)",
                    (username, pub, sig),
                )
            except sqlite3.IntegrityError:
                continue

    def upload_prekeys(
        self,
        username: str,
        opks: list[bytes],
        spk: tuple[bytes, bytes, float] | None = None,
        pq_opks: list[tuple[bytes, bytes]] | None = None,
    ) -> None:
        if spk:
            self.conn.execute(
                "INSERT OR REPLACE INTO signed_prekeys(username, spk_pub, spk_sig, created) VALUES(?,?,?,?)",
                (username, spk[0], spk[1], spk[2]),
            )
        for pub in opks:
            try:
                self.conn.execute(
                    "INSERT INTO one_time_prekeys(username, opk_pub) VALUES(?,?)",
                    (username, pub),
                )
            except sqlite3.IntegrityError:
                continue
        self._insert_pq_opks(username, pq_opks or [])
        self.conn.commit()

    def count_pq_opks(self, username: str) -> int:
        row = self.conn.execute(
            "SELECT COUNT(*) FROM pq_one_time_prekeys WHERE username=?",
            (username,),
        ).fetchone()
        return int(row[0]) if row else 0

    def fetch_bundle(
        self, username: str, *, consume_pq_opk: bool = False
    ) -> dict[str, Any] | None:
        user = self.get_user(username)
        if not user:
            return None
        ik_sign_pub, ik_dh_pub, pq_pub, pq_sig = user
        spk = self.conn.execute(
            "SELECT spk_pub, spk_sig, created FROM signed_prekeys WHERE username=?",
            (username,),
        ).fetchone()
        if not spk:
            return None
        with self.conn:
            opk_row = self.conn.execute(
                "SELECT id, opk_pub FROM one_time_prekeys WHERE username=? ORDER BY id LIMIT 1",
                (username,),
            ).fetchone()
            opk_pub = None
            if opk_row:
                self.conn.execute(
                    "DELETE FROM one_time_prekeys WHERE id=?", (opk_row[0],)
                )
                opk_pub = opk_row[1]
            pq_opk_pub = None
            pq_opk_sig = None
            if consume_pq_opk:
                pq_row = self.conn.execute(
                    "SELECT id, pq_opk_pub, pq_opk_sig FROM pq_one_time_prekeys "
                    "WHERE username=? ORDER BY id LIMIT 1",
                    (username,),
                ).fetchone()
                if pq_row:
                    self.conn.execute(
                        "DELETE FROM pq_one_time_prekeys WHERE id=?", (pq_row[0],)
                    )
                    pq_opk_pub = pq_row[1]
                    pq_opk_sig = pq_row[2]
        return {
            "ik_sign_pub": ik_sign_pub,
            "ik_dh_pub": ik_dh_pub,
            "pq_pub": pq_pub,
            "pq_sig": pq_sig,
            "spk_pub": spk[0],
            "spk_sig": spk[1],
            "spk_created": spk[2],
            "opk_pub": opk_pub,
            "pq_opk_pub": pq_opk_pub,
            "pq_opk_sig": pq_opk_sig,
        }

    def enqueue_offline(self, recipient: str, payload: str) -> None:
        self.conn.execute(
            "INSERT INTO offline_queue(recipient, payload, created) VALUES(?,?,?)",
            (recipient, payload, time.time()),
        )
        self.conn.commit()

    def list_offline(self, recipient: str) -> list[tuple[int, str]]:
        rows = self.conn.execute(
            "SELECT id, payload FROM offline_queue WHERE recipient=? ORDER BY id",
            (recipient,),
        ).fetchall()
        return [(int(row[0]), str(row[1])) for row in rows]

    def delete_offline(self, envelope_id: int) -> None:
        with self.conn:
            self.conn.execute(
                "DELETE FROM offline_queue WHERE id=?", (envelope_id,)
            )

    def drain_offline(self, recipient: str) -> list[str]:
        """测试/维护接口；运行时推送使用 list + 逐条成功后删除。"""
        rows = self.list_offline(recipient)
        with self.conn:
            self.conn.executemany(
                "DELETE FROM offline_queue WHERE id=?", [(row[0],) for row in rows]
            )
        return [row[1] for row in rows]

    def create_invited_group(self, state: GroupState, invites: list[str]) -> None:
        """Commit the verified genesis, its sole member and pending invitations together."""
        with self.conn:
            self.conn.execute("INSERT INTO groups(name) VALUES(?)", (state.name,))
            self.conn.execute(
                "INSERT INTO group_members(group_name, username) VALUES(?,?)",
                (state.name, state.signer),
            )
            self._insert_group_state(state)
            self.conn.executemany(
                """INSERT INTO group_invites
                   (group_name, username, inviter, kind, status, updated, invite_id, owner_approved)
                   VALUES(?,?,?,'invite','pending',?,?,1)""",
                [(state.name, name, state.signer, time.time(), uuid.uuid4().hex) for name in invites],
            )

    def group_exists(self, name: str) -> bool:
        return bool(self.group_members(name))

    def group_name_taken(self, name: str) -> bool:
        # Keep the signed terminal state. Reusing this identifier would fork the chain.
        row = self.conn.execute(
            "SELECT 1 FROM groups WHERE name=? UNION ALL SELECT 1 FROM group_titles WHERE title=?",
            (name, name),
        ).fetchone()
        return row is not None

    def group_title(self, name: str) -> dict | None:
        row = self.conn.execute(
            "SELECT title,version,signature FROM group_titles WHERE group_name=?", (name,)
        ).fetchone()
        return dict(title=row[0], version=row[1], signature=row[2]) if row else None

    def group_title_versions(self, username: str) -> dict[str, int]:
        return dict(self.conn.execute(
            "SELECT t.group_name,t.version FROM group_titles t JOIN group_members m "
            "ON t.group_name=m.group_name WHERE m.username=?", (username,),
        ))

    def rename_group(self, name: str, record: dict) -> None:
        with self.conn:
            old = self.group_title(name) or {"version": 0, "title": name}
            if old == record:
                return
            if record["version"] != old["version"] + 1:
                raise ValueError("群名已经更新，请同步后重试")
            title = record["title"]
            if title == old["title"] or (title != name and self.group_name_taken(title)):
                raise ValueError("这个群名已被使用")
            self.conn.execute(
                "INSERT OR REPLACE INTO group_titles(group_name,title,version,signature) VALUES(?,?,?,?)",
                (name, title, record["version"], record["signature"]),
            )

    def group_epochs(self, username: str) -> dict[str, int]:
        rows = self.conn.execute(
            """SELECT m.group_name, MAX(s.epoch) FROM group_members m JOIN group_states s
               ON s.group_name=m.group_name WHERE m.username=? GROUP BY m.group_name""",
            (username,),
        )
        return dict(rows)

    def group_members(self, name: str) -> list[str]:
        rows = self.conn.execute(
            "SELECT username FROM group_members WHERE group_name=? ORDER BY username",
            (name,),
        ).fetchall()
        return [r[0] for r in rows]

    def group_owner(self, name: str) -> str:
        """The verified first signer stays the owner regardless of member order or later signers."""
        row = self.conn.execute(
            "SELECT signer FROM group_states WHERE group_name=? AND epoch=1", (name,)
        ).fetchone()
        return str(row[0]) if row else ""

    def admit_group_member(self, state: GroupState, username: str, invite_id: str) -> None:
        """Consume this exact pair of approvals and append the signed roster atomically."""
        with self.conn:
            result = self.conn.execute(
                """DELETE FROM group_invites
                   WHERE group_name=? AND username=? AND invite_id=? AND status='accepted'
                     AND owner_approved=1 AND invitee_accepted=1
                     AND EXISTS (SELECT 1 FROM group_states AS g
                                 WHERE g.group_name=group_invites.group_name
                                   AND g.epoch=1 AND g.signer=?)""",
                (state.name, username, invite_id, state.signer),
            )
            if result.rowcount != 1:
                raise ValueError("入群邀请已经失效")
            self.conn.execute(
                "INSERT INTO group_members(group_name, username) VALUES(?,?)",
                (state.name, username),
            )
            self._insert_group_state(state)

    def commit_group_exit(self, state: GroupState) -> None:
        with self.conn:
            current = self.latest_group_state(state.name)
            if not current or current.state_hash() != state.prev_hash:
                raise ValueError("群成员已变化，请刷新后再试")
            self._insert_group_state(state)
            if state.members:
                self.conn.execute(
                    "DELETE FROM group_members WHERE group_name=? AND username=?",
                    (state.name, state.signer),
                )
                self.conn.execute(
                    "DELETE FROM group_invites WHERE group_name=? AND (username=? OR inviter=?)",
                    (state.name, state.signer, state.signer),
                )
            else:
                self.conn.execute("DELETE FROM group_members WHERE group_name=?", (state.name,))
                self.conn.execute("DELETE FROM group_invites WHERE group_name=?", (state.name,))

    def list_group_names(self) -> list[str]:
        rows = self.conn.execute("SELECT DISTINCT group_name FROM group_members ORDER BY group_name").fetchall()
        return [str(row[0]) for row in rows]

    def start_group_invite(self, group: str, username: str, inviter: str) -> None:
        """An empty inviter denotes an application submitted by the prospective member."""
        owner = self.group_owner(group)
        if not owner:
            raise ValueError("群缺少创建记录")
        with self.conn:
            result = self.conn.execute(
                """
                INSERT INTO group_invites
                    (group_name, username, inviter, kind, status, updated, invite_id,
                     owner_approved, invitee_accepted)
                VALUES(?,?,?,?,'pending',?,?,?,?)
                ON CONFLICT(group_name, username) DO UPDATE SET
                    inviter=excluded.inviter, kind=excluded.kind, status=excluded.status,
                    updated=excluded.updated, invite_id=excluded.invite_id,
                    owner_approved=excluded.owner_approved, invitee_accepted=excluded.invitee_accepted
                WHERE group_invites.status='rejected'
                """,
                (group, username, inviter, "invite" if inviter else "request", time.time(),
                 uuid.uuid4().hex, int(inviter == owner), int(not inviter)),
            )
            if result.rowcount != 1:
                raise ValueError("已有进行中的入群邀请或申请")

    def decide_group_invite(self, group: str, username: str, invite_id: str,
                            actor: str, accept: bool) -> None:
        """Record one authenticated decision. A refusal closes this round permanently."""
        if type(accept) is not bool:
            raise ValueError("入群决定必须为同意或拒绝")
        if actor == username:
            vote, other = "invitee_accepted", "owner_approved"
        elif actor == self.group_owner(group):
            vote, other = "owner_approved", "invitee_accepted"
        else:
            raise ValueError("无权处理此邀请")
        with self.conn:
            result = self.conn.execute(
                f"""UPDATE group_invites
                       SET {vote}=?, updated=?,
                           status=CASE WHEN ?=0 THEN 'rejected'
                                       WHEN {other}=1 THEN 'accepted' ELSE 'pending' END
                     WHERE group_name=? AND username=? AND invite_id=?
                       AND status='pending' AND {vote}=0""",
                (int(accept), time.time(), int(accept), group, username, invite_id),
            )
            if result.rowcount != 1:
                raise ValueError("邀请已处理或已失效，请刷新")

    def expire_group_invite(self, group: str, username: str, invite_id: str) -> None:
        with self.conn:
            result = self.conn.execute(
                """UPDATE group_invites SET status='rejected', updated=?
                   WHERE group_name=? AND username=? AND invite_id=?
                     AND status IN ('pending','accepted')""",
                (time.time(), group, username, invite_id),
            )
            if result.rowcount != 1:
                raise ValueError("邀请已处理或已失效")

    def get_group_invite(self, group: str, username: str) -> dict[str, Any] | None:
        rows = self.list_group_invites(group=group, username=username)
        return rows[0] if rows else None

    def list_group_invites(
        self, *, group: str | None = None, username: str | None = None,
        related_to: str | None = None,
    ) -> list[dict[str, Any]]:
        """Project active invitations to the invitee, original inviter and founding owner only."""
        clauses: list[str] = []
        args: list[str] = []
        if group is not None:
            clauses.append("i.group_name=?")
            args.append(group)
        if username is not None:
            clauses.append("i.username=?")
            args.append(username)
        if related_to is not None:
            clauses.extend((
                "(i.username=? OR i.inviter=? OR g.signer=?)",
                "i.status IN ('pending','accepted')",
                "NOT EXISTS (SELECT 1 FROM group_members AS m "
                "WHERE m.group_name=i.group_name AND m.username=i.username)",
            ))
            args.extend((related_to, related_to, related_to))
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        rows = self.conn.execute(
            f"""SELECT i.group_name, i.username, i.inviter, i.kind, i.status, i.updated,
                       i.invite_id, i.owner_approved, i.invitee_accepted, g.signer, t.title
                  FROM group_invites AS i JOIN group_states AS g
                    ON g.group_name=i.group_name AND g.epoch=1
                  LEFT JOIN group_titles AS t ON t.group_name=i.group_name
                  {where} ORDER BY i.updated DESC""",
            args,
        ).fetchall()
        return [
            {
                "group": str(row[0]), "username": str(row[1]), "inviter": str(row[2]),
                "kind": str(row[3]), "status": str(row[4]), "updated": float(row[5]),
                "invite_id": str(row[6]), "owner_approved": bool(row[7]),
                "invitee_accepted": bool(row[8]), "owner": str(row[9]),
                "display_name": row[10] or str(row[0]),
            }
            for row in rows
        ]

    def pending_invite_count(self, group: str) -> int:
        # Accepted invitations still reserve a seat while the owner's device is offline.
        row = self.conn.execute(
            """SELECT COUNT(*) FROM group_invites AS i
               WHERE i.group_name=? AND i.status IN ('pending','accepted')
                 AND NOT EXISTS (SELECT 1 FROM group_members AS m
                                 WHERE m.group_name=i.group_name AND m.username=i.username)""",
            (group,),
        ).fetchone()
        return int(row[0]) if row else 0

    def search_groups(self, viewer: str, query: str) -> list[dict[str, Any]]:
        """群名里的一段即可。只返回自己的群、邀请、以及好友已经在里面的群。"""
        needle = query.strip().lower()
        if not needle:
            return []
        friends = set(self.friend_names(viewer))
        found: list[dict[str, Any]] = []
        for name in self.list_group_names():
            title = (self.group_title(name) or {}).get("title", name)
            if needle not in name.lower() and needle not in title.lower():
                continue
            before = len(found)
            members = self.group_members(name)
            invite = self.get_group_invite(name, viewer)
            if viewer in members:
                found.append(
                    {
                        "name": name,
                        "relation": "member",
                        "size": len(members),
                        "members": members,
                    }
                )
            elif invite is not None and invite["status"] in {"pending", "accepted"}:
                if not invite["invitee_accepted"]:
                    relation = "invited"
                elif not invite["owner_approved"]:
                    relation = "requested"
                else:
                    relation = "joining"
                found.append({
                    "name": name, "relation": relation, "size": len(members),
                    "inviter": invite["inviter"], "invite_id": invite["invite_id"],
                    "owner_approved": invite["owner_approved"], "kind": invite["kind"],
                })
            else:
                overlap = [member for member in members if member in friends]
                if overlap:
                    found.append(
                        {
                            "name": name,
                            "relation": "discover",
                            "size": len(members),
                            "via": overlap[0],
                        }
                    )
            if len(found) > before:
                found[-1]["display_name"] = title
            if len(found) >= 30:
                break
        return found

    def set_video_stream_support(self, username: str, supported: bool) -> None:
        # The last authenticated client determines the format, even while offline/hidden.
        with self.conn:
            self.conn.execute(
                "INSERT OR IGNORE INTO video_stream_clients(username) VALUES(?)"
                if supported else "DELETE FROM video_stream_clients WHERE username=?",
                (username,),
            )

    def supports_video_stream(self, users: list[str]) -> bool:
        return bool(users) and all(self.conn.execute(
            "SELECT 1 FROM video_stream_clients WHERE username=?", (user,)
        ).fetchone() for user in users)

    def blob_get(self, blob_id: str) -> dict[str, Any] | None:
        row = self.conn.execute(
            "SELECT owner, size, chunks, recipients, complete FROM blobs WHERE id=?",
            (blob_id,),
        ).fetchone()
        if not row:
            return None
        recipients = json.loads(row[3])
        return {
            "owner": row[0],
            "size": int(row[1]),
            "chunks": int(row[2]),
            "recipients": list(recipients),
            "complete": bool(row[4]),
        }

    def blob_begin(
        self,
        blob_id: str,
        owner: str,
        size: int,
        chunks: int,
        recipients: list[str],
    ) -> None:
        encoded = json.dumps(recipients, ensure_ascii=False, separators=(",", ":"))
        with self.conn:
            current = self.blob_get(blob_id)
            if current is not None:
                return
            self.conn.execute(
                """
                INSERT INTO blobs(id, owner, size, chunks, recipients, complete, created)
                VALUES(?,?,?,?,?,0,?)
                """,
                (blob_id, owner, size, chunks, encoded, time.time()),
            )

    def _blob_dir(self, blob_id: str) -> Path:
        if not _BLOB_ID.fullmatch(blob_id):
            raise ValueError("文件编号无效")
        return self.path.parent / f"{self.path.stem}.blobs" / blob_id

    def blob_put_chunk(self, blob_id: str, index: int, data: bytes) -> None:
        """密文写到数据库旁边的文件。SQLite 只记序号，避免把大视频塞进 WAL。"""
        meta = self.conn.execute("SELECT size, chunks FROM blobs WHERE id=?", (blob_id,)).fetchone()
        if not meta or not 0 <= index < meta[1]:
            raise ValueError("文件或分片编号无效")
        stride = chunk_span(*meta) + GCM_TAG_LEN
        directory = self._blob_dir(blob_id)
        directory.mkdir(parents=True, exist_ok=True)
        target = directory / "data"
        fd = os.open(target, os.O_CREAT | os.O_RDWR | BINARY, 0o600)
        try:
            write_at(fd, data, index * stride)
        finally:
            os.close(fd)
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO blob_chunks(blob_id, idx, data) VALUES(?,?,?)
                ON CONFLICT(blob_id, idx) DO UPDATE SET data=excluded.data
                """,
                (blob_id, index, b""),
            )

    def blob_chunk(self, blob_id: str, index: int) -> bytes | None:
        meta = self.conn.execute(
            "SELECT size, chunks FROM blobs WHERE id=?",
            (blob_id,),
        ).fetchone()
        seen = self.conn.execute(
            "SELECT data FROM blob_chunks WHERE blob_id=? AND idx=?",
            (blob_id, index),
        ).fetchone()
        if not seen:
            return None
        if meta is not None:
            try:
                length = cipher_len(int(meta[0]), int(meta[1]), index)
            except Exception:
                length = 0
            path = self._blob_dir(blob_id) / "data"
            if length and path.is_file():
                fd = os.open(path, os.O_RDONLY | BINARY)
                try:
                    data = read_at(fd, length, index * (chunk_span(*meta) + GCM_TAG_LEN))
                finally:
                    os.close(fd)
                if len(data) == length:
                    return data
        stored = bytes(seen[0] or b"")
        return stored or None

    def blob_chunk_count(self, blob_id: str) -> int:
        row = self.conn.execute(
            "SELECT COUNT(*) FROM blob_chunks WHERE blob_id=?",
            (blob_id,),
        ).fetchone()
        return int(row[0] if row else 0)

    def blob_mark_complete(self, blob_id: str) -> None:
        with self.conn:
            self.conn.execute(
                "UPDATE blobs SET complete=1 WHERE id=?",
                (blob_id,),
            )

    def blob_mark_download(self, blob_id: str, username: str) -> bool:
        """记录收件人已取完。所有声明过的收件人都取完后删掉密文。"""
        with self.conn:
            info = self.blob_get(blob_id)
            if info is None:
                return False
            self.conn.execute(
                "INSERT OR IGNORE INTO blob_downloads(blob_id, username) VALUES(?,?)",
                (blob_id, username),
            )
            rows = self.conn.execute(
                "SELECT username FROM blob_downloads WHERE blob_id=?",
                (blob_id,),
            ).fetchall()
            got = {row[0] for row in rows}
            if set(info["recipients"]) <= got:
                self.conn.execute("DELETE FROM blob_chunks WHERE blob_id=?", (blob_id,))
                self.conn.execute("DELETE FROM blob_downloads WHERE blob_id=?", (blob_id,))
                self.conn.execute("DELETE FROM blobs WHERE id=?", (blob_id,))
                shutil.rmtree(self._blob_dir(blob_id), ignore_errors=True)
                return True
            return False

    def _insert_group_state(self, state: GroupState) -> None:
        """追加一条已验证的群状态。服务器只存签名后的完整状态，不存私钥。"""
        self.conn.execute(
            "INSERT INTO group_states(group_name, epoch, signer, state_json) VALUES(?,?,?,?)",
            (
                state.name,
                state.epoch,
                state.signer,
                json.dumps(
                    encode_group_state(state), ensure_ascii=False, separators=(",", ":")
                ),
            ),
        )

    def load_group_states(self, name: str) -> list:
        rows = self.conn.execute(
            "SELECT state_json FROM group_states WHERE group_name=? ORDER BY epoch",
            (name,),
        ).fetchall()
        try:
            return [decode_group_state(json.loads(row[0])) for row in rows]
        except Exception:
            return []

    def latest_group_state(self, name: str):
        states = self.load_group_states(name)
        return states[-1] if states else None

    def get_profile(self, username: str) -> dict[str, Any]:
        row = self.conn.execute(
            """SELECT p.display_name, p.bio, p.avatar, p.updated, h.version
               FROM profiles AS p LEFT JOIN profile_photos AS h ON h.username=p.username
               WHERE p.username=?""",
            (username,),
        ).fetchone()
        if row is None:
            return {
                "username": username,
                "display_name": username,
                "bio": "",
                "avatar": "",
                "updated": 0,
            }
        return {
            "username": username,
            "display_name": row[0],
            "bio": row[1],
            "avatar": row[2],
            "updated": row[3],
            **({"avatar_ref": row[4]} if row[4] else {}),
        }

    def get_portrait(self, username: str, version: str) -> str:
        row = self.conn.execute(
            "SELECT photo FROM profile_photos WHERE username=? AND version=?", (username, version)
        ).fetchone()
        return row[0] if row else ""

    def set_profile(self, username: str, display_name: str, bio: str, avatar: str,
                    *, portrait: str | None = None) -> dict[str, Any]:
        with self.conn:
            self.conn.execute(
                """INSERT INTO profiles(username, display_name, bio, avatar, updated)
                   VALUES(?,?,?,?,?)
                   ON CONFLICT(username) DO UPDATE SET
                     display_name=excluded.display_name,
                     bio=excluded.bio,
                     avatar=excluded.avatar,
                     updated=excluded.updated""",
                (username, display_name, bio, avatar, time.time()),
            )
            if portrait:
                self.conn.execute(
                    "INSERT OR REPLACE INTO profile_photos(username, version, photo) VALUES(?,?,?)",
                    (username, portrait_id(portrait), portrait),
                )
        return self.get_profile(username)

    def get_privacy(self, username: str) -> dict[str, Any]:
        row = self.conn.execute(
            """SELECT require_approval, moments_visibility, show_online, searchable
               FROM privacy WHERE username=?""",
            (username,),
        ).fetchone()
        if row is None:
            return {
                "require_approval": True,
                "moments_visibility": "friends",
                "show_online": True,
                "searchable": True,
            }
        return {
            "require_approval": bool(row[0]),
            "moments_visibility": row[1],
            "show_online": bool(row[2]),
            "searchable": bool(row[3]),
        }

    def set_privacy(
        self,
        username: str,
        *,
        require_approval: bool,
        moments_visibility: str,
        show_online: bool,
        searchable: bool,
    ) -> dict[str, Any]:
        now = time.time()
        self.conn.execute(
            """INSERT INTO privacy(
                   username, require_approval, moments_visibility,
                   show_online, searchable, updated
               ) VALUES(?,?,?,?,?,?)
               ON CONFLICT(username) DO UPDATE SET
                 require_approval=excluded.require_approval,
                 moments_visibility=excluded.moments_visibility,
                 show_online=excluded.show_online,
                 searchable=excluded.searchable,
                 updated=excluded.updated""",
            (
                username,
                1 if require_approval else 0,
                moments_visibility,
                1 if show_online else 0,
                1 if searchable else 0,
                now,
            ),
        )
        self.conn.commit()
        return self.get_privacy(username)

    def hidden_online_users(self) -> set[str]:
        rows = self.conn.execute(
            "SELECT username FROM privacy WHERE show_online=0"
        ).fetchall()
        return {row[0] for row in rows}

    def relation(self, left: str, right: str) -> dict[str, Any] | None:
        from src.social import pair_key

        user_lo, user_hi = pair_key(left, right)
        row = self.conn.execute(
            """SELECT status, requested_by, greeting, updated
               FROM friendships WHERE user_lo=? AND user_hi=?""",
            (user_lo, user_hi),
        ).fetchone()
        if row is None:
            return None
        return {
            "user_lo": user_lo,
            "user_hi": user_hi,
            "status": row[0],
            "requested_by": row[1],
            "greeting": row[2],
            "updated": row[3],
        }

    def save_relation(
        self,
        left: str,
        right: str,
        *,
        status: str,
        requested_by: str,
        greeting: str,
    ) -> None:
        from src.social import pair_key

        user_lo, user_hi = pair_key(left, right)
        self.conn.execute(
            """INSERT INTO friendships(user_lo, user_hi, status, requested_by, greeting, updated)
               VALUES(?,?,?,?,?,?)
               ON CONFLICT(user_lo, user_hi) DO UPDATE SET
                 status=excluded.status,
                 requested_by=excluded.requested_by,
                 greeting=excluded.greeting,
                 updated=excluded.updated""",
            (user_lo, user_hi, status, requested_by, greeting, time.time()),
        )
        self.conn.commit()

    def delete_relation(self, left: str, right: str) -> None:
        from src.social import pair_key

        user_lo, user_hi = pair_key(left, right)
        self.conn.execute(
            "DELETE FROM friendships WHERE user_lo=? AND user_hi=?",
            (user_lo, user_hi),
        )
        self.conn.commit()

    def relations_of(self, username: str) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            """SELECT user_lo, user_hi, status, requested_by, greeting, updated
               FROM friendships WHERE user_lo=? OR user_hi=?
               ORDER BY updated DESC""",
            (username, username),
        ).fetchall()
        found = []
        for user_lo, user_hi, status, requested_by, greeting, updated in rows:
            other = user_hi if username == user_lo else user_lo
            found.append(
                {
                    "username": other,
                    "status": status,
                    "requested_by": requested_by,
                    "greeting": greeting,
                    "updated": updated,
                }
            )
        return found

    def are_friends(self, left: str, right: str) -> bool:
        if left == right:
            return False
        rel = self.relation(left, right)
        return rel is not None and rel["status"] == "accepted"

    def friend_names(self, username: str) -> list[str]:
        return sorted(
            row["username"]
            for row in self.relations_of(username)
            if row["status"] == "accepted"
        )

    def directory_for(self, viewer: str, query: str = "") -> list[str]:
        needle = query.strip().lower()
        friends = set(self.friend_names(viewer))
        names = []
        for username in self.list_users():
            if username == viewer:
                continue
            privacy = self.get_privacy(username)
            visible = privacy["searchable"] or username in friends
            if not visible:
                continue
            profile = self.get_profile(username)
            haystack = f"{username} {profile['display_name']}".lower()
            if needle and needle not in haystack:
                continue
            names.append(username)
        return names

    def insert_moment(
        self,
        moment_id: str,
        author: str,
        body: str,
        image: str,
        visibility: str,
    ) -> None:
        self.conn.execute(
            """INSERT INTO moments(id, author, body, image, visibility, created, deleted)
               VALUES(?,?,?,?,?,?,0)""",
            (moment_id, author, body, image, visibility, time.time()),
        )
        self.conn.commit()

    def get_moment_row(
        self, moment_id: str, *, include_image: bool = True
    ) -> dict[str, Any] | None:
        row = self.conn.execute(
            """SELECT id, author, body, CASE WHEN ? THEN image ELSE '' END,
                      visibility, created, deleted, image != ''
               FROM moments WHERE id=?""",
            (include_image, moment_id),
        ).fetchone()
        if row is None:
            return None
        return {
            "id": row[0],
            "author": row[1],
            "body": row[2],
            "image": row[3],
            "visibility": row[4],
            "created": row[5],
            "deleted": bool(row[6]),
            "has_image": bool(row[7]),
        }

    def mark_moment_deleted(self, moment_id: str) -> None:
        self.conn.execute("UPDATE moments SET deleted=1 WHERE id=?", (moment_id,))
        self.conn.commit()

    def toggle_like(self, moment_id: str, username: str) -> bool:
        existing = self.conn.execute(
            "SELECT 1 FROM moment_likes WHERE moment_id=? AND username=?",
            (moment_id, username),
        ).fetchone()
        if existing:
            self.conn.execute(
                "DELETE FROM moment_likes WHERE moment_id=? AND username=?",
                (moment_id, username),
            )
            liked = False
        else:
            self.conn.execute(
                "INSERT INTO moment_likes(moment_id, username, created) VALUES(?,?,?)",
                (moment_id, username, time.time()),
            )
            liked = True
        self.conn.commit()
        return liked

    def add_comment(self, comment_id: str, moment_id: str, author: str, body: str) -> None:
        self.conn.execute(
            """INSERT INTO moment_comments(id, moment_id, author, body, created)
               VALUES(?,?,?,?,?)""",
            (comment_id, moment_id, author, body, time.time()),
        )
        self.conn.commit()

    def moment_likes(self, moment_id: str) -> list[str]:
        rows = self.conn.execute(
            "SELECT username FROM moment_likes WHERE moment_id=? ORDER BY created",
            (moment_id,),
        ).fetchall()
        return [row[0] for row in rows]

    def moment_comments(self, moment_id: str) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            """SELECT id, author, body, created FROM moment_comments
               WHERE moment_id=? ORDER BY created""",
            (moment_id,),
        ).fetchall()
        return [
            {"id": row[0], "author": row[1], "body": row[2], "created": row[3]}
            for row in rows
        ]

    def recent_moments(
        self, limit: int = 40, *, include_images: bool = True
    ) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            """SELECT id, author, body, CASE WHEN ? THEN image ELSE '' END,
                      visibility, created, deleted, image != ''
               FROM moments WHERE deleted=0 ORDER BY created DESC LIMIT ?""",
            (include_images, limit),
        ).fetchall()
        return [
            {
                "id": row[0],
                "author": row[1],
                "body": row[2],
                "image": row[3],
                "visibility": row[4],
                "created": row[5],
                "deleted": bool(row[6]),
                "has_image": bool(row[7]),
            }
            for row in rows
        ]


    def close(self) -> None:
        self.conn.close()
