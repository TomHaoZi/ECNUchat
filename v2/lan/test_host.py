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
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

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
    origin = "https://" + server.authority

    def post(path, body, headers=None):
        with closing(http.client.HTTPSConnection(host, port, context=tls)) as client:
            client.request("POST", path, json.dumps(body), {"Content-Type": "application/json",
                           "Origin": origin, **(headers or {})})
            resp = client.getresponse()
            return resp.status, json.loads(resp.read()), resp.getheader("Set-Cookie")

    def get(path, headers):
        with closing(http.client.HTTPSConnection(host, port, context=tls)) as client:
            client.request("GET", path, headers=headers)
            resp = client.getresponse()
            return resp.status, resp.read()

    status, page = get("/", {})
    assert status == 200 and "登录".encode() in page and b"ecnu-lan-device" not in page
    credentials = {"username": "alice", "password": password}
    assert post("/auth/login", credentials, {"Origin": "https://elsewhere.invalid"})[0] == 403
    assert post("/auth/register", credentials)[0] == 409
    assert post("/auth/login", dict(credentials, password="wrong"))[0] == 401
    status, challenge, _ = post("/auth/login", credentials)
    assert status == 200 and challenge["device"] == device
    key = Ed25519PrivateKey.generate()
    public = base64.b64encode(key.public_key().public_bytes_raw()).decode()
    proof = {"challenge": challenge["challenge"], "publicKey": public,
             "signature": base64.b64encode(key.sign(challenge["message"].encode())).decode()}
    status, _, cookie = post("/auth/finish", proof)
    assert status == 200 and all(flag in cookie for flag in ("HttpOnly", "Secure", "SameSite=Strict", "Path=/"))
    assert post("/auth/finish", proof)[0] == 401
    _, second, _ = post("/auth/login", credentials)
    assert second["publicKey"] == public
    other_key = Ed25519PrivateKey.generate()
    other_proof = {"challenge": second["challenge"],
                   "publicKey": base64.b64encode(other_key.public_key().public_bytes_raw()).decode(),
                   "signature": base64.b64encode(other_key.sign(second["message"].encode())).decode()}
    assert post("/auth/finish", other_proof)[0] == 403
    assert post("/auth/finish", other_proof)[0] == 401
    auth = {"Cookie": cookie.split(";")[0], "X-ECNU-Device": device}
    status, page = get("/", auth)
    assert status == 200 and device.encode() in page
    assert json.loads(get("/manifest.json", auth)[1])["name"]
    assert get("/v1/directory?username=alice", dict(auth, **{"X-ECNU-Device": "different-device"}))[0] == 401
    assert get("/v1/directory?username=alice", {})[0] == 401
    assert get("/v1/inbox?recipient=bobby:phone", auth)[0] == 403
    assert get("/v1/directory?username=alice", dict(auth, Origin="https://other.invalid"))[0] == 403
    for path, body in [("/v1/devices/register", {"username": "bobby", "device": device}),
                       ("/v1/envelopes", {"sender": "bobby:phone"})]:
        with closing(http.client.HTTPSConnection(host, port, context=tls)) as client:
            client.request("POST", path, json.dumps(body), dict(auth, **{"Content-Type": "application/json"}))
            assert client.getresponse().status == 403
    assert post("/auth/logout", {}, auth)[0] == 200
    assert get("/v1/directory?username=alice", auth)[0] == 401


