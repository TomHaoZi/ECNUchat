"""Client envelope codecs and the original public protocol import path."""

from __future__ import annotations

from typing import Any

from src import PROJECT_ABSTRACT, PROJECT_NAME
from src.double_ratchet import Header, RatchetMessage
from src.prekeys import MLKEM768_CT_LEN, MLKEM768_PUB_LEN
from src.shared.wire import (
    BLOB_HEADER_LEN, BLOB_MAGIC, MAX_BLOB_FRAME, MAX_GROUP_MEMBERS, MAX_WS_MESSAGE,
    PROTOCOL_TYPES, USERNAME_RE, ProtocolError, _fixed, b64d, b64e, check_size,
    decode_group_state, dumps, encode_group_state, error_msg, fingerprint, fingerprint_short,
    loads, pack_blob_frame, unpack_blob_frame, validate_group_name, validate_username,
)
from src.x3dh import InitialMessage


def encode_x3dh(init: InitialMessage) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "ik_dh_pub": b64e(init.ik_dh_pub),
        "ek_pub": b64e(init.ek_pub),
        "opk_pub": b64e(init.opk_pub),
        "signature": b64e(init.signature),
    }
    if init.ik_pq_pub is not None:
        payload["ik_pq_pub"] = b64e(init.ik_pq_pub)
    if init.pq_ek_pub is not None:
        payload["pq_ek"] = b64e(init.pq_ek_pub)
    if init.pq_ct is not None:
        payload["pq_ct"] = b64e(init.pq_ct)
    return payload


def decode_x3dh(data: dict[str, Any] | None) -> InitialMessage | None:
    if not data:
        return None
    return InitialMessage(
        ik_dh_pub=_fixed(data.get("ik_dh_pub"), 32, "IK_dh 公钥"),
        ek_pub=_fixed(data.get("ek_pub"), 32, "EK 公钥"),
        opk_pub=(
            _fixed(data.get("opk_pub"), 32, "OPK 公钥")
            if data.get("opk_pub") is not None
            else None
        ),
        signature=_fixed(data.get("signature"), 64, "初始消息签名"),
        ik_pq_pub=(
            _fixed(data.get("ik_pq_pub"), MLKEM768_PUB_LEN, "IK_PQ 公钥")
            if data.get("ik_pq_pub") is not None
            else None
        ),
        pq_ek_pub=(
            _fixed(data.get("pq_ek"), MLKEM768_PUB_LEN, "PQ 封装公钥")
            if data.get("pq_ek") is not None
            else None
        ),
        pq_ct=(
            _fixed(data.get("pq_ct"), MLKEM768_CT_LEN, "PQ 封装密文")
            if data.get("pq_ct") is not None
            else None
        ),
    )


def encode_ratchet_payload(
    message: RatchetMessage,
    *,
    x3dh: InitialMessage | None = None,
    group: str | None = None,
    kind: str = "chat",
) -> dict[str, Any]:
    """一封两人棘轮信封。`group` 只标记它属于哪个群，不表示全群共用钥匙。

    群扇出是对每个收件人各调用一次。EuroS&P 2018 分析的 Sender Keys
    会在这里变成一把群链钥匙；本函数没有那种钥匙。
    """
    payload: dict[str, Any] = {
        "dh_pub": b64e(message.header.dh_pub),
        "n": message.header.n,
        "pn": message.header.pn,
        "nonce": b64e(message.nonce),
        "ciphertext": b64e(message.ciphertext),
        "kind": kind,
    }
    if x3dh is not None:
        payload["x3dh"] = encode_x3dh(x3dh)
    if message.pq_ct is not None:
        payload["pq_ct"] = b64e(message.pq_ct)
    if group:
        payload["group"] = group
    return payload


def decode_ratchet_payload(payload: dict[str, Any]) -> tuple[RatchetMessage, InitialMessage | None]:
    try:
        n = int(payload["n"])
        pn = int(payload["pn"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ProtocolError("棘轮序号无效") from exc
    if not 0 <= n <= 0xFFFFFFFF or not 0 <= pn <= 0xFFFFFFFF:
        raise ProtocolError("棘轮序号超出 uint32 范围")
    header = Header(
        dh_pub=_fixed(payload.get("dh_pub"), 32, "DH 棘轮公钥"),
        n=n,
        pn=pn,
    )
    ciphertext = b64d(payload.get("ciphertext"))
    if ciphertext is None or len(ciphertext) < 16:
        raise ProtocolError("密文缺少 GCM 认证标签")
    msg = RatchetMessage(
        header=header,
        nonce=_fixed(payload.get("nonce"), 12, "AES-GCM nonce"),
        ciphertext=ciphertext,
        pq_ct=(
            _fixed(payload.get("pq_ct"), MLKEM768_CT_LEN, "PQ 封装密文")
            if payload.get("pq_ct") is not None
            else None
        ),
    )
    return msg, decode_x3dh(payload.get("x3dh"))
