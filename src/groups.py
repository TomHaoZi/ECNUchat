"""带签名、哈希链接的群状态：端到端的群成员一致性。

背景：EuroS&P 2018（Rösler、Mainka、Schwenk，*More is Less*）指出
Signal / WhatsApp 当年的群管理没有端到端保护。本仓库此前的实现把成员表
记在服务器上（`group_create` / `group_add` 直接改服务器状态），一个恶意
服务器可以往群里塞幽灵成员，或让两个成员看到不同的名单。

成员名单是一条按版本签名并由 prev_hash 链接的状态链。

- 第 1 版由创建者签署。新建群时服务端只允许写入创建者本人。
- 历史链的验证规则允许上一版成员签署下一版，便于兼容原有群。
  新增成员的在线审批由 backend/groups.py 强制执行，只有第 1 版签署者
  能在双方同意后提交新名单。每次只增加一名成员。
- 群消息密文中的 gstate 绑定发送时的群状态，接收方核对状态和发送者。
- 邀请编号和双方决定由服务端记录。签名覆盖的是成员名单和前驱哈希，
  不能独立证明被邀请人同意，也不能防止服务器隐瞒或延迟投递。

本模块只做字节进、字节出，不 import 网络或数据库。
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

GROUP_STATE_DOMAIN = b"group-state-v1\x00"
GENESIS_PREV_HASH = b""


class GroupStateError(Exception):
    """群状态验签、链接或成员规则失败。"""


def canonical_group_state(
    name: str,
    epoch: int,
    members: list[str],
    prev_hash: bytes,
    signer: str,
) -> bytes:
    """规范字节：域名 || 群名 || epoch(4B BE) || 签署者 || 成员… || prev_hash。

    成员先排序去重，因此同一状态只有一种字节表示。签名覆盖这些字节，
    前驱哈希也由这些字节的 SHA-256 定义，天然形成哈希链。
    """
    ordered = sorted(dict.fromkeys(members))
    parts = [
        GROUP_STATE_DOMAIN,
        name.encode("utf-8") + b"\x00",
        epoch.to_bytes(4, "big"),
        signer.encode("utf-8") + b"\x00",
    ]
    for member in ordered:
        parts.append(member.encode("utf-8") + b"\x00")
    parts.append(prev_hash)
    return b"".join(parts)


def group_state_hash(
    name: str,
    epoch: int,
    members: list[str],
    prev_hash: bytes,
    signer: str,
) -> bytes:
    return hashlib.sha256(
        canonical_group_state(name, epoch, members, prev_hash, signer)
    ).digest()


@dataclass(frozen=True)
class GroupState:
    name: str
    epoch: int
    members: tuple[str, ...]
    prev_hash: bytes
    signer: str
    signature: bytes

    def canonical(self) -> bytes:
        return canonical_group_state(
            self.name, self.epoch, list(self.members), self.prev_hash, self.signer
        )

    def state_hash(self) -> bytes:
        return hashlib.sha256(self.canonical()).digest()


def sign_group_state(
    ik_sign_priv: bytes,
    *,
    name: str,
    epoch: int,
    members: list[str],
    prev_hash: bytes,
    signer: str,
) -> GroupState:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    state = GroupState(
        name=name,
        epoch=epoch,
        members=tuple(sorted(dict.fromkeys(members))),
        prev_hash=prev_hash,
        signer=signer,
        signature=b"",
    )
    signature = Ed25519PrivateKey.from_private_bytes(ik_sign_priv).sign(
        state.canonical()
    )
    return GroupState(
        name=state.name,
        epoch=state.epoch,
        members=state.members,
        prev_hash=state.prev_hash,
        signer=state.signer,
        signature=signature,
    )


def verify_group_state_sig(state: GroupState, ik_sign_pub: bytes) -> None:
    """只验签名本身；链接和授权规则在 verify_state_transition 里。"""
    if state.epoch < 1:
        raise GroupStateError("群状态纪元必须从 1 开始")
    try:
        Ed25519PublicKey.from_public_bytes(ik_sign_pub).verify(
            state.signature, state.canonical()
        )
    except InvalidSignature as exc:
        raise GroupStateError("群状态签名无效") from exc


def verify_state_transition(
    previous: GroupState | None, state: GroupState
) -> None:
    """不碰公钥，只检查哈希链、纪元与成员演变规则。

    - 创世：epoch=1、前驱为空、签署者即创建者且必须在成员表里。
    - 后续：epoch 连续、prev_hash 指向前一状态、签署者是上一状态成员、
      成员表只能新增至多一人（邀请式成员制，没有群签名协商）。
    """
    if state.epoch < 1:
        raise GroupStateError("群状态纪元必须从 1 开始")
    if previous is None:
        if state.epoch != 1:
            raise GroupStateError("群状态缺少前驱")
        if state.prev_hash != GENESIS_PREV_HASH:
            raise GroupStateError("创世状态的前驱哈希必须为空")
        if state.signer not in state.members:
            raise GroupStateError("群创建者必须在成员表里")
        return
    if previous.name != state.name:
        raise GroupStateError("群状态群名不一致")
    if state.epoch != previous.epoch + 1:
        raise GroupStateError("群状态纪元必须连续递增")
    if state.prev_hash != previous.state_hash():
        raise GroupStateError("群状态前驱哈希不匹配")
    if state.signer not in previous.members:
        raise GroupStateError("只有上一状态的成员能签署新状态")
    if not set(previous.members) <= set(state.members):
        raise GroupStateError("成员只增不减")
    if len(state.members) > len(previous.members) + 1:
        raise GroupStateError("每次最多新增一名成员")


def build_genesis_state(
    ik_sign_priv: bytes, name: str, creator: str, members: list[str]
) -> GroupState:
    return sign_group_state(
        ik_sign_priv,
        name=name,
        epoch=1,
        members=members,
        prev_hash=GENESIS_PREV_HASH,
        signer=creator,
    )


def build_add_state(
    ik_sign_priv: bytes, previous: GroupState, new_member: str, signer: str
) -> GroupState:
    if new_member in previous.members:
        raise GroupStateError("新成员已在群内")
    members = list(previous.members) + [new_member]
    return sign_group_state(
        ik_sign_priv,
        name=previous.name,
        epoch=previous.epoch + 1,
        members=members,
        prev_hash=previous.state_hash(),
        signer=signer,
    )
