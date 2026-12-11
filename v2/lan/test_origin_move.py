"""One browser, two real HTTPS origins and entirely disposable identities."""

import base64
import hashlib
import threading

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import serialization

from v2.lan.host import make_server
from v2.tests.test_voice_browser import find_browser


@pytest.fixture
def move_phone(tmp_path):
    pw = pytest.importorskip("playwright.sync_api")
    server, ca = make_server("127.0.0.1", 0, tmp_path, site_name="study-room.local")
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        pins = []
        for file in (ca.with_name("server.pem"), tmp_path / "127.0.0.1" / "server.pem"):
            cert = x509.load_pem_x509_certificate(file.read_bytes())
            spki = cert.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
            pins.append(base64.b64encode(hashlib.sha256(spki).digest()).decode())
        with pw.sync_playwright() as p:
            browser = p.chromium.launch(executable_path=find_browser(), args=["--no-proxy-server",
                "--host-resolver-rules=MAP study-room.local 127.0.0.1", "--ignore-certificate-errors-spki-list=" + ",".join(pins)])
            phone = browser.new_context(viewport={"width":390, "height":844})
            device, password = server.devices.issue("student")
            source = phone.new_page()
            source.goto(server.legacy_origin)
            source.locator("#login-user").fill("student")
            source.locator("#login-password").fill(password)
            source.locator("#submit-login").click()
            source.locator("#new-chat").wait_for()
            yield pw, server, source, device, password
            browser.close()
    finally:
        server.shutdown()
        thread.join()
        server.server_close()
        server.relay.store.conn.close()


def open_move(source):
    source.locator("#open-menu").click()
    source.get_by_role("button", name="设置", exact=True).click()
    source.locator("#move-device").click()
    with source.expect_popup() as opened:
        source.locator("#move-open").click()
    target = opened.value
    target.locator("#move-password").wait_for()
    return target


MEDIA = """async ([device, write]) => {
    const db = await new Promise((ok, no) => {
      const req = indexedDB.open('ecnu-chat-v2-lan-' + device + '-media', 1);
      req.onupgradeneeded = () => { req.result.createObjectStore('chunks'); req.result.createObjectStore('drafts'); };
      req.onsuccess = () => ok(req.result); req.onerror = () => no(req.error);
    });
    const tx = db.transaction(['chunks','drafts'], write ? 'readwrite' : 'readonly');
    const chunks = tx.objectStore('chunks'), drafts = tx.objectStore('drafts');
    const key = ['f'.repeat(32), 3];
    const a = write ? chunks.put(new Uint8Array([1,2,3]).buffer, key) : chunks.get(key);
    const b = write ? drafts.put({m:{id:'f'.repeat(32)},encrypted:new Blob(['attachment draft'])}, 'bobby') : drafts.get('bobby');
    await new Promise((ok,no) => { tx.oncomplete = ok; tx.onabort = () => no(tx.error); });
    db.close();
    if (!write) return [Array.from(new Uint8Array(a.result)), await b.result.encrypted.text()];
}"""


