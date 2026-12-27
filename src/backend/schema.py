"""Relay SQLite schema and incremental migrations."""

from __future__ import annotations

import sqlite3


def initialize(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            ik_sign_pub BLOB NOT NULL,
            ik_dh_pub BLOB NOT NULL,
            pq_pub BLOB,
            pq_sig BLOB
        );
        CREATE TABLE IF NOT EXISTS group_titles (
            group_name TEXT PRIMARY KEY,
            title TEXT NOT NULL UNIQUE,
            version INTEGER NOT NULL,
            signature TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS video_stream_clients (
            username TEXT PRIMARY KEY
        );
        CREATE TABLE IF NOT EXISTS signed_prekeys (
            username TEXT PRIMARY KEY,
            spk_pub BLOB NOT NULL,
            spk_sig BLOB NOT NULL,
            created REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS one_time_prekeys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            opk_pub BLOB NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS pq_one_time_prekeys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            pq_opk_pub BLOB NOT NULL UNIQUE,
            pq_opk_sig BLOB NOT NULL
        );
        CREATE TABLE IF NOT EXISTS offline_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipient TEXT NOT NULL,
            payload TEXT NOT NULL,
            created REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS groups (
            name TEXT PRIMARY KEY
        );
        CREATE TABLE IF NOT EXISTS group_members (
            group_name TEXT NOT NULL,
            username TEXT NOT NULL,
            PRIMARY KEY (group_name, username)
        );
        CREATE TABLE IF NOT EXISTS blobs (
            id TEXT PRIMARY KEY,
            owner TEXT NOT NULL,
            size INTEGER NOT NULL,
            chunks INTEGER NOT NULL,
            recipients TEXT NOT NULL,
            complete INTEGER NOT NULL DEFAULT 0,
            created REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS blob_chunks (
            blob_id TEXT NOT NULL,
            idx INTEGER NOT NULL,
            data BLOB NOT NULL,
            PRIMARY KEY (blob_id, idx)
        );
        CREATE TABLE IF NOT EXISTS blob_downloads (
            blob_id TEXT NOT NULL,
            username TEXT NOT NULL,
            PRIMARY KEY (blob_id, username)
        );
        CREATE TABLE IF NOT EXISTS group_states (
            group_name TEXT NOT NULL,
            epoch INTEGER NOT NULL,
            signer TEXT NOT NULL,
            state_json TEXT NOT NULL,
            PRIMARY KEY (group_name, epoch)
        );
        CREATE TABLE IF NOT EXISTS profiles (
            username TEXT PRIMARY KEY,
            display_name TEXT NOT NULL,
            bio TEXT NOT NULL,
            avatar TEXT NOT NULL,
            updated REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS profile_photos (
            username TEXT PRIMARY KEY,
            version TEXT NOT NULL,
            photo TEXT NOT NULL
        );
        CREATE TRIGGER IF NOT EXISTS remove_profile_photo AFTER DELETE ON profiles
        BEGIN
            DELETE FROM profile_photos WHERE username=OLD.username;
        END;
        CREATE TRIGGER IF NOT EXISTS replace_profile_photo AFTER UPDATE OF avatar ON profiles
        WHEN OLD.avatar <> NEW.avatar
        BEGIN
            DELETE FROM profile_photos WHERE username=OLD.username;
        END;
        CREATE TABLE IF NOT EXISTS privacy (
            username TEXT PRIMARY KEY,
            require_approval INTEGER NOT NULL,
            moments_visibility TEXT NOT NULL,
            show_online INTEGER NOT NULL,
            searchable INTEGER NOT NULL,
            updated REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS friendships (
            user_lo TEXT NOT NULL,
            user_hi TEXT NOT NULL,
            status TEXT NOT NULL,
            requested_by TEXT NOT NULL,
            greeting TEXT NOT NULL,
            updated REAL NOT NULL,
            PRIMARY KEY (user_lo, user_hi)
        );
        CREATE TABLE IF NOT EXISTS moments (
            id TEXT PRIMARY KEY,
            author TEXT NOT NULL,
            body TEXT NOT NULL,
            image TEXT NOT NULL,
            visibility TEXT NOT NULL,
            created REAL NOT NULL,
            deleted INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS moment_likes (
            moment_id TEXT NOT NULL,
            username TEXT NOT NULL,
            created REAL NOT NULL,
            PRIMARY KEY (moment_id, username)
        );
        CREATE TABLE IF NOT EXISTS moment_comments (
            id TEXT PRIMARY KEY,
            moment_id TEXT NOT NULL,
            author TEXT NOT NULL,
            body TEXT NOT NULL,
            created REAL NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_moments_latest ON moments(created DESC)
            WHERE deleted=0;
        CREATE INDEX IF NOT EXISTS idx_moment_comments_order ON moment_comments(moment_id, created);
        CREATE TABLE IF NOT EXISTS group_invites (
            group_name TEXT NOT NULL,
            username TEXT NOT NULL,
            inviter TEXT NOT NULL,
            kind TEXT NOT NULL,
            status TEXT NOT NULL,
            updated REAL NOT NULL,
            invite_id TEXT NOT NULL,
            owner_approved INTEGER NOT NULL DEFAULT 0,
            invitee_accepted INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (group_name, username)
        );
        """
    )
    user_cols = {
        row[1] for row in conn.execute("PRAGMA table_info(users)")
    }
    if "pq_pub" not in user_cols:
        conn.execute("ALTER TABLE users ADD COLUMN pq_pub BLOB")
    if "pq_sig" not in user_cols:
        conn.execute("ALTER TABLE users ADD COLUMN pq_sig BLOB")
    conn.commit()
    _migrate_group_invites(conn)


def _migrate_group_invites(conn: sqlite3.Connection) -> None:
    """Preserve existing groups. Never count a member's old approval as the owner's."""
    columns = {row[1] for row in conn.execute("PRAGMA table_info(group_invites)")}
    if "invite_id" in columns:
        return
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("ALTER TABLE group_invites ADD COLUMN invite_id TEXT NOT NULL DEFAULT ''")
        conn.execute("ALTER TABLE group_invites ADD COLUMN owner_approved INTEGER NOT NULL DEFAULT 0")
        conn.execute("ALTER TABLE group_invites ADD COLUMN invitee_accepted INTEGER NOT NULL DEFAULT 0")
        # In the old format a self-request recorded its approver in inviter.
        conn.execute("""
            UPDATE group_invites
               SET invite_id=lower(hex(randomblob(16))),
                   owner_approved=EXISTS (
                       SELECT 1 FROM group_states AS g
                        WHERE g.group_name=group_invites.group_name AND g.epoch=1
                          AND g.signer=group_invites.inviter
                          AND (kind='invite' OR status='accepted')
                   ),
                   invitee_accepted=(kind='request' OR status='accepted')
             WHERE status IN ('pending','accepted')
        """)
        conn.execute("""
            UPDATE group_invites
               SET status=CASE WHEN owner_approved=1 AND invitee_accepted=1
                               THEN 'accepted' ELSE 'pending' END,
                   inviter=CASE WHEN kind='request' THEN '' ELSE inviter END
             WHERE status IN ('pending','accepted')
        """)
