"""Typing hints use the existing inbox poll and never enter chat history."""

import base64
from types import SimpleNamespace

import pytest

from v2.lan.test_host import lan
from v2.lan.test_sync import peers
from v2.relay.relay import ApiError


def test_typing_burst_send_and_thread_scope(peers, lan):
    a,b = peers
    posts = []
    a.on("request",lambda req: posts.append(req.post_data_json) if req.url.endswith("/v1/typing") else None)
    assert b.locator("#typing-status").count() == 1
    with a.expect_response(lambda r:r.url.endswith("/v1/typing")):
        a.locator("#message-text").press_sequentially("unsent draft",delay=25)
    b.evaluate("fetchInbox()")
    b.locator("#typing-status").wait_for()
    assert len(posts) == 1 and "unsent" not in str(posts)
    assert not b.evaluate("state.messages.length")
    assert not lan[0].relay.store.conn.execute("SELECT 1 FROM envelopes").fetchone()
    a.get_by_role("button",name="发送",exact=True).click()
    a.locator("#messages .out").wait_for()
    b.evaluate("fetchInbox()")
    assert not b.locator("#typing-status").is_visible()
    assert len(posts) == 2
    a.locator("#open-menu").click()
    a.locator("#new-thread").click()
    a.locator("#thread-title").fill("独立分组")
    a.locator("#thread-submit").click()
    a.locator("#thread-editor").wait_for(state="hidden")
    a.evaluate("ratchetWork")
    b.evaluate("fetchInbox()")
    with a.expect_response(lambda r:r.url.endswith("/v1/typing") and r.request.post_data_json["targets"]):
        a.locator("#message-text").fill("another private draft")
    b.evaluate("fetchInbox()")
    assert not b.locator("#typing-status").is_visible()
    b.locator(".contact",has_text="独立分组").click()
    b.locator("#typing-status").wait_for()
    assert "独立分组" not in str(posts) and "another private draft" not in str(posts)
    with a.expect_response(lambda r:r.url.endswith("/v1/typing") and not r.request.post_data_json["targets"]):
        a.locator(".contact").filter(has_text="unsent draft").click()
    b.evaluate("fetchInbox()")
    assert not b.locator("#typing-status").is_visible()


def test_group_typing_and_private_conversations(peers):
    from v2.lan.test_groups_browser import decide
    a,b = peers
    a.evaluate("async()=>lanChat.openConversation((await lanGroups.change(null,'讨论组',['bobby'])).username)")
    decide(b,"讨论组","同意入群")
    a.evaluate("fetchInbox()")
    b.evaluate("fetchInbox()")
    with a.expect_response(lambda r:r.url.endswith("/v1/typing")):
        a.locator("#message-text").fill("稿")
    b.evaluate("fetchInbox()")
    assert not b.locator("#typing-status").is_visible()
    b.get_by_role("button",name="打开群聊 讨论组").click()
    b.locator("#typing-status").wait_for()
    a.locator("#chat-details").click()
    a.locator("#conversation-privacy").select_option("high")
    a.locator("#apply-privacy").click()
    a.locator("#details").wait_for(state="hidden")
    posts = []
    a.on("request",lambda req: posts.append(req.url) if req.url.endswith("/v1/typing") else None)
    a.locator("#message-text").fill("不广播输入状态")
    a.wait_for_timeout(650)
    b.evaluate("fetchInbox()")
    assert not posts and not b.locator("#typing-status").is_visible()


def test_typing_expires_limits_and_rechecks_exact_pairing(lan,monkeypatch):
    server, _ = lan
    store, typing = server.relay.store, server.typing
    now = [100.]
    monkeypatch.setattr("v2.lan.typing.time",SimpleNamespace(monotonic=lambda:now[0]))
    for user,dev in (("alice","pc"),("bobby","pc"),("bobby","phone")):
        server.relay.register_device(dict(username=user,device=dev,identity_key=base64.b64encode(bytes(32)).decode()))
    with store.conn:
        store.social.paired("alice:pc","bobby:pc")
    box = "YWFh"*55
    body = {"id":"a"*32,"targets":[{"to":"bobby:pc","box":box},{"to":"bobby:phone","box":box}]}
    typing.update("alice:pc",body)
    assert typing.inbox("bobby:pc") == [{"from":"alice:pc","box":box,"ms":8000}]
    typing.update("alice:pc",{"id":"b"*32,"targets":[]})
    assert typing.inbox("bobby:pc")
    assert not typing.inbox("bobby:phone")
    now[0] += 8.1
    assert not typing.inbox("bobby:pc") and not typing.active
    for _ in range(3):
        typing.update("alice:pc",body)
    with pytest.raises(ApiError,match="limit"):
        typing.update("alice:pc",body)
    with pytest.raises(ApiError,match="Invalid typing"):
        typing.update("alice:pc",{**body,"targets":body["targets"]*33})
    store.social.request("POST","privacy",("alice","pc"),dict(show_online=False,searchable=True,
                         require_approval=True,moments_visibility="friends"))
    assert not typing.inbox("bobby:pc")
    now[0] += 3
    typing.update("alice:pc",body)
    assert not typing.inbox("bobby:pc")
    store.social.request("POST","privacy",("alice","pc"),dict(show_online=True,searchable=True,
                         require_approval=True,moments_visibility="friends"))
    typing.update("alice:pc",body)
    assert typing.inbox("bobby:pc")
    store.social.request("POST","block",("bobby","pc"),{"peer":"alice"})
    assert not typing.inbox("bobby:pc")
