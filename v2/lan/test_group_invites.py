"""Admission deadlines and idempotent delivery after a lost confirmation."""

from v2.lan.test_groups_browser import decide
from v2.lan.test_host import lan
from v2.lan.test_sync import peers


def test_expired_and_retried_group_decisions(peers):
    a, b = peers
    a.evaluate("() => lanGroups.change(null,'延期讨论',['bobby'])")
    b.evaluate("fetchInbox()")
    b.locator("#group-requests-button").click()
    b.evaluate("""() => {const cutoff=state.groupInvites[0].invite.expires; Date.now=()=>cutoff}""")
    b.get_by_role("button", name="同意入群", exact=True).click()
    b.locator("#group-request-error").get_by_text("邀请已过期，请重新邀请").wait_for()
    assert '已过期' in b.locator("#group-requests-list").inner_text()
    assert not b.get_by_role("button",name="同意入群",exact=True).count()
    assert not b.evaluate("state.groups?.length || 0")
    b.reload()
    # A reply reaches the relay but its HTTP response is lost. The pending
    # decision is durable and reuses the same ciphertext after reload.
    b.evaluate("""() => {const original=window.fetch; window.fetch=async (...args)=>{
        const response=await original(...args);
        if (!window.lostDecision && String(args[0]).endsWith('/directory/envelopes') &&
            JSON.parse(args[1].body).kind==='group_meta') {
            window.lostDecision=response.status; await response.text(); throw TypeError('response lost');
        }
        return response;
    }}""")
    decide(b,"延期讨论","同意入群")
    assert b.evaluate("window.lostDecision") == 201
    a.evaluate("fetchInbox()")
    assert a.evaluate("state.groups[0].chain.length") == 2
    b.reload()
    b.evaluate("fetchInbox()")
    a.evaluate("fetchInbox()")
    assert a.evaluate("state.groups[0].chain.length") == 2
    assert b.evaluate("state.groups[0].chain.at(-1).members") == ["alice","bobby"]


def test_interrupted_creation_restores_only_pending_invites(peers):
    a, b = peers
    a.evaluate("""() => {const original=window.fetch; window.fetch=async (...args)=>{
        const response=await original(...args);
        if (String(args[0]).endsWith('/groups/advance')) {
            await response.text(); throw TypeError('lost creation reply');
        }
        return response;
    }}""")
    assert a.evaluate("""async () => {
        try { await lanGroups.change(null,'重试建群',['bobby']); return false; }
        catch {return state.groupUpdates.length === 1;}
    }""")
    a.reload()
    a.evaluate("fetchInbox()")
    b.evaluate("fetchInbox()")
    assert a.evaluate("state.groups.map(g=>g.chain.at(-1).members)") == [["alice"]]
    assert b.evaluate("state.groupInvites.map(r=>r.status)") == ["invited"]
    assert not b.evaluate("state.groups?.length || 0")
