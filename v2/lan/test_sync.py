"""Deterministic multi-browser LAN delivery regressions with independent device keys."""

import base64
import hashlib

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import serialization
from v2.lan.test_host import lan
from v2.tests.test_voice_browser import find_browser


@pytest.fixture
def peers(lan):
    pw = pytest.importorskip("playwright.sync_api")
    server, ca = lan
    cert = x509.load_pem_x509_certificate(ca.with_name("server.pem").read_bytes())
    spki = cert.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    pin = base64.b64encode(hashlib.sha256(spki).digest()).decode()
    with pw.sync_playwright() as p:
        browser = p.chromium.launch(executable_path=find_browser(), args=["--no-proxy-server",
                                    "--use-fake-device-for-media-stream","--ignore-certificate-errors-spki-list="+pin])
        def device(name):
            _, password = server.devices.issue(name)
            ctx = browser.new_context()
            ctx.grant_permissions(["microphone"], origin="https://"+server.authority)
            ctx.add_init_script("window.setInterval=()=>0")
            page = ctx.new_page()
            page.goto("https://"+server.authority)
            page.locator("#login-user").fill(name)
            page.locator("#login-password").fill(password)
            page.locator("#submit-login").click()
            page.locator("#new-chat").wait_for()
            return page
        a,b = device("alice"),device("bobby")
        a.locator("#new-chat").click()
        a.locator("#target-user").fill("bobby")
        a.locator("#find-target").click()
        a.locator("#generate-code").click()
        a.locator("#issued-code").wait_for()
        code=a.locator("#issued-code").input_value()
        a.locator("#pair .close").click()
        b.locator("#new-chat").click()
        b.locator("#invite").fill(code)
        b.locator("#add-friend-form button").click()
        b.locator(".contact").click()
        a.evaluate("fetchInbox()")
        a.locator(".contact").click()
        yield a,b
        browser.close()


def send(page, text):
    page.locator("#message-text").fill(text)
    page.get_by_role("button",name="发送",exact=True).click()
    page.locator("#messages .bubble",has_text=text).wait_for()


def received(page):
    return page.evaluate("state.messages.filter(m=>m.dir==='in').map(m=>m.text)")


@pytest.mark.parametrize("empty_prekeys",[False, True], ids=["fresh-prekeys","depleted-pools"])
def test_crossed_first_sends_and_reload(peers,lan,empty_prekeys):
    a,b=peers
    if empty_prekeys:
        for page in peers:
            user, device = page.evaluate("[state.profile.username,state.profile.device]")
            for _ in range(21):
                lan[0].relay.fetch_bundle(user,device)
    # Both sides start a session before either has polled for the other's first message.
    send(a,"a-first"); send(b,"b-first")
    send(b,"b-next")
    a.evaluate("fetchInbox()"); b.evaluate("fetchInbox()")
    for p in (a,b):
        p.reload()
        p.locator(".contact").click()
    send(a,"a-reply"); send(b,"b-reply")
    b.evaluate("fetchInbox()"); a.evaluate("fetchInbox()")
    assert received(a)==["b-first","b-next","b-reply"]
    assert received(b)==["a-first","a-reply"]


def test_lost_inbox_and_lost_confirmation(peers):
    a,b=peers
    send(a,"survive lost response")
    b.evaluate("""() => {const original=window.fetch; window.fetch=async (...args)=>{
        const res=await original(...args);
        if (String(args[0]).includes('/v1/inbox?')) {await res.text(); throw new TypeError('connection lost');}
        return res;
    }}""")
    b.evaluate("fetchInbox()")
    assert not received(b)
    b.reload()
    b.route("**/v1/inbox/ack",lambda r:r.abort())
    b.evaluate("fetchInbox()")
    assert received(b)==["survive lost response"]
    b.unroute("**/v1/inbox/ack")
    b.reload()
    b.evaluate("fetchInbox()"); b.evaluate("fetchInbox()")
    assert received(b)==["survive lost response"]


def test_same_device_two_tabs(peers):
    a,b=peers
    other=a.context.new_page()
    other.goto(a.url)
    other.locator(".contact").click()
    for page, text in [(a,"tab one"),(other,"tab two")]:
        page.locator("#message-text").fill(text)
        page.evaluate("""() => {const bus = window.syncBus = new BroadcastChannel('test-send');
            bus.onmessage=() => document.querySelector('#send-form').requestSubmit();
        }""")
    a.evaluate("() => {const bus=new BroadcastChannel('test-send');bus.postMessage('go');bus.close()}")
    a.locator("#messages .bubble",has_text="tab one").wait_for()
    other.locator("#messages .bubble",has_text="tab two").wait_for()
    b.evaluate("fetchInbox()")
    assert sorted(received(b))==["tab one","tab two"]
    a.reload(); a.locator(".contact").click()
    assert a.locator("#messages .out").count()==2
    send(b,"shared history")
    other.evaluate("fetchInbox()")
    a.locator("#messages .bubble",has_text="shared history").wait_for(timeout=5000)


