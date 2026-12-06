"""Checks for one-time, device-bound offers and selective mailbox release."""

import base64
import hashlib
import time

import pytest

from v2.lan.pairing import LanMailbox
from v2.relay.relay import ApiError, Relay


def test_expiry_device_binding_and_durable_release(tmp_path):
    path = str(tmp_path / "mailbox.sqlite3")
    store = LanMailbox(path)
    relay = Relay(store)
    owner, guest, second = ("alice", "phone"), ("bobby", "phone"), ("bobby", "laptop")
    key = bytes(range(32))
    public = base64.b64encode(key).decode()
    digest = hashlib.sha256(key).hexdigest().upper()
    fingerprint = " ".join(digest[i:i + 4] for i in range(0, 64, 4))
    for user, device in (owner, guest, second):
        relay.register_device(dict(username=user, device=device, identity_key=public))
    offer = dict(id="1"*64, target=":".join(guest), targetKey=fingerprint, proof="X"*192)
    claim = dict(id=offer["id"], proof="Y"*192)
    try:
        store.pairing("create", owner, offer)
        with store.conn:
            store.conn.execute("UPDATE pair_invites SET expires=?", (int(time.time()) - 1,))
        with pytest.raises(ApiError) as error:
            store.pairing("claim", guest, claim)
        assert error.value.status == 410
        offer["id"] = claim["id"] = "2"*64
        store.pairing("create", owner, offer)
        with pytest.raises(ApiError) as error:
            store.pairing("claim", second, claim)
        assert error.value.status == 403
        assert store.pairing("claim", guest, claim) == store.pairing("claim", guest, claim)
        assert len(store.pending(*owner)) == 1
        with pytest.raises(ApiError) as error:
            store.pairing("ack", second, claim)
        assert error.value.status == 403
        for sender in (guest, second):
            store.enqueue(dict(envelope_id=":".join(sender), sender=":".join(sender),
                               recipient_username=owner[0], recipient_device=owner[1]))
    finally:
        store.conn.close()
    reopened = LanMailbox(path)
    try:
        assert len(reopened.pending(*owner)) == 1
        assert [e["sender"] for e in reopened.pop_all(*owner)] == ["bobby:laptop"]
        reopened.pairing("ack", owner, claim)
        assert [e["sender"] for e in reopened.pop_all(*owner)] == ["bobby:phone"]
        assert reopened.pop_all(*owner) == []
    finally:
        reopened.conn.close()


def test_mail_survives_restart_until_own_device_confirms(tmp_path):
    path = str(tmp_path / "mailbox.sqlite3")
    owner = ("alice", "phone")
    store = LanMailbox(path)
    try:
        for identifier in ("first", "second"):
            store.enqueue(dict(envelope_id=identifier, sender="bobby:phone",
                               recipient_username=owner[0], recipient_device=owner[1]))
        assert [env["envelope_id"] for env in store.peek_mail(*owner)] == ["first", "second"]
    finally:
        store.conn.close()
    reopened = LanMailbox(path)
    try:
        reopened.acknowledge_mail(("alice", "laptop"), ["first"])
        assert [env["envelope_id"] for env in reopened.peek_mail(*owner)] == ["first", "second"]
        for _ in range(2):
            reopened.acknowledge_mail(owner, ["first"])
        assert [env["envelope_id"] for env in reopened.peek_mail(*owner)] == ["second"]
    finally:
        reopened.conn.close()
