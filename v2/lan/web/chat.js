'use strict';

// Browser presentation of the desktop UI. The shared app owns the identity,
// verified device directory, message history, relay transport and ratchets.
const lanChat = (() => {
  const byId = id => document.getElementById(id);
  const colors = ['#E17076','#7BC862','#E5CA77','#65AADD','#EE7AAE','#A695E7','#6EC9CB','#FAA774'];
  const time = new Intl.DateTimeFormat('zh-CN', {hour: '2-digit', minute: '2-digit', hour12: false});
  const themeKey = 'ecnu-chat-lan-theme';
  document.querySelectorAll('.logout').forEach(button => button.onclick = async () => {
    button.disabled = true;
    try {
      const response = await fetch('/auth/logout', {method: 'POST',
        headers: {'Content-Type':'application/json'}, body: '{}'});
      if (!response.ok) throw new Error();
      localStorage.setItem('ecnu-lan-login-change', crypto.randomUUID());
      location.replace('/');
    } catch { button.disabled = false; notify('退出失败，请检查连接后重试。'); }
  });
  window.addEventListener('storage', event => {
    if (event.key === 'ecnu-lan-login-change') location.replace('/');
  });
  window.addEventListener('pageshow', event => { if (event.persisted) location.reload(); });
  let pane = 'chats';
  let peer = '', listVersion = '', shownPeer = '', shownCount = -1, shownPrivacy = '', timer;

  function element(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined) el.textContent = text;
    return el;
  }
  // Match the deterministic avatar palette in src/gui/widgets.py.
  const avatarColors = new Map();
  function avatar(el, name) {
    const person = lanSocial.card(name);
    el.textContent = person.display_name.slice(0, 1).toUpperCase();
    el.setAttribute('aria-hidden', 'true');
    el.dataset.owner = '';
    el.style.backgroundImage = '';
    if (person.avatar.startsWith('jpeg:')) {
      el.textContent = '';
      el.style.backgroundImage = 'url(data:image/jpeg;base64,'+person.avatar.slice(5)+')';
      el.style.backgroundSize = 'cover'; return;
    }
    if (/^preset:[0-7]$/.test(person.avatar)) {
      el.style.backgroundColor = colors[Number(person.avatar.slice(-1))]; return;
    }
    if (!crypto.subtle) return;
    if (!avatarColors.has(name)) {
      avatarColors.set(name, crypto.subtle.digest('SHA-256', new TextEncoder().encode(name))
        .then(hash => colors[new Uint8Array(hash)[0] % colors.length]));
    }
    el.dataset.owner = name;
    avatarColors.get(name).then(color => { if (el.dataset.owner === name) el.style.backgroundColor = color; });
  }
  function dialog(id) {
    document.querySelectorAll('dialog[open]').forEach(el => { if (el.id !== id) el.close(); });
    if (!byId(id).open) byId(id).showModal();
  }
  function openPair() {
    byId('pair-status').textContent = '';
    dialog('pair');
    lanPairing.clearExpired().catch(() => {}); // Retry housekeeping on the next visit.
  }
  function select(name) {
    if (peer !== name) lanMessageActions.cancelReply();
    showEmoji(false);
    lanComposer.leave();
    peer = name;
    byId('workspace').classList.toggle('in-chat', !!peer);
    renderChat();
    lanComposer.refreshDraft();
  }
  function profile(p) {
    const ready = !!p && !p.lanRegistrationPending;
    byId('activation').hidden = ready;
    byId('workspace').hidden = !ready;
    if (ready) {
      byId('profile').textContent = p.fingerprint;
      byId('my-name').textContent = lanSocial.card(p.username).display_name;
      lanSocial.refreshSoon();
      avatar(byId('my-avatar'), p.username);
    }
  }
  function friends() {
    lanGroupInvites.render();
    byId('open-people').hidden = pane !== 'contacts';
    if (state.profile && !state.profile.lanRegistrationPending) lanSocial.refreshSoon();
    const held = state.pendingGroups?.[0];
    byId('group-pending').hidden = !held || pane === 'settings' || pane === 'menu';
    if (held) byId('group-pending').textContent = '待核验群邀请 · '+held.hint;
    if (pane === 'menu' || pane === 'settings') {
      byId('empty-list').hidden = byId('friend-list').hidden = true;
      listVersion = '';
      return;
    }
    byId('friend-list').hidden = false;
    if (!state.friends.some(f => f.username === peer) && !lanGroups.find(peer) && !lanThreads.find(peer)) peer = '';
    const query = byId('search').value.trim().toLowerCase();
    const latest = new Map();
    const unread = new Map();
    for (const msg of state.messages) {
      if (msg.locallyDeleted) continue;
      latest.set(msg.peer,msg);
      if (msg.unread) unread.set(msg.peer,(unread.get(msg.peer)||0)+1);
    }
    const contacts = pane === 'contacts' ? state.friends : state.friends.concat(state.groups || [],lanThreads.visible());
    const rows = contacts.filter(f => [f.title || lanSocial.card(f.username).display_name,f.username]
      .some(name => name.toLowerCase().includes(query))).map(f => {
      const msg = latest.get(f.username);
      const devices = routableDevices(f).length;
      const profile = lanSocial.card(f.username);
      return {key:f.username,name:f.title || profile.display_name, group:!!f.group, threadPeer:f.tid && f.peer, avatar:profile.avatar, ts: msg?.ts,
        pinned:!!lanPrivacy.prefs(f).pinned, muted:!!lanPrivacy.prefs(f).muted, unread:unread.get(f.username)||0,
        preview:lanPrivacy.describe(f,msg,f.group ? lanGroups.members(f).length+' 人群聊' : devices ? '尚无消息' : '等待核验设备')};
    }).sort((a, b) => pane === 'contacts' ? a.name.localeCompare(b.name) : Number(b.pinned)-Number(a.pinned) || (b.ts || 0) - (a.ts || 0));
    const version = JSON.stringify([pane, peer, query, rows]);
    if (listVersion === version) return;
    listVersion = version;
    const list = byId('friend-list');
    list.replaceChildren();
    for (const row of rows) {
      const btn = element('button', 'contact');
      btn.setAttribute('aria-label', row.group ? '打开群聊 '+row.name : row.threadPeer ? '打开单聊 '+row.name+'（'+row.threadPeer+'）' : '打开与 ' + row.name + ' 的聊天');
      btn.setAttribute('aria-current', String(row.key === peer));
      const icon = element('span', 'avatar');
      avatar(icon, row.group ? row.name : row.threadPeer || row.key);
      const copy = element('span', 'row-copy');
      copy.append(element('strong', '', row.name), element('small', '', row.preview));
      btn.append(icon, copy);
      if (row.unread && !row.muted) btn.append(element('small','unread',String(row.unread)));
      if (row.pinned || row.muted) btn.append(element('small','row-flags',[row.pinned && '置顶',row.muted && '静音'].filter(Boolean).join(' · ')));
      if (row.ts) btn.append(element('time', '', time.format(row.ts)));
      btn.onclick = () => select(row.key);
      list.append(btn);
    }
    byId('empty-list').hidden = !!rows.length;
    byId('empty-list').querySelector('strong').textContent = query ? '没有找到匹配项' : pane === 'contacts' ? '还没有好友' : '还没有聊天';
  }
  function conversation(f) {
    lanTyping.render(f);
    friends();
    byId('workspace').classList.toggle('in-chat', !!f);
    byId('choose-chat').hidden = !!f;
    for (const id of ['chat-head','messages','send-form']) byId(id).hidden = !f;
    byId('retry-thread').hidden = !f?.announce;
    if (!f) { shownPeer = ''; return; }
    const contact = lanThreads.contact(f);
    const devices = routableDevices(f);
    const entries = cachedDirectory(contact)?.entries || [];
    const pending = entries.length - devices.length;
    const person = lanSocial.card(contact.username);
    byId('peer-name').textContent = f.title || person.display_name;
    byId('peer-social-card').textContent = f.group ? '' : '@'+contact.username+(person.online?' · 在线':'')+(person.bio?' · '+person.bio:'');
    byId('block-friend').hidden = !!f.group;
    avatar(byId('peer-avatar'), f.group ? f.title : contact.username);
    const groupSize = f.group ? lanGroups.members(f).length : 0;
    byId('fanout').textContent = f.group ? groupSize+' 位成员'+(groupSize === 1 ? ' · 等待好友同意入群' :
      devices.length ? '' : ' · 请先配对群成员') :
      (devices.length ? devices.length + ' 台已核验设备' : '等待核验设备') +
      (pending ? ' · ' + pending + ' 台待核验' : '');
    updateComposer();
    byId('roster-title').textContent = f.group ? '群成员' : '设备与身份指纹';
    for (const id of ['open-call','tool-call','remove-friend','verify-device']) byId(id).hidden = !!f.group;
    byId('group-add').hidden = !f.group || lanGroups.members(f).length >= 8;
    if (f.group) byId('pins').replaceChildren(...lanGroups.members(f).map(user => {
      const paired = state.friends.find(contact => contact.username === user);
      return element('p','',user+(user === state.profile.username ? '（我）' : !routableDevices(paired).length ? ' · 待配对' : ''));
    }));
    else byId('pins').replaceChildren(...entries.map(entry => element('p', '',
      entry.device + ' · ' + (trustedEntry(contact, entry) ? '已核验' : '待核验') + '\n' + (entry.fingerprint || ''))));
    const msgs = state.messages.filter(m => m.peer === f.username && !m.locallyDeleted);
    lanMessageActions.markRead(f.username);
    const privacy = lanPrivacy.level(f)+'/'+(lanPrivacy.prefs(f).protectedAt || '');
    if (shownPeer === f.username && shownCount === msgs.length && shownPrivacy === privacy) return;
    if (shownPeer === f.username && shownPrivacy !== privacy) lanComposer.privacyChanged?.(f.username);
    shownPrivacy = privacy;
    const box = byId('messages');
    const toBottom = shownPeer !== f.username || box.scrollHeight - box.clientHeight - box.scrollTop < 70;
    if (shownPeer !== f.username) { byId('message-text').value = ''; updateComposer(); }
    shownPeer = f.username;
    shownCount = msgs.length;
    box.replaceChildren();
    let previousDay = '';
    const sentStamps = new Map();
    const today = new Date().toLocaleDateString('zh-CN');
    for (const m of msgs) {
      if (m.dir === 'out' && sentStamps.has(m.localMessageId)) {
        sentStamps.get(m.localMessageId).title += '、' + m.to_device;
        continue;
      }
      const date = new Date(m.ts).toLocaleDateString('zh-CN');
      if (date !== previousDay) box.append(element('span', 'day', date === today ? '今天' : date));
      previousDay = date;
      if (m.system) {
        const notice = element('span','day',m.text); box.append(notice);
        if (m.localMessageId) sentStamps.set(m.localMessageId,notice);
        continue;
      }
      const row = element('div', 'message ' + (m.dir === 'out' ? 'out' : 'in'));
      if (m.dir === 'in') {
        const icon = element('span', 'avatar'); avatar(icon, m.fromUser || contact.username); row.append(icon);
      }
      const bubble = element('div', 'bubble', m.tag === 'DECRYPT FAILED' ? '消息未能解密，请核对对方的设备邀请。' : m.text);
      if (m.attachment) bubble.replaceChildren(lanComposer.card(m.attachment,f.username));
      if (f.group && m.dir === 'in') bubble.prepend(element('strong','group-sender',m.fromUser));
      const stamp = element('time', '', time.format(m.ts));
      lanMessageActions.bind(bubble,m);
      stamp.title = m.dir === 'out' ? '已发送至 ' + m.to_device : '来自 ' + m.from_device;
      if (m.dir === 'out' && m.localMessageId) sentStamps.set(m.localMessageId, stamp);
      bubble.append(stamp); row.append(bubble); box.append(row);
    }
    if (!msgs.length) box.append(element('span', 'day', '尚无消息'));
    if (toBottom) box.scrollTop = box.scrollHeight;
  }
  function notify(text) {
    if (!text) return;
    if (byId('pair').open) { byId('pair-status').textContent = text; return; }
    if (byId('files').open) { byId('files-status').textContent = text; return; }
    byId('status').textContent = text;
    clearTimeout(timer);
    timer = setTimeout(() => { byId('status').textContent = ''; }, 5000);
  }
  let clockStart, clockTimer;
  function voiceState(call, active, available) {
    if (active) { lanComposer.cancelRecording(); lanComposer.stopPlayback(); }
    const name = call.peer && active ? call.peer.split(':')[0] : lanThreads.find(peer)?.peer || peer;
    byId('call-peer').textContent = name;
    if (name) avatar(byId('call-avatar'), name);
    byId('call').classList.toggle('active-call', active);
    const labels = {inviting:'正在呼叫', ringing:'来电', connecting:'正在连接', 'in-call':'通话中'};
    const ended = {
      'microphone-denied':'麦克风权限未获允许。请检查系统给浏览器的麦克风权限，以及此网站的麦克风权限，然后重新呼叫。',
      'microphone-missing':'没有找到麦克风，请检查设备或耳机后重新呼叫。',
      'microphone-busy':'浏览器无法启用麦克风，请检查是否被其他应用占用后重试。',
      'microphone-failed':'无法启用麦克风，请检查设备和浏览器权限后重试。',
      failed:'通话连接失败。请确认双方均打开聊天页，且局域网允许两台设备直接互访。',
      expired:'呼叫已超时，请重新呼叫。', disconnected:'设备之间的连接已中断。'
    };
    byId('voice-mute').textContent = call.muted ? '取消静音' : '静音';
    byId('voice-answer').disabled = !!call.awaitingMicrophone;
    let status = available ? '选择要呼叫的设备' : '当前浏览器无法使用麦克风通话';
    if (call.awaitingMicrophone) status = '正在启用麦克风，如弹出权限请求，请选择允许。';
    else if (active) status = labels[call.state];
    else if (call.state === 'ended') status = ended[call.reason] || '通话已结束';
    byId('voice-status').textContent = status;
    byId('voice-call').hidden = active;
    const started = call.state === 'in-call' ? call.connectedAt : null;
    if (clockStart !== started) {
      clearInterval(clockTimer); clockStart = started;
      const clock = byId('call-time');
      clock.hidden = !started;
      if (started) {
        const tick = () => {
          const seconds = Math.max(0,Math.floor((Date.now()-started)/1000));
          clock.textContent = Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0');
        };
        tick(); clockTimer = setInterval(tick,1000);
      }
    }
    byId('voice-device').hidden = byId('call').querySelector('label').hidden = active;
    if (call.state === 'ringing' && !byId('call').open) dialog('call');
  }
  document.querySelectorAll('dialog .close').forEach(btn => btn.onclick = () => btn.closest('dialog').close());
  function showPane(next) {
    pane = next;
    const subpage = pane === 'contacts' || pane === 'settings';
    byId('menu').hidden = pane !== 'menu';
    byId('open-menu').hidden = subpage;
    byId('open-menu').setAttribute('aria-expanded', String(pane === 'menu'));
    byId('settings').hidden = pane !== 'settings';
    byId('side-back').hidden = byId('side-title').hidden = !subpage;
    byId('side-title').textContent = pane === 'settings' ? '设置' : '联系人';
    byId('search-field').hidden = pane === 'settings';
    byId('new-chat').hidden = pane === 'settings';
    byId('search').placeholder = pane === 'contacts' ? '搜索联系人' : '搜索';
    byId('search').value = '';
    friends();
  }
  byId('open-menu').onclick = () => showPane(pane === 'menu' ? 'chats' : 'menu');
  byId('side-back').onclick = () => showPane('chats');
  document.querySelectorAll('#menu [data-pane]').forEach(btn => btn.onclick = () => showPane(btn.dataset.pane));
  for (const id of ['new-chat','empty-add','verify-device','group-pending']) byId(id).onclick = openPair;
  byId('back').onclick = () => select('');
  byId('search').addEventListener('input', () => {
    if (pane === 'menu') { pane = 'chats'; byId('menu').hidden = true; byId('open-menu').setAttribute('aria-expanded', 'false'); }
    friends();
  });
  byId('chat-details').onclick = () => { lanPrivacy.settings(currentFriend()); dialog('details'); };
  byId('open-call').onclick = () => dialog('call');
  byId('tool-call').onclick = () => {
    lanComposer.showTools(false); dialog('call');
    if (routableDevices(currentFriend()).length === 1 && !byId('voice-call').disabled) byId('voice-call').click();
  };
  byId('open-files').onclick = () => { lanComposer.showFiles(); dialog('files'); };
  byId('remove-friend').onclick = async () => {
    const f = lanThreads.contact(currentFriend());
    if (f && confirm('移除好友 ' + f.username + '？')) {
      try {
        await lanSocial.remove(f.username);
        await removeFriend(f); byId('details').close();
      } catch (error) { byId('peer-social-card').textContent = '移除失败，请检查连接后重试。'; }
    }
  };
  byId('message-text').addEventListener('keydown', ev => {
    if (ev.key === 'Enter' && !ev.shiftKey && !ev.isComposing && ev.keyCode !== 229) {
      ev.preventDefault();
      if (!byId('send-form').querySelector('[type=submit]').disabled) byId('send-form').requestSubmit();
    }
  });
  function updateComposer() {
    const voiceMode = byId('voice-mode').getAttribute('aria-pressed') === 'true';
    const hasText = !voiceMode && !!byId('message-text').value.trim();
    const button = byId('send-form').querySelector('[type=submit]');
    button.disabled = !hasText || !routableDevices(currentFriend()).length;
    button.hidden = !hasText;
    byId('tools-button').hidden = hasText;
    byId('hold-talk').disabled = !routableDevices(currentFriend()).length;
    if (hasText) lanComposer.showTools(false);
  }
  function showEmoji(open) {
    if (open) { lanComposer.showTools(false); lanComposer.setVoiceMode(false); }
    byId('emoji-panel').hidden = !open;
    byId('emoji-button').setAttribute('aria-expanded',String(open));
  }
  byId('message-text').addEventListener('input', updateComposer);
  byId('emoji-button').onclick = () => showEmoji(byId('emoji-panel').hidden);
  for (const emoji of '😀 😂 😊 😍 😘 😭 😅 🤔 😴 🥳 👍 👎 👋 🙏 💪 🤝 👀 ❤️ 🔥 ✨ 🎉 ✅ ❌ 💯 🔒 🔑 💬 📎 ⭐ 🌟'.split(' ')) {
    const button = element('button', '', emoji);
    button.type = 'button';
    button.onclick = () => {
      const edit = byId('message-text');
      edit.setRangeText(emoji, edit.selectionStart, edit.selectionEnd, 'end');
      edit.focus(); updateComposer(); showEmoji(false);
    };
    byId('emoji-panel').append(button);
  }
  document.addEventListener('pointerdown', ev => {
    if (!ev.target.closest('#emoji-button,#emoji-panel')) showEmoji(false);
  });
  function setTheme(value) {
    document.documentElement.dataset.theme = value;
    document.querySelectorAll('#themes button').forEach(btn => btn.setAttribute('aria-pressed', String(btn.dataset.theme === value)));
  }
  setTheme(localStorage.getItem(themeKey) || 'telegram');
  document.querySelectorAll('#themes button').forEach(btn => btn.onclick = () => {
    localStorage.setItem(themeKey, btn.dataset.theme); setTheme(btn.dataset.theme);
  });
  return {profile, friends, conversation, notify, showChats: () => showPane('chats'),
    openConversation:name => { showPane('chats'); select(name); }, voiceState, updateComposer, get peer() { return peer; }};
})();
