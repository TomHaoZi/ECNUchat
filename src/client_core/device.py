"""Client-only device identification and proof signing."""

from __future__ import annotations

import hashlib

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src.shared.device import proof_message
from src.shared.wire import b64e


def device_id(key: Ed25519PrivateKey) -> str:
    return hashlib.sha256(key.public_key().public_bytes_raw()).hexdigest()


def sign_proof(packet: dict, nonce: bytes, key: Ed25519PrivateKey, account_secret: bytes) -> dict:
    device = key.public_key().public_bytes_raw()
    message = proof_message(packet, nonce, device)
    identity = Ed25519PrivateKey.from_private_bytes(account_secret)
    return dict(packet, device_proof={
        "device": b64e(device), "signature": b64e(key.sign(b"device\0" + message)),
        "account": b64e(identity.sign(b"account\0" + message)),
    })
