"""LAN chat UI, including mobile gestures and native encrypted attachment transfers."""

import base64
import hashlib
import os
import re
import time

from cryptography import x509
from cryptography.hazmat.primitives import serialization
import pytest

from v2.lan.test_host import lan
from v2.tests.test_voice_browser import find_browser


def test_file_resume_save_and_voice_messages(lan, tmp_path):
    pw = pytest.importorskip("playwright.sync_api")
    server, ca = lan
    url = "https://" + server.authority
    cert = x509.load_pem_x509_certificate(ca.with_name("server.pem").read_bytes())
    spki = cert.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    pin = base64.b64encode(hashlib.sha256(spki).digest()).decode()
    with pw.sync_playwright() as p:
        browser = p.chromium.launch(executable_path=find_browser(), args=["--no-proxy-server", "--mute-audio",
            "--use-fake-device-for-media-stream", "--ignore-certificate-errors-spki-list="+pin])
        def device(name):
            _, password = server.devices.issue(name)
            ctx = browser.new_context(viewport={"width":390, "height":844})
            ctx.grant_permissions(["microphone"], origin=url)
            page = ctx.new_page()
            page.goto(url)
            page.locator("#login-user").fill(name)
            page.locator("#login-password").fill(password)
            page.locator("#submit-login").click()
            pw.expect(page.locator("#new-chat")).to_be_visible()
            return page
        alice, bob = device("alice"), device("bobby")
        alice.locator("#new-chat").click()
        alice.locator("#target-user").fill("bobby")
        alice.locator("#find-target").click()
        alice.locator("#generate-code").click()
        pw.expect(alice.locator("#issued-code")).to_be_visible()
        code = alice.locator("#issued-code").input_value()
        alice.locator("#pair .close").click()
        bob.locator("#new-chat").click()
        bob.locator("#invite").fill(code)
        bob.locator("#add-friend-form button").click()
        alice.locator(".contact").click(timeout=15000)
        bob.locator(".contact").click()
        bob.context.set_offline(True)
        # Interrupt a later chunk. Reload both pages and use the visible retry button.
        file = tmp_path / "课堂视频.mp4"
        mb = int(os.environ.get("ECNU_MEDIA_TEST_MIB","3"))
        block = os.urandom(1024*1024)
        source_digest = hashlib.sha256()
        with file.open("wb") as stream:
            for _ in range(mb):
                stream.write(block)
                source_digest.update(block)
        alice.route("**/v1/files/*/1", lambda r: r.abort())
        alice.locator("#tools-button").click()
        with alice.expect_file_chooser() as chooser:
            alice.locator("#pick-file").click()
        chooser.value.set_files(file)
        pw.expect(alice.locator("#resume-file")).to_be_visible(timeout=60000)
        first = server.relay.store.conn.execute("SELECT id,data FROM file_chunks WHERE n=0").fetchone()
        assert first and block[:64] not in first[1]
        alice.unroute("**/v1/files/*/1")
        alice.reload()
        alice.locator(".contact").click()
        pw.expect(alice.locator("#resume-file")).to_be_visible()
        repeated = []
        alice.on("request",lambda req: repeated.append(req.url) if req.method == "POST" and req.url.endswith("/0") else None)
        alice.locator("#resume-file").click()
        pw.expect(alice.locator("#messages")).to_contain_text(file.name,timeout=240000)
        assert not repeated
        env = server.relay.store.conn.execute("SELECT data FROM envelopes WHERE data LIKE '%attachment_id%'").fetchone()[0]
        key = alice.evaluate("state.messages.find(m => m.attachment)?.attachment.key")
        assert file.name not in env and key not in env
        bob.context.set_offline(False)
        bob.reload()
        bob.locator(".contact").click()
        save = bob.get_by_role("button",name="保存 "+file.name,exact=True)
        pw.expect(save).to_be_visible(timeout=15000)
        # Exercise the ordinary browser download (also the mobile fallback).
        bob.evaluate("window.showSaveFilePicker = undefined")
        with bob.expect_download(timeout=240000) as download:
            save.click()
        with open(download.value.path(),"rb") as stream:
            assert hashlib.file_digest(stream,"sha256").digest() == source_digest.digest()
        assert download.value.suggested_filename == file.name
        if mb >= 32:
            # Use a real FileSystemWritableFileStream in an isolated browser directory.
            bob.evaluate("""window.showSaveFilePicker = async () => {
                const dir = await navigator.storage.getDirectory();
                return await dir.getFileHandle('saved.bin',{create:true});
            }""")
            bob.route("**/v1/files/*/1",lambda route: route.abort())
            save.click()
            pw.expect(bob.locator("#status")).to_contain_text("读取失败",timeout=20000)
            bob.unroute("**/v1/files/*/1")
            repeated_reads = []
            bob.on("request",lambda req: repeated_reads.append(req.url) if req.method=="GET" and req.url.endswith("/0") else None)
            save.click()
            pw.expect(bob.locator("#status")).to_have_text("文件已保存",timeout=240000)
            assert not repeated_reads
            digest = bob.evaluate("""async () => {
                const dir = await navigator.storage.getDirectory();
                const file = await (await dir.getFileHandle('saved.bin')).getFile();
                const hash = await crypto.subtle.digest('SHA-256', await file.arrayBuffer());
                return Array.from(new Uint8Array(hash),b => b.toString(16).padStart(2,'0')).join('');
            }""")
            assert digest == source_digest.hexdigest()
        # A modified ciphertext cannot open a download.
        damage = bytes([first[1][0]^1]) + first[1][1:]
        with server.relay.store._lock, server.relay.store.conn:
            server.relay.store.conn.execute("UPDATE file_chunks SET data=? WHERE id=? AND n=0",(damage,first[0]))
        save.click()
        pw.expect(bob.locator("#status")).to_contain_text("完整性校验失败")

        bob.locator("#voice-mode").click()
        hold = bob.locator("#hold-talk")
        box = hold.bounding_box()
        x,y = box["x"]+box["width"]/2, box["y"]+box["height"]/2
        def press():
            bob.mouse.move(x,y)
            bob.mouse.down()
            pw.expect(hold).to_have_text("松开发送")
            time.sleep(1.2)
        press()
        bob.mouse.move(x,y-75)
        pw.expect(bob.locator("#rec-feedback")).to_contain_text("松开取消")
        bob.mouse.up()
        assert not bob.locator("#messages .media-card button",has_text="▶").count()
        press()
        bob.mouse.up()
        play = alice.get_by_role("button",name=re.compile("^播放语音"))
        pw.expect(play).to_be_visible(timeout=20000)
        alice.reload()
        alice.locator(".contact").click()
        play.click()
        pw.expect(play).to_contain_text("暂停",timeout=8000)
        alice.context.set_offline(True)
        pw.expect(play).to_contain_text("▶")
        play.click()
        pw.expect(play).to_contain_text("暂停")
        alice.context.set_offline(False)
        bob.locator("#voice-mode").click()
        pw.expect(bob.locator("#message-text")).to_be_visible()
        assert bob.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert bob.evaluate("state.messages.filter(m=>m.attachment?.type==='voice').length") == 1
        bob.locator("#tools-button").click()
        bob.locator("#tool-call").click()
        pw.expect(alice.locator("#voice-answer")).to_be_visible(timeout=12000)
        pw.expect(alice.locator("#call-peer")).to_have_text("bobby")
        alice.locator("#voice-answer").click()
        pw.expect(bob.locator("#voice-status")).to_contain_text("通话中",timeout=22000)
        pw.expect(alice.locator("#call-time")).to_have_text(re.compile(r"\d+:\d{2}"))
        bob.locator("#voice-hangup").click()
        pw.expect(alice.locator("#voice-status")).to_contain_text("已结束",timeout=12000)
        browser.close()
