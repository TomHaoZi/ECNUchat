'use strict';

// A roster is a chain of Ed25519 signatures over full member lists. The relay
// serializes concurrent additions by hash. It never supplies a trusted roster.
const lanGroups = (() => {
  const utf8 = new TextEncoder();
  const memberLimit = 8;
  const idPattern = /^[0-9a-f]{32}$/;
  const id = () => crypto.randomUUID().replace(/-/g,'');
  const find = username => state.groups?.find(group => group.username === username);
  const friend = username => state.friends.find(f => f.username === username);
  const last = chain => chain[chain.length-1];
  const members = group => last(group.chain).members;
  function validTitle(title) {
    return typeof title === 'string' && title === title.trim() && title.length > 0 && [...title].length <= 32 &&
      !title.startsWith('/') &&
      !/[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/.test(title);
  }
  function suggestedTitle(users) {
    const short = users.slice(0,3).join('、')+(users.length > 3 ? '等' : '');
    return [...short].slice(0,32).join('') || '群聊';
  }
  function bytes(s) {
    const fields = [s.id,s.title,s.epoch,s.parent,s.signer,s.device,s.publicKey,s.members];
    if (s.resetEpoch) fields.push(s.resetEpoch);
    return utf8.encode(JSON.stringify(s.v === 2 ? ['ECNUchat LAN approved group v2',...fields,s.admission || null] :
      ['ECNUchat LAN signed group v1',...fields]));
  }
  async function hash(data) {
    return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),
      n => n.toString(16).padStart(2,'0')).join('');
  }
  function pinned(user,device,fingerprint) {
    if (user === state.profile.username && device === state.profile.device) return fingerprint === state.profile.fingerprint;
    const f = friend(user);
    return !!f && (cachedDirectory(f)?.entries || []).some(e =>
      e.device === device && e.fingerprint === fingerprint && trustedEntry(f,e));
  }
  async function verify(chain, group) {
    if (!Array.isArray(chain) || !chain.length || chain.length > memberLimit) throw Error('群状态链长度无效');
    const founder = chain[0];
    // A new device can read an old group's signed prefix only as part of a
    // modern admission for its own account. Saved legacy membership stays valid.
    const joiningLegacy = !group && chain.some(s => s?.v === 2 && s.admission?.invite?.guest === state.profile.username);
    let prev, missingPin;
    for (const s of chain) {
      if (!s || (s.resetEpoch ?? 0) !== lanGroupEpoch || typeof s.id !== 'string' || !idPattern.test(s.id) || !validTitle(s.title) || !Array.isArray(s.members) ||
          s.members.length < (s.v === 2 ? 1 : 2) || s.members.length > memberLimit || !USER_RE.test(s.signer) ||
          typeof s.device !== 'string' || !/^[A-Za-z0-9_.-]{1,64}$/.test(s.device) || !/^[A-Za-z0-9+/]{43}=$/.test(s.publicKey) ||
          !/^[A-Za-z0-9+/]{86}==$/.test(s.signature) || !/^[0-9a-f]{64}$/.test(s.hash) ||
          !s.members.every((u,i) => typeof u === 'string' && USER_RE.test(u) && (!i || s.members[i-1] < u))) {
        throw Error('群成员或签名格式无效');
      }
      if (s.epoch !== (prev?.epoch || 0)+1 || s.parent !== (prev?.hash || '') ||
          !(prev || s).members.includes(s.signer) || (prev && (s.id !== prev.id || s.title !== prev.title ||
            s.members.length !== prev.members.length+1 || !prev.members.every(u => s.members.includes(u))))) {
        throw Error('群成员变更或前序状态无效');
      }
      const data = bytes(s);
      const key = unb64(s.publicKey);
      if (await hash(data) !== s.hash || !nacl.sign.detached.verify(data,unb64(s.signature),key)) {
        throw Error('群状态签名无效');
      }
      const accepted = group?.chain[s.epoch-1];
      if (accepted && accepted.hash !== s.hash) throw Error('群状态与本机已核验的记录冲突');
      if (s.v === 2) {
        if (s.signer !== founder.signer || s.device !== founder.device || s.publicKey !== founder.publicKey ||
            (!prev && (s.members.length !== 1 || s.admission))) throw Error('群名单须由创建群的设备签署');
        if (prev && !accepted) {
          const guest = s.members.find(u => !prev.members.includes(u));
          await lanGroupInvites.verifyAdmission(s.admission,founder,guest);
        }
      } else if (s.v !== undefined || prev?.v === 2 || (!accepted && !joiningLegacy)) {
        throw Error('旧版直接入群已关闭，请重新发送入群邀请');
      }
      if (!accepted && !missingPin && !pinned(s.signer,s.device,await ECNUcrypto.fingerprintOf(key))) {
        missingPin = Object.assign(Error('请先配对群成员 '+s.signer+' 的签名设备 '+s.device),{waitingForPin:true});
      }
      prev = s;
    }
    if (missingPin) throw missingPin;
    return prev;
  }
  // A partly paired roster can receive messages from paired senders. Sending
  // requires an eligible device for each other member; no directory key is
  // trusted merely because a member named its owner in a signed roster.
  function devices(group) {
    const result = [];
    for (const user of members(group)) {
      if (user === state.profile.username) continue;
      const targets = routableDevices(friend(user));
      if (!targets.length) return [];
      result.push(...targets.map(device => user+':'+device));
    }
    return result;
  }
  function install(chain) {
    const head = last(chain);
    let group = find('#'+head.id);
    if (group) {
      if (chain.length > group.chain.length) group.chain = chain;
    } else {
      group = {group:true, username:'#'+head.id, title:head.title, chain};
      (state.groups ||= []).push(group);
    }
    return group;
  }
  function frame(chain,type,body) {
    return {v:1,id:id(),chain,gstate:last(chain).hash,type,...body};
  }
  async function fanout(job) {
    const peers = devices({chain:job.frame.chain});
    if (!peers.length && members({chain:job.frame.chain}).length > 1) throw Error('请先配对每位群成员的设备');
    for (const address of peers) {
      if (job.sent.includes(address)) continue;
      const [user,device] = address.split(':');
      const wire = job.wire['user:'+user] ||= Object.create(null);
      await sendWithDirectory(friend(user), JSON.stringify(job.frame), 'group_meta', device, null,
        {id:job.frame.id+'@'+address, wire, attachmentId:job.frame.attachment?.id});
      job.sent.push(address);
      persist();
    }
    return job.sent;
  }
  async function publish(job) {
    const head = last(job.frame.chain);
    if (!job.published) {
      try {
        await relayJson('/v1/groups/advance',{method:'POST',headers:{'Content-Type':'application/json','X-ECNU-Group-Consent':'2'},
          body:JSON.stringify({id:head.id,parent:head.parent,head:head.hash})});
      } catch (e) {
        if (e.code !== 'GROUP_HEAD_CHANGED') throw e;
        state.groupUpdates = state.groupUpdates.filter(item => item !== job);
        persist();
        throw Error('其他成员已更新名单，请收取消息后重试');
      }
      install(job.frame.chain);
      job.published = true;
      persist();
    }
    await fanout(job);
    if (job.initialInvites) {
      const {guests,devices} = job.initialInvites;
      lanGroupInvites.prepare(find('#'+head.id),guests,new Map(devices));
    }
    state.groupUpdates = state.groupUpdates.filter(item => item !== job);
    persist();
    return find('#'+head.id);
  }
  // Called while holding the shared ratchet/state lock. Only the founder
  // signs a singleton genesis or adds one guest with a verified acceptance.
  async function commit(group,title,admission,groupId,initialInvites) {
    const prev = group && last(group.chain);
    const guest = admission?.invite.guest;
    if (group && (group.chain[0].signer+':'+group.chain[0].device !== meAddress() || !guest)) throw Error('需要群主审批');
    if (group && members(group).includes(guest)) return group;
    const users = prev ? [...prev.members,guest].sort() : [state.profile.username];
    let job = state.groupUpdates?.find(j => last(j.frame.chain).id === groupId &&
      last(j.frame.chain).parent === (prev?.hash || '') && last(j.frame.chain).admission?.invite.id === admission?.invite.id);
    if (!job) {
      const keys = myIdentity().ikSign;
      const next = {v:2,id:groupId,title,epoch:(prev?.epoch || 0)+1,parent:prev?.hash || '',
        ...(lanGroupEpoch ? {resetEpoch:lanGroupEpoch} : {}),
        signer:state.profile.username,device:state.profile.device,publicKey:b64(keys.publicKey),members:users,admission:admission || null};
      const data = bytes(next);
      next.hash = await hash(data);
      next.signature = b64(nacl.sign.detached(data,keys.secretKey));
      const chain = [...(group?.chain || []),next];
      await verify(chain,group);
      job = {frame:frame(chain,'state'),sent:[],wire:{}};
      if (initialInvites) job.initialInvites = initialInvites;
      (state.groupUpdates ||= []).push(job);
      persist();
    }
    return publish(job);
  }
  async function change(group,title,selected,selectedDevices) {
    return withRatchet(async () => {
      if (group) {
        group = find(group.username);
        if (!group) throw Error('找不到这个群，请重新打开会话');
      }
      const prev = group && last(group.chain);
      const users = [...(prev?.members || [state.profile.username]),...selected].sort();
      if (!validTitle(title)) throw Error('群名须为 1 至 32 个字符，且不能以 / 开头');
      if (!selected.length || (group && selected.length !== 1) || users.length > memberLimit ||
          new Set(users).size !== users.length ||
          !users.every(u => u === state.profile.username || routableDevices(friend(u)).length)) {
        throw Error('请选择已配对的联系人，每个群最多 8 人，每次可邀请一名新成员');
      }
      if (group) lanGroupInvites.prepare(group,selected,selectedDevices);
      else {
        const invites = {guests:[...selected].sort(),devices:[...(selectedDevices || [])].sort()};
        const pending = state.groupUpdates?.find(job => job.frame.chain[0].title === title &&
          JSON.stringify(job.initialInvites) === JSON.stringify(invites));
        group = await commit(null,title,null,pending?.frame.chain[0].id || id(),invites);
      }
      await lanGroupInvites.flush();
      return group;
    });
  }
  async function send(group,text,attachment) {
    return withRatchet(async () => {
      group = find(group.username);
      if (!group || !devices(group).length) throw Error('请先配对每位群成员的设备');
      const draft = lanDelivery.textDraft(group.username, attachment ? 'file:'+attachment.id : 'text:'+text);
      if (!draft.frame) {
        draft.frame = frame(group.chain,attachment ? 'file' : 'text',
          {privacy:lanPrivacy.forMedia(group,attachment),...(attachment ? {attachment} : {text})});
        draft.sent = [];
        persist();
      }
      const sent = await fanout(draft);
      state.messages.push({peer:group.username,dir:'out',text,ts:Date.now(),from_device:state.profile.device,
        to_device:sent.join('、'),tag:'E2EE',localMessageId:draft.frame.id,privacy:draft.frame.privacy,...(attachment ? {attachment} : {})});
      const previousDrafts = state.pendingTexts;
      state.pendingTexts = previousDrafts.filter(d => d !== draft);
      try { persist(); } catch (e) { state.messages.pop(); state.pendingTexts = previousDrafts; throw e; }
      renderChat();
      return sent;
    });
  }
  async function accept(env, f, tag) {
    if (f?.v !== 1 || typeof f.id !== 'string' || !idPattern.test(f.id) || !['state','text','file'].includes(f.type)) {
      throw Error('群消息格式无效');
    }
    const head = Array.isArray(f.chain) && last(f.chain);
    if (!head || !Array.isArray(head.members) || f.gstate !== head.hash || !head.members.includes(env.sender_username) ||
        !head.members.includes(state.profile.username)) throw Error('消息与签名成员名单不符');
    const group = find('#'+head.id);
    await verify(f.chain,group);
    let row;
    if (f.type !== 'state') {
      if (f.type === 'text' && (typeof f.text !== 'string' || !f.text.trim())) throw Error('群消息正文无效');
      const file = f.type === 'file' && lanMedia.parse(JSON.stringify(f.attachment),env.attachment_id);
      const peer = '#'+head.id;
      if (!state.messages.some(m => m.peer === peer && m.fromUser === env.sender_username &&
          m.from_device === env.sender_device && m.groupMessageId === f.id)) {
        row = {peer,dir:'in',fromUser:env.sender_username,from_device:env.sender_device,to_device:state.profile.device,
          ts:Date.parse(env.timestamp) || Date.now(),tag,groupMessageId:f.id,text:file ? lanMedia.label(file) : f.text,
          privacy:f.privacy === 'high' ? 'high' : null,...(file ? {attachment:file} : {})};
      }
    }
    const prior = group?.chain;
    const updated = install(f.chain);
    return {row,undo:() => {
      if (prior) updated.chain = prior;
      else state.groups = state.groups.filter(g => g !== updated);
    }};
  }
  async function receive(env,text,tag) {
    if ((env.group_epoch ?? 0) !== lanGroupEpoch) return {};
    const [sender_username,sender_device] = env.sender.split(':');
    env = {sender_username,sender_device,timestamp:env.timestamp,attachment_id:env.attachment_id};
    const f = JSON.parse(text);
    if (((f?.control ? f.invite : f?.chain?.[0])?.resetEpoch ?? 0) !== lanGroupEpoch) return {};
    if (f?.v === 2 && f.control) return lanGroupInvites.receive(env,f);
    try { return await accept(env,f,tag); }
    catch (e) {
      if (!e.waitingForPin) throw e;
      const held = state.pendingGroups ||= [];
      held.push({env,frame:f,tag,hint:e.message});
      lanChat.notify(e.message);
      return {undo:() => held.pop()};
    }
  }
  async function resume() {
    if (!state.pendingGroups?.length && !state.groupUpdates?.length && !lanGroupInvites.hasWork()) return;
    await withRatchet(async () => {
      for (const job of (state.pendingGroups || []).slice()) {
        let received;
        try {
          const contact = friend(job.env.sender_username);
          if (!routableDevices(contact).includes(job.env.sender_device)) continue;
          received = await accept(job.env,job.frame,job.tag);
        } catch (e) {
          if (e.waitingForPin) {
            if (job.hint !== e.message) { job.hint = e.message; persist(); }
            continue;
          }
          lanChat.notify(e.message);
        }
        const undoPrivacy = received?.row && lanPrivacy.stage(received.row);
        if (received?.row) state.messages.push(received.row);
        state.pendingGroups = state.pendingGroups.filter(item => item !== job);
        try { persist(); } catch (e) {
          state.pendingGroups.push(job);
          if (received?.row) state.messages.pop();
          undoPrivacy?.(); received?.undo(); throw e;
        }
      }
      for (const update of (state.groupUpdates || []).slice()) {
        if (last(update.frame.chain).v !== 2) {
          state.groupUpdates = state.groupUpdates.filter(item => item !== update);
          persist();
          continue;
        }
        try { await publish(update); } catch (e) { lanChat.notify(e.message); }
      }
      await lanGroupInvites.flush();
      renderChat();
    });
  }
  const el = key => document.getElementById(key);
  let editing, picked = new Set(), selectedDevices = new Map(), submitting = false;
  function refreshEditor() {
    const current = editing ? members(editing) : [state.profile.username];
    const search = el('group-search').value.trim().toLowerCase();
    const max = editing ? 1 : memberLimit-1;
    const candidates = state.friends.filter(f => !current.includes(f.username) &&
      routableDevices(f).length && f.username.toLowerCase().includes(search));
    el('group-candidates').replaceChildren(...candidates.map(f => {
      const label = document.createElement('label');
      const input = document.createElement('input');
      input.type = 'checkbox'; input.value = f.username;
      input.checked = picked.has(f.username);
      input.disabled = !input.checked && picked.size >= max;
      input.onchange = () => {
        if (input.checked) picked.add(f.username); else picked.delete(f.username);
        refreshEditor();
      };
      label.append(input,document.createTextNode(f.username));
      const devices = routableDevices(f);
      if (input.checked && devices.length > 1) {
        const container = document.createElement('div'), select = document.createElement('select');
        select.setAttribute('aria-label','接收邀请的设备 · '+f.username);
        for (const device of devices) select.add(new Option(device,device));
        if (devices.includes(selectedDevices.get(f.username))) select.value = selectedDevices.get(f.username);
        select.onchange = () => selectedDevices.set(f.username,select.value);
        container.append(label,select);
        return container;
      }
      return label;
    }));
    if (!candidates.length) el('group-candidates').textContent = '没有匹配的已配对联系人';
    const names = [...picked];
    el('group-name').placeholder = names.length ? suggestedTitle(names) : '使用所选成员的名字';
    el('group-count').textContent = '已选 '+names.length+' 人 · '+(editing && editing.chain[0].signer+':'+editing.chain[0].device !== meAddress() ?
      '群主通过申请后，对方还须同意入群' : '对方同意后才加入群聊');
    el('group-submit').disabled = submitting || !names.length;
  }
  function editor(group) {
    for (const dialog of document.querySelectorAll('dialog[open]')) dialog.close();
    editing = group;
    picked = new Set();
    selectedDevices = new Map();
    el('group-search').value = '';
    el('group-name').value = group?.title || '';
    el('group-name').hidden = el('group-name-label').hidden = !!group;
    el('group-editor-title').textContent = group ? '邀请群成员' : '新建群聊';
    el('group-error').textContent = '';
    refreshEditor();
    el('group-editor').showModal();
  }
  el('new-group').onclick = el('pair-new-group').onclick = () => editor(null);
  el('group-add').onclick = () => editor(currentFriend());
  el('group-search').oninput = refreshEditor;
  el('group-form').onsubmit = async event => {
    event.preventDefault();
    if (submitting || !picked.size) return;
    submitting = true; refreshEditor();
    try {
      const names = [...picked];
      const title = editing?.title || el('group-name').value.trim() || suggestedTitle(names);
      const group = await change(editing,title,names,selectedDevices);
      el('group-editor').close();
      lanChat.openConversation(group.username);
      lanChat.notify('已提交邀请，可在「群聊邀请与申请」查看进度');
    } catch (e) { el('group-error').textContent = e.message; }
    finally { submitting = false; refreshEditor(); }
  };
  return {find,devices,members,verify,change,commit,send,receive,resume,validTitle};
})();
