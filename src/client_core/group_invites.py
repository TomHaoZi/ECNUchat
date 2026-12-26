"""Bind the owner's local signing permission to a single invitation round."""

from __future__ import annotations

import json
from typing import Any

from src.client_core.store import ClientStore
from src.shared.wire import ProtocolError

Invite = dict[str, Any]
InviteKey = tuple[str, str, str]


def invite_key(item: Invite) -> InviteKey:
    return item["group"], item["username"], item["invite_id"]


def find_invite(items: list[Invite], group: str, target: str, invite_id: str | None) -> Invite | None:
    """Desktop actions supply the displayed round. The terminal can use the current one."""
    for item in items:
        if item.get("group") == group and item.get("username") == target:
            if not item.get("invite_id"):
                raise ProtocolError("请先升级群聊服务器，再处理邀请")
            if invite_id is not None and item["invite_id"] != invite_id:
                raise ProtocolError("原邀请已失效，请查看最新邀请")
            return item
    return None


class GroupApprovals:
    """A relay notification alone never authorizes the owner to sign a new roster."""

    def __init__(self, store: ClientStore, username: str) -> None:
        self.store = store
        self.username = username
        try:
            previous = json.loads(store.load_ui_value("group_sign_queue", "[]"))
        except (TypeError, ValueError):
            previous = []
        # Old two-field entries do not identify a particular invitation. Ask again if needed.
        self.authorized: set[InviteKey] = set()
        if isinstance(previous, list):
            for key in previous:
                if isinstance(key, list) and len(key) == 3 and all(isinstance(x, str) and x for x in key):
                    self.authorized.add((key[0], key[1], key[2]))
        self.ready: set[InviteKey] = set()

    def _save(self) -> None:
        self.store.save_ui_value("group_sign_queue", json.dumps(sorted(self.authorized), ensure_ascii=False))

    def reconcile(self, state: Invite, *, sent: tuple[str, list[str]] | None = None,
                  approved: InviteKey | None = None) -> list[Invite]:
        """Retain only current approvals. Return jobs that require explicit local confirmation."""
        authorized = set()
        self.ready.clear()
        confirm = []
        for section in ("outgoing", "ready"):
            for item in state.get(section) or ():
                if (item.get("owner") != self.username or item.get("owner_approved") is not True
                        or not item.get("invite_id")):
                    continue
                key = invite_key(item)
                group, target, _ = key
                sent_here = (sent and group == sent[0] and target in sent[1]
                             and item.get("inviter") == self.username)
                if sent_here or key == approved or key in self.authorized:
                    authorized.add(key)
                if (section == "ready" and item.get("status") == "accepted"
                        and item.get("invitee_accepted") is True):
                    if key in authorized:
                        self.ready.add(key)
                    else:
                        confirm.append({**item, "confirm": True})
        if self.authorized != authorized:
            self.authorized = authorized
            self._save()
        return confirm

    def finish(self, key: InviteKey) -> None:
        self.ready.discard(key)
        if key in self.authorized:
            self.authorized.remove(key)
            self._save()