def test_move_preserves_local_data_and_recovers_lost_finish(move_phone):
    pw, server, source, device, password = move_phone
    fingerprint = source.evaluate("""async () => {
        await withRatchet(() => {
          state.messages.push({peer:'bobby',text:'previous chat message',dir:'out',ts:12345});
          persist();
        });
        localStorage.setItem(STORE_KEY + '-invite-' + 'a'.repeat(64),JSON.stringify({code:'pending invite'}));
        localStorage.setItem('unrelated-app-secret','private');
        return state.profile.fingerprint;
    }""")
    source.evaluate(MEDIA, [device, True])
    sibling = source.context.new_page()
    sibling.goto(server.legacy_origin)
    sibling.locator("#new-chat").wait_for()
    target = open_move(source)
    target.locator("#move-password").fill(password)
    target.locator("#move-submit").click()
    pw.expect(target.locator("#move-status")).to_contain_text("关闭")
    assert target.evaluate("device => !localStorage.getItem(lanOriginGuard.key(device))", device)
    sibling.close()
    target.route("**/auth/finish", lambda route: route.abort())
    target.locator("#move-submit").click()
    target.wait_for_function("device => lanOriginGuard.mark(device)?.phase === 'destSealed'", arg=device)
    source.wait_for_function("device => lanOriginGuard.mark(device)?.phase === 'sourceSealed'", arg=device)
    assert source.evaluate("device => !!JSON.parse(localStorage.getItem(lanOriginGuard.key(device))).movedDevice", device)
    target.close()
    resumed = source.context.new_page()
    resumed.goto(server.site_origin + "/move.html")
    resumed.locator("#move-password").fill(password)
    resumed.locator("#move-submit").click()
    resumed.locator("#new-chat").wait_for()
    assert resumed.evaluate("[state.profile.fingerprint,state.lanOriginMoveSource,state.messages[0].text]") == [
        fingerprint, server.legacy_origin, "previous chat message"]
    assert resumed.evaluate("JSON.parse(localStorage.getItem(STORE_KEY + '-invite-' + 'a'.repeat(64))).code") == "pending invite"
    assert resumed.evaluate("localStorage.getItem('unrelated-app-secret')") is None
    assert resumed.evaluate(MEDIA, [device, False]) == [[1, 2, 3], "attachment draft"]
    source.goto(server.legacy_origin)
    source.locator("#login-user").fill("student")
    source.locator("#login-password").fill(password)
    source.locator("#submit-login").click()
    pw.expect(source.locator("#login-status")).to_contain_text("固定网址")
    assert source.locator("#new-chat").count() == 0


def test_move_refuses_occupied_target_and_wrong_password(move_phone):
    pw, server, source, device, password = move_phone
    target = open_move(source)
    target.locator("#move-password").fill("wrong-password")
    target.locator("#move-submit").click()
    pw.expect(target.locator("#move-status")).to_contain_text("密码不正确")
    assert source.evaluate("device => lanOriginGuard.mark(device).phase", device) == "offering"
    storage_key = "ecnu-chat-v2-lan-" + device
    target.evaluate("k => localStorage.setItem(k, 'existing-data')", storage_key)
    target.locator("#move-password").fill(password)
    target.locator("#move-submit").click()
    pw.expect(target.locator("#move-status")).to_contain_text("已有")
    assert target.evaluate("k => localStorage.getItem(k)", storage_key) == "existing-data"
    assert source.evaluate("k => !!JSON.parse(localStorage.getItem(k)).profile", storage_key)


def test_partial_media_copy_retries_from_current_source(move_phone):
    pw, server, source, device, password = move_phone
    source.evaluate(MEDIA, [device, True])
    first = open_move(source)
    first.evaluate("""() => {
        const add = IDBObjectStore.prototype.add;
        IDBObjectStore.prototype.add = function(...args) {
            if (this.name === 'chunks') throw Error('模拟空间不足');
            return add.apply(this,args);
        };
    }""")
    first.locator("#move-password").fill(password)
    first.locator("#move-submit").click()
    pw.expect(first.locator("#move-status")).to_contain_text("模拟空间不足")
    assert first.evaluate("d => lanOriginGuard.mark(d).phase", device) == "copying"
    assert source.evaluate("d => lanOriginGuard.mark(d).phase", device) == "offering"
    first.close()
    source.goto(server.legacy_origin)
    source.locator("#new-chat").wait_for()
    source.evaluate("""() => withRatchet(() => {
        state.messages.push({peer:'bobby',text:'after interruption',dir:'out',ts:98765});
        persist();
    })""")
    target = open_move(source)
    target.locator("#move-password").fill(password)
    target.locator("#move-submit").click()
    target.locator("#new-chat").wait_for()
    assert target.evaluate("state.messages.at(-1).text") == "after interruption"
    assert target.evaluate(MEDIA, [device, False]) == [[1, 2, 3], "attachment draft"]
    assert source.evaluate("d => lanOriginGuard.mark(d).phase", device) == "sourceDone"
