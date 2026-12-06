"""A host reset must preserve private mail, including a ratchet started by a group invite."""

import json
import sqlite3
from contextlib import closing

import pytest

from v2.lan.group_heads import reset_groups
from v2.lan.host import main
from v2.lan.pairing import LanMailbox
from v2.lan.test_host import lan
from v2.lan.test_sync import peers, received, send
from v2.relay.relay import ApiError


def test_group_reset_reconnect_preserves_dm(peers, lan, tmp_path):
    a, b = peers
    a.evaluate("lanGroups.change(null,'旧群',['bobby'])")
    original = lan[0].relay.store.peek_mail(*b.evaluate("[lanProfile.user,lanProfile.device]"))[0]
    other = a.context.new_page()
    other.goto(a.url)
    send(a, "private after invite")
    a.evaluate("""async () => {
        const group = state.groups[0].username, direct = 'bobby#'+'a'.repeat(32);
        await withRatchet(() => {
            state.threads=[{username:direct,peer:'bobby',title:'私聊',tid:'a'.repeat(32)}];
            state.messages.push({peer:group,text:'group history',attachment:{id:'group-file'}},
                                {peer:direct,text:'private thread history'});
            state.pendingTexts.push({peer:group,text:'group draft'},{peer:direct,text:'private draft'});
            state.conversationSettings={['conv/'+group]:{pinned:true},['conv/'+direct]:{pinned:true}};
            persist();
        });
        const conn = await new Promise((ok,fail) => {const r=indexedDB.open(STORE_KEY+'-media',1);
            r.onupgradeneeded=()=>{r.result.createObjectStore('drafts');r.result.createObjectStore('chunks')};
            r.onsuccess=()=>ok(r.result);r.onerror=()=>fail(r.error)});
        await new Promise((ok,fail) => {const tx=conn.transaction(['drafts','chunks'],'readwrite');
            tx.objectStore('drafts').put({m:{id:'orphan-group-file'}},'#old-draft');
            tx.objectStore('drafts').put({m:{id:'direct-file'}},direct);
            for (const id of ['group-file','orphan-group-file','direct-file']) tx.objectStore('chunks').put('cipher',[id,0]);
            tx.oncomplete=ok;tx.onabort=()=>fail(tx.error)});
        conn.close();
    }""")
    # Simulate the offline transaction at an idle request boundary on this
    # isolated host. The live CLI additionally requires the host to stop.
    with closing(sqlite3.connect(tmp_path / "mailbox.sqlite3")) as db:
        report = reset_groups(db)
    assert report["groups"] == 1 and report["retired_envelopes"] == 1
    # A stale page's normal inbox poll refreshes it, and the second tab
    # receives the migration notification without polling or manual reload.
    a.evaluate("void fetchInbox()")
    b.evaluate("void fetchInbox()")
    for page in (a, b, other):
        page.locator('meta[name="ecnu-lan-device"][data-group-epoch="1"]').wait_for(state="attached")
        page.locator("#new-chat").wait_for()
        assert page.evaluate("state.groupEpoch") == 1
        assert not page.evaluate("state.groups?.length || state.groupInvites?.length || 0")
        assert page.evaluate("state.friends.length") == 1
    assert b.evaluate("""async () => (await fetch('/v1/inbox?recipient='+meAddress(),
        {headers:{'X-ECNU-Device':lanProfile.device,'X-ECNU-Group-Consent':'2'}})).status""") == 401
    assert a.evaluate("""async old => {
        const directory=await relayJson('/v1/directory?username=bobby');
        try {
            await relayJson('/v1/directory/envelopes',{method:'POST',headers:{'Content-Type':'application/json',
                'X-ECNU-Group-Consent':'2','X-Directory-Version':directory.version},body:JSON.stringify(old)});
        } catch(e) {return e.code;}
    }""", original) == "GROUP_DISSOLVED"
    b.evaluate("fetchInbox()")
    assert received(b) == ["private after invite"]
    assert not b.evaluate("state.groupInvites?.length")
    b.locator(".contact").click()
    send(b,"reply after reset")
    a.evaluate("fetchInbox()")
    assert a.evaluate("state.messages.map(m=>m.text)") == ["private after invite","private thread history","reply after reset"]
    assert a.evaluate("state.pendingTexts.map(d=>d.text)") == ["private draft"]
    assert a.evaluate("Object.keys(state.conversationSettings)") == ["conv/bobby#"+"a"*32]
    assert a.evaluate("""async () => {
        const conn = await new Promise(ok => {const r=indexedDB.open(STORE_KEY+'-media');r.onsuccess=()=>ok(r.result)});
        const tx=conn.transaction(['drafts','chunks']);
        const keys=await Promise.all(['drafts','chunks'].map(name=>new Promise(ok=>{
            const r=tx.objectStore(name).getAllKeys();r.onsuccess=()=>ok(r.result)})));
        conn.close();return keys;
    }""") == [["bobby#"+"a"*32],[["direct-file",0]]]
    a.evaluate("lanGroups.change(null,'新群',['bobby'])")
    b.evaluate("fetchInbox()")
    assert b.evaluate("state.groupInvites.map(r=>r.invite.title)") == ["新群"]
    assert other.evaluate("state.groupEpoch") == report["epoch"]


