"""Named DMs share one verified contact transport but keep separate local histories."""

import json
import time

from v2.lan.test_host import lan
from v2.lan.test_media_browser import choose_attachment
from v2.lan.test_sync import peers, send


def test_private_and_ordinary_threads_route_text_files_and_voice(peers,lan):
    a,b = peers
    def create(title,privacy):
        a.locator("#open-menu").click()
        a.locator("#new-thread").click()
        a.locator("#thread-person").select_option("bobby")
        a.locator("#thread-title").fill(title)
        a.locator("#thread-level").select_option(privacy)
        a.locator("#thread-submit").click()
        a.locator("#peer-name").get_by_text(title,exact=True).wait_for()
        a.evaluate("ratchetWork")
    def open_thread(page,title,user):
        page.get_by_role("button",name=f"打开单聊 {title}（{user}）",exact=True).click()
    create("校友聚会","low")
    create("私密讨论","high")
    # A receiver learns both titles even if nobody has sent a text yet.
    store = lan[0].relay.store
    raw = json.dumps(store.peek_mail(*b.evaluate("[state.profile.username,state.profile.device]")),ensure_ascii=False)
    assert "私密讨论" not in raw and "校友聚会" not in raw
    b.evaluate("fetchInbox()")
    open_thread(b,"私密讨论","alice")
    b.locator("#messages").get_by_text("对方创建了这个聊天",exact=True).wait_for()
    assert b.evaluate("lanPrivacy.level(currentFriend())")== "high"
    send(a,"只给讨论组的私信")
    b.evaluate("fetchInbox()")
    b.locator("#messages .bubble",has_text="只给讨论组的私信").wait_for()
    send(b,"已收到私信")
    a.evaluate("fetchInbox()")
    a.locator("#messages .bubble",has_text="已收到私信").wait_for()
    open_thread(a,"校友聚会","bobby")
    open_thread(b,"校友聚会","alice")
    assert not b.locator("#messages .bubble").count() and b.evaluate("lanPrivacy.level(currentFriend())")=="low"
    send(a,"聚会地点")
    choose_attachment(a,{"name":"meeting.txt","mimeType":"text/plain","buffer":b"meeting"})
    a.locator("#confirm-file").click()
    a.locator("#messages .media-card",has_text="meeting.txt").wait_for()
    b.evaluate("fetchInbox()")
    b.locator("#messages .media-card",has_text="meeting.txt").wait_for()
    b.locator("#voice-mode").click()
    box = b.locator("#hold-talk").bounding_box()
    b.mouse.move(box["x"]+12,box["y"]+12)
    b.mouse.down()
    b.get_by_text("松开发送",exact=True).wait_for()
    time.sleep(.8)
    b.mouse.up()
    b.locator('#messages button[aria-label^="播放语音"]').wait_for()
    a.evaluate("fetchInbox()")
    a.locator('#messages button[aria-label^="播放语音"]').wait_for()
    b.reload()
    open_thread(b,"私密讨论","alice")
    assert "聚会地点" not in b.locator("#messages").inner_text() and not b.locator("#messages .media-card").count()
    assert b.evaluate("state.messages.filter(m=>m.peer==='alice').length")==0
    assert len(b.evaluate("Object.keys(state.sessions).filter(k=>!k.endsWith('/crossed'))"))==1


def test_lost_thread_announcement_response_retries_without_duplicate(peers):
    a,b = peers
    a.evaluate("""() => { const original = window.fetch; window.fetch = async (...args) => {
        const res = await original(...args);
        if (String(args[0]).endsWith('/directory/envelopes')) {
            await res.text(); throw new TypeError('response lost after delivery');
        }
        return res;
    }; }""")
    a.locator("#open-menu").click()
    a.locator("#new-thread").click()
    a.locator("#thread-title").fill("失联续传")
    a.locator("#thread-submit").click()
    a.locator("#retry-thread").wait_for()
    a.evaluate("ratchetWork")
    b.evaluate("fetchInbox()")
    b.get_by_role("button",name="打开单聊 失联续传（alice）").click()
    assert b.locator("#messages").get_by_text("对方创建了这个聊天",exact=True).count()==1
    a.reload()
    a.get_by_role("button",name="打开单聊 失联续传（bobby）").click()
    a.locator("#retry-thread").click()
    a.locator("#retry-thread").wait_for(state="hidden")
    b.evaluate("fetchInbox()")
    assert b.evaluate("state.threads.length")==1
    assert b.evaluate("state.messages.filter(m=>m.system && m.dir==='in').length")==1