def test_double_submit_and_send_response_lost(peers, lan):
    a,b=peers
    a.locator("#message-text").fill("one tap")
    a.evaluate("() => {const f=document.querySelector('#send-form'); f.requestSubmit(); f.requestSubmit()}")
    a.evaluate("ratchetWork"); b.evaluate("fetchInbox()")
    assert received(b)==["one tap"]
    a.evaluate("""() => {const original=window.fetch; window.fetch=async (...args)=>{
        const res=await original(...args);
        if (String(args[0]).endsWith('/directory/envelopes')) {await res.text(); throw new TypeError('lost');}
        return res;
    }}""")
    a.on("dialog",lambda d:d.dismiss())
    a.locator("#message-text").fill("retry after restart")
    a.get_by_role("button",name="发送",exact=True).click()
    a.evaluate("ratchetWork")
    b.evaluate("fetchInbox()")
    a.reload(); a.locator(".contact").click()
    # The recipient added an unverified device while the sender was offline.
    lan[0].relay.register_device(dict(username="bobby", device="new-phone",
                                      identity_key=base64.b64encode(bytes(32)).decode()))
    send(a,"retry after restart")
    b.evaluate("fetchInbox()")
    assert received(b)==["one tap","retry after restart"]
    assert a.locator("#messages .out").count()==2
    assert not lan[0].relay.store.peek_mail("bobby","new-phone")
    send(a,"retry after restart")
    a.locator("#messages .out").nth(2).wait_for()
    b.evaluate("fetchInbox()")
    assert received(b)==["one tap","retry after restart","retry after restart"]


def test_storage_full_keeps_uncommitted_message(peers):
    a,b=peers
    send(a,"retry after storage recovers")
    b.evaluate("""() => { const set=Storage.prototype.setItem;
      Storage.prototype.setItem=function(k,v){
        if(k===STORE_KEY && v.includes('retry after storage recovers')) throw new DOMException('full','QuotaExceededError');
        return set.call(this,k,v);
      }
    }""")
    b.evaluate("fetchInbox()")
    assert not received(b)
    b.reload(); b.evaluate("fetchInbox()")
    assert received(b)==["retry after storage recovers"]


def test_reply_arrives_before_crossed_initial(peers):
    a,b=peers
    send(a,"opening from a"); send(b,"opening from b")
    b.evaluate("fetchInbox()")
    send(b,"reply on agreed session")
    # Return the two authenticated frames in the opposite delivery order.
    a.evaluate("""() => {const original=window.fetch; window.fetch=async (...args)=>{
        const res=await original(...args);
        if (!String(args[0]).includes('/v1/inbox?')) return res;
        const batch=await res.json(); batch.envelopes.reverse();
        return Response.json(batch);
    }}""")
    a.evaluate("fetchInbox()")
    assert sorted(received(a))==sorted(["opening from b","reply on agreed session"])
    send(a,"after reordered bootstrap")
    b.evaluate("fetchInbox()")
    assert received(b)==["opening from a","after reordered bootstrap"]


def test_directory_response_cut_midway(peers):
    a, b = peers
    send(a, "after directory reconnect")
    b.evaluate("""() => withRatchet(() => {delete currentFriend().directory; persist()})""")
    b.route("**/v1/directory?*", lambda route: route.fulfill(status=200, content_type="application/json", body='{"devices":'))
    b.evaluate("fetchInbox()")
    assert received(b) == []
    b.unroute("**/v1/directory?*")
    b.evaluate("fetchInbox()")
    assert received(b) == ["after directory reconnect"]


def test_call_answer_fetched_by_another_tab(peers):
    a, b = peers
    other = a.context.new_page()
    other.goto(a.url)
    other.locator(".contact").click()
    a.bring_to_front()
    a.locator("#tools-button").click()
    a.locator("#tool-call").click()
    for _ in range(40):
        b.evaluate("fetchInbox()")
        if b.locator("#voice-answer").is_visible():
            break
        b.wait_for_timeout(150)
    assert b.locator("#voice-answer").is_visible(), [page.evaluate("voice.snapshot()") for page in (a,b)]
    b.locator("#voice-answer").click()
    # Only the caller's *other* tab collects the answer and remote ICE.
    for _ in range(20):
        b.evaluate("fetchInbox()")
        other.evaluate("fetchInbox()")
        if a.evaluate("voice.snapshot().state === 'in-call'"):
            break
        a.wait_for_timeout(150)
    assert "通话中" in a.locator("#voice-status").inner_text()
    b.locator("#voice-hangup").click()
    for _ in range(20):
        other.evaluate("fetchInbox()")
        if a.evaluate("voice.snapshot().state === 'ended'"):
            break
        a.wait_for_timeout(150)
    assert a.evaluate("voice.snapshot().state === 'ended'")
