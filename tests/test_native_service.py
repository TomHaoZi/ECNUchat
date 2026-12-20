"""TLS, profile import, device key persistence and HTTPS-origin rejection."""
import asyncio
import json
import ssl

import pytest
import websockets
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src.client import ChatEngine
from src.protocol import ProtocolError


def test_native_tls_accepts_only_the_expected_server(tmp_path):
    asyncio.run(exercise_tls(tmp_path))


async def exercise_tls(tmp_path):
    from src.desktop_profile import Endpoint
    from src.native_service import initialize, listener

    serve = tmp_path / "server"
    profile = initialize(serve, "127.0.0.1", 443)
    config = Endpoint.read(profile)
    assert b"PRIVATE KEY" not in profile.read_bytes()
    with pytest.raises(FileExistsError):
        initialize(serve, "127.0.0.1", 443)
    other = Endpoint.read(initialize(tmp_path / "other", "127.0.0.1", 443))
    device = Ed25519PrivateKey.generate()
    alice = ChatEngine.open("alice", "local-only-test", str(tmp_path / "a.db"))
    async with listener(serve, "127.0.0.1", 0) as ws:
        url = f"wss://127.0.0.1:{ws.sockets[0].getsockname()[1]}"
        with pytest.raises(ssl.SSLCertVerificationError):
            await alice.connect(url, device=device, tls=other.context())
        with pytest.raises(websockets.exceptions.InvalidStatus):
            await websockets.connect(url, ssl=config.context(), origin="https://browser.invalid", proxy=None)
        with pytest.raises(ProtocolError):
            await alice.connect("ws://example.org:80", device=device)
        with pytest.raises(ProtocolError):
            await alice.connect(url, device=device)
        await alice.connect(url, device=device, tls=config.context())
        assert alice.connected
        await alice.close()

    again = ChatEngine.open("alice", "local-only-test", str(tmp_path / "a.db"))
    async with listener(serve, "127.0.0.1", 0) as ws:
        url = f"wss://127.0.0.1:{ws.sockets[0].getsockname()[1]}"
        await again.connect(url, device=device, tls=config.context())
        assert "alice" in (await again.list_users())["users"]
        await again.close()


def test_credentials_survive_restart_and_bad_credentials_never_regenerate(tmp_path):
    from src.desktop_profile import installation_key, Profiles, Endpoint
    from src.native_service import initialize
    from src.device import device_id

    class Store:
        password = None

        def get_password(self, *args):
            return self.password

        def set_password(self, service, username, password):
            self.password = password

    store = Store()
    first = installation_key(store)
    assert device_id(first) == device_id(installation_key(store))
    state = tmp_path / "local"
    ep = Endpoint.read(initialize(tmp_path / "server", "127.0.0.1", 443))
    profiles = Profiles(state, ep, device_id(first))
    assert not profiles.accounts()
    assert profiles.db("Alice") != profiles.db("alice")
    assert profiles.db("con").parent == profiles.db("carol").parent
    with pytest.raises(ProtocolError):
        profiles.db("../../x")
    profiles.remember("alice")
    assert Profiles(state, ep, device_id(first)).accounts() == ["alice"]
    profiles.remember("carol")
    profiles.remember("alice")
    assert profiles.accounts() == ["alice", "carol"]
    with pytest.raises(ValueError):
        Profiles(state, ep, "0" * 64).accounts()
    store.password = "broken"
    with pytest.raises(ValueError):
        installation_key(store)
    assert store.password == "broken"
    store.password = None
    with pytest.raises(ValueError):
        installation_key(store, create=False)


def test_reject_incomplete_or_redirected_profile(tmp_path):
    from src.desktop_profile import Endpoint
    from src.native_service import initialize
    profile = initialize(tmp_path / "server", "127.0.0.1", 443)
    info = json.loads(profile.read_text())
    for address in ("ws://a.test", "wss://a.test#x", "wss://u:p@a.test",
                    "wss://a.test/x", "wss://a.test?secret", "file://x", "wss://a.test:0"):
        profile.write_text(json.dumps(dict(info, server=address)))
        with pytest.raises(ValueError):
            Endpoint.read(profile)
    profile.write_text(json.dumps(dict(info, ca="")))
    with pytest.raises(ValueError):
        Endpoint.read(profile)
