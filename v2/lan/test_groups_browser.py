"""Exercise signed LAN membership and delivery using independent browser identities."""

import base64
import hashlib
import json
import threading

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import serialization

from v2.lan.host import make_server
from v2.relay.relay import ApiError
from v2.tests.test_voice_browser import find_browser


@pytest.fixture
def lan(tmp_path):
    def start(port):
        server, ca = make_server("127.0.0.1",port,tmp_path)
        thread = threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        return server, ca, thread

    def stop(server, thread):
        server.shutdown()
        thread.join()
        server.server_close()
        server.relay.store.conn.close()

    server, ca, thread = start(0)
    def restart():
        nonlocal server, thread
        port = server.server_port
        stop(server,thread)
        server, _, thread = start(port)
        return server
    try:
        yield server, ca, restart
    finally:
        stop(server,thread)


def test_concurrent_group_heads_and_retry(lan):
    server, _, restart = lan
    heads = server.relay.store.group_heads
    genesis = {"id":"4"*32,"parent":"","head":"a"*64}
    addition = {**genesis,"parent":genesis["head"],"head":"b"*64}
    assert heads.advance(genesis)["ok"] and heads.advance(addition)["ok"]
    heads = restart().relay.store.group_heads
    assert heads.advance(genesis)["ok"] and heads.advance(addition)["ok"]
    with pytest.raises(ApiError,match="Group membership changed"):
        heads.advance({**addition,"head":"c"*64})


def pair(owner, guest, name):
    for page in (owner,guest):
        if not page.locator("#new-chat").is_visible():
            page.locator("#back").click()
    owner.locator("#new-chat").click()
    owner.locator("#target-user").fill(name)
    owner.locator("#find-target").click()
    owner.locator("#generate-code").click()
    owner.locator("#issued-code").wait_for()
    code = owner.locator("#issued-code").input_value()
    owner.locator("#pair .close").click()
    guest.locator("#new-chat").click()
    guest.locator("#invite").fill(code)
    guest.locator("#add-friend-form button").click()
    guest.locator("#pair").wait_for(state="hidden")
    owner.evaluate("fetchInbox()")


def open_group(page):
    if not page.locator("#new-chat").is_visible():
        page.locator("#back").click()
    page.get_by_role("button", name="打开群聊 读书会", exact=True).click()


def send(page, text):
    page.locator("#message-text").fill(text)
    page.get_by_role("button", name="发送", exact=True).click()
    page.evaluate("ratchetWork")
    page.locator("#messages .out", has_text=text).wait_for()


