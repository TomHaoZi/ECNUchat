"""Keep an actual browser profile and encrypted conversation across a LAN IP change."""

import base64
import hashlib
import threading
from contextlib import ExitStack

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import serialization

from v2.lan.host import make_server
from v2.lan.test_fixed_host import request, serving
from v2.lan.test_groups_browser import decide, pair
from v2.lan.test_sync import send
from v2.lan.tls import certificates
from v2.tests.test_voice_browser import find_browser


def leaf_pin(ca):
    leaf = x509.load_pem_x509_certificate(ca.with_name("server.pem").read_bytes())
    spki = leaf.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    return base64.b64encode(hashlib.sha256(spki).digest()).decode()


def test_ip_entry_distributes_the_fixed_sites_public_ca(tmp_path):
    with serving(tmp_path) as (server, fixed_ca):
        ip = server.server_address[0]
        legacy_ca = tmp_path / ip / "ECNUchat-LAN.cer"
        status, content, _ = request(server,legacy_ca,ip,"/fixed-ca.cer")
        assert status == 200 and content == fixed_ca.read_bytes()


def test_bookmark_keeps_devices_messages_and_trust_after_ip_change(tmp_path):
    pw = pytest.importorskip("playwright.sync_api")
    site = "ecnuchat-roaming.local"
    state = tmp_path / "server"
    users = ("alice", "bobby")
    identities, passwords = {}, {}
    port = 0
    with pw.sync_playwright() as p:
        for first, address in ((True, "127.0.0.1"), (False, "127.0.0.2")):
            server, ca = make_server(address, port, state, site_name=site)
            port = server.server_port
            origin = f"https://{site}:{port}"
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                if first:
                    original_ca = ca.read_bytes()
                else:
                    assert ca.read_bytes() == original_ca
                pin = leaf_pin(ca)
                with ExitStack() as stack:
                    pages = []
                    for user in users:
                        ctx = p.chromium.launch_persistent_context(tmp_path / user, executable_path=find_browser(),
                            args=["--no-proxy-server", f"--host-resolver-rules=MAP {site} {address}",
                                  "--ignore-certificate-errors-spki-list=" + pin])
                        stack.callback(ctx.close)
                        page = ctx.pages[0]
                        page.goto(origin)
                        if first:
                            _, passwords[user] = server.devices.issue(user)
                        page.locator("#login-user").fill(user)
                        page.locator("#login-password").fill(passwords[user])
                        page.locator("#submit-login").click()
                        page.locator("#new-chat").wait_for()
                        identity = page.evaluate("[state.profile.device,state.profile.fingerprint]")
                        if first:
                            identities[user] = identity
                        else:
                            assert identity == identities[user]
                        pages.append(page)
                    a, b = pages
                    if first:
                        pair(a,b,"bobby")
                    for page in pages:
                        page.locator(".contact").click()
                    if first:
                        send(a,"宿舍发出的消息")
                        b.evaluate("fetchInbox()")
                        b.locator("#messages .in",has_text="宿舍发出的消息").wait_for()
                    else:
                        for page in pages:
                            page.locator("#messages",has_text="宿舍发出的消息").wait_for()
                        send(b,"校园网继续回复")
                        a.evaluate("fetchInbox()")
                        a.locator("#messages .in",has_text="校园网继续回复").wait_for()
                    if first:
                        for page in pages:
                            page.locator("#open-menu").click()
                            page.get_by_role("button",name="设置",exact=True).click()
                            page.get_by_role("button",name="退出登录").click()
                            page.locator("#submit-login").wait_for()
            finally:
                server.shutdown()
                thread.join()
                server.server_close()
                server.relay.store.conn.close()


def test_move_existing_phone_and_keep_decrypting_with_same_friend(tmp_path):
    pw = pytest.importorskip("playwright.sync_api")
    site = "ecnuchat-move.local"
    with pw.sync_playwright() as p, ExitStack() as hosts:
        server, ip_ca = hosts.enter_context(serving(tmp_path,name=None))
        ca, _, _ = certificates(tmp_path,site)
        old = "https://" + server.authority
        port = server.server_port
        browser = p.chromium.launch(executable_path=find_browser(), args=["--no-proxy-server",
            f"--host-resolver-rules=MAP {site} 127.0.0.1",
            "--ignore-certificate-errors-spki-list="+",".join(map(leaf_pin,(ca,ip_ca)))])
        users = []
        for user in ("alice","bobby"):
            _, secret = server.devices.issue(user)
            page = browser.new_page()
            page.goto(old)
            page.locator("#login-user").fill(user)
            page.locator("#login-password").fill(secret)
            page.locator("#submit-login").click()
            page.locator("#new-chat").wait_for()
            users.append((page,secret))
        (a, password),(b, _) = users
        pair(a,b,"bobby")
        a.evaluate("lanGroups.change(null,'宿舍旧群',['bobby'])")
        decide(b,"宿舍旧群","同意入群")
        a.evaluate("fetchInbox()")
        b.evaluate("fetchInbox()")
        for page in (a,b):
            friend = "bobby" if page is a else "alice"
            page.get_by_role("button",name="打开与 "+friend+" 的聊天",exact=True).click()
        send(a,"迁移前的旧消息")
        b.evaluate("fetchInbox()")
        b.locator("#messages .in",has_text="迁移前的旧消息").wait_for()
        # Exercise a pending inbound envelope on the existing ratchet.
        send(b,"迁移期间收到的消息")
        before = a.evaluate("[state.profile.device,state.profile.fingerprint,directoryScope()]")
        hosts.close()
        server, _ = hosts.enter_context(serving(tmp_path,port=port,name=site))
        stable = "https://" + server.authority
        a.reload()
        b.reload()
        b.get_by_role("button",name="打开与 alice 的聊天",exact=True).click()
        a.locator("#open-menu").click()
        a.get_by_role("button",name="设置",exact=True).click()
        a.locator("#move-device").click()
        with a.expect_popup() as popup:
            a.locator("#move-open").click()
        moved = popup.value
        moved.locator("#move-password").fill(password)
        moved.locator("#move-submit").click()
        moved.locator("#new-chat").wait_for()
        assert moved.url == stable+"/"
        assert moved.evaluate("[state.profile.device,state.profile.fingerprint,directoryScope()]") == before
        moved.get_by_role("button",name="打开与 bobby 的聊天",exact=True).click()
        moved.evaluate("fetchInbox()")
        moved.locator("#messages .out",has_text="迁移前的旧消息").wait_for()
        moved.locator("#messages .in",has_text="迁移期间收到的消息").wait_for()
        send(moved,"迁移后的回复")
        b.evaluate("fetchInbox()")
        b.locator("#messages .in",has_text="迁移后的回复").wait_for()
        # The group's original approval was signed under the IP-only origin.
        moved.evaluate("""async () => {
            const chain = state.groups.find(g => g.title === '宿舍旧群').chain;
            await lanGroupInvites.verifyAdmission(chain[1].admission,chain[0],'bobby');
        }""")
        browser.close()
