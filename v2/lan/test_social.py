import base64
import hashlib
import time

import pytest

from v2.lan.pairing import LanMailbox
from v2.lan.test_host import lan
from v2.lan.test_sync import peers
from v2.relay.relay import ApiError, Relay


def test_social_audience_requires_both_device_verifications_and_survives_cleanup(tmp_path):
    path = str(tmp_path / "test.sqlite3")
    store = LanMailbox(path)
    relay = Relay(store)
    a, b, second, c = ("alice","phone"), ("bobby","phone"), ("bobby","desktop"), ("carol","tablet")
    for who in (a,b,second,c):
        key = hashlib.sha256(":".join(who).encode()).digest()
        relay.register_device(dict(username=who[0],device=who[1],identity_key=base64.b64encode(key).decode()))
    def read(who, action, **body):
        return store.social.request("GET",action,who,body)
    def write(who, action, **body):
        return store.social.request("POST",action,who,body)
    def posts(who):
        return read(who,"feed")["moments"]
    try:
        write(a,"profile",display_name="廊下",avatar="preset:2",bio="校友")
        write(a,"post",body="回学校啦",visibility="friends")
        write(a,"post",body="仅自己",visibility="private")
        assert read(c,"search",q="廊下")["users"][0]["bio"] == "校友"
        privacy = dict(show_online=False,searchable=False,require_approval=False,moments_visibility="three_days")
        write(a,"privacy",**privacy)
        assert not read(c,"search",q="廊下")["users"]
        with pytest.raises(ApiError):
            store.social.require_directory(c,"alice")
        write(a,"request",peer="bobby",greeting="同学")
        write(b,"approve",peer="alice")
        assert not posts(b)
        invite = {"id":"e"*64,"proof":"x"*192,"target":":".join(b),"targetKey":store._card(b,"")["fingerprint"]}
        store.pairing("create",a,invite)
        store.pairing("claim",b,invite)
        store.pairing("ack",b,invite)
        assert not posts(b)
        store.pairing("ack",a,invite)
        assert not read(b,"state")["requests"]
        with store.conn:
            store.conn.execute("DELETE FROM pair_invites")
        store.conn.close()
        store = LanMailbox(path)
        assert len(posts(a))==2 and not posts(second) and not posts(c)
        [post] = posts(b)
        assert post["body"]=="回学校啦" and post["display_name"]=="廊下"
        for viewer in (second,c):
            with pytest.raises(ApiError):
                write(viewer,"comment",id=post["id"],body="hidden")
        with pytest.raises(ApiError):
            write(b,"delete",id=post["id"])
        write(b,"like",id=post["id"],liked=True)
        write(b,"like",id=post["id"],liked=True)
        write(b,"comment",id=post["id"],body="欢迎")
        assert posts(b)[0]["likes"]==["bobby"] and posts(b)[0]["comments"][0]["body"]=="欢迎"
        with store.conn:
            store.conn.execute("UPDATE social_posts SET created=?", (time.time()-4*86400,))
        assert not posts(b)
        write(a,"privacy",**{**privacy,"moments_visibility":"friends"})
        assert posts(b)
        def enqueue():
            store.enqueue(dict(envelope_id="opaque",sender="alice:phone",sender_username="alice",
                               recipient_username="bobby",recipient_device="phone",ciphertext="YWJj"))
        enqueue()
        write(b,"block",peer="alice")
        assert not posts(b) and not store.peek_mail(*b)
        with pytest.raises(ApiError):
            enqueue()
        with pytest.raises(ApiError):
            store.pairing("create",a,invite)
        write(b,"unblock",peer="alice")
        assert not posts(b)
        with pytest.raises(ApiError):
            enqueue()
        write(a,"delete",id=post["id"])
        assert len(posts(a))==1
    finally:
        store.conn.close()


