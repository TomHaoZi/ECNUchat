import base64
import hashlib
import http.client
import json
import os
import sqlite3
import ssl
import threading
import time
from contextlib import closing

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import serialization

from v2.lan.host import make_server


@pytest.fixture
def lan(tmp_path):
    server, ca = make_server(os.environ.get("ECNU_LAN_TEST_IP", "127.0.0.1"), 0, tmp_path)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server, ca
    finally:
        server.shutdown()
        thread.join()
        server.server_close()
        server.relay.store.conn.close()


def test_authenticated_mailboxes(lan):
    server, ca = lan
    host, port = server.server_address
    tls = ssl.create_default_context(cadata=ca.read_bytes())
    device, password = server.devices.issue("alice")
    token = base64.b64encode(("alice:" + password).encode()).decode()
    auth = {"Authorization": "Basic " + token}

    def get(path, headers):
        with closing(http.client.HTTPSConnection(host, port, context=tls)) as client:
            client.request("GET", path, headers=headers)
            resp = client.getresponse()
            return resp.status, resp.read()

    assert get("/", {})[0] == 401
    status, page = get("/", auth)
    assert status == 200 and device.encode() in page
    assert json.loads(get("/manifest.json", auth)[1])["name"]
    assert get("/v1/directory?username=alice", {})[0] == 401
    assert get("/v1/inbox?recipient=bobby:phone", auth)[0] == 403
    assert get("/v1/directory?username=alice", dict(auth, Origin="https://other.invalid"))[0] == 403
    for path, body in [("/v1/devices/register", {"username": "bobby", "device": device}),
                       ("/v1/envelopes", {"sender": "bobby:phone"})]:
        with closing(http.client.HTTPSConnection(host, port, context=tls)) as client:
            client.request("POST", path, json.dumps(body), dict(auth, **{"Content-Type": "application/json"}))
            assert client.getresponse().status == 403


def test_chosen_device_password(lan):
    server, _ = lan
    devices = server.devices
    def auth(user, secret):
        token = base64.b64encode(f"{user}:{secret}".encode()).decode()
        return devices.authenticate("Basic " + token)
    first, _ = devices.issue("alice", "宿舍聊天12")
    second, _ = devices.issue("bobby", "宿舍聊天12")
    assert first != second
    assert auth("alice", "宿舍聊天12") == ("alice", first)
    assert auth("bobby", "宿舍聊天12") == ("bobby", second)
    assert auth("alice", "wrong") is None
    with pytest.raises(ValueError, match="already belong"):
        devices.issue("alice", "宿舍聊天12")


def test_hybrid_chat_on_lan(lan):
    pw = pytest.importorskip("playwright.sync_api")
    from v2.tests.test_voice_browser import find_browser
    server, ca = lan
    url = "https://" + server.authority
    cert = x509.load_pem_x509_certificate(ca.with_name("server.pem").read_bytes())
    spki = cert.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    pin = base64.b64encode(hashlib.sha256(spki).digest()).decode()
    with pw.sync_playwright() as p:
        browser = p.chromium.launch(executable_path=find_browser(), args=[
            "--no-proxy-server", "--ignore-certificate-errors-spki-list=" + pin])
        def device(name, chosen_password=None):
            device_id, password = server.devices.issue(name, chosen_password)
            ctx = browser.new_context(http_credentials={"username": name, "password": password, "origin": url})
            page = ctx.new_page()
            # Keep the ordering of the two real inbox polls deterministic.
            page.add_init_script("window.setInterval = () => 0")
            page.goto(url)
            assert page.evaluate("isSecureContext && !!crypto.subtle && directoryCacheEnabled()")
            page.locator("#register-form button").click()
            pw.expect(page.locator("#status")).to_contain_text("Registered device with relay")
            invite = page.evaluate("({username:state.profile.username, device:state.profile.device, relay:relayBase(), fingerprint:state.profile.fingerprint})")
            assert invite["device"] == device_id
            return page, invite

        def add(page, invite):
            page.locator("#invite").fill(json.dumps(invite))
            page.locator("#add-friend-form button").click()
            deadline = time.monotonic() + 5
            while not page.evaluate("d => state.friends.some(f => f.devices.includes(d))", invite["device"]):
                assert time.monotonic() < deadline, page.locator("#status").inner_text()
                time.sleep(0.05)
            page.locator("#chat-friend").select_option(invite["username"])

        def send(page, text):
            page.locator("#message-text").fill(text)
            page.locator("#send-form button").click()
            pw.expect(page.locator("#message-text")).to_have_value("")
            pw.expect(page.locator("#messages")).to_contain_text(text)

        def receive(page, text):
            page.evaluate("fetchInbox()")
            assert page.evaluate("s => state.messages.filter(m => m.dir === 'in' && m.text === s && m.tag.includes('hybrid')).length", text) == 1

        def envelopes(invite):
            with closing(sqlite3.connect(ca.parent.parent / "mailbox.sqlite3")) as db:
                return [json.loads(r[0]) for r in db.execute("SELECT data FROM envelopes WHERE device=? ORDER BY created_at",
                                                            (invite["device"],))]
        alice, a = device("alice", "example-test-secret")
        bob, b = device("bobby")
        add(alice, b)
        add(bob, a)
        send(alice, "first LAN secret")
        full, = envelopes(b)
        ct = base64.b64decode(full["pq_ct"], validate=True)
        assert len(ct) == 1088 and full["x3dh"] and not full.get("pq_ref")
        assert "first LAN secret" not in json.dumps(full)
        receive(bob, "first LAN secret")
        receipt, = envelopes(a)
        assert receipt["message_type"] == "pq_ack_v1"
        alice.evaluate("fetchInbox()")
        bob.context.set_offline(True)
        send(alice, "queued LAN secret")
        compact, = envelopes(b)
        assert not compact.get("pq_ct") and not compact.get("x3dh")
        assert base64.b64decode(compact["pq_ref"], validate=True) == hashlib.sha256(ct).digest()
        bob.context.set_offline(False)
        bob.reload()
        receive(bob, "queued LAN secret")
        bob.locator("#chat-friend").select_option(a["username"])
        send(bob, "LAN reply")
        receive(alice, "LAN reply")
        bob2, b2 = device("bobby")
        add(bob2, a)
        send(alice, "approved devices only")
        receive(bob, "approved devices only")
        assert envelopes(b2) == []
        add(alice, b2)
        send(alice, "both devices")
        receive(bob, "both devices")
        receive(bob2, "both devices")
        browser.close()
