"""Native engine + real vaults. Only transport/delivery order are controlled."""
from __future__ import annotations

import asyncio
import sqlite3
from copy import deepcopy

import pytest

from src.client import ChatEngine
from src.double_ratchet import GCMError, RatchetError, ReplayError
from src.protocol import ProtocolError, b64e


class Link:
    def __init__(self, root):
        self.root = root
        self.frames = []
        self.clients = {}
        self.reopen()

    def reopen(self):
        # Deliberately omit ChatEngine.persist(), as on a process exit.
        self.close()
        self.clients = {
            name: ChatEngine.open(name, "temporary-password", str(self.root / (name + ".db")))
            for name in ("alice", "bob")
        }
        self.a, self.b = self.clients.values()
        for engine in self.clients.values():
            engine.request = self.request
            for other in self.clients.values():
                i = other.identity
                engine.peer_keys[i.username] = (i.ik_sign_pub, i.ik_dh_pub, i.pq_pub)

    def close(self):
        for engine in self.clients.values():
            engine.store.close()

    async def request(self, obj, *expect, **kwargs):
        if obj["type"] == "fetch_bundle":
            i = self.clients[obj["username"]].identity
            return {
                "ik_sign_pub": b64e(i.ik_sign_pub), "ik_dh_pub": b64e(i.ik_dh_pub),
                "spk_pub": b64e(i.spk.pub), "spk_sig": b64e(i.spk.signature),
                "opk": b64e(i.opks[0].pub), "pq_pub": b64e(i.pq_pub),
                "pq_sig": b64e(i.pq_sig), "pq_opk": b64e(i.pq_opks[0].pub),
                "pq_opk_sig": b64e(i.pq_opks[0].signature),
            }
        assert obj["type"] == "envelope"
        self.frames.append(deepcopy(obj))
        return {"type": "envelope_ok", "to": obj["to"]}

    async def send(self, text, *, reverse=False):
        src, dst = (self.b, self.a) if reverse else (self.a, self.b)
        await src.send_text(text, peer=dst.username)
        return self.frames.pop(0)

    async def receive(self, frame, text):
        engine = self.clients[frame["to"]]
        await engine._on_envelope(frame)
        item = engine.inbox.get_nowait()
        assert item.error is None and item.text == text, item
        assert not self.frames


@pytest.fixture
def link(tmp_path):
    pair = Link(tmp_path)
    try:
        yield pair
    finally:
        pair.close()


def test_full_envelopes_and_late_messages_across_restarts(link):
    async def scenario():
        first = await link.send("first")
        await link.receive(first, "first")
        link.reopen()
        later = [await link.send(str(i)) for i in range(3)]
        for frame in later:
            payload = frame["payload"]
            assert set(payload) == {"dh_pub", "n", "pn", "nonce", "ciphertext", "kind", "pq_ct"}
            assert payload["pq_ct"] == first["payload"]["pq_ct"]
        await link.receive(later[2], "2")
        reply = await link.send("reply", reverse=True)
        assert reply["payload"]["pn"] == 0
        await link.receive(reply, "reply")
        next_chain = await link.send("new")
        assert next_chain["payload"]["pn"] == 4
        assert next_chain["payload"]["pq_ct"] != first["payload"]["pq_ct"]
        await link.receive(next_chain, "new")
        link.reopen()
        for i in (1, 0):
            await link.receive(later[i], str(i))
        with pytest.raises(ReplayError):
            await link.b._decrypt_envelope("alice", later[0]["payload"])
        assert not link.b.sessions["alice"].skipped

    asyncio.run(scenario())


