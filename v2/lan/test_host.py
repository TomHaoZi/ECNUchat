import base64
import hashlib
import http.client
import json
import os
import re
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


def test_same_phone_changes_lan_address(lan, tmp_path):
    pw = pytest.importorskip("playwright.sync_api")
    from v2.tests.test_voice_browser import find_browser

    original, ca = lan
    campus, campus_ca = make_server("127.0.0.2", 0, tmp_path)
    worker = threading.Thread(target=campus.serve_forever, daemon=True)
    worker.start()
    try:
        pins = []
        for path in (ca, campus_ca):
            cert = x509.load_pem_x509_certificate(path.with_name("server.pem").read_bytes())
            spki = cert.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
            pins.append(base64.b64encode(hashlib.sha256(spki).digest()).decode())
        device, password = original.devices.issue("student")
        with pw.sync_playwright() as p:
            browser = p.chromium.launch(executable_path=find_browser(), args=[
                "--no-proxy-server", "--ignore-certificate-errors-spki-list=" + ",".join(pins)])
            phone = browser.new_page(viewport={"width": 390, "height": 844})

            def login(host):
                phone.goto("https://" + host.authority)
                phone.locator("#login-user").fill("student")
                phone.locator("#login-password").fill(password)
                phone.locator("#submit-login").click()

            login(original)
            phone.locator("#new-chat").wait_for()
            fingerprint = phone.evaluate("state.profile.fingerprint")
            phone.locator("#open-menu").click()
            phone.get_by_role("button", name="设置", exact=True).click()
            phone.get_by_role("button", name="退出登录").click()
            phone.locator("#submit-login").wait_for()

            login(campus)
            pw.expect(phone.locator("#login-status")).to_contain_text("密码已通过")
            pw.expect(phone.locator("#login-status")).to_contain_text("原网址")
            assert phone.evaluate("key => localStorage.getItem(key)", "ecnu-chat-v2-lan-" + device) is None
            assert phone.context.cookies("https://" + campus.authority) == []

            login(original)
            phone.locator("#new-chat").wait_for()
            assert phone.evaluate("[state.profile.device,state.profile.fingerprint]") == [device, fingerprint]
            browser.close()
    finally:
        campus.shutdown()
        worker.join()
        campus.server_close()
        campus.relay.store.conn.close()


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
    assert b'href="/help"' in page
    status, guide = get("/help", {})
    assert status == 200 and "网页版使用说明".encode() in guide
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
    assert b'href="/help"' in page and get("/help", auth) == (200,guide)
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


