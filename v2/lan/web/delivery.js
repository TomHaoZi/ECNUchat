'use strict';

const lanDelivery = (() => {
  let lastRaw, changesQueued = false, calls;
  function remember(raw) { lastRaw = raw; }
  function lock(name, run) {
    return navigator.locks ? navigator.locks.request(STORE_KEY + '-' + name, run) : run();
  }
  function synchronize() {
    const raw = localStorage.getItem(STORE_KEY);
    if (raw === lastRaw) return;
    const saved = JSON.parse(raw);
    if (!saved?.profile || saved.profile.device !== lanProfile.device ||
        saved.profile.fingerprint !== state.profile?.fingerprint) throw Error('本机身份已变化，请刷新页面');
    // Async directory and upload callbacks hold contact references. Keep the
    // objects for contacts still present, but replace their entire contents.
    for (const list of ['friends','groups','threads']) {
      saved[list] = (saved[list] || []).map(item => {
        const old = state[list]?.find(f => f.username === item.username);
        if (!old) return item;
        for (const key of Object.keys(old)) delete old[key];
        return Object.assign(old,item);
      });
    }
    const previousSettings = state.conversationSettings;
    state = saved;
    remember(raw);
    lanPrivacy.reconcile(previousSettings,saved.conversationSettings);
  }
  function write(run) { return lock('state', () => { synchronize(); return run(); }); }
  function textDraft(peer,text) {
    const now = Date.now();
    state.pendingTexts = (state.pendingTexts || []).filter(d => now-d.created < 7*86400000);
    const privacy = lanPrivacy.level(peer);
    let draft = state.pendingTexts.find(d => d.peer === peer && d.text === text && (d.privacy || 'low') === privacy);
    if (!draft) {
      draft = {peer,text,privacy,id:crypto.randomUUID(),created:now,wire:{}};
      state.pendingTexts.push(draft);
    }
    return draft;
  }
  window.addEventListener('storage', e => {
    if (e.key !== STORE_KEY || changesQueued || !e.newValue) return;
    changesQueued = true;
    withRatchet(() => { renderAll(); }).catch(() => {}).finally(() => { changesQueued = false; });
  });

  function stage(env, row) {
    const ids = state.inboxAcks ||= [];
    if (row) {
      row.inboxId = env.envelope_id;
      row.unread = document.hidden || row.peer !== lanChat.peer;
    }
    const undoPrivacy = row && lanPrivacy.stage(row);
    ids.push(env.envelope_id);
    if (row) state.messages.push(row);
    return () => { ids.pop(); if (row) state.messages.pop(); undoPrivacy?.(); };
  }
  function record(env, row) {
    const undo = stage(env,row);
    try { persist(); } catch (e) { undo(); throw e; }
  }
  function messageRow(env, text, tag, privacy) {
    const file = env.kind === 'file' ? lanMedia.parse(text,env.attachment_id) : null;
    return {peer:env.sender_username, dir:'in', from_device:env.sender_device,
      to_device:state.profile.device, ts:Date.parse(env.timestamp) || Date.now(), tag,
      text:file ? lanMedia.label(file) : text, privacy, ...(file ? {attachment:file} : {})};
  }
  async function consume(env) {
    let signal;
    await withRatchet(async () => {
      if (state.inboxAcks?.includes(env.envelope_id)) return;
      try {
        if (env.message_type === 'pq_ack_v1') {
          await receivePqReceipt(env);
          record(env);
          return;
        }
        await decryptRelayEnvelope(env, async (text,tag,privacy,thread) => {
          if (thread) {
            const entry = lanThreads.receive(env,thread,privacy);
            let undo;
            try {
              const row = env.kind === 'thread_init'
                ? (entry.created ? lanThreads.systemRow(entry.thread,'对方创建了这个聊天','in',env.sender.split(':')[1],tag) : null)
                : messageRow(env,text,tag,privacy);
              if (row) row.peer = entry.thread.username;
              undo = stage(env,row);
            } catch (e) { entry.undo(); throw e; }
            return () => { undo(); entry.undo(); };
          }
          if (env.kind === 'thread_init') throw Error('创建单聊缺少已认证的线程信息');
          if (env.kind === 'group_meta') {
            const group = await lanGroups.receive(env,text,tag);
            const undo = stage(env,group.row);
            return () => { undo(); group.undo?.(); };
          }
          if (env.kind === 'call') signal = JSON.parse(text);
          return stage(env,env.kind === 'call' ? null : messageRow(env,text,tag,privacy));
        });
      } catch (e) {
        if (e.storageFailure || e.transportFailure || e.name === 'QuotaExceededError' ||
            e.status === 401 || e.status === 429 || e.status >= 500) {
          signal = null; throw e;
        }
        signal = null;
        record(env,{peer:env.sender_username,dir:'in',from_device:env.sender_device,to_device:state.profile.device,
          ts:Date.now(),tag:'DECRYPT FAILED',text:'消息未能解密'});
      }
    });
    if (signal && voice && knownVoiceDevice(env.sender_username,env.sender_device)) {
      // An answer/ICE/hangup may have been fetched by another tab of this
      // device. The voice controller validates peer and call ID before use.
      if (signal.type !== 'call-invite') calls?.postMessage({sender:env.sender,signal});
      await voice.receive(env.sender,signal);
    }
  }
  function connectCalls() {
    if (typeof BroadcastChannel !== 'function') return;
    calls = new BroadcastChannel(STORE_KEY+'-calls');
    calls.onmessage = ({data}) => {
      if (data?.signal && data.signal.type !== 'call-invite' && typeof data.sender === 'string' && knownVoiceDevice(...data.sender.split(':'))) {
        voice?.receive(data.sender,data.signal).catch(() => {});
      }
    };
  }
  async function acknowledge() {
    await withRatchet(async () => {
      const ids = state.inboxAcks?.slice(0,64);
      if (!ids?.length) return;
      await relayJson('/v1/inbox/ack',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ids})});
      state.inboxAcks = state.inboxAcks.filter(id => !ids.includes(id));
      persist();
    });
  }
  return {remember,write,poll:fn => lock('inbox',() => fn()),consume,acknowledge,connectCalls,textDraft};
})();
