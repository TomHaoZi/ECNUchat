'use strict';

const lanMessageActions = (() => {
  const el = id => document.getElementById(id);
  let active, quote, reading;
  function author(row) { return row.dir === 'out' ? state.profile.username : row.fromUser || row.peer.split('#')[0]; }
  function cancelReply() { quote = null; el('reply-bar').hidden = true; el('reply-snippet').textContent = ''; }
  function compose(text, peer) {
    if (!quote || quote.peer !== peer) return text;
    const excerpt = quote.private && lanPrivacy.level(peer) !== 'high' ? '私密消息' : quote.text;
    return '回复 '+quote.author+'：「'+excerpt+'」\n'+text;
  }
  function match(row, target) {
    if (row.peer !== target.peer || row.dir !== target.dir) return false;
    if (target.localMessageId) return row.localMessageId === target.localMessageId;
    if (target.inboxId) return row.inboxId === target.inboxId;
    return row.ts === target.ts && row.text === target.text && row.from_device === target.from_device;
  }
  function open(row) {
    active = row; el('confirm-local-delete').hidden = true;
    el('message-actions').showModal();
  }
  function bind(bubble, row) {
    bubble.tabIndex = 0;
    bubble.addEventListener('contextmenu',event => { event.preventDefault(); open(row); });
    bubble.addEventListener('keydown',event => {
      if (event.target === bubble && (event.key === 'Enter' || event.key === 'ContextMenu')) {event.preventDefault();open(row);}
    });
    let timer, x, y;
    const reset = () => clearTimeout(timer);
    bubble.addEventListener('pointerdown',event => {
      if (event.pointerType !== 'touch' || event.target.closest('button,video,audio')) return;
      x=event.clientX; y=event.clientY; timer=setTimeout(() => {if (!el('message-actions').open) open(row);},550);
    });
    bubble.addEventListener('pointermove',event => {if (Math.abs(event.clientX-x)+Math.abs(event.clientY-y)>12) reset();});
    for (const name of ['pointerup','pointercancel','pointerleave']) bubble.addEventListener(name,reset);
    const parts = !row.attachment && /^回复 ([^：\n]+)：「(.*?)」\n([\s\S]*)$/u.exec(row.text);
    if (parts) {
      const quoted = document.createElement('blockquote');
      quoted.textContent = parts[1]+' · '+parts[2];
      bubble.replaceChildren(quoted,document.createTextNode(parts[3]));
    }
  }
  el('message-copy').onclick = async () => {
    try { await navigator.clipboard.writeText(active.text); el('message-actions').close(); }
    catch { lanChat.notify('浏览器未允许复制'); }
  };
  el('message-reply').onclick = () => {
    const flat = Array.from(active.text.trim().replace(/\s+/gu,' '));
    quote = {peer:active.peer,author:author(active),private:active.privacy === 'high' || lanPrivacy.forMedia(active.peer,active.attachment)==='high',
      text:flat.slice(0,80).join('')+(flat.length>80?'…':'')};
    el('reply-snippet').textContent = '回复 '+quote.author+' · '+quote.text;
    el('reply-bar').hidden=false; el('message-actions').close(); el('message-text').focus();
  };
  el('cancel-reply').onclick = cancelReply;
  el('message-delete').onclick = () => { el('confirm-local-delete').hidden = false; };
  el('confirm-local-delete').onclick = async () => {
    const target = active;
    try {
      await withRatchet(() => {
        const previous = state.messages;
        state.messages = previous.map(row => {
          if (!match(row,target)) return row;
          const {attachment, ...marker} = row;
          return {...marker,text:'',locallyDeleted:true,unread:false};
        });
        try { persist(); } catch (error) {state.messages = previous; throw error;}
        renderAll();
      });
      el('message-actions').close();
    } catch (error) { lanChat.notify('本机记录删除失败：'+error.message); }
  };
  function markRead(peer) {
    if (!peer || reading || document.hidden || !state.messages.some(m => m.peer === peer && m.unread)) return;
    reading = true;
    withRatchet(() => {
      if (lanChat.peer !== peer || document.hidden) return;
      const rows = state.messages.filter(m => m.peer === peer && m.unread);
      if (!rows.length) return;
      rows.forEach(m => {delete m.unread;});
      try {persist();} catch (error) {rows.forEach(m => {m.unread=true;});throw error;}
      renderFriends();
    }).catch(e=>lanChat.notify(e.message)).finally(()=>{reading=false;});
  }
  document.addEventListener('visibilitychange',()=>{if (!document.hidden) markRead(lanChat.peer);});
  return {bind,compose,cancelReply,markRead};
})();
