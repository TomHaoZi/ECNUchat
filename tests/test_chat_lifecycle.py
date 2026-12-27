"""本机删除、退群和解散的独立边界。仅用临时账号和回环中继。"""

import asyncio
import json
from pathlib import Path

import pytest
import websockets

from src.application.queries import snapshot
from src.attachments import AttachmentError, seal_path
from src.client_core.video_stream import VideoSource
from src.groups import sign_group_state
from src.gui.sidebar import conversation_items, exit_action
from src.protocol import ProtocolError, encode_group_state
from src.server import ChatServer
from src.store import ServerStore
from tests.test_e2e import accept_group, engine, make_friends
from tests.test_social import wait_until


def test_delete_only_selected_thread(tmp_path: Path) -> None:
    user = engine(tmp_path, "alice")
    db = user.store
    selected, other = "dm:bob#one", "dm:bob#two"
    try:
        for conv in (selected, other):
            db.save_thread(conv, "bob", conv.split("#")[1], conv)
            db.add_history(conv, "bob", "历史 " + conv)
        db.set_conversation_privacy(selected, "high")
        db.save_unread({selected: 1, other: 2})
        db.save_ui_values({"current_conv": selected, "pins": json.dumps([selected, other]),
                           "hidden": json.dumps([selected + "\nbob\n1\nlegacy"])})
        db.save_message_status("job", selected, "未发送", "failed")
        db.save_file_job("job", {"conv": selected, "caption": "未发送"})
        user.delete_chat(selected)
        assert db.get_history(selected) == [] and db.get_history(other)
        assert db.load_unread() == {other: 2}
        assert db.load_ui_value("current_conv") == ""
        assert json.loads(db.load_ui_value("hidden")) == []
        assert db.get_conversation_privacy(selected) == "high"
        assert db.load_file_job("job") is None and not db.pending_message_statuses(selected)
    finally:
        asyncio.run(user.close())
    reopened = engine(tmp_path, "alice")
    try:
        def keys():
            return {i.key for i in conversation_items(snapshot(reopened), None, {}, set(), set())}
        assert selected not in keys() and other in keys()
        reopened.store.add_history(selected, "bob", "新消息")
        assert selected in keys()
        assert [m[1] for m in reopened.store.get_history(selected)] == ["新消息"]
    finally:
        asyncio.run(reopened.close())


def test_exit_roles_and_history(tmp_path: Path) -> None:
    asyncio.run(_group_lifecycle(tmp_path))


async def _group_lifecycle(tmp_path: Path) -> None:
    store = ServerStore(tmp_path / "relay.db")
    server = ChatServer(store)
    owner, member, guest = [engine(tmp_path, user) for user in ("zoe", "amy", "bob")]
    group = "项目组"
    conv = f"group:{group}"
    try:
        async with websockets.serve(server.handler, "127.0.0.1", 0) as srv:
            uri = f"ws://127.0.0.1:{srv.sockets[0].getsockname()[1]}"
            for user in (owner, member, guest):
                await user.connect(uri)
            await make_friends(owner, member)
            await make_friends(owner, guest)
            await owner.create_group(group, ["amy"])
            await accept_group(member, group, owner)
            original = owner.group_chain[group][-1].state_hash()
            with pytest.raises(ProtocolError):
                await member.rename_group(group, "无权改名")
            await owner.rename_group(group, "周末小组")
            await wait_until(lambda: snapshot(member)["group_titles"].get(group) == "周末小组")
            assert owner.group_chain[group][-1].state_hash() == original
            assert store.search_groups("amy", "周末")[0]["name"] == group
            assert member.store.load_group_titles()[group]["title"] == "周末小组"
            assert exit_action(snapshot(owner), conv) == "dissolve_group"
            assert exit_action(snapshot(member), conv) == "leave_group"
            member.delete_chat(conv)
            assert group in member.groups and member.store.get_history(conv) == []
            with pytest.raises(ProtocolError):
                await owner.exit_group(group, dissolve=False)
            previous = member.group_chain[group][-1]
            forged = sign_group_state(member.identity.ik_sign_priv, name=group, signer="amy",
                                      members=[], epoch=previous.epoch + 1, prev_hash=previous.state_hash())
            with pytest.raises(ProtocolError):
                await member.request({"type": "group_dissolve", "group": group,
                                      "state": encode_group_state(forged)}, "group_update")
            assert store.group_members(group) == ["amy", "zoe"]
            await member.exit_group(group, dissolve=False)
            await wait_until(lambda: owner.groups.get(group) == ["zoe"])
            assert group not in member.groups
            with pytest.raises(ProtocolError):
                await member.send_text("已退群", group=group)
            await owner.invite_group_member(group, "bob")
            await accept_group(guest, group, owner)
            await wait_until(lambda: snapshot(guest)["group_titles"].get(group) == "周末小组")
            await member.sync_group(group)
            assert member.group_chain[group][-1].epoch == previous.epoch + 1
            await owner.invite_group_member(group, "amy")
            await owner.exit_group(group, dissolve=True)
            await wait_until(lambda: group not in guest.groups)
            assert not store.group_exists(group) and store.group_name_taken(group)
            assert store.get_group_invite(group, "amy") is None
            assert snapshot(guest)["archived_groups"][group] == "已解散"
            assert owner.store.get_history(conv)
            assert store.latest_group_state(group).members == ()
    finally:
        for user in (owner, member, guest):
            await user.close()
        store.close()


@pytest.mark.parametrize("streaming, count", [(False, 1), (True, 4)])
def test_video_authenticates_before_read(tmp_path: Path, streaming: bool, count: int) -> None:
    plain = b"x" * (250 * 1024)
    meta = seal_path(plain, tmp_path, "video.mp4", "video/mp4", streaming=streaming)
    assert meta.chunks == count
    folder = tmp_path / meta.file_id.hex()
    source = VideoSource(meta, folder, incoming=True)
    order = source.indices()
    assert next(order) == 0
    if streaming:
        assert next(order) == count - 1
    block = folder / "0"
    altered = bytearray(block.read_bytes())
    altered[-1] ^= 1
    block.write_bytes(altered)
    source.written(0)
    reader = source.reader()
    try:
        with pytest.raises(AttachmentError):
            reader.read_at(0, 1)
    finally:
        reader.close()
