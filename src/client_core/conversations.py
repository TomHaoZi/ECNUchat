"""Conversation IDs, thread validation and incoming notifications."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


def split_dm_conv(conv: str) -> tuple[str, str | None]:
    """拆分 `dm:名字#线程`。旧格式 `dm:名字` 的线程为 None。"""
    body = conv[3:] if conv.startswith("dm:") else conv
    if "#" in body:
        peer, tid = body.split("#", 1)
        return peer, tid or None
    return body, None


def _thread_token(value: object) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or not value or len(value) > 32:
        raise ValueError
    for ch in value:
        if not (ch.isalnum() or ch in "_-"):
            raise ValueError
    return value


@dataclass
class Incoming:
    sender: str
    text: str
    group: str | None
    kind: str
    error: str | None = None
    attachment: dict[str, Any] | None = None
    local_id: str | None = None
    conv: str | None = None


def send_target(conv: str) -> dict[str, str]:
    """Map a selected conversation to the common text/file/voice target arguments."""
    if conv.startswith("dm:"):
        peer, _ = split_dm_conv(conv)
        if peer:
            return {"peer": peer, "conv": conv}
    elif conv.startswith("group:") and conv[6:]:
        return {"group": conv[6:]}
    raise ValueError("会话 ID 无效")


def latest_thread(threads: dict[str, dict], peer: str) -> str | None:
    """Use the last inserted thread for ties, matching the original desktop ordering."""
    latest = None
    newest = float("-inf")
    for key, info in threads.items():
        if isinstance(info, dict) and info.get("peer") == peer:
            created = float(info.get("created") or 0)
            if created >= newest:
                latest, newest = key, created
    return latest
