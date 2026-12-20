"""Real desktop enrollments on an isolated relay, without the OS keychain."""
import asyncio
import hashlib
import sqlite3

import pytest
import websockets
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src.client import ChatEngine
from src.protocol import MAX_BLOB_FRAME, ProtocolError, dumps, loads
from src.server import ChatServer
from src.store import ServerStore
from tests.test_e2e import make_friends, wait_pred


def test_device_bound_accounts_and_one_use_exception(tmp_path):
    asyncio.run(run_enrollment(tmp_path))


async def run_enrollment(tmp_path):
    from src.device import device_id, issue_extra_code

    db = ServerStore(tmp_path / "relay.db")
    server = ChatServer(db, require_device=True)
    laptop = Ed25519PrivateKey.generate()
    mac = Ed25519PrivateKey.generate()
    mac_id = device_id(mac)
    engines = []

    def account(name, suffix=""):
        engine = ChatEngine.open(name, "not a real password", str(tmp_path / f"{name}{suffix}.db"))
        engines.append(engine)
        return engine

    try:
        async with websockets.serve(server.handler, "127.0.0.1", 0, compression=None,
                                    max_size=MAX_BLOB_FRAME) as ws:
            uri = f"ws://127.0.0.1:{ws.sockets[0].getsockname()[1]}"
            alice = account("alice")
            await alice.connect(uri, device=laptop)
            bob = account("bobby")
            await bob.connect(uri, device=mac)
            await make_friends(alice, bob)
            await alice.send_text("native one", peer="bobby")
            await wait_pred(bob, lambda m: m.text == "native one")

            with pytest.raises(ProtocolError, match="设备"):
                await account("legacy").connect(uri)
            with pytest.raises(ProtocolError, match="授权码"):
                await account("carol").connect(uri, device=laptop)
            assert not db.user_exists("carol")

            # A code cannot enable a different username or a different installation.
            code = issue_extra_code(db.conn, device_id(laptop), "carol", ttl=600)
            assert code.encode() not in db.conn.serialize()
            with pytest.raises(ProtocolError, match="授权码"):
                await account("david").connect(uri, device=laptop, extra_code=code)
            with pytest.raises(ProtocolError, match="授权码"):
                await account("carol", "-other").connect(uri, device=mac, extra_code=code)
            carol = account("carol", "-ok")
            await carol.connect(uri, device=laptop, extra_code=code)
            assert db.user_exists("carol")
            assert not db.conn.execute("SELECT 1 FROM extra_codes").fetchone()
            with pytest.raises(ProtocolError, match="授权码"):
                await account("delta").connect(uri, device=laptop, extra_code=code)

            # Even a copy of the unlocked account vault must prove the original device.
            await alice.close()
            engines.remove(alice)
            with pytest.raises(ProtocolError, match="设备"):
                await account("alice").connect(uri, device=mac)
            assert mac_id == device_id(mac)
            # The first two devices can still converse after an additional login.
            again = account("alice")
            await again.connect(uri, device=laptop)
            await bob.send_text("native two", peer="alice")
            await wait_pred(again, lambda m: m.text == "native two")
            async with websockets.connect(uri, proxy=None) as raw:
                await raw.send(dumps({"type": "register", "username": "no_device"}))
                result = loads(await raw.recv())
                assert result["type"] == "error" and "设备" in result["message"]
            assert db.list_users() == ["alice", "bobby", "carol"]
    finally:
        for engine in engines:
            await engine.close()
        db.conn.close()


def test_device_proof_is_for_one_message_and_challenge():
    from src.device import sign_proof, verify_proof

    key = Ed25519PrivateKey.generate()
    identity = Ed25519PrivateKey.generate()
    body = {"type": "register", "username": "alice", "opks": ["one"]}
    nonce = b"a" * 32
    signed = sign_proof(body, nonce, key, identity.private_bytes_raw())
    assert verify_proof(signed, nonce, identity.public_key().public_bytes_raw()) == (
        hashlib.sha256(key.public_key().public_bytes_raw()).hexdigest()
    )
    for packet, challenge in [
        (signed, b"b" * 32),
        (dict(signed, username="carol"), nonce),
        (dict(signed, opks=[]), nonce),
        (dict(signed, type="login"), nonce),
        (dict(signed, device_proof=None), nonce),
    ]:
        with pytest.raises(ProtocolError):
            verify_proof(packet, challenge, identity.public_key().public_bytes_raw())


def test_expired_or_rolled_back_authorization_does_not_grant_access(tmp_path):
    from src.device import bind_device, issue_extra_code, prepare_devices, device_id

    db = sqlite3.connect(tmp_path / "claims.db")
    prepare_devices(db)
    device = device_id(Ed25519PrivateKey.generate())
    with db:
        bind_device(db, device, "alice", "", now=1)
    old = issue_extra_code(db, device, "bobby", ttl=60, now=1)
    with pytest.raises(ProtocolError), db:
        bind_device(db, device, "bobby", old, now=61)
    code = issue_extra_code(db, device, "bobby", ttl=60, now=70)
    with pytest.raises(sqlite3.IntegrityError), db:
        bind_device(db, device, "bobby", code, now=71)
        bind_device(db, device_id(Ed25519PrivateKey.generate()), "alice", "", now=71)
    with db:
        bind_device(db, device, "bobby", code, now=72)
    db.close()