def test_failure_to_store_session_does_not_consume_prekeys(link):
    async def scenario():
        first = await link.send("hello")
        identity = deepcopy(link.b.identity)
        link.b.store.conn.execute(
            "CREATE TEMP TRIGGER reject_state BEFORE INSERT ON sessions "
            "BEGIN SELECT RAISE(ABORT, 'injected session failure'); END"
        )
        with pytest.raises(sqlite3.IntegrityError):
            await link.b._decrypt_envelope("alice", first["payload"])
        assert not link.b.sessions and link.b.store.load_session("alice") is None
        assert link.b.identity == link.b.store.load_identity() == identity
        link.reopen()
        await link.receive(first, "hello")
        assert len(link.b.identity.opks) == len(identity.opks) - 1
        assert len(link.b.identity.pq_opks) == len(identity.pq_opks) - 1

    asyncio.run(scenario())


def test_rejected_metadata_and_wrong_peer_leave_valid_message_usable(link):
    async def scenario():
        await link.receive(await link.send("hello"), "hello")
        msg = await link.send("next")
        before = deepcopy(link.b.sessions["alice"])
        with pytest.raises(GCMError):
            await link.b._decrypt_envelope("alice", {**msg["payload"], "kind": "file"})
        link.b.sessions["other"] = link.b.sessions["alice"]
        with pytest.raises(ProtocolError):
            await link.b._decrypt_envelope("other", msg["payload"])
        await link.b._on_envelope({**msg, "to": "other"})
        assert link.b.inbox.empty()
        assert before == link.b.sessions["alice"] == link.b.store.load_session("alice")
        await link.receive(msg, "next")

    asyncio.run(scenario())


def test_failed_outbox_transaction_never_advances_a_chain(link):
    async def scenario():
        await link.receive(await link.send("hello"), "hello")
        before = deepcopy(link.a.sessions["bob"])
        link.a.store.conn.execute(
            "CREATE TEMP TRIGGER reject_frame BEFORE INSERT ON outbox "
            "BEGIN SELECT RAISE(ABORT, 'injected outbox failure'); END"
        )
        with pytest.raises(sqlite3.IntegrityError):
            await link.send("unsaved")
        assert not link.frames
        assert before == link.a.sessions["bob"] == link.a.store.load_session("bob")
        link.a.store.conn.execute("DROP TRIGGER reject_frame")
        message = await link.send("saved")
        assert message["payload"]["n"] == 1
        await link.receive(message, "saved")

    asyncio.run(scenario())


def test_outbox_after_restart_retries_exact_frame(link):
    async def scenario():
        async def timeout(obj, *args, **kwargs):
            result = await link.request(obj, *args, **kwargs)
            if obj["type"] == "envelope":
                raise TimeoutError
            return result

        for i in range(2):
            link.a.request = timeout
            with pytest.raises(TimeoutError):
                await link.send(str(i))
            original = link.frames.pop(0)
            link.reopen()
            await link.a._flush_outbox("bob")
            assert link.frames.pop(0) == original
            assert link.a.store.load_outbox("bob") is None
            assert link.a.sessions["bob"].ns == i + 1
            await link.receive(original, str(i))

    asyncio.run(scenario())


def test_hybrid_state_requires_full_encapsulation(link, monkeypatch):
    from src import double_ratchet as dr

    async def scenario():
        first = await link.send("first")
        payload = {k: v for k, v in first["payload"].items() if k != "pq_ct"}
        with pytest.raises(RatchetError, match="PQ"):
            await link.b._decrypt_envelope("alice", payload)
        await link.receive(first, "first")
        link.a.sessions["bob"].dhs_pq_ct = None
        with pytest.raises(RatchetError, match="PQ"):
            await link.send("incomplete")
        assert not link.frames and link.a.sessions["bob"].ns == 1
        prior = deepcopy(link.b.sessions["alice"])
        monkeypatch.setattr(dr, "MLKEM_SUPPORTED", False)
        with pytest.raises(RatchetError, match="PQ"):
            await link.send("unavailable", reverse=True)
        assert link.b.sessions["alice"] == prior and not link.frames
        with pytest.raises(RatchetError, match="PQ"):
            dr.init_sender(
                bytes(32), link.b.identity.spk.pub, "alice", "bob",
                remote_pq_pk=link.b.identity.pq_pub, handshake_pq="pqopk",
            )

    asyncio.run(scenario())
