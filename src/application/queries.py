"""Read models passed to desktop views. Only the application thread reads the vault."""

from __future__ import annotations

from typing import Any

from src.attachments import preview_text
from src.client_core.engine import ChatEngine
from src.shared.wire import fingerprint_short


UI_DEFAULTS = {
    "theme": "telegram_light", "reduce_motion": "0", "current_conv": "",
    "pins": "", "mutes": "", "hidden": "",
}


def snapshot(engine: ChatEngine) -> dict[str, Any]:
    settings = engine.store.load_ui_values(UI_DEFAULTS)
    privacy = engine.store.load_conversation_privacy()
    recent = [
        {
            "conv": conv,
            "sender": sender,
            "body": "私密会话" if privacy.get(conv) == "high" else body,
            "ts": ts,
        }
        for conv, sender, body, ts in engine.store.recent_previews()
    ]
    sessions = {
        peer: state.dh_ratchet_count for peer, state in engine.sessions.items()
    }
    fingerprints = {
        peer: fingerprint_short(keys[0])
        for peer, keys in engine.peer_keys.items()
    }
    return {
        "username": engine.username,
        "connected": engine.connected,
        "online": sorted(engine.online_users),
        "groups": dict(engine.groups),
        "group_titles": {name: item["title"] for name, item in engine.group_history.titles.items()},
        "group_owners": {name: chain[0].signer for name, chain in engine.group_chain.items()
                         if chain and name in engine.groups},
        "archived_groups": {name: "已退出" if chain[-1].members else "已解散"
                            for name, chain in engine.group_chain.items() if chain and name not in engine.groups},
        "deleted_conversations": engine.store.deleted_conversations(),
        "conversation_privacy": privacy,
        "sessions": sessions,
        "threads": dict(engine.threads),
        "fingerprints": fingerprints,
        "recent": recent,
        "unread": engine.store.load_unread(),
        **settings,
        "reduce_motion": settings["reduce_motion"] == "1",
        "friends": list(engine.friends),
        "incoming": list(engine.incoming_requests),
        "outgoing": list(engine.outgoing_requests),
        "blocked": list(engine.blocked_users),
        "rejected": list(engine.rejected_requests),
        "profile": dict(engine.profile),
        "privacy": dict(engine.privacy),
        **({"moments": list(engine.moments)}
           if engine.feed.visible and engine.feed.ready else {}),
        "group_incoming": list(engine.group_incoming),
        "group_outgoing": list(engine.group_outgoing),
        "group_requests": list(engine.group_requests),
        "group_joining": list(engine.group_joining),
    }


def history(engine: ChatEngine, conv: str) -> dict[str, list[dict]]:
    private = engine.privacy_level(conv) == "high"
    rows = []
    for sender, body, ts in engine.store.get_history(conv, limit=1000):
        row: dict[str, Any] = {"sender": sender, "body": body, "ts": ts}
        view = engine.media.view(conv, body, private=private)
        if view is not None:
            row["attachment"] = view
        rows.append(row)
    pending = [
        {
            "local_id": local_id,
            "conv": conv,
            "body": body,
            "state": state,
            "ts": ts,
            "attachment": engine.media.view(conv, body, private=private),
        }
        for local_id, _, body, state, ts in engine.store.pending_message_statuses(conv)
    ]
    return {"messages": rows, "pending": pending}


def search(engine: ChatEngine, query: str, conv: str | None) -> list[dict[str, Any]]:
    return [
        {"id": row_id, "conv": key, "sender": sender, "body": preview_text(body), "ts": ts}
        for row_id, key, sender, body, ts in engine.store.search_history(query, conv, limit=80, visible_only=True)
    ]
