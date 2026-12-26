"""Read-only service probe used by the packaged client."""

from __future__ import annotations

import asyncio

from src.client_core.transport import open_socket
from src.shared.endpoint import Endpoint
from src.shared.wire import b64d, dumps, loads


async def check_service(profile: Endpoint) -> None:
    async with open_socket(profile.server, authenticated_device=True, tls=profile.context()) as channel:
        await channel.send(dumps({"type": "device_nonce", "username": "desktop_check"}))
        reply = loads(await asyncio.wait_for(channel.recv(), timeout=6))
        if reply.get("type") != "device_nonce_ok" or len(b64d(reply.get("nonce")) or b"") != 32:
            raise RuntimeError("Server did not return a device challenge")
