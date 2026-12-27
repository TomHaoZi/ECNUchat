"""Group membership, signed state updates and invitation approvals."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import Any

from src.groups import (
    GroupState,
    GroupStateError,
    verify_group_state_sig,
    verify_group_title,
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
        if self.store.group_name_taken(name):
            raise ProtocolError("群名已存在或已被解散，请换一个群名")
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
        if username != self.store.group_owner(name):
            raise ProtocolError("只有群主能签署新增成员的群名单")
        invite = self.store.get_group_invite(name, newbie)
        if (not invite or invite["status"] != "accepted"
                or not invite["owner_approved"] or not invite["invitee_accepted"]):
            raise ProtocolError("需要群主和被邀请人都同意才能入群")
        self._check_round(invite, msg)
        if not self._eligible(invite):
            await self._expire_invite(invite)
            raise ProtocolError("好友关系已变化，请重新邀请")
        if len(state.members) > MAX_GROUP_MEMBERS:
            raise ProtocolError("群最多 8 人")
        try:
            verify_state_transition(last, state)
            verify_group_state_sig(state, self.store.get_user(state.signer)[0])
        except GroupStateError as exc:
            raise ProtocolError(f"群状态签名无效：{exc}") from exc
        try:
            self.store.admit_group_member(state, newbie, invite["invite_id"])
        except ValueError as exc:
            raise ProtocolError(str(exc)) from exc
        await self._publish_state(state)
        log.info("group_add name=%s member=%s epoch=%s", name, newbie, state.epoch)

    async def on_group_rename(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        name, members = self._member_group(username, msg)
        if username != self.store.group_owner(name):
            raise ProtocolError("只有群主可以修改群名")
        record = msg.get("record")
        genesis = self.store.load_group_states(name)[0]
        try:
            verify_group_title(self.store.get_user(username)[0], genesis, record)
            self.store.rename_group(name, record)
        except (GroupStateError, ValueError) as exc:
            raise ProtocolError(str(exc)) from exc
        update = {"group": name, "record": record}
        await self._fanout_control([user for user in members if user != username],
                                   dumps({"type": "group_title", **update}))
        await ws.send(dumps({"type": "group_renamed", **update}))
        for invite in self.store.list_group_invites(group=name):
            await self._push_group_invite(name, invite["username"])

    async def on_group_exit(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        name, members = self._member_group(username, msg)
        state = _requested_state(msg)
        previous = self.store.latest_group_state(name)
        owner = self.store.group_owner(name)
        dissolve = msg["type"] == "group_dissolve"
        if previous is None or state.name != name or state.signer != username:
            raise ProtocolError("退群签署者或群名不匹配")
        if dissolve != (username == owner) or dissolve != (not state.members):
            raise ProtocolError("仅群主可解散群聊，普通成员可退出群聊")
        if username in state.members:
            raise ProtocolError("退群名单无效")
        try:
            verify_state_transition(previous, state, owner=owner)
            verify_group_state_sig(state, self.store.get_user(username)[0])
            invites = self.store.list_group_invites(group=name)
            self.store.commit_group_exit(state)
        except (GroupStateError, ValueError) as exc:
            raise ProtocolError(str(exc)) from exc
        # The prior audience includes the signer, who needs the acknowledgement.
        await self._publish_state(state, audience=members)
        affected = {i["username"] for i in invites if dissolve or i["inviter"] == username}
        await self._fanout_control(sorted(affected), dumps({"type": "group_invite", "group": name}))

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

    async def _publish_state(self, state: GroupState, *, audience: list[str] | None = None) -> None:
        members = list(state.members)
        await self._fanout_control(members if audience is None else audience, dumps({
            "type": "group_update", "group": state.name,
            "members": members, "state": encode_group_state(state),
        }))

    def _group_invite_state(self, username: str) -> dict[str, Any]:
        state: dict[str, Any] = {
            "type": "group_invites", "approval_version": 2, "incoming": [], "outgoing": [],
            "requests": [], "ready": [], "joining": [],
        }
        for item in self.store.list_group_invites(related_to=username):
            if item["username"] == username:
                key = "joining" if item["invitee_accepted"] else "incoming"
            elif item["owner"] == username:
                if not item["owner_approved"]:
                    key = "requests"
                elif item["invitee_accepted"] and item["status"] == "accepted":
                    key = "ready"
                else:
                    key = "outgoing"
            else:
                # Original inviter can follow progress but cannot approve or sign.
                key = "outgoing"
            state[key].append(item)
        return state

    async def _push_group_invite(self, group: str, username: str) -> None:
        invite = self.store.get_group_invite(group, username)
        if invite:
            targets = {username, invite["owner"], invite["inviter"]} - {""}
            # Offline notifications are hints only. Clients re-read the current round.
            await self._fanout_control(sorted(targets), dumps({"type": "group_invite", "group": group}))

    @staticmethod
    def _check_round(invite: dict[str, Any], msg: dict[str, Any]) -> None:
        if not msg.get("invite_id") or msg["invite_id"] != invite["invite_id"]:
            raise ProtocolError("邀请已失效，请更新客户端并刷新邀请")

    def _eligible(self, invite: dict[str, Any]) -> bool:
        members = self.store.group_members(invite["group"])
        target = invite["username"]
        if invite["kind"] == "request":
            return any(self.store.are_friends(target, member) for member in members)
        inviter = invite["inviter"]
        return inviter in members and self.store.are_friends(inviter, target)

    async def _expire_invite(self, invite: dict[str, Any]) -> None:
        self.store.expire_group_invite(invite["group"], invite["username"], invite["invite_id"])
        await self._push_group_invite(invite["group"], invite["username"])

    def _open_invite(self, group: str, target: str, inviter: str, size: int) -> None:
        existing = self.store.get_group_invite(group, target)
        if existing and existing["status"] in {"pending", "accepted"}:
            raise ProtocolError("已有进行中的邀请或入群申请")
        if size + self.store.pending_invite_count(group) >= MAX_GROUP_MEMBERS:
            raise ProtocolError("群最多 8 人")
        try:
            self.store.start_group_invite(group, target, inviter)
        except ValueError as exc:
            raise ProtocolError(str(exc)) from exc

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
        self._open_invite(name, newbie, username, len(members))
        await ws.send(dumps(self._group_invite_state(username)))
        await self._push_group_invite(name, newbie)
        log.info("group_invite name=%s by=%s user=%s", name, username, newbie)

    async def on_group_respond(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        name = str(msg.get("group") or "")
        validate_group_name(name)
        await self._decide(ws, name, username, username, msg)

    async def _decide(self, ws: Any, name: str, target: str, actor: str, msg: dict[str, Any]) -> None:
        accept = msg.get("accept")
        if type(accept) is not bool:
            raise ProtocolError("请明确选择同意或拒绝")
        invite = self.store.get_group_invite(name, target)
        if not invite or invite["status"] not in {"pending", "accepted"}:
            raise ProtocolError("没有待处理的入群邀请或申请")
        self._check_round(invite, msg)
        if actor == target and invite["kind"] != "invite":
            raise ProtocolError("不能审批自己的入群申请")
        if accept and not self._eligible(invite):
            await self._expire_invite(invite)
            raise ProtocolError("好友关系已变化，请重新邀请")
        try:
            if invite["status"] == "accepted" and actor == invite["owner"] and not accept:
                # The owner may decline a recovered signing job before the roster is committed.
                self.store.expire_group_invite(name, target, invite["invite_id"])
            else:
                self.store.decide_group_invite(name, target, invite["invite_id"], actor, accept)
        except ValueError as exc:
            raise ProtocolError(str(exc)) from exc
        await self._push_group_invite(name, target)
        await ws.send(dumps(self._group_invite_state(actor)))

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
        self._open_invite(name, username, "", len(members))
        await ws.send(dumps(self._group_invite_state(username)))
        await self._push_group_invite(name, username)
        log.info("group_join_request name=%s user=%s", name, username)

    async def on_group_approve(self, ws: Any, username: str, msg: dict[str, Any]) -> None:
        name = str(msg.get("group") or "")
        newbie = str(msg.get("username") or "")
        validate_group_name(name)
        validate_username(newbie)
        if username != self.store.group_owner(name):
            raise ProtocolError("只有群主能审批入群")
        await self._decide(ws, name, newbie, username, msg)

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
        name = msg.get("group", "")
        validate_group_name(name)
        states = self.store.load_group_states(name)
        # An offline member may have missed the exit. Never reveal subsequent changes.
        last = next((s for s in reversed(states) if username in s.members), None)
        if last is None:
            raise ProtocolError("你不在这个群里")
        states = states[:last.epoch + 1]
        await ws.send(
            dumps(
                {
                    "type": "group_states",
                    "group": name,
                    "states": [encode_group_state(s) for s in states],
                    "title_record": self.store.group_title(name) if username in states[-1].members else None,
                }
            )
        )

    async def _fanout_control(self, members: list[str], raw: str) -> None:
        for member in members:
            await self._forward(member, raw)
