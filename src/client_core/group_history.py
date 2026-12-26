"""Keep the signed group history and the displayed membership in sync."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from src.client_core.store import ClientStore
from src.groups import GroupState, GroupStateError, verify_group_state_sig, verify_state_transition
from src.shared.wire import ProtocolError, decode_group_state


@dataclass
class GroupHistory:
    store: ClientStore
    members: dict[str, list[str]]
    chains: dict[str, list[GroupState]]

    def restore(self) -> None:
        self.members.update(self.store.load_groups())
        for name in self.members:
            chain = self.store.load_group_chain(name)
            if chain:
                self.chains[name] = chain
                self.members[name] = list(chain[-1].members)

    def latest(self, name: str) -> GroupState:
        chain = self.chains.get(name)
        if not chain:
            raise ProtocolError(f"群 {name} 没有已验证的成员状态，先 /group {name} 同步")
        return chain[-1]

    def includes(self, name: str, digest: str, sender: str) -> bool:
        for state in reversed(self.chains.get(name, [])):
            if state.state_hash().hex() == digest:
                return sender in state.members
        return False

    async def receive(self, name: str, records: list[dict[str, Any]],
                      fetch_user: Callable[[str], Awaitable[tuple[bytes, bytes, bytes | None]]],
                      *, full: bool = False) -> bool:
        """Verify an entire response before publishing any part of it."""
        current = self.chains.get(name)
        previous = current[-1] if current and not full else None
        verified = []
        for raw in records:
            if not isinstance(raw, dict):
                raise ProtocolError("群状态格式无效")
            state = decode_group_state(raw)
            if state.name != name:
                raise GroupStateError("群状态群名不一致")
            if not full and previous and state.epoch <= previous.epoch:
                continue
            verify_state_transition(previous, state)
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
        for state in verified:
            if state.epoch in known:
                if known[state.epoch].state_hash() != state.state_hash():
                    raise GroupStateError("群状态与本地记录不一致")
                continue
            verify_state_transition(previous, state)
            additions.append(state)
            previous = state
        if additions:
            self.store.save_group_updates(additions)
            self.chains[name] = current + additions
            self.members[name] = list(additions[-1].members)
