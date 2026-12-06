"""LAN clients use the same encrypted transport and locally enforce chat privacy."""

from v2.lan.test_host import lan
from v2.lan.test_sync import peers, send


def test_chat_privacy_and_previews(peers):
    sender, recipient = peers
    send(sender, "ordinary preview")
    recipient.evaluate("fetchInbox()")
    assert "ordinary preview" in recipient.locator(".contact small").inner_text()
    sender.locator("#chat-details").click()
    sender.locator("#conversation-privacy").select_option("high", timeout=2500)
    sender.locator("#apply-privacy").click()
    sender.locator("#details").wait_for(state="hidden")
    send(sender, "private message content")
    recipient.evaluate("fetchInbox()")
    for page in peers:
        assert "private message content" in page.locator("#messages").inner_text()
        assert "private message content" not in page.locator(".contact").inner_text()
        assert "私密" in page.locator(".contact").inner_text()
        page.reload()
        assert "private message content" not in page.locator(".contact").inner_text()
    recipient.locator(".contact").click()
    recipient.locator("#chat-details").click()
    recipient.locator("#conversation-privacy").select_option("low")
    recipient.locator("#apply-privacy").click()
    recipient.locator("#details").wait_for(state="hidden")
    assert "private message content" not in recipient.locator(".contact").inner_text()
    send(recipient, "next ordinary message")
    sender.evaluate("fetchInbox()")
    assert "next ordinary message" in recipient.locator(".contact small").inner_text()


def test_reply_search_and_local_delete(peers):
    a,b = peers
    send(a, "project check")
    b.evaluate("fetchInbox()")
    bubble = b.locator("#messages .bubble",has_text="project check")
    bubble.click(button="right")
    b.locator("#message-reply").click(timeout=2000)
    send(b, "looks good")
    a.evaluate("fetchInbox()")
    assert "project check" in a.locator("#messages .in blockquote").inner_text()
    a.locator("#chat-details").click()
    a.locator("#search-chat").click()
    a.locator("#history-query").fill("looks good")
    assert "looks good" in a.locator("#history-results").inner_text()
    a.locator("#history-search .close").click()
    a.locator("#messages .in .bubble").click(button="right")
    a.locator("#message-delete").click()
    a.locator("#confirm-local-delete").click()
    a.reload()
    a.locator(".contact").click()
    assert a.locator("#messages .in").count() == 0
    assert b.locator("#messages .out").count() == 1
