"""Local encrypted account database, outbox and chat history."""

from __future__ import annotations

import json
import os
import sqlite3
import time
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from src.attachments import preview_text
from src.client_core.schema import initialize
from src.client_core.vault import (
    NONCE_LEN, SALT_LEN, _identity_from_json, _identity_to_json, _state_from_json,
    _state_to_json, decrypt_blob, derive_vault_key, encrypt_blob,
)
from src.double_ratchet import RatchetState
from src.groups import GroupState
from src.prekeys import IdentityKeys
from src.shared.wire import b64d, b64e, decode_group_state, dumps, encode_group_state


class ClientStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._key: bytes | None = None
        # Only ordinary conversation summaries, scoped to this unlocked vault.
        # Exact sealed bytes (not a row id alone) identify an unchanged message.
        self._previews: dict[str, tuple[int, str, bytes, str]] = {}
        self.conn = sqlite3.connect(self.path)
        self.conn.execute("PRAGMA journal_mode=WAL")
        # 消息序号和一次性预密钥的变更需要随会话一起持久化。
        self.conn.execute("PRAGMA synchronous=FULL")
        initialize(self.conn)

    def exists(self) -> bool:
        row = self.conn.execute("SELECT v FROM meta WHERE k='salt'").fetchone()
        return row is not None

    def create(self, password: str, identity: IdentityKeys) -> None:
        salt = os.urandom(SALT_LEN)
        self._key = derive_vault_key(password, salt)
        with self.conn:
            self.conn.execute("INSERT INTO meta(k, v) VALUES('salt', ?)", (salt,))
            self.conn.execute("INSERT INTO meta(k, v) VALUES('sealed_bodies', ?)", (b"1",))
            self._write_identity(identity)

    def unlock(self, password: str) -> IdentityKeys:
        self._previews.clear()
        row = self.conn.execute("SELECT v FROM meta WHERE k='salt'").fetchone()
        if not row:
            raise RuntimeError("本地还没有身份，请先注册")
        self._key = derive_vault_key(password, row[0])
        try:
            return self.load_identity()
        except Exception:
            self._key = None
            raise

    def _require_key(self) -> bytes:
        if self._key is None:
            raise RuntimeError("保险库未解锁")
        return self._key

    def save_identity(self, identity: IdentityKeys) -> None:
        with self.conn:
            self._write_identity(identity)

    def _write_identity(self, identity: IdentityKeys) -> None:
        blob = encrypt_blob(self._require_key(), _identity_to_json(identity))
        self.conn.execute(
            "INSERT OR REPLACE INTO vault(name, blob) VALUES('identity', ?)",
            (blob,),
        )

    def load_identity(self) -> IdentityKeys:
        row = self.conn.execute("SELECT blob FROM vault WHERE name='identity'").fetchone()
        if not row:
            raise RuntimeError("身份密文缺失")
        return _identity_from_json(decrypt_blob(self._require_key(), row[0]))

    def save_pending_prekeys(self, pubs: list[bytes]) -> None:
        raw = json.dumps([b64e(pub) for pub in pubs], separators=(",", ":")).encode()
        blob = encrypt_blob(self._require_key(), raw)
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO vault(name, blob) VALUES('pending_prekeys', ?)",
                (blob,),
            )

    def load_pending_prekeys(self) -> list[bytes]:
        row = self.conn.execute(
            "SELECT blob FROM vault WHERE name='pending_prekeys'"
        ).fetchone()
        if not row:
            return []
        raw = decrypt_blob(self._require_key(), row[0])
        return [b64d(item) or b"" for item in json.loads(raw.decode())]

    def clear_pending_prekeys(self) -> None:
        with self.conn:
            self.conn.execute("DELETE FROM vault WHERE name='pending_prekeys'")

    def save_pending_pq_opks(self, items: list[tuple[bytes, bytes]]) -> None:
        raw = json.dumps(
            [{"pub": b64e(pub), "sig": b64e(sig)} for pub, sig in items],
            separators=(",", ":"),
        ).encode()
        blob = encrypt_blob(self._require_key(), raw)
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO vault(name, blob) VALUES('pending_pq_opks', ?)",
                (blob,),
            )

    def load_pending_pq_opks(self) -> list[tuple[bytes, bytes]]:
        row = self.conn.execute(
            "SELECT blob FROM vault WHERE name='pending_pq_opks'"
        ).fetchone()
        if not row:
            return []
        raw = decrypt_blob(self._require_key(), row[0])
        loaded = json.loads(raw.decode())
        return [(b64d(item["pub"]) or b"", b64d(item["sig"]) or b"") for item in loaded]

    def clear_pending_pq_opks(self) -> None:
        with self.conn:
            self.conn.execute("DELETE FROM vault WHERE name='pending_pq_opks'")

    def save_session(
        self, peer: str, state: RatchetState, *, identity: IdentityKeys | None = None
    ) -> None:
        """在同一事务内保存接收链和已消耗预密钥的身份记录。"""
        blob = encrypt_blob(self._require_key(), _state_to_json(state))
        with self.conn:
            if identity is not None:
                self._write_identity(identity)
            self.conn.execute(
                "INSERT OR REPLACE INTO sessions(peer, blob) VALUES(?, ?)",
                (peer, blob),
            )

    def save_session_with_outbox(
        self,
        peer: str,
        state: RatchetState,
        payload: dict[str, Any],
        file_job: tuple[str, dict[str, Any]] | None = None,
    ) -> None:
        state_blob = encrypt_blob(self._require_key(), _state_to_json(state))
        payload_blob = encrypt_blob(
            self._require_key(),
            json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode(
                "utf-8"
            ),
        )
        job_blob = None
        job_id = None
        if file_job is not None:
            job_id, record = file_job
            job_blob = self._seal_json(record)
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO sessions(peer, blob) VALUES(?, ?)",
                (peer, state_blob),
            )
            self.conn.execute(
                "INSERT OR REPLACE INTO outbox(peer, blob) VALUES(?, ?)",
                (peer, payload_blob),
            )
            if job_id is not None:
                self.conn.execute(
                    "INSERT OR REPLACE INTO file_jobs(local_id, blob) VALUES(?, ?)",
                    (job_id, job_blob),
                )

    def _seal_json(self, record: dict[str, Any]) -> bytes:
        raw = json.dumps(record, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        return encrypt_blob(self._require_key(), raw)

    def _open_json(self, blob: bytes) -> dict[str, Any]:
        value = json.loads(decrypt_blob(self._require_key(), blob).decode("utf-8"))
        if not isinstance(value, dict):
            raise RuntimeError("附件任务格式无效")
        return value

    def save_file_job(self, local_id: str, record: dict[str, Any]) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO file_jobs(local_id, blob) VALUES(?, ?)",
                (local_id, self._seal_json(record)),
            )

    def load_file_job(self, local_id: str) -> dict[str, Any] | None:
        row = self.conn.execute(
            "SELECT blob FROM file_jobs WHERE local_id=?", (local_id,)
        ).fetchone()
        if not row:
            return None
        return self._open_json(row[0])

    def list_file_jobs(self) -> list[dict[str, Any]]:
        rows = self.conn.execute("SELECT blob FROM file_jobs").fetchall()
        return [self._open_json(row[0]) for row in rows]

    def save_media_meta(self, blob_id: str, meta: dict[str, Any]) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO media_meta(blob_id, blob) VALUES(?, ?)",
                (blob_id, self._seal_json(meta)),
            )

    def load_media_meta(self, blob_id: str) -> dict[str, Any] | None:
        # New records only need one encrypted copy. Keep reading old caches in place.
        row = self.conn.execute(
            """SELECT blob FROM media_meta WHERE blob_id=?
               UNION ALL SELECT blob FROM file_cache WHERE file_id=? LIMIT 1""",
            (blob_id, blob_id),
        ).fetchone()
        return self._open_json(row[0]) if row else None

    def save_file_cache(self, file_id: str, meta: dict[str, Any]) -> None:
        self.save_media_meta(file_id, meta)

    def load_file_cache(self, file_id: str) -> dict[str, Any] | None:
        return self.load_media_meta(file_id)

    def get_conversation_privacy(self, conv: str) -> str | None:
        row = self.conn.execute(
            "SELECT level FROM conversation_privacy WHERE conv=?", (conv,)
        ).fetchone()
        return str(row[0]) if row else None

    def set_conversation_privacy(self, conv: str, level: str) -> None:
        if level not in {"low", "high"}:
            raise ValueError("私密等级必须是 low 或 high")
        self._previews.pop(conv, None)
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO conversation_privacy(conv, level) VALUES(?,?)",
                (conv, level),
            )

    def load_conversation_privacy(self) -> dict[str, str]:
        rows = self.conn.execute(
            "SELECT conv, level FROM conversation_privacy"
        ).fetchall()
        return {str(conv): str(level) for conv, level in rows}

    def save_thread(self, conv: str, peer: str, tid: str, title: str) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO threads(conv, peer, tid, title, created) VALUES(?,?,?,?,?)",
                (conv, peer, tid, title, time.time()),
            )

    def load_threads(self) -> dict[str, dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT conv, peer, tid, title, created FROM threads ORDER BY created"
        ).fetchall()
        return {
            str(conv): {
                "peer": str(peer),
                "tid": str(tid),
                "title": str(title),
                "created": float(created),
            }
            for conv, peer, tid, title, created in rows
        }

    def save_incoming_file(self, blob_id: str, record: dict[str, Any]) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO incoming_files(blob_id, blob) VALUES(?, ?)",
                (blob_id, self._seal_json(record)),
            )

    def delete_incoming_file(self, blob_id: str) -> None:
        with self.conn:
            self.conn.execute("DELETE FROM incoming_files WHERE blob_id=?", (blob_id,))

    def incoming_file_ids(self) -> list[str]:
        return [row[0] for row in self.conn.execute("SELECT blob_id FROM incoming_files ORDER BY blob_id")]

    def load_incoming_file(self, blob_id: str) -> dict[str, Any] | None:
        row = self.conn.execute("SELECT blob FROM incoming_files WHERE blob_id=?", (blob_id,)).fetchone()
        return self._open_json(row[0]) if row else None

    def list_incoming_files(self) -> list[tuple[str, dict[str, Any]]]:
        rows = self.conn.execute(
            "SELECT blob_id, blob FROM incoming_files ORDER BY blob_id"
        ).fetchall()
        return [(str(row[0]), self._open_json(row[1])) for row in rows]

    def load_outbox(self, peer: str) -> dict[str, Any] | None:
        row = self.conn.execute(
            "SELECT blob FROM outbox WHERE peer=?", (peer,)
        ).fetchone()
        if not row:
            return None
        raw = decrypt_blob(self._require_key(), row[0])
        value = json.loads(raw.decode("utf-8"))
        if not isinstance(value, dict):
            raise RuntimeError("待发信封格式无效")
        return value

    def delete_outbox(self, peer: str) -> None:
        with self.conn:
            self.conn.execute("DELETE FROM outbox WHERE peer=?", (peer,))

    def list_outbox_peers(self) -> list[str]:
        rows = self.conn.execute("SELECT peer FROM outbox ORDER BY peer").fetchall()
        return [str(row[0]) for row in rows]

    def load_session(self, peer: str) -> RatchetState | None:
        row = self.conn.execute(
            "SELECT blob FROM sessions WHERE peer=?", (peer,)
        ).fetchone()
        if not row:
            return None
        return _state_from_json(decrypt_blob(self._require_key(), row[0]))

    def list_sessions(self) -> list[str]:
        rows = self.conn.execute("SELECT peer FROM sessions").fetchall()
        return [r[0] for r in rows]

    def _seal_text(self, body: str, *fields: str) -> bytes:
        nonce = os.urandom(NONCE_LEN)
        aad = json.dumps(["ECNUchat/text/v1", *fields], separators=(",", ":")).encode()
        return nonce + AESGCM(self._require_key()).encrypt(nonce, body.encode(), aad)

    def _open_text(self, body: bytes | str, *fields: str) -> str:
        key = self._require_key()
        if isinstance(body, str):
            # Only legacy source checkouts created text rows. Installed clients
            # get a new vault and reject cleartext substituted for a sealed row.
            if self.conn.execute("SELECT 1 FROM meta WHERE k='sealed_bodies'").fetchone():
                raise ValueError("本机消息格式异常")
            return body
        aad = json.dumps(["ECNUchat/text/v1", *fields], separators=(",", ":")).encode()
        return AESGCM(key).decrypt(body[:NONCE_LEN], body[NONCE_LEN:], aad).decode()

    def add_history(self, conv: str, sender: str, body: str) -> None:
        with self.conn:
            self._insert_history(conv, sender, body)

    def record_received_file(self, blob_id: str, record: dict, conv: str, body: str) -> None:
        """A restart must see either a pending download or a pending acknowledgement."""
        logged = self._seal_json({**record, "logged": True, "history": body})
        with self.conn:
            self._insert_history(conv, str(record["sender"]), body)
            self.conn.execute(
                "INSERT OR REPLACE INTO incoming_files(blob_id, blob) VALUES(?, ?)", (blob_id, logged)
            )

    def deleted_conversations(self) -> list[str]:
        return [row[0] for row in self.conn.execute("SELECT conv FROM deleted_conversations")]

    def delete_chat(self, conv: str, *, active_downloads: set[str]) -> None:
        """Clear one transcript. Keep ratchets, threads, privacy, rosters and saved files."""
        self._require_key()
        if not conv.startswith(("dm:", "group:")) or not conv.partition(":")[2]:
            raise ValueError("会话无效")
        if self.conn.execute(
            "SELECT 1 FROM message_status WHERE conv=? AND state='sending'", (conv,)
        ).fetchone():
            raise ValueError("还有消息正在发送，请稍后再删除")
        pending = []
        for blob_id, item in self.list_incoming_files():
            group = item.get("group")
            target = item.get("conv") or (f"group:{group}" if group else f"dm:{item.get('sender')}")
            if target != conv:
                continue
            if not item.get("logged") and blob_id in active_downloads:
                raise ValueError("还有文件正在接收，请稍后再删除")
            # Retain only the acknowledgement, never redownload deleted history.
            pending.append((self._seal_json({"discarded": True, "meta": {"id": blob_id}}), blob_id))
        jobs = [(key,) for key, blob in self.conn.execute("SELECT local_id, blob FROM file_jobs")
                if self._open_json(blob).get("conv") == conv]
        unread = self.load_unread()
        unread.pop(conv, None)
        ui = {"unread": json.dumps(unread, ensure_ascii=False)}
        for key in ("pins", "mutes", "hidden"):
            values = json.loads(self.load_ui_value(key, "[]") or "[]")
            # Legacy single-message hides include the raw body after the conversation ID.
            if key == "hidden":
                values = [v for v in values if not v.startswith(conv + "\n")]
            else:
                values = [v for v in values if v != conv]
            ui[key] = json.dumps(values, ensure_ascii=False)
        if self.load_ui_value("current_conv") == conv:
            ui["current_conv"] = ""
        with self.conn:
            self.conn.execute("DELETE FROM history WHERE conv=?", (conv,))
            self.conn.execute("DELETE FROM message_status WHERE conv=?", (conv,))
            self.conn.executemany("DELETE FROM file_jobs WHERE local_id=?", jobs)
            self.conn.executemany("UPDATE incoming_files SET blob=? WHERE blob_id=?", pending)
            self.conn.executemany("INSERT OR REPLACE INTO ui_state(k,v) VALUES(?,?)", ui.items())
            self.conn.execute("INSERT OR IGNORE INTO deleted_conversations(conv) VALUES(?)", (conv,))
        self._previews.pop(conv, None)

    def _insert_history(self, conv: str, sender: str, body: str) -> None:
        self.conn.execute("DELETE FROM deleted_conversations WHERE conv=?", (conv,))
        self._previews.pop(conv, None)
        self.conn.execute(
            "INSERT INTO history(conv, sender, body, ts) VALUES(?,?,?,?)",
            (conv, sender, self._seal_text(body, "history", conv, sender), time.time()),
        )

    def get_history(self, conv: str, limit: int = 80) -> list[tuple[str, str, float]]:
        rows = self.conn.execute(
            "SELECT sender, body, ts FROM history WHERE conv=? ORDER BY id DESC LIMIT ?",
            (conv, limit),
        ).fetchall()
        return [(r[0], self._open_text(r[1], "history", conv, r[0]), float(r[2])) for r in reversed(rows)]

    def recent_messages(self) -> list[tuple[str, str, str, float]]:
        rows = self.conn.execute(
            """
            SELECT h.conv, h.sender, h.body, h.ts
            FROM history h
            INNER JOIN (
                SELECT conv, MAX(id) AS id FROM history GROUP BY conv
            ) t ON h.id = t.id
            ORDER BY h.id DESC
            """
        ).fetchall()
        return [(r[0], r[1], self._open_text(r[2], "history", r[0], r[1]), float(r[3])) for r in rows]

    def recent_previews(self) -> list[tuple[str, str, str, float]]:
        """Summaries for the sidebar only. Reading history always authenticates the full row."""
        self._require_key()
        rows = self.conn.execute(
            """
            SELECT h.id, h.conv, h.sender,
                   CASE WHEN p.level='high' THEN NULL ELSE h.body END, h.ts
            FROM history AS h
            JOIN (SELECT MAX(id) AS id FROM history GROUP BY conv) AS last ON last.id=h.id
            LEFT JOIN conversation_privacy AS p ON p.conv=h.conv
            ORDER BY h.id DESC
            """
        )
        fresh = {}
        result = []
        for row_id, conv, sender, sealed, ts in rows:
            if sealed is None:
                result.append((conv, sender, "私密会话", float(ts)))
                continue
            cached = self._previews.get(conv)
            if cached is not None and cached[:3] == (row_id, sender, sealed):
                summary = cached[3]
            else:
                summary = preview_text(self._open_text(sealed, "history", conv, sender))
            # Never retain legacy plaintext rows or large messages in this cache.
            if isinstance(sealed, bytes) and len(sealed) <= 4096 and len(fresh) < 256:
                fresh[conv] = (row_id, sender, sealed, summary[:160])
            result.append((conv, sender, summary[:160], float(ts)))
        self._previews = fresh
        return result

    def search_history(
        self, query: str, conv: str | None = None, limit: int = 50, *, visible_only: bool = False
    ) -> list[tuple[int, str, str, str, float]]:
        # Keep the plaintext out of SQLite and its indexes. Stream recent rows
        # in the existing worker and stop as soon as enough matches are found.
        needle = query.strip().casefold()
        if not needle or limit < 1:
            return []
        sql = "SELECT id, conv, sender, body, ts FROM history AS h"
        clauses = []
        if conv:
            clauses.append("h.conv=?")
        if visible_only:
            clauses.append(
                "NOT EXISTS (SELECT 1 FROM conversation_privacy AS p "
                "WHERE p.conv=h.conv AND p.level='high')"
            )
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        result = []
        for row in self.conn.execute(sql + " ORDER BY id DESC", (conv,) if conv else ()):
            text = self._open_text(row[3], "history", row[1], row[2])
            if needle in text.casefold():
                result.append((int(row[0]), row[1], row[2], text, float(row[4])))
                if len(result) >= limit:
                    break
        return result

    def save_message_status(
        self, local_id: str, conv: str, body: str, state: str
    ) -> None:
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO message_status(local_id, conv, body, state, ts)
                VALUES(?,?,?,?,?)
                ON CONFLICT(local_id) DO UPDATE SET
                    conv=excluded.conv,
                    body=excluded.body,
                    state=excluded.state
                """,
                (local_id, conv, self._seal_text(body, "status", conv, local_id), state, time.time()),
            )

    def update_message_status(self, local_id: str, state: str) -> None:
        with self.conn:
            self.conn.execute(
                "UPDATE message_status SET state=? WHERE local_id=?",
                (state, local_id),
            )

    def sending_message_ids(self) -> list[tuple[str, str]]:
        """Recovery needs only the local ID and destination, not the message text."""
        return self.conn.execute(
            "SELECT local_id, conv FROM message_status WHERE state='sending'"
        ).fetchall()

    def pending_message_statuses(
        self, conv: str | None = None,
    ) -> list[tuple[str, str, str, str, float]]:
        sql = ("SELECT local_id, conv, body, state, ts FROM message_status "
               "WHERE state IN ('sending', 'failed')")
        if conv is not None:
            sql += " AND conv=?"
        rows = self.conn.execute(sql + " ORDER BY ts", (conv,) if conv is not None else ()).fetchall()
        return [(r[0], r[1], self._open_text(r[2], "status", r[1], r[0]), r[3], float(r[4])) for r in rows]

    def save_group_title(self, name: str, record: dict) -> None:
        sealed = self._seal_json({"name": name, "record": record})
        with self.conn:
            self.conn.execute("INSERT OR REPLACE INTO group_titles(group_name,record) VALUES(?,?)",
                              (name, sealed))

    def load_group_titles(self) -> dict[str, dict]:
        titles = {}
        for name, blob in self.conn.execute("SELECT group_name,record FROM group_titles"):
            item = self._open_json(blob)
            if item["name"] == name:
                titles[name] = item["record"]
        return titles

    def save_group_updates(self, states: list[GroupState]) -> None:
        """Commit only new verified epochs and the corresponding member list."""
        last = states[-1]
        with self.conn:
            self.conn.executemany(
                "INSERT INTO group_chain(name, epoch, state) VALUES(?,?,?)",
                [(state.name, state.epoch, dumps(encode_group_state(state))) for state in states],
            )
            self.conn.execute(
                "INSERT OR REPLACE INTO groups(name, members) VALUES(?, ?)",
                (last.name, json.dumps(last.members, ensure_ascii=False)),
            )

    def load_groups(self) -> dict[str, list[str]]:
        rows = self.conn.execute("SELECT name, members FROM groups").fetchall()
        return {n: json.loads(m) for n, m in rows}

    def load_group_chain(self, name: str):
        rows = self.conn.execute(
            "SELECT state FROM group_chain WHERE name=? ORDER BY epoch", (name,)
        ).fetchall()
        try:
            return [decode_group_state(json.loads(row[0])) for row in rows]
        except Exception:
            return []

    def latest_group_state(self, name: str):
        chain = self.load_group_chain(name)
        return chain[-1] if chain else None

    def save_peer(
        self,
        username: str,
        ik_sign_pub: bytes,
        ik_dh_pub: bytes,
        ik_pq_pub: bytes | None = None,
    ) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO peers(username, ik_sign_pub, ik_dh_pub, ik_pq_pub) VALUES(?,?,?,?)",
            (username, ik_sign_pub, ik_dh_pub, ik_pq_pub),
        )
        self.conn.commit()

    def load_peer(self, username: str) -> tuple[bytes, bytes, bytes | None] | None:
        row = self.conn.execute(
            "SELECT ik_sign_pub, ik_dh_pub, ik_pq_pub FROM peers WHERE username=?",
            (username,),
        ).fetchone()
        if not row:
            return None
        return row[0], row[1], row[2]

    def save_unread(self, unread: dict[str, int]) -> None:
        clean = {key: min(999, max(0, int(value))) for key, value in unread.items()}
        self.save_ui_value("unread", json.dumps(clean, ensure_ascii=False))

    def load_unread(self) -> dict[str, int]:
        value = json.loads(self.load_ui_value("unread", "{}"))
        if not isinstance(value, dict):
            return {}
        return {str(key): int(count) for key, count in value.items()}

    def save_own_portrait(self, username: str, thumb: str, photo: str) -> None:
        """Store only the approved square in the unlocked account's encrypted vault."""
        with self.conn:
            if not photo:
                self.conn.execute("DELETE FROM vault WHERE name='profile_photo'")
                return
            blob = self._seal_text(photo, "profile-photo/v1", username, thumb)
            self.conn.execute(
                "INSERT OR REPLACE INTO vault(name, blob) VALUES('profile_photo', ?)", (blob,)
            )

    def load_own_portrait(self, username: str, thumb: str) -> str:
        row = self.conn.execute("SELECT blob FROM vault WHERE name='profile_photo'").fetchone()
        if not row or not isinstance(row[0], bytes) or not thumb.startswith("jpeg:"):
            return ""
        try:
            return self._open_text(row[0], "profile-photo/v1", username, thumb)
        except (InvalidTag, ValueError):
            # A changed thumbnail invalidates the previous crop, not the account.
            return ""

    def save_ui_value(self, key: str, value: str) -> None:
        self.save_ui_values({key: value})

    def save_ui_values(self, values: dict[str, str]) -> None:
        with self.conn:
            self.conn.executemany("INSERT OR REPLACE INTO ui_state(k, v) VALUES(?, ?)", values.items())

    def load_ui_values(self, defaults: dict[str, str]) -> dict[str, str]:
        keys = tuple(defaults)
        placeholders = ",".join("?" for _ in keys)
        rows = self.conn.execute(f"SELECT k, v FROM ui_state WHERE k IN ({placeholders})", keys)
        return {**defaults, **dict(rows)}

    def load_ui_value(self, key: str, default: str = "") -> str:
        row = self.conn.execute(
            "SELECT v FROM ui_state WHERE k=?", (key,)
        ).fetchone()
        return str(row[0]) if row else default

    def close(self) -> None:
        self._previews.clear()
        self._key = None
        self.conn.close()
