"""Public prekey verification. Signing and key generation stay on the client."""

from __future__ import annotations

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

MLKEM768_PUB_LEN = 1184
# 与长期 PQK 的签名输入分开，避免一次性公钥被服务器换进长期槽。
PQ_OPK_PREFIX = b"pq-opk-v1\x00"


def verify_spk(ik_sign_pub: bytes, spk_pub: bytes, username: str, signature: bytes) -> None:
    data = spk_pub + username.encode("utf-8")
    try:
        Ed25519PublicKey.from_public_bytes(ik_sign_pub).verify(signature, data)
    except InvalidSignature as exc:
        raise InvalidSignature("对方预密钥签名无效") from exc


def verify_pq(ik_sign_pub: bytes, pq_pub: bytes, username: str, signature: bytes) -> None:
    data = pq_pub + username.encode("utf-8")
    try:
        Ed25519PublicKey.from_public_bytes(ik_sign_pub).verify(signature, data)
    except InvalidSignature as exc:
        raise InvalidSignature("对方 PQ 密钥签名无效") from exc


def verify_pq_opk(
    ik_sign_pub: bytes, pq_opk_pub: bytes, username: str, signature: bytes
) -> None:
    data = PQ_OPK_PREFIX + pq_opk_pub + username.encode("utf-8")
    try:
        Ed25519PublicKey.from_public_bytes(ik_sign_pub).verify(signature, data)
    except InvalidSignature as exc:
        raise InvalidSignature("对方一次性 PQ 预密钥签名无效") from exc
