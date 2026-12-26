"""Local account settings passed to a desktop session."""

from __future__ import annotations

from dataclasses import dataclass, field

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src.desktop_profile import Profiles


@dataclass(frozen=True)
class ConnectionConfig:
    username: str
    password: str = field(repr=False)
    profiles: Profiles
    device: Ed25519PrivateKey = field(repr=False)
    extra_code: str = field(default="", repr=False)

    @property
    def db_path(self) -> str:
        return str(self.profiles.db(self.username))

    @property
    def uri(self) -> str:
        return self.profiles.endpoint.server
