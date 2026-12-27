"""Keep the signed group history and the displayed membership in sync."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

from src.client_core.store import ClientStore
from src.groups import GroupState, GroupStateError, verify_group_state_sig, verify_group_title, verify_state_transition
from src.shared.wire import ProtocolError, decode_group_state


@dataclass
class GroupHistory:
    store: ClientStore
    members: dict[str, list[str]]
    chains: dict[str, list[GroupState]]
    username: str = ""
    titles: dict[str, dict] = field(default_factory=dict)

    def title_version(self, name: str) -> int:
        return self.titles.get(name, {}).get("version", 0)

    def apply_title(self, name: str, record: dict, owner_public: bytes) -> None:
        if name not in self.members or not self.chains.get(name):
            raise GroupStateError("不能修改非成员群聊")
        verify_group_title(owner_public, self.chains[name][0], record)
        current = self.title_version(name)
        if record["version"] == current and record != self.titles.get(name):
            raise GroupStateError("群名版本冲突")
        if record["version"] > current:
            self.store.save_group_title(name, record)
            self.titles[name] = record

    def _publish(self, state: GroupState) -> None:
        if state.members and (not self.username or self.username in state.members):
            self.members[state.name] = list(state.members)
        else:
            self.members.pop(state.name, None)

    def restore(self) -> None:
        self.titles.update(self.store.load_group_titles())
        self.members.update(self.store.load_groups())
        for name in list(self.members):
            chain = self.store.load_group_chain(name)
            if chain:
                self.chains[name] = chain
                self._publish(chain[-1])

    def latest(self, name: str) -> GroupState:
        chain = self.chains.get(name)
        if not chain:
            raise ProtocolError(f"群 {name} 没有已验证的成员状态，先 /group {name} 同步")
        return chain[-1]

    def includes(self, name: str, digest: str, sender: str) -> bool:
        for state in reversed(self.chains.get(name, [])):
            # A rejoin cannot restore permission to use an old membership epoch.
            if sender not in state.members or (self.username and self.username not in state.members):
                return False
            if state.state_hash().hex() == digest:
                return True
        return False

    async def receive(self, name: str, records: list[dict[str, Any]],
                      fetch_user: Callable[[str], Awaitable[tuple[bytes, bytes, bytes | None]]],
                      *, full: bool = False) -> bool:
        """Verify an entire response before publishing any part of it."""
        current = self.chains.get(name)
        previous = current[-1] if current and not full else None
        owner = current[0].signer if previous else None
        verified = []
        for raw in records:
            if not isinstance(raw, dict):
                raise ProtocolError("群状态格式无效")
            state = decode_group_state(raw)
            if state.name != name:
                raise GroupStateError("群状态群名不一致")
            if not full and previous and state.epoch <= previous.epoch:
                continue
            verify_state_transition(previous, state, owner=owner)
            if previous is None:
                owner = state.signer
            signing_key, _, _ = await fetch_user(state.signer)
            verify_group_state_sig(state, signing_key)
            verified.append(state)
            previous = state
        if not verified:
            return False
        self.commit(verified)
        return True

    def commit(self, verified: list[GroupState]) -> None:
        """Local signing, push and sync all publish through this synchronous step."""
        name = verified[-1].name
        current = self.chains.get(name, [])
        # A response and its push can race while a signing key is being fetched.
        known = {item.epoch: item for item in current}
        additions = []
        previous = current[-1] if current else None
        owner = current[0].signer if current else None
        for state in verified:
            if state.epoch in known:
                if known[state.epoch].state_hash() != state.state_hash():
                    raise GroupStateError("群状态与本地记录不一致")
                continue
            verify_state_transition(previous, state, owner=owner)
            if previous is None:
                owner = state.signer
            additions.append(state)
            previous = state
        if additions:
            self.store.save_group_updates(additions)
            self.chains[name] = current + additions
            self._publish(additions[-1])
