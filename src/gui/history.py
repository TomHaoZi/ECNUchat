"""Map local history and live notifications to the same chat rows, without Qt."""

from __future__ import annotations

from collections import deque
import time
from typing import Any

from src.gui.logic import ChatItem, classify_row, day_label, decode_reply, finalize_groups, hidden_key, security_hint


def message_item(sender: str, raw: str, ts: float, *, mine: bool, state: str, kind: str, key: str,
                 local_id: str = "", attachment: dict | None = None, animate: bool = False) -> ChatItem:
    shown = str(attachment.get("caption") or "") if attachment else raw
    mapped = classify_row(sender, shown, kind)
    author, quote, body = decode_reply(shown) if mapped == "message" else ("", "", shown)
    return ChatItem(
        sender=sender, mine=mine and mapped == "message", ts=ts, kind=mapped, body=body, raw=raw,
        state=state, local_id=local_id, reply_author=author, reply_text=quote,
        hint=security_hint(shown) or "", key=local_id or key, anim=0.0 if animate else 1.0,
        attachment=attachment, progress=0.0 if attachment and state == "sending" else -1.0,
    )


def history_items(conv: str, username: str, rows: list[dict[str, Any]],
                  pending: list[dict[str, Any]], hidden: set[str]) -> list[ChatItem]:
    items: list[ChatItem] = []
    days: set[str] = set()
    by_id: dict[str, ChatItem] = {}
    by_body: dict[str, deque[ChatItem]] = {}

    def add(row: dict[str, Any], sender: str) -> None:
        raw = str(row.get("body", ""))
        ts = float(row.get("ts") or time.time())
        if hidden and hidden_key(conv, sender, ts, raw) in hidden:
            return
        day = day_label(ts)
        if day not in days:
            days.add(day)
            items.append(ChatItem(kind="date", body=day, ts=ts, key=f"date:{day}:{len(items)}"))
        item = message_item(
            sender, raw, ts, mine=sender == username, state=str(row.get("state") or "accepted"),
            kind=str(row.get("kind") or ""), key=f"{ts:.3f}:{sender}:{len(items)}:{raw[:12]}",
            local_id=str(row.get("local_id") or ""),
            attachment=row.get("attachment") if isinstance(row.get("attachment"), dict) else None,
        )
        items.append(item)
        if item.local_id:
            by_id[item.local_id] = item
        elif pending and item.mine:
            by_body.setdefault(raw, deque()).append(item)

    for row in rows:
        add(row, str(row.get("sender", "")))
    for row in pending:
        if row.get("conv") != conv:
            continue
        local_id = str(row["local_id"])
        matched = by_id.get(local_id)
        if matched is None:
            # Older history rows have no local ID. Consume equal texts in order, at most once.
            matches = by_body.get(str(row.get("body") or ""))
            if not matches:
                add(row, username)
                continue
            matched = matches.popleft()
            by_id[local_id] = matched
        matched.local_id = matched.key = local_id
        matched.state = str(row.get("state") or matched.state)
        if matched.attachment is None and isinstance(row.get("attachment"), dict):
            matched.attachment = row["attachment"]
            matched.body = str(matched.attachment.get("caption") or matched.body)
        if matched.attachment and matched.state == "sending":
            matched.progress = max(0.0, matched.progress)

    finalize_groups(items, is_group=conv.startswith("group:"))
    return items