def test_encrypted_group_membership_offline_files_and_reload(lan):
    pw = pytest.importorskip("playwright.sync_api")
    server, ca, restart = lan
    url = "https://" + server.authority
    cert = x509.load_pem_x509_certificate(ca.with_name("server.pem").read_bytes())
    spki = cert.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    pin = base64.b64encode(hashlib.sha256(spki).digest()).decode()
    with pw.sync_playwright() as p:
        browser = p.chromium.launch(executable_path=find_browser(), args=[
            "--no-proxy-server", "--use-fake-device-for-media-stream", "--ignore-certificate-errors-spki-list="+pin])

        def device(name):
            _, password = server.devices.issue(name)
            ctx = browser.new_context()
            ctx.grant_permissions(["microphone"], origin=url)
            ctx.add_init_script("window.setInterval=()=>0")
            page = ctx.new_page()
            page.goto(url)
            page.locator("#login-user").fill(name)
            page.locator("#login-password").fill(password)
            page.locator("#submit-login").click()
            page.locator("#new-chat").wait_for()
            return page

        a, b, c = (device(name) for name in ("alice", "bobby", "carol"))
        pair(a, b, "bobby")
        pair(b, c, "carol")
        a.locator("#open-menu").click()
        assert a.locator("#new-group").count() == 1
        a.locator("#new-group").click()
        a.locator("#group-name").fill("读书会")
        a.locator('#group-candidates input[value="bobby"]').check()
        a.locator("#group-submit").click()
        pw.expect(a.locator("#peer-name")).to_have_text("读书会")
        send(a, "入群前的消息")
        b.evaluate("fetchInbox()")
        open_group(b)
        pw.expect(b.locator("#messages")).to_contain_text("入群前的消息")
        b.locator("#chat-details").click()
        b.locator("#group-add").click()
        b.locator('#group-candidates input[value="carol"]').check()
        b.locator("#group-submit").click()
        b.locator("#group-editor").wait_for(state="hidden")
        a.evaluate("fetchInbox()")
        c.evaluate("fetchInbox()")
        # The new member has not verified the creator's signing key yet.
        assert not c.evaluate("state.groups?.length || 0")
        assert "carol" not in a.evaluate("state.friends.map(f=>f.username)")
        assert a.evaluate("routableDevices(currentFriend()).length") == 0
        pair(a, c, "carol")
        c.evaluate("fetchInbox()")
        open_group(c)
        assert c.evaluate("currentFriend().chain.at(-1).members") == ["alice", "bobby", "carol"]
        assert not c.locator("#messages").get_by_text("入群前的消息").count()
        c.context.set_offline(True)
        send(b, "离线群消息")
        a.evaluate("fetchInbox()")
        pw.expect(a.locator("#messages")).to_contain_text("离线群消息")
        pw.expect(a.locator("#messages .in").last).to_contain_text("bobby")
        b.locator("#tools-button").click()
        with b.expect_file_chooser() as chosen:
            b.locator("#pick-file").click()
        chosen.value.set_files({"name":"课堂笔记.txt", "mimeType":"text/plain", "buffer":b"chapter seven"})
        b.locator("#confirm-file").click()
        b.locator("#messages .out", has_text="课堂笔记.txt").wait_for()
        b.evaluate("""() => lanMedia.stage(currentFriend(),new Blob(['voice sample']),
                    {mime:'audio/webm',duration:1})""")
        stored = "".join(row[0] for row in server.relay.store.conn.execute("SELECT data FROM envelopes"))
        assert "ciphertext" in stored
        for content in ("读书会", "离线群消息", "课堂笔记", "chapter seven"):
            assert content not in stored and json.dumps(content, ensure_ascii=True)[1:-1] not in stored
        assert b.evaluate("state.messages.find(m=>m.attachment).attachment.key") not in stored
        server = restart()
        c.context.set_offline(False)
        c.reload()
        c.evaluate("fetchInbox()")
        open_group(c)
        pw.expect(c.locator("#messages")).to_contain_text("离线群消息")
        pw.expect(c.locator("#messages .in").filter(has_text="离线群消息")).to_have_count(1)
        assert c.evaluate("""async () => {
          const result=[];
          for(const row of state.messages.filter(x=>x.attachment)) {
            result.push([row.attachment.type,await (await lanMedia.download(row.attachment,()=>{})).text()]);
          }
          return result;
        }""") == [["file", "chapter seven"], ["voice", "voice sample"]]
        send(c, "收到附件")
        for page in (a, b):
            page.evaluate("fetchInbox()")
            pw.expect(page.locator("#messages")).to_contain_text("收到附件")
        # Receivers reject invalid transitions even if signed by a real, paired key.
        validation = c.evaluate("""async () => {
          const group=currentFriend(), [genesis,head]=group.chain, keys=myIdentity().ikSign;
          async function sign(fields) {
            const s={...fields,signer:'carol',device:state.profile.device,publicKey:b64(keys.publicKey)};
            const data=new TextEncoder().encode(JSON.stringify(['ECNUchat LAN signed group v1',s.id,s.title,s.epoch,
              s.parent,s.signer,s.device,s.publicKey,s.members]));
            s.signature=b64(nacl.sign.detached(data,keys.secretKey));
            s.hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),
              n=>n.toString(16).padStart(2,'0')).join('');
            return s;
          }
          const eight=['alice','bobby','carol','dave','edna','faye','george','helen'];
          const genesisFor=members=>sign({...genesis,members});
          const next=fields=>sign({...head,epoch:3,parent:head.hash,members:[...head.members,'dave'],...fields});
          const candidates=[
            [await genesisFor(eight)], [await genesisFor([...eight,'ivy'])], [await genesisFor(['alice','bobby'])],
            [genesis,await sign(head)], [genesis,head,await next({})], [genesis,head,await next({parent:genesis.hash})],
            [genesis,head,await next({members:['alice','carol','dave']})],
            [genesis,head,await next({members:[...head.members,'dave','edna']})],
            [genesis,{...head,title:'unsigned rename'}]
          ];
          return Promise.all(candidates.map(async chain=>{
            try {await lanGroups.verify(chain); return true;} catch {return false;}
          }));
        }""")
        assert validation == [True, False, False, False, True, False, False, False, False]

        # Lose the second recipient's HTTP confirmation. A browser restart and
        # re-send must leave exactly one accepted row on every member's device.
        b.on("dialog",lambda dialog:dialog.dismiss())
        b.evaluate("""() => {const original=window.fetch; window.fetch=async (...args)=>{
          const response=await original(...args);
          if(String(args[0]).endsWith('/directory/envelopes') && JSON.parse(args[1].body).recipient.startsWith('carol:')) {
            await response.text(); throw new TypeError('interrupted response');
          }
          return response;
        }}""")
        b.locator("#message-text").fill("确认丢失之后")
        b.get_by_role("button",name="发送",exact=True).click()
        b.evaluate("ratchetWork")
        for page in (a,c):
            page.evaluate("fetchInbox()")
        b.reload()
        open_group(b)
        send(b,"确认丢失之后")
        for page in (a,c):
            page.evaluate("fetchInbox()")
            pw.expect(page.locator("#messages .in").filter(has_text="确认丢失之后")).to_have_count(1)
        # Adding a new device to an existing account does not grant it access.
        second_alice = device("alice")
        b.locator("#chat-details").click()
        b.locator("#conversation-privacy").select_option("high")
        b.locator("#apply-privacy").click()
        b.locator("#details").wait_for(state="hidden")
        send(b,"私密群消息")
        for member in (a,c):
            member.evaluate("fetchInbox()")
            pw.expect(member.locator("#messages .in").last).to_contain_text("私密群消息")
            assert member.evaluate("lanPrivacy.level(currentFriend())") == "high"
        second_alice.evaluate("fetchInbox()")
        assert not second_alice.evaluate("state.groups?.length || state.messages.length")
        assert not server.relay.store.peek_mail("alice",second_alice.evaluate("state.profile.device"))
        browser.close()
