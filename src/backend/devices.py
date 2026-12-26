"""Relay-only account binding and one-time device approvals."""

from __future__ import annotations

import base64
import hashlib
import re
import secrets
import sqlite3
import time

from src.shared.wire import ProtocolError, validate_username


def prepare_devices(db: sqlite3.Connection) -> None:
    db.executescript("""
        CREATE TABLE IF NOT EXISTS device_accounts (
            username TEXT PRIMARY KEY, device TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS accounts_by_device ON device_accounts(device);
        CREATE TABLE IF NOT EXISTS extra_codes (
            digest BLOB PRIMARY KEY, device TEXT NOT NULL, username TEXT NOT NULL,
            expires INTEGER NOT NULL, UNIQUE(device, username)
        );
    """)


def _digest(code: str) -> bytes:
    return hashlib.sha256(code.encode("ascii")).digest()


def issue_extra_code(db: sqlite3.Connection, device: str, username: str, *,
                     ttl: int = 900, now: int | None = None) -> str:
    validate_username(username)
    if not re.fullmatch("[0-9a-f]{64}", device) or not 1 <= ttl <= 3600:
        raise ValueError("请提供目标设备的完整标识和 1 至 3600 秒有效期")
    now = int(time.time()) if now is None else now
    code = base64.b32encode(secrets.token_bytes(15)).decode("ascii")
    with db:
        db.execute("DELETE FROM extra_codes WHERE expires<=?", (now,))
        if not db.execute("SELECT 1 FROM device_accounts WHERE device=?", (device,)).fetchone():
            raise ValueError("该设备还没有首个账号")
        if db.execute("SELECT 1 FROM device_accounts WHERE username=?", (username,)).fetchone():
            raise ValueError("用户名已存在")
        db.execute("INSERT OR REPLACE INTO extra_codes VALUES (?,?,?,?)",
                   (_digest(code), device, username, now + ttl))
    return code


def bind_device(db: sqlite3.Connection, device: str, username: str, code: str, *,
                now: int | None = None) -> None:
    """Runs inside the same write transaction as users, profiles and prekeys."""
    if not db.in_transaction:
        db.execute("BEGIN IMMEDIATE")
    now = int(time.time()) if now is None else now
    # Take the write lock before counting bindings. Parallel registrations must
    # never both see an unused device. A failure rolls the insert back as well.
    db.execute("INSERT INTO device_accounts VALUES (?,?)", (username, device))
    if db.execute("SELECT 1 FROM device_accounts WHERE device=? AND username<>?",
                  (device, username)).fetchone():
        if (not isinstance(code, str) or not re.fullmatch("[A-Z2-7]{24}", code)
                or db.execute("DELETE FROM extra_codes WHERE digest=? AND device=? AND username=? AND expires>?",
                              (_digest(code), device, username, now)).rowcount != 1):
            raise ProtocolError("本机已有账号，新增账号需要有效的单次授权码")
    elif code:
        raise ProtocolError("该授权码仅用于已有账号的指定设备")
