'use strict';

// A conversation key identifies local history. Device addresses and ratchet
// sessions always use the paired contact's actual username.
const lanThreads = (() => {
  const el = id => document.getElementById(id);
  const contact = f => f?.tid ? state.friends.find(p => p.username === f.peer) : f;
  const visible = () => (state.threads || []).filter(t => contact(t));
  const find = key => visible().find(t => t.username === key);
  function validTitle(title) {
    return typeof title === 'string' && title === title.trim() && title.length > 0 && [...title].length <= 64 &&
      !/[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/.test(title);
  }
  function install(peer,tid,title) {
    const thread = {username:peer+'#'+tid,peer,tid,title};
    (state.threads ||= []).push(thread);
    return thread;
  }
  function receive(env,metadata,privacy) {
    // Only the ratchet's decrypted and authenticated inner fields reach here.
    const sender = env.sender.split(':')[0], {tid,title} = metadata;
    if (!/^[a-f0-9]{32}$/.test(tid) || !validTitle(title)) throw Error('单聊标识或名称无效');
    const existing = find(sender+'#'+tid);
    if (existing && existing.title !== title) throw Error('单聊名称与本机记录不符');
    const thread = existing || install(sender,tid,title);
    const undoPrivacy = privacy === 'high' ? lanPrivacy.stage({peer:thread.username,privacy}) : null;
    return {thread,created:!existing,undo:() => {
      undoPrivacy?.();
      if (!existing) state.threads = state.threads.filter(t => t !== thread);
    }};
  }
  function systemRow(thread,text,dir,device,tag) {
    return {peer:thread.username,dir,system:true,text,ts:Date.now(),tag,
      from_device:dir==='out' ? state.profile.device : device, to_device:dir==='out' ? device : state.profile.device};
  }
  async function announce(key) {
    return withRatchet(async () => {
      const thread = find(key);
      if (!thread?.announce) return;
      const draft = thread.announce;
      await sendWithDirectory(thread,'','thread_init',null,(device,tag) => {
        const row = systemRow(thread,'聊天已创建','out',device,tag);
        row.localMessageId = draft.id;
        state.messages.push(row);
        try { persist(); } catch (e) { state.messages.pop(); throw e; }
      },draft);
      delete thread.announce;
      try { persist(); } catch (e) { thread.announce = draft; throw e; }
      renderAll();
    });
  }
  async function create(peer,title,privacy) {
    const key = await withRatchet(() => {
      if (!routableDevices(state.friends.find(f => f.username === peer)).length) throw Error('请先核验联系人设备');
      const n = (state.threads || []).filter(t=>t.peer===peer).length;
      title = title.trim() || (n ? peer+' · '+(n+1) : peer);
      if (!validTitle(title)) throw Error('聊天名称须为 1 至 64 个字符');
      const t = install(peer,crypto.randomUUID().replace(/-/g,''),title);
      t.announce = {id:crypto.randomUUID(),wire:{}};
      const undo = lanPrivacy.stage({peer:t.username,privacy});
      try { persist(); } catch (e) {
        state.threads = state.threads.filter(item => item !== t); undo?.(); throw e;
      }
      return t.username;
    });
    el('thread-editor').close();
    lanChat.openConversation(key);
    try { await announce(key); }
    catch (e) { lanChat.notify('创建通知尚未发完，可点聊天标题下的“重新通知”重试。'+e.message); }
    return key;
  }
  el('new-thread').onclick = () => {
    const choices = state.friends.filter(f=>routableDevices(f).length);
    el('thread-person').replaceChildren(...choices.map(f=>new Option(lanSocial.card(f.username).display_name+' · '+f.username,f.username)));
    el('thread-submit').disabled = !choices.length;
    el('thread-error').textContent = choices.length ? '' : '请先配对一位联系人';
    el('thread-title').value = ''; el('thread-level').value = 'low';
    el('thread-editor').showModal();
  };
  el('thread-form').onsubmit = async e => {
    e.preventDefault();
    if (el('thread-submit').disabled) return;
    el('thread-submit').disabled = true;
    try { await create(el('thread-person').value,el('thread-title').value,el('thread-level').value); }
    catch (err) { el('thread-error').textContent = err.message; }
    finally { el('thread-submit').disabled = false; }
  };
  el('retry-thread').onclick = async () => {
    const key = lanChat.peer; el('retry-thread').disabled = true;
    try { await announce(key); } catch (e) { lanChat.notify('通知未完成：'+e.message); }
    finally { el('retry-thread').disabled = false; }
  };
  return {contact,visible,find,receive,systemRow};
})();