def test_chosen_device_password(lan):
    server, _ = lan
    devices = server.devices
    def auth(user, secret):
        return devices.authenticate(user, secret)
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
            signup = name == "alice"
            device_id, password = (None, chosen_password) if signup else server.devices.issue(name, chosen_password)
            size = {"width": 390, "height": 844} if name == "bobby" else {"width": 1140, "height": 760}
            ctx = browser.new_context(viewport=size)
            page = ctx.new_page()
            # Keep the ordering of the two real inbox polls deterministic.
            page.add_init_script("window.setInterval = () => 0")
            page.goto(url)
            assert page.locator("html").get_attribute("lang") == "zh-CN"
            if signup:
                register_path = "**/v1/devices/register"
                page.route(register_path, lambda route: route.fulfill(status=503, body="{}"))
                page.get_by_role("button", name="注册账号", exact=True).click()
                page.get_by_label("确认密码", exact=True).fill(password)
            page.get_by_label("用户名", exact=True).fill(name)
            page.get_by_label("密码", exact=True).fill(password)
            page.get_by_role("button", name="注册并登录" if signup else "登录", exact=True).click()
            if signup:
                pw.expect(page.locator("#status")).to_contain_text("启用失败")
                original_fingerprint = page.evaluate("state.profile.fingerprint")
                page.unroute(register_path)
                page.get_by_role("button", name="启用这台设备").click()
            pw.expect(page.get_by_placeholder("搜索")).to_be_visible()
            assert page.evaluate("isSecureContext && !!crypto.subtle && directoryCacheEnabled()")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.get_by_role("button", name="菜单").click()
            page.locator("#sidebar").get_by_role("button", name="设置", exact=True).click(timeout=2000)
            page.get_by_role("button", name="微信", exact=True).click()
            assert page.locator("html").get_attribute("data-theme") == "wechat"
            page.get_by_role("button", name="夜间", exact=True).click()
            page.get_by_role("button", name="返回聊天").click()
            ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=url)
            page.get_by_role("button", name="新建聊天").click()
            page.get_by_role("button", name="复制我的邀请").click()
            pw.expect(page.locator("#pair-status")).to_have_text("已复制本机邀请")
            invite = json.loads(page.evaluate("navigator.clipboard.readText()"))
            page.get_by_role("button", name="关闭").click()
            if device_id:
                assert invite["device"] == device_id
            if name == "alice":
                assert invite["fingerprint"] == original_fingerprint
            return page, invite

        def add(page, invite):
            if page.get_by_role("button", name="返回会话列表").is_visible():
                page.get_by_role("button", name="返回会话列表").click()
            page.get_by_role("button", name="新建聊天").click()
            page.locator("#invite").fill(json.dumps(invite))
            page.locator("#add-friend-form button").click()
            deadline = time.monotonic() + 5
            while not page.evaluate("d => state.friends.some(f => f.devices.includes(d))", invite["device"]):
                assert time.monotonic() < deadline, page.locator("#status").inner_text()
                time.sleep(0.05)
            page.get_by_role("button", name="打开与 " + invite["username"] + " 的聊天").click()

        def send(page, text):
            page.locator("#message-text").fill(text)
            page.get_by_role("button", name="发送", exact=True).click()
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
        bob.get_by_role("button", name="新建聊天").click()
        bob.locator("#invite").fill(json.dumps(dict(a, fingerprint="0" * 64)))
        bob.get_by_role("button", name="核验并添加").click()
        pw.expect(bob.locator("#pair-status")).to_contain_text("未能核验")
        assert not bob.evaluate("state.friends.length")
        bob.get_by_role("button", name="关闭").click()
        add(alice, b)
        add(bob, a)
        bob.get_by_role("button", name="表情", exact=True).click()
        bob.get_by_role("button", name="👍", exact=True).click()
        pw.expect(bob.locator("#message-text")).to_have_value("👍")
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
        assert bob.evaluate("state.profile.fingerprint") == b["fingerprint"]
        bob.get_by_role("button", name="打开与 alice 的聊天").click()
        pw.expect(bob.get_by_placeholder("搜索")).to_be_hidden()
        pw.expect(bob.locator("#messages")).to_contain_text("queued LAN secret")
        assert bob.evaluate("document.documentElement.scrollWidth <= innerWidth")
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
        assert alice.locator(".bubble", has_text="both devices").count() == 1

        alice.get_by_role("button", name="菜单").click()
        alice.get_by_role("button", name="设置", exact=True).click()
        alice.get_by_role("button", name="退出登录").click()
        pw.expect(alice.get_by_role("button", name="登录", exact=True)).to_be_visible()
        assert alice.evaluate("fetch('/v1/inbox?recipient=alice').then(r => r.status)") == 401

        # Model an upgrade: only the old relay bundle + browser identity exist.
        with closing(sqlite3.connect(server.devices.path)) as db, db:
            db.execute("DELETE FROM browser_keys WHERE device=?", (a["device"],))
        fresh = browser.new_context()
        new_page = fresh.new_page()
        new_page.goto(url)
        new_page.get_by_label("用户名", exact=True).fill("alice")
        new_page.get_by_label("密码", exact=True).fill("example-test-secret")
        new_page.get_by_role("button", name="登录", exact=True).click()
        pw.expect(new_page.locator("#login-status")).to_contain_text("原浏览器")
        fresh.close()
        alice.get_by_label("用户名", exact=True).fill("alice")
        alice.get_by_label("密码", exact=True).fill("wrong-password")
        alice.get_by_role("button", name="登录", exact=True).click()
        pw.expect(alice.locator("#login-status")).to_have_text("用户名或密码不正确。")
        alice.get_by_label("密码", exact=True).fill("example-test-secret")
        alice.get_by_role("button", name="登录", exact=True).click()
        alice.get_by_role("button", name="打开与 bobby 的聊天").click()
        assert alice.evaluate("state.profile.fingerprint") == a["fingerprint"]
        pw.expect(alice.locator("#messages")).to_contain_text("LAN reply")
        send(alice, "signed back in")
        receive(bob, "signed back in")
        browser.close()
