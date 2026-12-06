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
  let peer = '', listVersion = '', shownPeer = '', shownCount = -1, timer;

  function element(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined) el.textContent = text;
    return el;
  }
  // Match the deterministic avatar palette in src/gui/widgets.py.
  const avatarColors = new Map();
  function avatar(el, name) {
    el.textContent = name.slice(0, 1).toUpperCase();
    el.setAttribute('aria-hidden', 'true');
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
      byId('my-name').textContent = p.username;
      avatar(byId('my-avatar'), p.username);
    }
  }
  function friends() {
    if (pane === 'menu' || pane === 'settings') {
      byId('empty-list').hidden = byId('friend-list').hidden = true;
      listVersion = '';
      return;
    }
    byId('friend-list').hidden = false;
    if (!state.friends.some(f => f.username === peer)) peer = '';
    const query = byId('search').value.trim().toLowerCase();
    const latest = new Map();
    for (const msg of state.messages) latest.set(msg.peer, msg);
    const rows = state.friends.filter(f => f.username.toLowerCase().includes(query)).map(f => {
      const msg = latest.get(f.username);
      const devices = routableDevices(f).length;
      return {name: f.username, ts: msg?.ts, preview: msg?.tag === 'DECRYPT FAILED' ? '消息未能解密' :
        msg?.text || (devices ? '尚无消息' : '等待核验设备')};
    }).sort((a, b) => pane === 'contacts' ? a.name.localeCompare(b.name) : (b.ts || 0) - (a.ts || 0));
    const version = JSON.stringify([pane, peer, query, rows]);
    if (listVersion === version) return;
    listVersion = version;
    const list = byId('friend-list');
    list.replaceChildren();
    for (const row of rows) {
      const btn = element('button', 'contact');
      btn.setAttribute('aria-label', '打开与 ' + row.name + ' 的聊天');
      btn.setAttribute('aria-current', String(row.name === peer));
      const icon = element('span', 'avatar');
      avatar(icon, row.name);
      const copy = element('span', 'row-copy');
      copy.append(element('strong', '', row.name), element('small', '', row.preview));
      btn.append(icon, copy);
      if (row.ts) btn.append(element('time', '', time.format(row.ts)));
      btn.onclick = () => select(row.name);
      list.append(btn);
    }
    byId('empty-list').hidden = !!rows.length;
    byId('empty-list').querySelector('strong').textContent = query ? '没有找到匹配项' : pane === 'contacts' ? '还没有好友' : '还没有聊天';
  }
  function conversation(f) {
    friends();
    byId('workspace').classList.toggle('in-chat', !!f);
    byId('choose-chat').hidden = !!f;
    for (const id of ['chat-head','messages','send-form']) byId(id).hidden = !f;
    if (!f) { shownPeer = ''; return; }
    const devices = routableDevices(f);
    const entries = cachedDirectory(f)?.entries || [];
    const pending = entries.length - devices.length;
    byId('peer-name').textContent = f.username;
    avatar(byId('peer-avatar'), f.username);
    byId('fanout').textContent = (devices.length ? devices.length + ' 台已核验设备' : '等待核验设备') +
      (pending ? ' · ' + pending + ' 台待核验' : '');
    updateComposer();
    byId('pins').replaceChildren(...entries.map(entry => element('p', '',
      entry.device + ' · ' + (trustedEntry(f, entry) ? '已核验' : '待核验') + '\n' + (entry.fingerprint || ''))));
    const msgs = state.messages.filter(m => m.peer === f.username);
    if (shownPeer === f.username && shownCount === msgs.length) return;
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
      const row = element('div', 'message ' + (m.dir === 'out' ? 'out' : 'in'));
      if (m.dir === 'in') {
        const icon = element('span', 'avatar'); avatar(icon, f.username); row.append(icon);
      }
      const bubble = element('div', 'bubble', m.tag === 'DECRYPT FAILED' ? '消息未能解密，请核对对方的设备邀请。' : m.text);
      if (m.attachment) bubble.replaceChildren(lanComposer.card(m.attachment));
      const stamp = element('time', '', time.format(m.ts));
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
    const name = call.peer && active ? call.peer.split(':')[0] : peer;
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
  for (const id of ['new-chat','empty-add','verify-device']) byId(id).onclick = openPair;
  byId('back').onclick = () => select('');
  byId('search').addEventListener('input', () => {
    if (pane === 'menu') { pane = 'chats'; byId('menu').hidden = true; byId('open-menu').setAttribute('aria-expanded', 'false'); }
    friends();
  });
  byId('chat-details').onclick = () => dialog('details');
  byId('open-call').onclick = () => dialog('call');
  byId('tool-call').onclick = () => {
    lanComposer.showTools(false); dialog('call');
    if (routableDevices(currentFriend()).length === 1 && !byId('voice-call').disabled) byId('voice-call').click();
  };
  byId('open-files').onclick = () => { lanComposer.showFiles(); dialog('files'); };
  byId('remove-friend').onclick = async () => {
    const f = currentFriend();
    if (f && confirm('移除好友 ' + f.username + '？')) {
      byId('details').close();
      await removeFriend(f);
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
  return {profile, friends, conversation, notify, showChats: () => showPane('chats'), voiceState, updateComposer, get peer() { return peer; }};
})();
