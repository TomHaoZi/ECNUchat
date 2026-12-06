"""LAN chat UI, including mobile gestures and native encrypted attachment transfers."""

import base64
import hashlib
import json
import os
import re
import time
from pathlib import Path

from cryptography import x509
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import pytest

from v2.lan.test_host import lan
from v2.lan.video_fixture import make_seekable_video
from v2.tests.test_voice_browser import find_browser


@pytest.fixture
def media_pair(lan):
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
        yield pw, alice, bob, server
        browser.close()


def choose_attachment(page, file):
    page.locator("#tools-button").click()
    with page.expect_file_chooser() as chooser:
        page.locator("#pick-file").click()
    chooser.value.set_files(file)


def test_file_resume_save_and_voice_messages(media_pair, tmp_path, monkeypatch, record_property):
    pw, alice, bob, server = media_pair
    bob.context.set_offline(True)
    # Interrupt a later chunk. Reload both pages and use the visible retry button.
    mb = int(os.environ.get("ECNU_MEDIA_TEST_MIB","3"))
    file = tmp_path / ("课堂视频.mp4" if mb >= 32 else "课堂资料.bin")
    if mb >= 32:
        seek_time = make_seekable_video(file, size_mib=mb)
    else:
        with file.open("wb") as stream:
            for _ in range(mb):
                stream.write(os.urandom(1024*1024))
    with file.open("rb") as stream:
        prefix = stream.read(64)
        stream.seek(0)
        source_digest = hashlib.file_digest(stream, "sha256")
    alice.route("**/v1/files/*/1", lambda r: r.abort())
    choose_attachment(alice, file)
    alice.locator("#confirm-file").click()
    pw.expect(alice.locator("#resume-file")).to_be_visible(timeout=60000)
    first = server.relay.store.conn.execute("SELECT id,data FROM file_chunks WHERE n=0").fetchone()
    assert first and prefix not in first[1]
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
    # Independently decode two on-wire chunks using the manifest that reached
    # the recipient through the ratchet. The relay has neither this key nor
    # the plaintext. Index/file/length binding also applies to random seeks.
    manifest = bob.evaluate("state.messages.find(m=>m.attachment?.type==='file').attachment")
    aes = AESGCM(base64.b64decode(manifest["key"], validate=True))
    assert len(base64.b64decode(manifest["key"])) == 32
    rows = server.relay.store.conn.execute(
        "SELECT n,data FROM file_chunks WHERE id=? ORDER BY n LIMIT 2", (manifest["id"],)
    ).fetchall()
    with file.open("rb") as original:
        for n, data in rows:
            fields = ["ecnu-lan-file-v1", manifest["id"], manifest["size"], n, mb]
            aad = json.dumps(fields, separators=(",", ":")).encode()
            assert aes.decrypt(data[:12], data[12:], aad) == original.read(1024*1024)
            for pos, value in ((1, "other-file"), (2, manifest["size"]+1), (3, n+1), (4, mb+1)):
                changed = fields.copy()
                changed[pos] = value
                with pytest.raises(InvalidTag):
                    aes.decrypt(data[:12], data[12:], json.dumps(changed, separators=(",", ":")).encode())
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
        if mb > 32:
            assert bob.locator("#messages .media-card video").count() == 0
        reads = []
        attachments = server.relay.store.attachments
        real_read = attachments.read
        def observe_read(blob, viewer, index):
            data = real_read(blob, viewer, index)
            if blob == manifest["id"]:
                reads.append((index,len(data)))
            return data
        monkeypatch.setattr(attachments,"read",observe_read)
        bob.get_by_role("button", name="查看 "+file.name, exact=True).click()
        video = bob.locator("#media-view video")
        pw.expect(video).to_be_visible(timeout=240000)
        video.evaluate("v => { void v.play().catch(() => {}); }")
        bob.wait_for_function("""() => {
            const v = document.querySelector('#media-view video');
            return v && v.videoWidth > 0 && v.currentTime > 0;
        }""",timeout=30000)
        record_property("startup_chunk_requests",len(reads))
        record_property("startup_ciphertext_bytes",sum(length for _,length in reads))
        assert 0 < len({i for i,_ in reads}) < mb
        video.evaluate("(v, at) => { v.currentTime = at; }",seek_time)
        bob.wait_for_function("""at => {
            const v = document.querySelector('#media-view video');
            return v && !v.seeking && v.readyState >= 2 && v.videoWidth > 0 && v.currentTime >= at-0.05;
        }""",arg=seek_time,timeout=30000)
        record_property("through_seek_ciphertext_bytes",sum(length for _,length in reads))
        assert mb-1 in {i for i,_ in reads}
        assert len({i for i,_ in reads}) < mb
        bob.locator("#media-view .close").click()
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


