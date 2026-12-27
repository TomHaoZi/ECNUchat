"""Transport framing, validation, group records and protocol errors."""

from __future__ import annotations

import base64
import hashlib
import json
import re
from typing import Any

from src.groups import GENESIS_PREV_HASH, GroupState

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,20}$")
MAX_WS_MESSAGE = 64 * 1024
# 聊天信封仍是 64KB。附件密文走二进制帧，8MiB 明文加上 GCM 标签和 73 字节头。
# 通话声音是另一条二进制帧，魔数 ECC1，定义在 src/shared/frames.py，不进这条附件帧。
MAX_BLOB_FRAME = 8 * 1024 * 1024 + 64 * 1024
BLOB_MAGIC = b"ECB1"
BLOB_HEADER_LEN = 73
# 群正文按收件人各发一封双棘轮信封，信封数随人数线性增长，所以封顶。
# 不是 Sender Keys 的一条群链。见 ChatEngine.send_text。
MAX_GROUP_MEMBERS = 8
# group_update also acknowledges an authenticated change for its author.
PUSH_TYPES = frozenset({
    "group_title",
    "envelope", "presence", "social_update", "moment_update", "group_invite", "group_join_ready",
})
PROTOCOL_TYPES = (
    "register",
    "login_challenge",
    "login",
    "upload_prekeys",
    "fetch_bundle",
    "envelope",
    "blob_plan",
    "blob_begin",
    "blob_chunk",
    "blob_finish",
    "blob_fetch",
    "blob_done",
    "group_sync",
    "group_rename",
    "group_leave",
    "group_dissolve",
    "error",
)


class ProtocolError(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


def b64e(data: bytes | None) -> str | None:
    if data is None:
        return None
    return base64.b64encode(data).decode("ascii")


def b64d(data: str | None) -> bytes | None:
    if data is None:
        return None
    if not isinstance(data, str):
        raise ProtocolError("Base64 字段必须是字符串")
    try:
        return base64.b64decode(data, validate=True)
    except (ValueError, base64.binascii.Error) as exc:
        raise ProtocolError("Base64 字段无效") from exc


def _fixed(data: str | None, length: int, name: str) -> bytes:
    decoded = b64d(data)
    if decoded is None or len(decoded) != length:
        raise ProtocolError(f"{name} 必须是 {length} 字节")
    return decoded


def validate_username(username: str) -> None:
    if not isinstance(username, str) or not USERNAME_RE.fullmatch(username):
        raise ProtocolError("用户名只允许 3 到 20 位字母数字下划线")


def validate_group_name(name: str) -> None:
    if not isinstance(name, str) or not name or len(name) > 32 or name.startswith("/"):
        raise ProtocolError("群名长度须为 1 到 32，且不能以 / 开头")


def fingerprint(ik_sign_pub: bytes) -> str:
    """IK_sign 公钥 SHA-256，16 组、每组 4 个大写十六进制。"""
    digest = hashlib.sha256(ik_sign_pub).hexdigest().upper()
    return " ".join(digest[i : i + 4] for i in range(0, 64, 4))


def fingerprint_short(ik_sign_pub: bytes) -> str:
    return " ".join(fingerprint(ik_sign_pub).split()[:8])


def dumps(obj: dict[str, Any]) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def loads(raw: str | bytes) -> dict[str, Any]:
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8")
    data = json.loads(raw)
    if not isinstance(data, dict) or not isinstance(data.get("type"), str):
        raise ProtocolError("报文必须是带 type 的 JSON")
    return data


def check_size(raw: str | bytes, limit: int | None = None) -> None:
    cap = MAX_WS_MESSAGE if limit is None else limit
    n = len(raw.encode("utf-8") if isinstance(raw, str) else raw)
    if n > cap:
        if cap > MAX_WS_MESSAGE:
            raise ProtocolError("单条 WebSocket 消息超过 8MiB")
        raise ProtocolError("单条 WebSocket 消息超过 64KB")


def pack_blob_frame(kind: str, request_id: str, file_id: str, index: int, data: bytes) -> bytes:
    """附件密文二进制帧：不走 base64，也不把密文放进 JSON。"""
    if (
        kind not in {"U", "D"}
        or len(request_id) != 32
        or len(file_id) != 32
        or not request_id.isalnum()
        or not file_id.isalnum()
        or isinstance(index, bool)
        or not isinstance(index, int)
        or not 0 <= index <= 0xFFFFFFFF
        or not isinstance(data, (bytes, bytearray))
    ):
        raise ProtocolError("分片帧无效")
    return b"".join(
        (
            BLOB_MAGIC,
            kind.encode("ascii"),
            request_id.encode("ascii"),
            file_id.encode("ascii"),
            index.to_bytes(4, "big"),
            bytes(data),
        )
    )


def unpack_blob_frame(raw: bytes | bytearray) -> tuple[str, str, str, int, bytes] | None:
    """返回 kind、request_id、file_id 十六进制、序号和密文。对不上魔数就返回 None。"""
    if not isinstance(raw, (bytes, bytearray)) or len(raw) < BLOB_HEADER_LEN or raw[:4] != BLOB_MAGIC:
        return None
    kind = bytes(raw[4:5]).decode("ascii", "replace")
    request_id = bytes(raw[5:37]).decode("ascii", "replace")
    file_id = bytes(raw[37:69]).decode("ascii", "replace")
    index = int.from_bytes(raw[69:73], "big")
    if kind not in {"U", "D"} or len(request_id) != 32 or len(file_id) != 32:
        return None
    return kind, request_id, file_id, index, bytes(raw[BLOB_HEADER_LEN:])


def encode_group_state(state: GroupState) -> dict[str, Any]:
    return {
        "name": state.name,
        "epoch": state.epoch,
        "members": list(state.members),
        "prev_hash": b64e(state.prev_hash) if state.prev_hash else None,
        "signer": state.signer,
        "signature": b64e(state.signature),
    }


def decode_group_state(data: dict[str, Any]) -> GroupState:
    epoch = data.get("epoch")
    if not isinstance(epoch, int) or epoch < 1:
        raise ProtocolError("群状态纪元无效")
    members = data.get("members")
    if not isinstance(members, list) or not all(isinstance(m, str) for m in members):
        raise ProtocolError("群状态成员表无效")
    signer = data.get("signer")
    if not isinstance(signer, str):
        raise ProtocolError("群状态签署者无效")
    name = data.get("name")
    if not isinstance(name, str):
        raise ProtocolError("群状态群名无效")
    prev_hash = b64d(data.get("prev_hash")) if data.get("prev_hash") else GENESIS_PREV_HASH
    signature = b64d(data.get("signature"))
    if signature is None or len(signature) != 64:
        raise ProtocolError("群状态签名无效")
    return GroupState(
        name=name,
        epoch=epoch,
        members=tuple(members),
        prev_hash=prev_hash,
        signer=signer,
        signature=signature,
    )


def error_msg(message: str) -> dict[str, Any]:
    return {"type": "error", "message": message}
