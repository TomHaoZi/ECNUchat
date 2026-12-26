"""Qt-free projection of conversation and search rows from the latest account snapshot."""

from __future__ import annotations

from dataclasses import dataclass

from src.client_core.conversations import split_dm_conv
from src.gui.logic import list_clock


@dataclass
class ConvItem:
    key: str
    title: str
    preview: str
    ts: float = 0.0
    online: bool = False
    unread: int = 0
    pinned: bool = False
    muted: bool = False
    kind: str = "dm"
    clock: str = ""
    avatar: str = ""


def split_request(conv: str) -> tuple[str, str]:
    user, _, group = conv.removeprefix("request:").partition(":")
    return (user, group) if group else ("", user)


def conversation_title(snapshot: dict, conv: str) -> str:
    if conv.startswith("dm:"):
        peer, thread = split_dm_conv(conv)
        info = (snapshot.get("threads") or {}).get(conv) or {}
        return str(info.get("title") or peer) if thread else peer
    if conv.startswith("request:"):
        return split_request(conv)[1]
    if conv.startswith(("invite:", "joining:", "find:", "wait:", "group:")):
        return conv.partition(":")[2]
    return conv


def invitations(snapshot: dict) -> dict[str, str]:
    return {
        str(item["group"]): f"{item.get('inviter') or '好友'} 邀请你加入"
        for item in snapshot.get("group_incoming") or [] if item.get("group")
    }


def _row(snapshot: dict, conv: str, text: str, ts: float = 0.0, **flags) -> ConvItem:
    return ConvItem(
        key=conv, title=conversation_title(snapshot, conv), preview=text, ts=ts, clock=list_clock(ts),
        kind="dm" if conv.startswith("dm:") else "group", **flags,
    )


def conversation_items(snapshot: dict, current: str | None, unread: dict[str, int],
                       pins: set[str], mutes: set[str]) -> list[ConvItem]:
    groups = snapshot.get("groups") or {}
    threads = snapshot.get("threads") or {}
    recent = {row["conv"]: row for row in snapshot.get("recent") or []}
    peers = {info.get("peer") for info in threads.values() if isinstance(info, dict)}
    keys = set(recent) | set(threads)
    keys.update(f"group:{name}" for name in groups)
    keys.update(f"dm:{peer}" for peer in snapshot.get("sessions", {}) if peer not in peers)
    notes = {f"invite:{name}": note for name, note in invitations(snapshot).items() if name not in groups}
    for item in snapshot.get("group_joining") or []:
        name = item.get("group")
        if name and name not in groups:
            notes[f"joining:{name}"] = "正在加入"
    for item in snapshot.get("group_requests") or []:
        name, user = item.get("group"), item.get("username")
        if name and user:
            notes[f"request:{user}:{name}"] = f"{user} 申请加入"
    keys.update(notes)
    if current and not current.startswith(("find:", "wait:")):
        keys.add(current)

    def sort_key(key: str) -> tuple:
        when = float(recent.get(key, {}).get("ts") or 0)
        return key not in pins, not key.startswith(("invite:", "request:")), -when, key

    privacy = snapshot.get("conversation_privacy") or {}
    online = set(snapshot.get("online") or [])
    rows = []
    for conv in sorted(keys, key=sort_key):
        row = recent.get(conv, {})
        dm = conv.startswith("dm:")
        preview = str(row.get("body") or notes.get(conv) or ("" if dm else "还没有消息"))
        rows.append(_row(
            snapshot, conv, "私密会话" if privacy.get(conv) == "high" else preview,
            float(row.get("ts") or 0), online=dm and split_dm_conv(conv)[0] in online,
            unread=unread.get(conv, 0), pinned=conv in pins, muted=conv in mutes,
        ))
    return rows


def search_items(snapshot: dict, query: str, people: list[dict], history: list[dict],
                 group_hits: list[dict]) -> list[ConvItem]:
    """Prioritize local history, then local contacts, then directory hits."""
    needle = query.casefold()
    privacy = snapshot.get("conversation_privacy") or {}
    found: dict[str, ConvItem] = {}

    def add(key: str, text: str, ts: float = 0.0) -> None:
        if key and key not in found:
            found[key] = _row(snapshot, key, text, ts)

    for row in history:
        key = str(row.get("conv") or "")
        if privacy.get(key) != "high":
            add(key, str(row.get("body") or ""), float(row.get("ts") or 0))
    for name in snapshot.get("groups") or {}:
        if needle in name.casefold():
            add(f"group:{name}", "群聊")
    for item in snapshot.get("group_incoming") or []:
        name, inviter = str(item.get("group") or ""), str(item.get("inviter") or "好友")
        if name and (needle in name.casefold() or needle in inviter.casefold()):
            add(f"invite:{name}", f"{inviter} 邀请你加入")
    for person in people:
        name = str(person.get("name") or "")
        if name and needle in name.casefold():
            add(f"dm:{name}", "联系人")
    for item in group_hits:
        name = str(item.get("name") or "")
        if not name or needle not in name.casefold():
            continue
        relation = item.get("relation")
        if relation == "member":
            add(f"group:{name}", "群聊")
        elif relation == "invited":
            add(f"invite:{name}", f"{item.get('inviter') or '好友'} 邀请你加入")
        elif relation == "requested":
            add(f"wait:{name}", "已申请，等待对方同意")
        elif relation == "joining":
            add(f"joining:{name}", "正在加入")
        else:
            add(f"find:{name}", f"{item.get('via') or '好友'} 的群 · {item.get('size') or 0} 人 · 申请加入")
    return list(found.values())