def test_confirm_cancel_and_decodable_previews(media_pair):
    pw, alice, bob, server = media_pair
    root = Path(__file__).resolve().parents[2]
    picture = root / "v2/pwa/icon-192.png"
    movie = root / "docs/media/ui-demo.mp4"
    choose_attachment(alice, picture)
    pw.expect(alice.locator("#pending-file")).to_contain_text("bobby")
    pw.expect(alice.locator("#pending-file")).to_contain_text(picture.name)
    pw.expect(alice.locator("#pending-file")).to_contain_text("KiB")
    alice.locator("#cancel-file").click()
    choose_attachment(alice, movie)
    alice.locator("#back").click()
    alice.locator(".contact").click()
    pw.expect(alice.locator("#pending-file")).to_be_hidden()
    assert not server.relay.store.conn.execute("SELECT 1 FROM file_chunks").fetchone()
    assert not alice.evaluate("state.messages.some(m => !!m.attachment)")
    choose_attachment(alice, picture)
    alice.locator("#file-caption").fill("课堂合影")
    alice.locator("#confirm-file").click()
    pw.expect(bob.locator("#messages")).to_contain_text("课堂合影", timeout=15000)
    pw.expect(bob.locator("#messages .media-card img")).to_have_js_property("naturalWidth",192,timeout=15000)
    choose_attachment(alice, movie)
    alice.locator("#confirm-file").click()
    thumbnail = bob.locator("#messages .media-card video")
    pw.expect(thumbnail).to_be_visible(timeout=15000)
    assert thumbnail.evaluate("v => v.videoWidth > 0")
    button = bob.get_by_role("button", name="查看 "+movie.name, exact=True)
    button.click()
    video = bob.locator("#media-view video")
    pw.expect(video).to_be_visible()
    assert video.evaluate("""async v => {
        await v.play();
        await new Promise(resolve => v.addEventListener('timeupdate',resolve,{once:true}));
        return v.currentTime > 0;
    }""")
    bob.locator("#media-view .close").click()
    pw.expect(bob.locator("#media-view video")).to_have_count(0)
    for event in ["drop", "paste"]:
        alice.evaluate("""event => {
            const dt = new DataTransfer();
            dt.items.add(new File(['sample'], event + '.txt'));
            const init = {bubbles:true, cancelable:true};
            const e = event === 'drop' ? new DragEvent(event,{...init,dataTransfer:dt}) :
                new ClipboardEvent(event,{...init,clipboardData:dt});
            document.getElementById('message-text').dispatchEvent(e);
        }""", event)
        pw.expect(alice.locator("#pending-file")).to_contain_text(event + ".txt")
        alice.locator("#cancel-file").click()
    fake = {"name":"伪装.png", "mimeType":"image/png",
            "buffer":b'<svg xmlns="http://www.w3.org/2000/svg" onload="document.body.dataset.ran=1"/>'}
    choose_attachment(alice, fake)
    alice.locator("#confirm-file").click()
    card = bob.locator(".media-card").filter(has_text=fake["name"])
    card.get_by_role("button", name="查看 "+fake["name"]).click(timeout=15000)
    pw.expect(bob.locator("#media-status")).to_contain_text("预览失败")
    assert not bob.locator("#media-content img,#media-content iframe,#media-content object").count()
    assert not bob.evaluate("document.body.dataset.ran")


