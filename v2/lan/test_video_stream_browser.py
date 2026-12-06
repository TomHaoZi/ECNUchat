"""Local HTTPS receiver, native video decoder and real independently authenticated chunks."""

from v2.lan.test_host import lan
from v2.lan.test_media_browser import choose_attachment, media_pair
from v2.lan.video_fixture import make_seekable_video


def test_native_seek_capability_and_corruption(media_pair, tmp_path):
    pw, alice, bob, server = media_pair
    movie = tmp_path / "课堂录像.mp4"
    chunks = 12
    seek_time = make_seekable_video(movie, size_mib=chunks)
    alice.locator("#chat-details").click()
    alice.locator("#conversation-privacy").select_option("high")
    alice.locator("#apply-privacy").click()
    choose_attachment(alice, movie)
    alice.locator("#confirm-file").click()
    open_video = bob.get_by_role("button", name="查看 "+movie.name, exact=True)
    pw.expect(open_video).to_be_visible(timeout=45000)
    # Legacy v1 rows can identify videos solely by filename. Their ciphertext
    # and manifest keys are the same bytes used by the current sender.
    bob.evaluate("""async () => withRatchet(() => {
        delete state.messages.find(row => row.attachment).attachment.mime;
        persist();
    })""")
    bob.reload()
    bob.locator(".contact").click()
    other = bob.context.new_page()
    other.goto(bob.url)
    pw.expect(other.locator("#new-chat")).to_be_visible()
    reads, held, ranges = [], [], []
    tail_requests = []
    hold_tail = False

    def ciphertext(route):
        index = int(route.request.url.rsplit("/", 1)[1])
        reads.append(index)
        if hold_tail and index == chunks-1:
            tail_requests.append(route)
        elif 0 < index < chunks-1:
            held.append(route)  # A contiguous download could never finish.
        else:
            route.continue_()

    def record(response):
        if "/_local_video/" in response.url and response.status == 206:
            ranges.append((response.from_service_worker, response.headers))

    bob.route("**/v1/files/*/*", ciphertext)
    bob.on("response", record)
    open_video.click()
    video = bob.locator("#media-content video")
    pw.expect(video).to_be_visible(timeout=20000)

    def play_frame():
        assert video.evaluate("""v => new Promise(resolve => {
            const start = v.currentTime;
            let frame;
            const timer = setTimeout(() => finish(false),8000);
            function finish(result) {
                clearTimeout(timer); v.cancelVideoFrameCallback(frame); v.pause(); resolve(result);
            }
            function decoded(now,metadata) {
                if (metadata.mediaTime > start && v.videoWidth > 0) finish(true);
                else frame = v.requestVideoFrameCallback(decoded);
            }
            frame = v.requestVideoFrameCallback(decoded);
            v.play().catch(() => finish(false));
        })""")

    play_frame()
    assert reads[0] == 0 and chunks-1 not in reads
    worker = bob.context.service_workers[0]
    assert worker.evaluate("""() => [
        byteRange('bytes=2-7',10),byteRange('bytes=-2',10),byteRange(null,10),
        byteRange('bytes=10-',10),byteRange('bytes=5-2',10),byteRange('bytes=1-2,4-5',10)
    ]""") == [{"start":2,"end":7},{"start":8,"end":9},{"start":0,"end":9},None,None,None]
    url = video.evaluate("v => v.currentSrc")
    assert "/_local_video/" in url
    assert bob.evaluate("async url => (await fetch(url,{headers:{Range:'bytes=0-4'}})).status", url) == 404
    # The other logged-in tab owns the same E2EE identity. Even its native
    # video requests cannot resolve this tab's private in-memory capability.
    def denied(page,capability):
        with page.expect_response(lambda r: r.url == capability,timeout=10000) as response:
            result = page.evaluate("""src => new Promise(resolve => {
                const video = document.createElement('video');
                const timer = setTimeout(() => resolve('timed out'),8000);
                video.onerror = () => { clearTimeout(timer); resolve('denied'); };
                video.onloadeddata = () => { clearTimeout(timer); resolve('decoded'); };
                video.src = src;
            })""", capability)
        assert (result,response.value.status) == ("denied",404)

    denied(other,url)
    navigation = other.context.new_page()
    assert navigation.goto(url).status == 404
    navigation.close()

    def seek():
        video.evaluate("(v,time) => { v.currentTime = time; }", seek_time)

    seek()
    bob.wait_for_function("""time => {
        const v = document.querySelector('#media-content video');
        return v && !v.seeking && v.readyState >= 2 && Math.abs(v.currentTime-time) < 0.01;
    }""", arg=seek_time, timeout=20000)
    assert chunks-1 in reads
    play_frame()
    assert ranges and all(worker and head["cache-control"] == "no-store" for worker,head in ranges)
    assert any(int(head["content-range"].split()[1].split("-")[0]) >= (chunks-1)*1024**2
               for _,head in ranges)
    bob.locator("#media-view .close").click()
    denied(bob,url)
    # No ciphertext or decoded video bytes from this preview went to IndexedDB.
    assert bob.evaluate("""() => new Promise(resolve => {
        const req = indexedDB.open(STORE_KEY+'-media');
        req.onsuccess = () => {
            const db = req.result, count = db.transaction('chunks').objectStore('chunks').count();
            count.onsuccess = () => { db.close(); resolve(count.result); };
        };
    })""") == 0
    store = server.relay.store
    ident, final = store.conn.execute("SELECT id,data FROM file_chunks WHERE n=?", (chunks-1,)).fetchone()
    first = store.conn.execute("SELECT data FROM file_chunks WHERE id=? AND n=0", (ident,)).fetchone()[0]

    def pending_seek():
        open_video.click()
        pw.expect(video).to_be_visible(timeout=20000)
        capability = video.evaluate("v => v.currentSrc")
        with bob.expect_request(lambda req: req.url.endswith(f"/{ident}/{chunks-1}")):
            seek()
        return capability

    hold_tail = True
    revoked = pending_seek()
    other.locator(".contact").click()
    other.locator("#chat-details").click()
    other.locator("#conversation-privacy").select_option("low")
    other.locator("#apply-privacy").click()
    pw.expect(video).to_have_count(0)
    tail_requests.pop().continue_()
    denied(bob,revoked)
    hold_tail = False
    for damage, message in [(final[:-1]+bytes([final[-1]^1]), "完整性校验失败"),
                            (first, "完整性校验失败"), (final[:-1], "长度不符")]:
        with store._lock, store.conn:
            store.conn.execute("UPDATE file_chunks SET data=? WHERE id=? AND n=?", (damage,ident,chunks-1))
        open_video.click()
        pw.expect(video).to_be_visible(timeout=20000)
        seek()
        pw.expect(bob.locator("#media-status")).to_contain_text(message,timeout=15000)
        pw.expect(video).to_have_count(0)
        bob.locator("#media-view .close").click()
    # Revoke the receiver after its authenticated request starts but before
    # the relay authorizes the next encrypted chunk.
    other.close()
    with store._lock, store.conn:
        store.conn.execute("UPDATE file_chunks SET data=? WHERE id=? AND n=?", (final,ident,chunks-1))
    hold_tail = True
    pending_seek()
    server.relay.revoke_device("bobby",bob.evaluate("lanProfile.device"))
    with bob.expect_response(lambda r: r.url.endswith(f"/{ident}/{chunks-1}") and r.status == 401):
        tail_requests.pop().continue_()
    pw.expect(bob.locator("#login-user")).to_be_visible(timeout=10000)
    for route in held:
        route.abort()
    # Signing out in another tab revokes the sender's open player as well.
    settings = alice.context.new_page()
    settings.goto(alice.url)
    settings.locator("#open-menu").click()
    settings.locator("[data-pane=settings]").click()
    alice.get_by_role("button", name="查看 "+movie.name, exact=True).click()
    mine = alice.locator("#media-content video")
    pw.expect(mine).to_be_visible(timeout=20000)
    capability = mine.evaluate("v => v.currentSrc")
    settings.locator("#settings .logout").click()
    pw.expect(alice.locator("#login-user")).to_be_visible(timeout=10000)
    denied(alice,capability)