def test_moments_profile_and_block_from_browser(peers):
    a,b = peers
    image = a.evaluate("""() => { const canvas=document.createElement('canvas');canvas.width=canvas.height=24;
        const ctx=canvas.getContext('2d');ctx.fillStyle='#369';ctx.fillRect(0,0,24,24);
        return canvas.toDataURL('image/png').split(',')[1]; }""")
    photo = {"name":"campus.png","mimeType":"image/png","buffer":base64.b64decode(image)}
    for page in peers:
        page.locator("#open-menu").click()
    a.locator("[data-pane=settings]").click()
    a.locator("#open-profile").click()
    a.locator("#social-name").fill("林同学")
    a.locator("#social-bio").fill("图书馆见")
    a.locator("#avatar-photo").set_input_files(photo)
    a.locator("#profile-editor button").click()
    a.get_by_text("资料已保存",exact=True).wait_for()
    a.locator("#social-online").uncheck()
    a.locator("#social-searchable").uncheck()
    a.locator("#privacy-editor button").click()
    a.get_by_text("隐私设置已保存",exact=True).wait_for()
    a.locator("#social-profile .close").click()
    a.locator("#side-back").click()
    a.locator("#open-menu").click()
    a.locator("#open-moments").click()
    a.locator("#moment-body").fill("周末回校")
    a.locator("#moment-image").set_input_files(photo)
    a.locator("#moment-editor button").click()
    a.locator("#moment-feed article",has_text="周末回校").wait_for()
    a.locator("#moment-body").fill("私人日记")
    a.locator("#moment-visibility").select_option("private")
    a.locator("#moment-editor button").click()
    a.locator("#moment-feed article",has_text="私人日记").wait_for()
    b.locator("#open-moments").click()
    item = b.locator("#moment-feed article",has_text="周末回校")
    item.get_by_role("heading",name="林同学").wait_for()
    item.get_by_alt_text("动态配图").wait_for()
    assert item.locator("img").evaluate_all("(imgs)=>imgs.length===2 && imgs.every(i=>i.complete && i.naturalWidth>0)")
    assert b.locator("#moment-feed article").count()==1
    item.get_by_role("button",name="赞",exact=True).click()
    item.get_by_role("button",name="取消赞").wait_for()
    item.get_by_label("评论内容").fill("周末见")
    item.get_by_role("button",name="评论",exact=True).click()
    item.get_by_text("bobby · 周末见").wait_for()
    a.locator("#refresh-moments").click()
    a.locator("#moment-feed").get_by_text("bobby · 周末见").wait_for()
    a.on("dialog",lambda dialog: dialog.accept())
    a.locator("#moment-feed article",has_text="周末回校").get_by_role("button",name="删除动态").click()
    a.locator("#moment-feed article",has_text="周末回校").wait_for(state="detached")
    a.locator("#social-moments .close").click()
    a.locator("#chat-details").click()
    a.locator("#block-friend").click()
    a.locator("#details").wait_for(state="hidden")
    b.evaluate("fetchInbox()")
    assert b.evaluate("!state.friends.some(f=>f.username==='alice')")
    a.locator("[data-pane=contacts]").click()
    a.locator("#open-people").click()
    a.locator("#people-blocked").get_by_text("bobby",exact=True).wait_for()
    a.locator("#people-blocked").get_by_role("button",name="取消拉黑").click()
    a.locator("#people-blocked button").wait_for(state="detached")
    a.locator("#people-query").fill("bobb")
    a.locator("#people-search button").click()
    a.get_by_label("验证消息").fill("周末同学会")
    a.get_by_role("button",name="发送申请").click()
    a.get_by_text("等待对方同意").wait_for()
    b.locator("#social-moments .close").click()
    b.locator("[data-pane=contacts]").click()
    b.locator("#open-people").click()
    b.get_by_text("周末同学会").wait_for()
    b.get_by_role("button",name="拒绝",exact=True).click()
    b.get_by_text("申请未通过").wait_for()
    a.locator("#refresh-people").click()
    a.get_by_role("button",name="再次申请").click()
    a.get_by_text("等待对方同意").wait_for()
    b.locator("#refresh-people").click()
    b.get_by_role("button",name="同意",exact=True).click()
    b.get_by_role("button",name="核验设备").click()
    b.locator("#target-pin").get_by_text(a.evaluate("state.profile.fingerprint"),exact=True).wait_for()
    assert b.evaluate("!state.friends.some(f=>f.username==='alice')")
    b.locator("#generate-code").click()
    b.locator("#issued-code").wait_for()
    code = b.locator("#issued-code").input_value()
    a.locator("#social-people .close").click()
    a.locator("#new-chat").click()
    a.locator("#invite").fill(code)
    a.locator("#add-friend-form button").click()
    a.locator("#pair").wait_for(state="hidden")
    b.evaluate("fetchInbox()")
    assert b.evaluate("state.friends.some(f=>f.username==='alice')")
    assert a.evaluate("state.friends.some(f=>f.username==='bobby')")
