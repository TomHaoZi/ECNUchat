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
    exit_action: str = ""


def exit_action(snapshot: dict, conv: str) -> str:
    if conv.startswith("group:"):
        owner = snapshot.get("group_owners", {}).get(conv[6:])
        if owner:
            return "dissolve_group" if owner == snapshot.get("username") else "leave_group"
    return ""


def split_request(conv: str) -> tuple[str, str]:
    user, _, group = conv.removeprefix("request:").partition(":")
    return (user, group) if group else ("", user)


def conversation_title(snapshot: dict, conv: str) -> str:
    if conv.startswith("dm:"):
        peer, thread = split_dm_conv(conv)
        info = (snapshot.get("threads") or {}).get(conv) or {}
        return str(info.get("title") or peer) if thread else peer
    if conv.startswith(("request:", "invite:", "joining:", "find:", "wait:", "group:")):
        group = split_request(conv)[1] if conv.startswith("request:") else conv.partition(":")[2]
        if conv.startswith(("invite:", "request:", "joining:")):
            item = group_action_item(snapshot, conv)
            if item and item.get("display_name") and group not in snapshot.get("groups", {}):
                return item["display_name"]
        return snapshot.get("group_titles", {}).get(group, group)
    return conv


def invite_note(item: dict) -> str:
    text = f"{item.get('inviter') or '好友'} 邀请你加入"
    if item.get("owner_approved") is False:
        return text + "，还需群主同意"
    return text


def request_note(item: dict) -> str:
    target = item["username"]
    if item.get("confirm"):
        return f"{target} 已同意，请确认更新群名单"
    if item.get("kind") == "request":
        return f"{target} 申请加入"
    progress = "对方已同意" if item.get("invitee_accepted") else "等待对方同意"
    return f"{item['inviter']} 邀请 {target} 加入，{progress}"


def waiting_note(item: dict) -> str:
    if item.get("owner_approved"):
        return "双方已同意，等待群主上线同步名单"
    return "已申请，等待群主审批" if item.get("kind") == "request" else "已同意邀请，等待群主审批"


def group_action_item(snapshot: dict, conv: str) -> dict | None:
    """Resolve a pending row without treating it as a conversation with membership."""
    prefix, _, group = conv.partition(":")
    if prefix == "request":
        user, group = split_request(conv)
        rows = snapshot.get("group_requests") or []
        return next((i for i in rows if i["group"] == group and i["username"] == user), None)
    key = "group_incoming" if prefix == "invite" else "group_joining"
    return next((i for i in snapshot.get(key) or [] if i["group"] == group), None)


def resolve_group_action(snapshot: dict, conv: str) -> str:
    """Keep waiting, show the admitted conversation or close a finished invitation."""
    if not conv.startswith(("invite:", "joining:", "request:")) or group_action_item(snapshot, conv):
        return conv
    group = split_request(conv)[1] if conv.startswith("request:") else conv.partition(":")[2]
    if group in snapshot.get("groups", {}):
        return f"group:{group}"
    return f"joining:{group}" if group_action_item(snapshot, f"joining:{group}") else ""


def _row(snapshot: dict, conv: str, text: str, ts: float = 0.0, **flags) -> ConvItem:
    return ConvItem(
        key=conv, title=conversation_title(snapshot, conv), preview=text, ts=ts, clock=list_clock(ts),
        exit_action=exit_action(snapshot, conv),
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
    keys.difference_update(set(snapshot.get("deleted_conversations", ())) - recent.keys())
    notes = {f"invite:{item['group']}": invite_note(item) for item in snapshot.get("group_incoming") or []
             if item.get("group") and item["group"] not in groups}
    for item in snapshot.get("group_joining") or []:
        name = item.get("group")
        if name and name not in groups:
            notes[f"joining:{name}"] = waiting_note(item)
    for item in snapshot.get("group_requests") or []:
        name, user = item.get("group"), item.get("username")
        if name and user:
            notes[f"request:{user}:{name}"] = request_note(item)
    keys.update(notes)
    if current and current.startswith(("group:", "dm:")):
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
        archive = snapshot.get("archived_groups", {}).get(conv[6:]) if conv.startswith("group:") else None
        if archive:
            preview = f"{archive} · 仅本机记录"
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
        if needle in name.casefold() or needle in conversation_title(snapshot, f"group:{name}").casefold():
            add(f"group:{name}", "群聊")
    for item in snapshot.get("group_incoming") or []:
        name, inviter = str(item.get("group") or ""), str(item.get("inviter") or "好友")
        if name and (needle in name.casefold() or needle in inviter.casefold()):
            add(f"invite:{name}", invite_note(item))
    for item in snapshot.get("group_requests") or []:
        name, user = item["group"], item["username"]
        if needle in name.casefold() or needle in user.casefold():
            add(f"request:{user}:{name}", request_note(item))
    for item in snapshot.get("group_joining") or []:
        name = item["group"]
        if needle in name.casefold():
            add(f"joining:{name}", waiting_note(item))
    for person in people:
        name = str(person.get("name") or "")
        if name and needle in name.casefold():
            add(f"dm:{name}", "联系人")
    for item in group_hits:
        name = str(item.get("name") or "")
        title = str(item.get("display_name") or name)
        if not name or not any(needle in s.casefold() for s in (name, title)) or f"joining:{name}" in found:
            continue
        relation = item.get("relation")
        if relation == "member":
            add(f"group:{name}", "群聊")
        elif relation == "invited":
            add(f"invite:{name}", invite_note(item))
        elif relation == "requested":
            add(f"wait:{name}", waiting_note(item))
        elif relation == "joining":
            add(f"joining:{name}", waiting_note(item))
        else:
            add(f"find:{name}", f"{item.get('via') or '好友'} 的群 · {item.get('size') or 0} 人 · 申请加入")
        if relation != "member":
            for prefix in ("invite", "wait", "joining", "find"):
                hit = found.get(f"{prefix}:{name}")
                if hit:
                    hit.title = title
    return list(found.values())