@pytest.mark.parametrize("old_one_way", [False, True], ids=["fresh", "old-one-way"])
def test_hybrid_chat_on_lan(lan, old_one_way):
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
        def device(name, chosen_password=None, *, automatic=False):
            signup = name == "alice"
            device_id, password = (None, chosen_password) if signup else server.devices.issue(name, chosen_password)
            size = {"width": 1140, "height": 760} if name == "alice" else {"width": 390, "height": 844}
            ctx = browser.new_context(viewport=size)
            page = ctx.new_page()
            # Keep the ordering of the two real inbox polls deterministic.
            if not automatic:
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
            pw.expect(page.get_by_placeholder("搜索", exact=True)).to_be_visible()
            assert page.evaluate("isSecureContext && !!crypto.subtle && directoryCacheEnabled()")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.get_by_role("button", name="菜单").click()
            page.locator("#sidebar").get_by_role("button", name="设置", exact=True).click(timeout=2000)
            page.get_by_role("button", name="微信", exact=True).click()
            assert page.locator("html").get_attribute("data-theme") == "wechat"
            page.get_by_role("button", name="夜间", exact=True).click()
            page.get_by_role("button", name="返回聊天").click()
            ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=url)
            invite = page.evaluate("({username:state.profile.username,device:state.profile.device,fingerprint:state.profile.fingerprint})")
            if device_id:
                assert invite["device"] == device_id
            if name == "alice":
                assert invite["fingerprint"] == original_fingerprint
            return page, invite

        def issue(page, target):
            if page.get_by_role("button", name="返回会话列表").is_visible():
                page.get_by_role("button", name="返回会话列表").click()
            page.get_by_role("button", name="新建聊天").click()
            page.get_by_label("要邀请的用户名").fill(target["username"])
            page.get_by_role("button", name="查找设备").click()
            page.locator("#target-device").select_option(target["device"])
            pw.expect(page.locator("#target-pin")).to_have_text(target["fingerprint"])
            page.get_by_role("button", name="生成邀请码").click()
            page.get_by_role("button", name="复制邀请码").click()
            pw.expect(page.locator("#pair-status")).to_have_text("已复制邀请码")
            code = page.evaluate("navigator.clipboard.readText()")
            assert re.fullmatch(r"[A-Za-z0-9_-]{22}", code)
            page.get_by_role("button", name="关闭").click()
            return code

        def add(page, invite):
            if page.get_by_role("button", name="返回会话列表").is_visible():
                page.get_by_role("button", name="返回会话列表").click()
            page.get_by_role("button", name="新建聊天").click()
            page.locator("#invite").fill(invite["code"])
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
        if old_one_way:
            # The old page stored the invite only on the device that pasted it.
            alice.evaluate("""async peer => {
                const f = {...peer, relay:location.origin, devices:[]}; state.friends.push(f);
                await readFriendDirectory(f, peer);
            }""", b)
            alice.get_by_role("button", name="打开与 bobby 的聊天").click()
            send(alice, "message sent before the upgrade")
            bob.evaluate("fetchInbox()")
            assert bob.evaluate("!state.friends.length && state.messages.some(m => m.tag === 'DECRYPT FAILED')")
        b["code"] = issue(bob, a)
        bob2, b2 = device("bobby")
        lookup = hashlib.sha256(("ECNUchat invite lookup v1\n" + b["code"]).encode()).hexdigest()
        with closing(sqlite3.connect(ca.parent.parent / "mailbox.sqlite3")) as db:
            offer_blob, = db.execute("SELECT offer FROM pair_invites WHERE id=?", (lookup,)).fetchone()
        assert b["code"] not in offer_blob
        sealed = json.loads(offer_blob)["proof"]
        # Even a copied code plus the actual sealed offer cannot open on another device.
        assert bob2.evaluate("""s => {
            const v = unb64(s.replace(/-/g,'+').replace(/_/g,'/'));
            return !nacl.box.open(v.slice(56),v.slice(32,56),v.slice(0,32),myIdentity().spk.secretKey);
        }""", sealed)
        # A copied code cannot be redeemed by another authenticated device.
        bob2.get_by_role("button", name="新建聊天").click()
        bob2.locator("#invite").fill(b["code"])
        bob2.locator("#add-friend-form button").click()
        pw.expect(bob2.locator("#pair-status")).to_contain_text("指定设备")
        bob2.get_by_role("button", name="关闭").click()
        bob.get_by_role("button", name="新建聊天").click()
        bob.locator("#invite").fill(b["code"])
        bob.locator("#add-friend-form button").click()
        pw.expect(bob.locator("#pair-status")).to_contain_text("本机")
        assert not bob.evaluate("state.friends.length")
        bob.get_by_role("button", name="关闭").click()
        # Corrupted offer never reaches the claim step or changes any pins.
        def corrupt_offer(route):
            body = {"id": lookup, "role": "guest", "peer": json.loads(offer_blob)}
            proof = body["peer"]["proof"]
            body["peer"]["proof"] = proof[:90] + ("A" if proof[90] != "A" else "B") + proof[91:]
            route.fulfill(status=200, json=body)
        alice.route("**/v1/pair/resolve", corrupt_offer)
        alice.get_by_role("button", name="新建聊天").click()
        alice.locator("#invite").fill(b["code"])
        alice.locator("#add-friend-form button").click()
        pw.expect(alice.locator("#pair-status")).to_contain_text("核验失败")
        assert alice.evaluate("state.friends.length") == int(old_one_way)
        alice.unroute("**/v1/pair/resolve")
        alice.get_by_role("button", name="关闭").click()
        bob.context.set_offline(True)
        add(alice, b)
        alice.get_by_role("button", name="表情", exact=True).click()
        alice.get_by_role("button", name="👍", exact=True).click()
        pw.expect(alice.locator("#message-text")).to_have_value("👍")
        send(alice, "first LAN secret")
        full, = envelopes(b)
        ct = base64.b64decode(full["pq_ct"], validate=True)
        assert len(ct) == 1088 and full["x3dh"] and not full.get("pq_ref")
        assert "first LAN secret" not in json.dumps(full)
        bob.context.set_offline(False)
        bob.reload()
        # A temporary pin-lookup failure must leave the first message queued.
        directory_route = "**/v1/directory?username=alice"
        bob.route(directory_route, lambda route: route.fulfill(status=503, body="{}"))
        bob.evaluate("fetchInbox()")
        assert len(envelopes(b)) == 1 and not bob.evaluate("state.friends.length")
        bob.unroute(directory_route)
        receive(bob, "first LAN secret")
        pw.expect(bob.locator("#friend-list")).to_contain_text("first LAN secret")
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
        pw.expect(bob.get_by_placeholder("搜索", exact=True)).to_be_hidden()
        pw.expect(bob.locator("#messages")).to_contain_text("queued LAN secret")
        assert bob.evaluate("document.documentElement.scrollWidth <= innerWidth")
        send(bob, "LAN reply")
        receive(alice, "LAN reply")
        alice.get_by_role("button", name="新建聊天").click()
        alice.locator("#invite").fill(b["code"])
        alice.locator("#add-friend-form button").click()
        pw.expect(alice.locator("#pair-status")).to_contain_text("已使用")
        alice.get_by_role("button", name="关闭").click()
        send(alice, "approved devices only")
        receive(bob, "approved devices only")
        assert envelopes(b2) == []
        b2["code"] = issue(bob2, a)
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
        if not old_one_way:
            mobile, m = device("carol", automatic=True)
            m["code"] = issue(mobile, a)
            mobile.context.set_offline(True)
            add(alice, m)
            send(alice, "first mobile message while offline")
            mobile.context.set_offline(False)
            # No manual fetch or reciprocal invite: use the normal five-second poll.
            mobile.get_by_role("button", name="打开与 alice 的聊天").click(timeout=15000)
            pw.expect(mobile.locator("#messages")).to_contain_text("first mobile message while offline")
            send(mobile, "mobile can reply")
            receive(alice, "mobile can reply")
        browser.close()