def test_private_media_is_transient_and_stays_private(media_pair):
    pw, alice, bob, server = media_pair
    picture = Path(__file__).resolve().parents[2] / "v2/pwa/icon-192.png"
    # Padding makes the second chunk independently tamperable.
    file = {"name":"私密图片.png","mimeType":"image/png","buffer":picture.read_bytes() + bytes(1024*1024)}

    def privacy(page, level):
        page.locator("#chat-details").click()
        page.locator("#conversation-privacy").select_option(level)
        page.locator("#apply-privacy").click()
        pw.expect(page.locator("#details")).to_be_hidden()

    def disk_count(page, store):
        return page.evaluate("""store => new Promise((resolve, reject) => {
            const req = indexedDB.open(STORE_KEY + '-media');
            req.onerror = () => reject(req.error);
            req.onsuccess = () => {
                const db = req.result, count = db.transaction(store).objectStore(store).count();
                count.onsuccess = () => { db.close(); resolve(count.result); };
            };
        })""", store)

    privacy(alice, "high")
    alice.route("**/v1/files/*/1",lambda r: r.abort())
    reads = []
    bob.on("request", lambda req: reads.append(req.url) if req.method=="GET" and "/v1/files/" in req.url else None)
    choose_attachment(alice, file)
    alice.locator("#confirm-file").click()
    pw.expect(alice.locator("#resume-file")).to_be_visible(timeout=15000)
    assert disk_count(alice, "drafts") == 0
    alice.unroute("**/v1/files/*/1")
    alice.locator("#resume-file").click()
    view = bob.get_by_role("button", name="查看 "+file["name"], exact=True)
    pw.expect(view).to_be_visible(timeout=20000)
    assert not reads
    assert not bob.locator("#messages .media-card img,#messages .media-card video").count()
    assert not bob.get_by_role("button",name="保存 "+file["name"]).count()
    view.click()
    pw.expect(bob.locator("#media-content img")).to_have_js_property("naturalWidth",192,timeout=15000)
    assert reads and disk_count(bob, "chunks") == 0
    bob.locator("#media-view .close").click()
    pw.expect(bob.locator("#media-content img")).to_have_count(0)
    privacy(bob, "low")
    bob.reload()
    bob.locator(".contact").click()
    pw.expect(view).to_be_visible()
    assert not bob.get_by_role("button",name="保存 "+file["name"]).count()
    bob.locator("#back").click()
    bob.locator("#open-menu").click()
    bob.locator("#open-files").click()
    files = bob.locator("#file-list")
    pw.expect(files).to_contain_text(file["name"])
    assert not files.get_by_role("button",name="保存 "+file["name"]).count()
    assert not files.locator("img,video").count()
    with server.relay.store._lock, server.relay.store.conn:
        db = server.relay.store.conn
        ident, raw = db.execute("SELECT id,data FROM file_chunks WHERE n=1").fetchone()
        db.execute("UPDATE file_chunks SET data=? WHERE id=? AND n=1",(raw[:-1]+bytes([raw[-1]^1]),ident))
    files.get_by_role("button", name="查看 "+file["name"]).click()
    pw.expect(bob.locator("#media-status")).to_contain_text("完整性校验失败")
    assert not bob.locator("#media-content img").count()
    assert disk_count(bob, "chunks") == 0


def test_privacy_change_cancels_an_in_progress_media_save_in_another_tab(media_pair):
    pw, alice, bob, _ = media_pair
    png = Path(__file__).resolve().parents[2] / "v2/pwa/icon-192.png"
    name = "正在保存.png"
    choose_attachment(alice,{"name":name,"mimeType":"image/png","buffer":png.read_bytes()+bytes(1024*1024)})
    alice.locator("#confirm-file").click()
    pw.expect(bob.locator("#messages .media-card img")).to_have_js_property("naturalWidth",192,timeout=15000)
    other = bob.context.new_page()
    other.goto(bob.url)
    other.locator(".contact").click()
    downloads, held = [], []
    bob.on("download",lambda download: downloads.append(download))
    bob.route("**/v1/files/*/1",lambda route: held.append(route))
    save = bob.get_by_role("button",name="保存 "+name,exact=True)
    with bob.expect_request(lambda req: "/v1/files/" in req.url and req.url.endswith("/1")):
        save.click()
    other.locator("#chat-details").click()
    other.locator("#conversation-privacy").select_option("high")
    other.locator("#apply-privacy").click()
    pw.expect(save).to_have_count(0,timeout=10000)
    assert held
    held[0].continue_()
    pw.expect(bob.locator("#messages .media-card img")).to_have_count(0)
    assert not downloads
    other.close()
