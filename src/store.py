"""Compatibility exports for tools using the original combined storage module."""

from src.backend.store import ServerStore
from src.client_core.store import ClientStore
from src.client_core.vault import (
    KEY_LEN, NONCE_LEN, PBKDF2_ITERS, SALT_LEN, _identity_from_json, _identity_to_json,
    _state_from_json, _state_to_json, decrypt_blob, derive_vault_key, encrypt_blob,
)

__all__ = [
    "ClientStore", "ServerStore", "derive_vault_key", "decrypt_blob", "encrypt_blob",
    "KEY_LEN", "NONCE_LEN", "PBKDF2_ITERS", "SALT_LEN",
]