def test_cli_requires_existing_offline_mailbox(tmp_path, monkeypatch):
    monkeypatch.setattr("sys.argv", ["host", "--state", str(tmp_path), "reset-groups"])
    with pytest.raises(SystemExit):
        main()
    assert not (tmp_path / "mailbox.sqlite3").exists()


def test_cli_refuses_running_host(lan, tmp_path, monkeypatch):
    monkeypatch.setattr("sys.argv", ["host", "--state", str(tmp_path), "reset-groups"])
    with pytest.raises(SystemExit):
        main()
    assert lan[0].relay.store.group_heads.epoch() == 0


def test_reset_removes_proven_group_files_atomically(tmp_path, monkeypatch, capsys):
    path = tmp_path / "mailbox.sqlite3"
    store = LanMailbox(str(path))
    owner, reader = "alice:one", "bobby:two"
    genesis = {"id":"4"*32, "parent":"", "head":"1"*64}
    with closing(store.conn) as db:
        store.group_heads.advance(genesis,owner)
        for i, name in enumerate(["new-group", "legacy-group", "ambiguous", "private", "mixed"]):
            blob = str(i)*32
            store.attachments.begin(blob,owner,0,group=name!="private")
            store.attachments.put(blob,owner,0,bytes(28))
            store.enqueue(dict(envelope_id=name, sender=owner, recipient=reader, recipient_username="bobby",
                               recipient_device="two", kind="file" if name=="private" else "group_meta", attachment_id=blob))
        with db:
            db.execute("DELETE FROM file_scopes WHERE id IN (?,?)", ("1"*32,"2"*32))
            db.execute("INSERT INTO file_readers VALUES (?,?)", ("2"*32,"carol:acked"))
            store.attachments.grant("4"*32,owner,"carol:acked")
            db.execute("CREATE TRIGGER stop_reset BEFORE INSERT ON group_reset BEGIN SELECT RAISE(ABORT,'rollback'); END")
        with pytest.raises(sqlite3.IntegrityError,match="rollback"):
            reset_groups(db)
        assert store.group_heads.epoch() == 0
        assert db.execute("SELECT count(*) FROM files").fetchone()[0] == 5
        assert db.execute("SELECT count(*) FROM group_heads").fetchone()[0] == 1
        db.execute("DROP TRIGGER stop_reset")
    monkeypatch.setattr("sys.argv", ["host", "--state", str(tmp_path), "reset-groups"])
    main()
    assert json.loads(capsys.readouterr().out) == dict(epoch=1,groups=1,retired_envelopes=4,removed_files=2)
    store = LanMailbox(str(path))
    with closing(store.conn) as db:
        for table in ("files","file_chunks","file_readers"):
            assert {r[0] for r in db.execute(f"SELECT DISTINCT id FROM {table}")} == {"2"*32,"3"*32,"4"*32}
        with pytest.raises(ApiError,match="这个群已解散"):
            store.group_heads.advance(genesis,owner)
