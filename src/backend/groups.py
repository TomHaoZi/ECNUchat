"""Group membership, signed state updates and invitation approvals."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import Any

from src.groups import (
    GroupState,
    GroupStateError,
    verify_group_state_sig,
    verify_state_transition,
)
from src.shared.wire import (
    MAX_GROUP_MEMBERS,
    ProtocolError,
    decode_group_state,
    dumps,
    encode_group_state,
    validate_group_name,
    validate_username,
)
from src.backend.store import ServerStore


log = logging.getLogger("e2ee-server")


def _requested_state(msg: dict[str, Any]) -> GroupState:
    try:
        state = decode_group_state(msg.get("state") or {})
    except (ProtocolError, KeyError) as exc:
        raise ProtocolError(f"群状态无效：{exc}") from exc
    validate_group_name(state.name)
    return state


class GroupService:
    def __init__(self, store: ServerStore, forward: Callable[[str, str], Awaitable[None]]) -> None:
        self.store = store
        self._forward = forward

    async def on_group_create(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        state = _requested_state(msg)
        name = state.name
        if self.store.group_exists(name):
            raise ProtocolError("群名已存在")
        if state.signer != username or tuple(state.members) != (username,):
            raise ProtocolError("创世状态只能有创建者本人，其他人要等对方同意")
        invites = self._clean_invites(username, msg.get("invites"))
        if not invites:
            raise ProtocolError("至少邀请一名好友")
        if 1 + len(invites) > MAX_GROUP_MEMBERS:
            raise ProtocolError("群最多 8 人")
        try:
            verify_state_transition(None, state)
            verify_group_state_sig(state, self.store.get_user(state.signer)[0])
        except GroupStateError as exc:
            raise ProtocolError(f"群状态签名无效：{exc}") from exc
        # 创世名单只有创建者。邀请先记在服务器上，对方同意之后才由创建者补签拉人状态。
        self.store.create_invited_group(state, invites)
        await self._publish_state(state)
        for member in invites:
            await self._push_group_invite(name, member)
        log.info("group_create name=%s invites=%s epoch=%s", name, len(invites), state.epoch)

    async def on_group_add(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        state = _requested_state(msg)
        name = state.name
        if not self.store.group_exists(name):
            raise ProtocolError("群不存在")
        last = self.store.latest_group_state(name)
        if last is None:
            raise ProtocolError("群状态链缺失，无法拉人")
        newbies = [m for m in state.members if m not in last.members]
        if len(newbies) != 1:
            raise ProtocolError("每次拉人必须恰好新增一名成员")
        newbie = newbies[0]
        validate_username(newbie)
        if state.signer != username:
            raise ProtocolError("签署者必须是你自己")
        if not self.store.user_exists(newbie):
            raise ProtocolError("新成员未注册")
        if not self.store.are_friends(username, newbie):
            raise ProtocolError("只能把好友拉进群")
        invite = self.store.get_group_invite(name, newbie)
        if invite is None or invite["status"] != "accepted":
            raise ProtocolError("对方还没同意入群")
        if len(state.members) > MAX_GROUP_MEMBERS:
            raise ProtocolError("群最多 8 人")
        try:
            verify_state_transition(last, state)
            verify_group_state_sig(state, self.store.get_user(state.signer)[0])
        except GroupStateError as exc:
            raise ProtocolError(f"群状态签名无效：{exc}") from exc
        self.store.admit_group_member(state, newbie)
        await self._publish_state(state)
        log.info("group_add name=%s member=%s epoch=%s", name, newbie, state.epoch)

    def _clean_invites(self, username: str, raw: Any) -> list[str]:
        if raw is None:
            return []
        if not isinstance(raw, list):
            raise ProtocolError("邀请名单无效")
        cleaned: list[str] = []
        for item in raw:
            if not isinstance(item, str):
                raise ProtocolError("邀请名单无效")
            validate_username(item)
            if item == username:
                raise ProtocolError("不能邀请自己")
            if item in cleaned:
                continue
            if not self.store.user_exists(item):
                raise ProtocolError(f"成员 {item} 未注册")
            if not self.store.are_friends(username, item):
                raise ProtocolError(f"{item} 还不是好友，先等对方同意申请")
            cleaned.append(item)
        return cleaned

    async def _publish_state(self, state: GroupState) -> None:
        members = list(state.members)
        await self._fanout_control(members, dumps({
            "type": "group_update", "group": state.name,
            "members": members, "state": encode_group_state(state),
        }))

    def _group_invite_state(self, username: str) -> dict[str, Any]:
        invites = self.store.list_group_invites
        return {
            "type": "group_invites",
            "incoming": invites(username=username, status="pending", kind="invite"),
            "outgoing": invites(inviter=username, status="pending", kind="invite"),
            "requests": invites(member=username, status="pending", kind="request"),
            "ready": invites(inviter=username, status="accepted", unjoined=True),
            "joining": invites(username=username, status="accepted", unjoined=True),
        }

    async def _push_group_invite(self, group: str, username: str) -> None:
        invite = self.store.get_group_invite(group, username)
        if invite is None:
            return
        members = self.store.group_members(group)
        payload = {"type": "group_invite", **invite, "size": len(members)}
        targets = {username}
        if invite.get("inviter"):
            targets.add(str(invite["inviter"]))
        if invite.get("kind") == "request":
            targets.update(members)
        await self._fanout_control(sorted(targets), dumps(payload))

    async def on_group_invite(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        name = str(msg.get("group") or "")
        validate_group_name(name)
        newbie = str(msg.get("username") or "")
        validate_username(newbie)
        if not self.store.group_exists(name):
            raise ProtocolError("群不存在")
        members = self.store.group_members(name)
        if username not in members:
            raise ProtocolError("只有群成员能邀请")
        if newbie == username:
            raise ProtocolError("不能邀请自己")
        if newbie in members:
            raise ProtocolError("已在群里")
        if not self.store.user_exists(newbie):
            raise ProtocolError("新成员未注册")
        if not self.store.are_friends(username, newbie):
            raise ProtocolError("只能邀请好友")
        existing = self.store.get_group_invite(name, newbie)
        if existing and existing["status"] == "pending":
            raise ProtocolError("已经邀请过，等待对方同意")
        if existing and existing["status"] == "accepted":
            raise ProtocolError("对方已同意，正在加入")
        if len(members) + self.store.pending_invite_count(name) >= MAX_GROUP_MEMBERS:
            raise ProtocolError("群最多 8 人")
        self.store.upsert_group_invite(name, newbie, username, "invite", "pending")
        await ws.send(dumps(self._group_invite_state(username)))
        await self._push_group_invite(name, newbie)
        log.info("group_invite name=%s by=%s user=%s", name, username, newbie)

    async def on_group_respond(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        name = str(msg.get("group") or "")
        validate_group_name(name)
        invite = self.store.get_group_invite(name, username)
        if invite is None or invite["status"] != "pending" or invite["kind"] != "invite":
            raise ProtocolError("没有待处理的入群邀请")
        if bool(msg.get("accept")):
            self.store.upsert_group_invite(name, username, invite["inviter"], "invite", "accepted")
            await self._fanout_control(
                [invite["inviter"]],
                dumps({"type": "group_join_ready", "group": name, "username": username}),
            )
            log.info("group_accept name=%s user=%s", name, username)
        else:
            self.store.upsert_group_invite(name, username, invite["inviter"], "invite", "rejected")
            log.info("group_reject name=%s user=%s", name, username)
        await self._push_group_invite(name, username)
        await ws.send(dumps(self._group_invite_state(username)))

    async def on_group_join_request(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        name = str(msg.get("group") or "")
        validate_group_name(name)
        if not self.store.group_exists(name):
            raise ProtocolError("群不存在")
        members = self.store.group_members(name)
        if username in members:
            raise ProtocolError("已在群里")
        if not any(self.store.are_friends(username, member) for member in members):
            raise ProtocolError("只能申请好友所在的群")
        existing = self.store.get_group_invite(name, username)
        if existing and existing["status"] == "pending":
            raise ProtocolError("已经申请过，等待对方同意")
        if existing and existing["status"] == "accepted":
            raise ProtocolError("对方已同意，正在加入")
        if len(members) + self.store.pending_invite_count(name) >= MAX_GROUP_MEMBERS:
            raise ProtocolError("群最多 8 人")
        self.store.upsert_group_invite(name, username, "", "request", "pending")
        await ws.send(dumps(self._group_invite_state(username)))
        await self._push_group_invite(name, username)
        log.info("group_join_request name=%s user=%s", name, username)

    async def on_group_approve(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        name = str(msg.get("group") or "")
        newbie = str(msg.get("username") or "")
        validate_group_name(name)
        validate_username(newbie)
        if username not in self.store.group_members(name):
            raise ProtocolError("只有群成员能同意申请")
        invite = self.store.get_group_invite(name, newbie)
        if invite is None or invite["status"] != "pending" or invite["kind"] != "request":
            raise ProtocolError("没有待处理的入群申请")
        if not self.store.are_friends(username, newbie):
            raise ProtocolError("只能同意好友的入群申请")
        if bool(msg.get("accept")):
            self.store.upsert_group_invite(name, newbie, username, "request", "accepted")
            await self._fanout_control(
                [username],
                dumps({"type": "group_join_ready", "group": name, "username": newbie}),
            )
            log.info("group_approve name=%s by=%s user=%s", name, username, newbie)
        else:
            self.store.upsert_group_invite(name, newbie, username, "request", "rejected")
            log.info("group_deny name=%s by=%s user=%s", name, username, newbie)
        await self._push_group_invite(name, newbie)
        await ws.send(dumps(self._group_invite_state(username)))

    async def on_group_invite_sync(self, ws: Any, username: str, _msg: dict[str, Any]) -> None:
        await ws.send(dumps(self._group_invite_state(username)))

    async def on_group_search(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        query = str(msg.get("query") or "").strip()
        if len(query) > 32:
            raise ProtocolError("搜索太长")
        await ws.send(
            dumps({"type": "group_search", "groups": self.store.search_groups(username, query)})
        )

    def _member_group(self, username: str, msg: dict[str, Any]) -> tuple[str, list[str]]:
        name = msg.get("group", "")
        validate_group_name(name)
        if not self.store.group_exists(name):
            raise ProtocolError("群不存在")
        members = self.store.group_members(name)
        if username not in members:
            raise ProtocolError("你不在这个群里")
        return name, members

    async def on_group_info(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        name, members = self._member_group(username, msg)
        state = self.store.latest_group_state(name)
        await ws.send(
            dumps(
                {
                    "type": "group_update",
                    "group": name,
                    "members": members,
                    "state": encode_group_state(state) if state else None,
                }
            )
        )

    async def on_group_sync(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        name, _ = self._member_group(username, msg)
        states = self.store.load_group_states(name)
        await ws.send(
            dumps(
                {
                    "type": "group_states",
                    "group": name,
                    "states": [encode_group_state(s) for s in states],
                }
            )
        )

    async def _fanout_control(self, members: list[str], raw: str) -> None:
        for member in members:
            await self._forward(member, raw)
