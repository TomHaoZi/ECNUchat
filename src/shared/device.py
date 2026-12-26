"""Device proof encoding and public signature verification."""

from __future__ import annotations

import hashlib
import json

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from src.shared.wire import ProtocolError, b64d


def proof_message(packet: dict, nonce: bytes, device: bytes) -> bytes:
    if len(nonce) != 32 or len(device) != 32:
        raise ProtocolError("设备验证参数不完整")
    unsigned = {k: v for k, v in packet.items() if k not in {"request_id", "device_proof"}}
    encoded = json.dumps(unsigned, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return b"ECNUchat/desktop/v1\0" + nonce + device + hashlib.sha256(encoded).digest()


def verify_proof(packet: dict, nonce: bytes, account: bytes) -> str:
    try:
        proof = packet["device_proof"]
        device = b64d(proof["device"]) or b""
        message = proof_message(packet, nonce, device)
        Ed25519PublicKey.from_public_bytes(device).verify(
            b64d(proof["signature"]) or b"", b"device\0" + message)
        Ed25519PublicKey.from_public_bytes(account).verify(
            b64d(proof["account"]) or b"", b"account\0" + message)
        return hashlib.sha256(device).hexdigest()
    except (InvalidSignature, ValueError, KeyError, TypeError, ProtocolError) as exc:
        raise ProtocolError("设备验证失败，请在原设备解锁") from exc
