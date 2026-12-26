"""Compatibility imports for earlier scripts. Runtime code imports its own layer."""

from src.backend.devices import bind_device, issue_extra_code, prepare_devices
from src.client_core.device import device_id, sign_proof
from src.shared.device import verify_proof

__all__ = ["bind_device", "device_id", "issue_extra_code", "prepare_devices", "sign_proof", "verify_proof"]
