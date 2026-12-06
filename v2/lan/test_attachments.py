import pytest

from v2.lan.pairing import LanMailbox
from v2.relay.relay import ApiError


def test_file_is_complete_and_scoped_to_queued_devices(tmp_path):
    store = LanMailbox(str(tmp_path / "mail.sqlite3"))
    blob = "c1" * 16
    alice, bob, eve = "alice:phone", "bobby:phone", "bobby:laptop"
    envelope = dict(envelope_id="first", sender=alice, recipient=bob, recipient_username="bobby",
                    recipient_device="phone", kind="file", attachment_id=blob)
    try:
        with pytest.raises(ApiError):
            store.attachments.begin(blob, alice, 256*1024*1024+1)
        store.attachments.begin(blob, alice, 3)
        with pytest.raises(ApiError):
            store.enqueue(envelope)
        cipher = bytes(range(31))
        store.attachments.put(blob, alice, 0, cipher)
        store.attachments.put(blob, alice, 0, cipher)
        with pytest.raises(ApiError):
            store.attachments.put(blob, alice, 0, bytes(31))
        with pytest.raises(ApiError):
            store.attachments.read(blob, bob, 0)
        store.enqueue(envelope)
        store.enqueue(dict(envelope,envelope_id="retry"))
        assert store.count("bobby","phone") == 1
        assert store.attachments.read(blob, bob, 0) == cipher
        with pytest.raises(ApiError):
            store.attachments.read(blob, eve, 0)
        with pytest.raises(ApiError):
            store.enqueue(dict(envelope, sender=eve, envelope_id="wrong"))
    finally:
        store.conn.close()
