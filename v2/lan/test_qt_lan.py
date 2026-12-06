"""Exercise the original Qt application and an independent browser on a temporary LAN host."""

import base64
import hashlib
import importlib.util
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import serialization
from v2.lan.group_heads import reset_groups
from v2.lan.test_host import lan
from v2.tests.test_voice_browser import find_browser


def test_qt_and_web_exchange(lan, tmp_path):
    pw = pytest.importorskip("playwright.sync_api")
    python = os.environ.get("ECNU_DESKTOP_PYTHON")
    if not python and not importlib.util.find_spec("PySide6"):
        pytest.skip("Set ECNU_DESKTOP_PYTHON to the Python environment of the original Qt app")
    server, ca = lan
    # The temporary server has no clients yet. Exercise both normal entry
    # points on a host whose old groups have already been dissolved.
    with server.relay.store._lock:
        assert reset_groups(server.relay.store.conn)["epoch"] == 1
    origin = "https://" + server.authority
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = dict(os.environ, QTWEBENGINE_REMOTE_DEBUGGING=f"127.0.0.1:{port}",
               QT_QPA_PLATFORM="offscreen", ECNU_DESKTOP_DATA=str(tmp_path / "desktop"))
    root = Path(__file__).resolve().parents[2]
    # Supply a destination for the native OS save picker in this headless test.
    destination = tmp_path / "received-from-phone.txt"
    native_entry = ("from PySide6.QtWidgets import QFileDialog; from src.gui.app import run; "
                    f"QFileDialog.getSaveFileName = lambda *a, **kw: ({str(destination)!r}, ''); "
                    "raise SystemExit(run())")
    proc = subprocess.Popen([python or sys.executable, "-c", native_entry, "--lan-url", origin, "--lan-ca", str(ca)],
                            cwd=root, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        with pw.sync_playwright() as p:
            deadline = time.monotonic() + 20
            while True:
                assert proc.poll() is None
                try:
                    qt = p.chromium.connect_over_cdp(f"http://127.0.0.1:{port}", timeout=2500, no_defaults=True)
                    break
                except pw.Error:
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(0.1)
            desk = qt.contexts[0].pages[0]
            desk.set_default_timeout(12000)
            pub = x509.load_pem_x509_certificate(ca.with_name("server.pem").read_bytes()).public_key()
            spki = pub.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
            pin = base64.b64encode(hashlib.sha256(spki).digest()).decode()
            chrome = p.chromium.launch(executable_path=find_browser(), args=["--no-proxy-server", "--ignore-certificate-errors-spki-list="+pin])
            phone = chrome.new_page(viewport={"width":390, "height":844})
            phone.goto(origin)
            for name, page in (("desktop",desk),("phone",phone)):
                _, pwd = server.devices.issue(name)
                page.locator("#login-user").fill(name)
                page.locator("#login-password").fill(pwd)
                page.locator("#submit-login").click()
                page.locator("#new-chat").wait_for()
            desk.locator("#new-chat").click()
            desk.locator("#target-user").fill("phone")
            desk.locator("#find-target").click()
            desk.locator("#generate-code").click()
            desk.locator("#issued-code").wait_for()
            code = desk.locator("#issued-code").input_value()
            desk.locator("#pair .close").click()
            phone.locator("#new-chat").click()
            phone.locator("#invite").fill(code)
            phone.locator("#add-friend-form button").click()
            for page in (phone,desk):
                page.locator(".contact").first.click(timeout=18000)
            for sender, recipient, text in ((desk,phone,"from native window"),(phone,desk,"from phone")):
                with sender.expect_response(lambda res:res.url.endswith("/v1/typing") and res.request.post_data_json["targets"]):
                    sender.locator("#message-text").fill(text)
                recipient.evaluate("fetchInbox()")
                pw.expect(recipient.locator("#typing-status")).to_be_visible()
                sender.get_by_role("button", name="发送", exact=True).click()
                recipient.locator("#messages .in .bubble",has_text=text).wait_for(timeout=15000)
            from v2.lan.test_groups_browser import pair, open_group, send, decide
            tablet = chrome.new_page(viewport={"width": 768, "height": 1024})
            tablet.goto(origin)
            _, pwd = server.devices.issue("tablet")
            tablet.locator("#login-user").fill("tablet")
            tablet.locator("#login-password").fill(pwd)
            tablet.locator("#submit-login").click()
            tablet.locator("#new-chat").wait_for()
            pair(desk,tablet,"tablet")
            pair(phone,tablet,"tablet")
            desk.locator("#open-menu").click()
            desk.locator("#new-group").click()
            desk.locator("#group-name").fill("读书会")
            for user in ("phone","tablet"):
                desk.locator(f'#group-candidates input[value="{user}"]').check()
            desk.locator("#group-submit").click()
            pw.expect(desk.locator("#peer-name")).to_have_text("读书会")
            assert desk.evaluate("lanGroups.members(currentFriend())") == ["desktop"]
            for page in (phone,tablet):
                decide(page,"读书会","同意入群")
            desk.evaluate("fetchInbox()")
            for page in (phone,tablet):
                page.evaluate("fetchInbox()")
                open_group(page)
            send(desk,"桌面发给群成员")
            for page in (phone,tablet):
                page.evaluate("fetchInbox()")
                pw.expect(page.locator("#messages .in")).to_contain_text("桌面发给群成员")
            send(phone,"手机回复群消息")
            desk.evaluate("fetchInbox()")
            pw.expect(desk.locator("#messages .in")).to_contain_text("手机回复群消息")
            # Exercise the same file-confirmation UI as a native desktop drop.
            sample = b"ECNUchat native group attachment\n"*128
            transfer = desk.evaluate_handle("""data => {
                const payload = new DataTransfer();
                payload.items.add(new File([Uint8Array.from(data)], 'desktop-group.txt', {type:'text/plain'}));
                return payload;
            }""",list(sample))
            desk.locator("#conversation").dispatch_event("drop",{"dataTransfer":transfer})
            pw.expect(desk.locator("#pending-target")).to_contain_text("读书会")
            desk.locator("#confirm-file").click()
            desk.locator("#messages .out").filter(has_text="desktop-group.txt").wait_for()
            phone.evaluate("fetchInbox()")
            with phone.expect_download() as saved:
                phone.get_by_role("button",name="保存 desktop-group.txt",exact=True).click()
            assert saved.value.suggested_filename == "desktop-group.txt"
            assert hashlib.sha256(Path(saved.value.path()).read_bytes()).digest() == hashlib.sha256(sample).digest()
            phone_file = b"from mobile to the desktop native downloads handler"
            phone.locator("#tools-button").click()
            with phone.expect_file_chooser() as chooser:
                phone.locator("#pick-file").click()
            chooser.value.set_files({"name":"mobile.txt","mimeType":"text/plain","buffer":phone_file})
            phone.locator("#confirm-file").click()
            phone.locator("#messages .out",has_text="mobile.txt").wait_for()
            desk.evaluate("fetchInbox()")
            desk.get_by_role("button",name="保存 mobile.txt",exact=True).click()
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline and (not destination.exists() or destination.stat().st_size != len(phone_file)):
                time.sleep(0.1)
            assert destination.read_bytes() == phone_file
            # The 96 x 64 VP8 fixture was recorded from eight solid-colour canvas frames.
            # This exercises the native decoder without requiring a proprietary codec.
            clip = Path(__file__).with_name("fixtures") / "colors-vp8.webm"
            phone.locator("#tools-button").click()
            with phone.expect_file_chooser() as chooser:
                phone.locator("#pick-file").click()
            chooser.value.set_files({"name":"本地播放.webm","mimeType":"video/webm","buffer":clip.read_bytes()})
            phone.locator("#confirm-file").click()
            phone.locator("#messages .out",has_text="本地播放.webm").wait_for()
            desk.evaluate("fetchInbox()")
            desk.get_by_role("button",name="查看 本地播放.webm",exact=True).click()
            video = desk.locator("#media-view video")
            pw.expect(video).to_be_visible(timeout=20000)
            video.evaluate("v => { v.muted = true; void v.play().catch(() => {}); }")
            desk.wait_for_function("""() => {
                const v = document.querySelector('#media-view video');
                return v && new URL(v.currentSrc).pathname.startsWith('/_local_video/') &&
                    v.videoWidth === 96 && v.currentTime > 0;
            }""",timeout=15000)
            desk.locator("#media-view .close").click()
            chrome.close()
    finally:
        proc.terminate()
        proc.wait(timeout=15)
