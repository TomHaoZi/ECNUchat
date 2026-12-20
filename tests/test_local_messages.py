from cryptography.exceptions import InvalidTag
import pytest

from src.prekeys import generate_identity
from src.store import ClientStore


def test_message_and_retry_text_are_sealed_and_searchable_after_reopen(tmp_path):
    path = tmp_path / "device.db"
    storage = ClientStore(path)
    storage.create("local secret", generate_identity("alice"))
    text = "desktop private 100%_OK中文"
    storage.add_history("dm:bobby", "alice", text)
    storage.save_message_status("pending123", "dm:bobby", text, "failed")
    assert text.encode() not in storage.conn.serialize()
    storage.close()
    storage = ClientStore(path)
    with pytest.raises(InvalidTag):
        storage.unlock("wrong password")
    storage.unlock("local secret")
    assert storage.get_history("dm:bobby")[0][1] == text
    assert storage.search_history("%_ok中")[0][3] == text
    assert storage.search_history("private", "dm:other") == []
    assert storage.pending_message_statuses()[0][2] == text
    assert storage.recent_messages()[0][2] == text
    storage.conn.execute("UPDATE history SET sender='other'")
    with pytest.raises(InvalidTag):
        storage.get_history("dm:bobby")
    storage.close()
