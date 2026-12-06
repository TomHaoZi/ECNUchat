"""Local ciphertext storage. File keys and names stay inside ratchet envelopes."""

import re
import time

from v2.relay.relay import ApiError


CHUNK = 1024 * 1024
MAX_SIZE = 256 * CHUNK
ID = re.compile(r"[0-9a-f]{32}")


def ensure_file_scopes(db):
    db.execute("CREATE TABLE IF NOT EXISTS file_scopes (id TEXT PRIMARY KEY, scope TEXT NOT NULL)")


class Attachments:
    def __init__(self, store):
        self.db = store.conn
        self.lock = store._lock
        with self.lock, self.db:
            ensure_file_scopes(self.db)
            self.db.executescript("""
                CREATE TABLE IF NOT EXISTS files (
                    id TEXT PRIMARY KEY, owner TEXT NOT NULL, size INTEGER NOT NULL, touched INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS file_chunks (
                    id TEXT NOT NULL, n INTEGER NOT NULL, data BLOB NOT NULL, PRIMARY KEY(id,n));
                CREATE TABLE IF NOT EXISTS file_readers (
                    id TEXT NOT NULL, device TEXT NOT NULL, PRIMARY KEY(id,device));
            """)

    def begin(self, blob, owner, size, *, group=False):
        if not isinstance(blob, str) or not ID.fullmatch(blob) or type(size) is not int or not 0 <= size <= MAX_SIZE:
            raise ApiError(400, "INVALID_FILE", "Invalid file identifier or size")
        with self.lock, self.db:
            now = int(time.time())
            # Only unfinished, never-shared uploads expire. Successful offline deliveries stay readable.
            expired = self.db.execute("SELECT id FROM files WHERE touched<? AND NOT EXISTS "
                                      "(SELECT 1 FROM file_readers WHERE file_readers.id=files.id)", (now-7*86400,)).fetchall()
            self.db.executemany("DELETE FROM file_chunks WHERE id=?", expired)
            self.db.executemany("DELETE FROM file_scopes WHERE id=?", expired)
            self.db.executemany("DELETE FROM files WHERE id=?", expired)
            created = self.db.execute("INSERT OR IGNORE INTO files VALUES (?,?,?,?)", (blob, owner, size, now)).rowcount
            row = self.db.execute("SELECT owner,size FROM files WHERE id=?", (blob,)).fetchone()
            if tuple(row) != (owner, size):
                raise ApiError(409, "FILE_CONFLICT", "Cannot reuse file identifier")
            if created:
                self.db.execute("INSERT INTO file_scopes VALUES (?,?)", (blob, "group" if group else "private"))
            self.db.execute("UPDATE files SET touched=? WHERE id=?", (now, blob))
            return {"received": [r[0] for r in self.db.execute("SELECT n FROM file_chunks WHERE id=?", (blob,))]}

    def put(self, blob, owner, index, data):
        with self.lock, self.db:
            row = self.db.execute("SELECT size FROM files WHERE id=? AND owner=?", (blob, owner)).fetchone()
            if not row:
                raise ApiError(404, "FILE_UNKNOWN", "Upload not found")
            size = row[0]
            if not 0 <= index < max(1, (size+CHUNK-1)//CHUNK) or len(data) != min(CHUNK, size-index*CHUNK)+28:
                raise ApiError(400, "INVALID_CHUNK", "Incorrect chunk length or index")
            changed = self.db.execute("INSERT OR IGNORE INTO file_chunks VALUES (?,?,?)", (blob, index, data))
            if not changed.rowcount and self.db.execute("SELECT data FROM file_chunks WHERE id=? AND n=?",
                                                        (blob, index)).fetchone()[0] != data:
                raise ApiError(409, "CHUNK_CONFLICT", "Cannot replace an uploaded chunk")
            self.db.execute("UPDATE files SET touched=? WHERE id=?", (int(time.time()), blob))

    def grant(self, blob, sender, recipient, *, group=False):
        # Caller holds the mailbox lock and commits this together with the envelope.
        if not isinstance(blob, str) or not ID.fullmatch(blob):
            raise ApiError(400, "INVALID_FILE", "Invalid attachment identifier")
        row = self.db.execute("SELECT size,(SELECT count(*) FROM file_chunks WHERE id=files.id) "
                              "FROM files WHERE id=? AND owner=?", (blob, sender)).fetchone()
        if not row or row[1] != max(1, (row[0]+CHUNK-1)//CHUNK):
            raise ApiError(409, "FILE_NOT_READY", "Upload must be complete and belong to the sender")
        self.db.execute("UPDATE file_scopes SET scope='mixed' WHERE id=? AND scope!=?",
                        (blob, "group" if group else "private"))
        return self.db.execute("INSERT OR IGNORE INTO file_readers VALUES (?,?)", (blob, recipient)).rowcount == 1

    def read(self, blob, viewer, index):
        with self.lock:
            row = self.db.execute("SELECT c.data FROM file_chunks c JOIN files f ON f.id=c.id "
                                  "WHERE c.id=? AND c.n=? AND (f.owner=? OR EXISTS "
                                  "(SELECT 1 FROM file_readers r WHERE r.id=c.id AND r.device=?))",
                                  (blob, index, viewer, viewer)).fetchone()
        if not row:
            raise ApiError(404, "FILE_UNKNOWN", "File is unavailable on this device")
        return row[0]
