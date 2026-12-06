'use strict';

const lanPrivacy = (() => {
  const id = value => typeof value === 'string' ? value : value?.username;
  const key = value => 'conv/' + id(value);
  const prefs = value => state.conversationSettings?.[key(value)] || {};
  const level = value => prefs(value).privacy === 'high' ? 'high' : 'low';
  const forMedia = (value, media) => media?.privacy === 'high' ? 'high' : level(value);
  function change(peer, patch) {
    const options = state.conversationSettings ||= {};
    const k = key(peer), previous = options[k];
    options[k] = {...previous,...patch};
    // Historical protected content stays protected even if the conversation
    // is subsequently switched back to ordinary. Include older LAN records.
    const changed = [];
    if (patch.privacy === 'high' && previous?.privacy !== 'high') {
      options[k].protectedAt = crypto.randomUUID();
      for (const msg of state.messages) {
        if (msg.peer !== id(peer)) continue;
        for (const item of [msg, msg.attachment]) {
          if (item && item.privacy !== 'high') {
            changed.push([item,item.privacy]); item.privacy = 'high';
          }
        }
      }
    }
    return () => {
      if (previous) options[k] = previous; else delete options[k];
      for (const [item,old] of changed) item.privacy = old;
    };
  }
  function stage(row) {
    const isPrivate = row.privacy === 'high' || forMedia(row.peer,row.attachment) === 'high';
    if (!isPrivate) return;
    row.privacy = 'high';
    if (row.attachment) row.attachment.privacy = 'high';
    if (level(row.peer) === 'high') return;
    const undo = change(row.peer,{privacy:'high'});
    const stamp = prefs(row.peer).protectedAt;
    queueMicrotask(() => { if (prefs(row.peer).protectedAt === stamp) mediaChanged(row.peer); });
    return undo;
  }
  function mediaChanged(peer,raised=true) {
    lanComposer.privacyChanged?.(peer,raised).catch(error => lanChat.notify('本地媒体清理失败：'+error.message));
  }
  function reconcile(previous, current) {
    for (const k of new Set([...Object.keys(previous || {}),...Object.keys(current || {})])) {
      if (!k.startsWith('conv/')) continue;
      const before = previous?.[k], after = current?.[k];
      const raised = after?.protectedAt && after.protectedAt !== before?.protectedAt;
      if (raised || (before?.privacy === 'high') !== (after?.privacy === 'high')) {
        mediaChanged(k.slice(5),!!raised || after?.privacy === 'high');
      }
    }
  }
  async function update(peer, patch) {
    await withRatchet(() => {
      const undo = change(peer, patch);
      try { persist(); } catch (e) { undo(); throw e; }
      renderAll();
    });
  }
  function describe(peer, msg, fallback) {
    if (level(peer) === 'high' || msg?.privacy === 'high' || msg?.attachment?.privacy === 'high') return '私密会话';
    return msg?.tag === 'DECRYPT FAILED' ? '消息未能解密' : msg?.text || fallback;
  }
  const el = name => document.getElementById(name);
  function settings(peer) {
    el('conversation-privacy').value = level(peer);
    el('pin-chat').textContent = prefs(peer).pinned ? '取消置顶' : '置顶会话';
    el('mute-chat').textContent = prefs(peer).muted ? '取消静音' : '静音';
  }
  async function saveSetting(patch) {
    const peer = currentFriend();
    if (!peer) return;
    try {
      await update(peer,patch);
      el('details').close();
      if (patch.privacy) await lanComposer.privacyChanged?.(peer.username);
    } catch (error) { lanChat.notify('会话设置保存失败：'+error.message); }
  }
  el('apply-privacy').onclick = () => saveSetting({privacy:el('conversation-privacy').value});
  el('pin-chat').onclick = () => saveSetting({pinned:!prefs(currentFriend()).pinned});
  el('mute-chat').onclick = () => saveSetting({muted:!prefs(currentFriend()).muted});
  el('search-chat').onclick = () => {
    el('details').close();
    el('history-query').value = ''; el('history-results').replaceChildren();
    el('history-search').showModal(); el('history-query').focus();
  };
  el('history-query').oninput = () => {
    const q = el('history-query').value.trim().toLocaleLowerCase(), peer = currentFriend();
    const rows = q && peer ? state.messages.filter(m => m.peer === peer.username && m.text.toLocaleLowerCase().includes(q)) : [];
    const out = el('history-results'); out.replaceChildren();
    const seen = new Set();
    for (const row of rows.slice().reverse()) {
      if (row.localMessageId && seen.has(row.localMessageId)) continue;
      seen.add(row.localMessageId);
      const item = document.createElement('p'); item.textContent = row.text; out.append(item);
    }
    if (q && !rows.length) out.textContent = '没有找到匹配的消息';
  };
  return {level, forMedia, stage, describe, prefs, settings, reconcile};
})();
