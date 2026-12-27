"""Desktop SQLite schema and incremental migrations."""

from __future__ import annotations

import sqlite3


def initialize(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS meta (
            k TEXT PRIMARY KEY,
            v BLOB NOT NULL
        );
        CREATE TABLE IF NOT EXISTS vault (
            name TEXT PRIMARY KEY,
            blob BLOB NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessions (
            peer TEXT PRIMARY KEY,
            blob BLOB NOT NULL
        );
        CREATE TABLE IF NOT EXISTS outbox (
            peer TEXT PRIMARY KEY,
            blob BLOB NOT NULL
        );
        CREATE TABLE IF NOT EXISTS group_titles (
            group_name TEXT PRIMARY KEY,
            record BLOB NOT NULL
        );
        CREATE TABLE IF NOT EXISTS deleted_conversations (
            conv TEXT PRIMARY KEY
        );
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conv TEXT NOT NULL,
            sender TEXT NOT NULL,
            body TEXT NOT NULL,
            ts REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS groups (
            name TEXT PRIMARY KEY,
            members TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS peers (
            username TEXT PRIMARY KEY,
            ik_sign_pub BLOB NOT NULL,
            ik_dh_pub BLOB NOT NULL,
            ik_pq_pub BLOB
        );
        CREATE TABLE IF NOT EXISTS group_chain (
            name TEXT NOT NULL,
            epoch INTEGER NOT NULL,
            state TEXT NOT NULL,
            PRIMARY KEY (name, epoch)
        );
        CREATE TABLE IF NOT EXISTS ui_state (
            k TEXT PRIMARY KEY,
            v TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS message_status (
            local_id TEXT PRIMARY KEY,
            conv TEXT NOT NULL,
            body TEXT NOT NULL,
            state TEXT NOT NULL,
            ts REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS file_jobs (
            local_id TEXT PRIMARY KEY,
            blob BLOB NOT NULL
        );
        CREATE TABLE IF NOT EXISTS incoming_files (
            blob_id TEXT PRIMARY KEY,
            blob BLOB NOT NULL
        );
        CREATE TABLE IF NOT EXISTS file_cache (
            file_id TEXT PRIMARY KEY,
            blob BLOB NOT NULL
        );
        CREATE TABLE IF NOT EXISTS media_meta (
            blob_id TEXT PRIMARY KEY,
            blob BLOB NOT NULL
        );
        CREATE TABLE IF NOT EXISTS conversation_privacy (
            conv TEXT PRIMARY KEY,
            level TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS threads (
            conv TEXT PRIMARY KEY,
            peer TEXT NOT NULL,
            tid TEXT NOT NULL,
            title TEXT NOT NULL,
            created REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS dropbox (
            id TEXT PRIMARY KEY,
            peer TEXT NOT NULL,
            name TEXT NOT NULL,
            direction TEXT NOT NULL,
            size INTEGER NOT NULL,
            path TEXT NOT NULL,
            created REAL NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_history_conv_id ON history(conv, id);
        CREATE INDEX IF NOT EXISTS idx_status_pending ON message_status(conv, ts)
            WHERE state IN ('sending', 'failed');
        """
    )
    peers_cols = {
        row[1] for row in conn.execute("PRAGMA table_info(peers)")
    }
    if "ik_pq_pub" not in peers_cols:
        conn.execute("ALTER TABLE peers ADD COLUMN ik_pq_pub BLOB")
    conn.commit()
