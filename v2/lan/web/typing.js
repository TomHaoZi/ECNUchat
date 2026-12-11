'use strict';

// Typing is transient and never advances a message ratchet. Each box uses the
// two paired devices' identity-signed prekeys and a fresh random nonce.
const lanTyping = (() => {
  const input = document.getElementById('message-text');
  const status = document.getElementById('typing-status');
  const keys = new Map(), utf8 = new TextEncoder();
  const direct = 'd'+'0'.repeat(32);
  let current, pending, idle, expire, work = Promise.resolve(), version = 0, visible = [];
  function conversationCode(f) { return f.group ? 'g'+f.username.slice(1) : f.tid ? 't'+f.tid : direct; }
  function devices(f) {
    if (!f || lanPrivacy.level(f) === 'high') return [];
    if (f.group) return lanGroups.devices(f);
    return routableDevices(f).map(d=>lanThreads.contact(f).username+':'+d);
  }
  function peerPin(address) {
    const [user,device] = address.split(':');
    const f = state.friends.find(friend=>friend.username === user);
    const entry = f && cachedDirectory(f)?.entries.find(row=>row.device === device && trustedEntry(f,row));
    return entry?.fingerprint;
  }
  async function sharedKey(address) {
    const pin = peerPin(address);
    if (!pin) throw Error('Unpaired typing sender');
    const cached = keys.get(address);
    if (cached?.pin === pin) return cached.key;
    const [username,device] = address.split(':');
    const query = new URLSearchParams({username,device});
    const bundle = ECNUcrypto.parseBundle(await relayJson('/v1/pair/bundle?'+query),username);
    if (peerPin(address) !== pin || await ECNUcrypto.fingerprintOf(bundle.ik_sign_pub) !== pin) throw Error('Device changed');
    const key = nacl.box.before(bundle.spk_pub,myIdentity().spk.secretKey);
    keys.set(address,{pin,key});
    return key;
  }
  function payload(from,to,code,at,origin=lanSiteOrigin) {
    return JSON.stringify(['ECNUchat typing v1',origin,from,to,code,at]);
  }
  async function seal(to,code) {
    const key = await sharedKey(to);
    const nonce = crypto.getRandomValues(new Uint8Array(nacl.box.nonceLength));
    const ciphertext = nacl.box.after(utf8.encode(payload(meAddress(),to,code,Date.now())),nonce,key);
    return {to,box:b64(new Uint8Array([...nonce,...ciphertext]))};
  }
  function post(id,targets) {
    return relayJson('/v1/typing',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id,targets})});
  }
  function queue(fn) { work = work.then(fn).catch(()=>{}); }
  function stop() {
    clearTimeout(idle); clearTimeout(pending);
    pending = null;
    const prior = current; current = null;
    if (prior?.posted) queue(()=>post(prior.id,[]));
  }
  function changed() {
    const f = currentFriend();
    if (!input.value.trim() || document.hidden || !lanSocial.showOnline || !f || lanPrivacy.level(f) === 'high') { stop(); return; }
    if (current && current.peer !== f.username) stop();
    const burst = current ||= {peer:f.username,id:crypto.randomUUID().replace(/-/g,''),lastPost:0};
    burst.lastKey = Date.now();
    clearTimeout(idle); idle = setTimeout(stop,6000);
    if (pending) return;
    pending = setTimeout(() => {
      pending = null;
      queue(async () => {
        if (current !== burst || currentFriend()?.username !== burst.peer || Date.now()-burst.lastKey > 1500) return;
        const targets = devices(currentFriend());
        if (!targets.length || targets.length > 64) return;
        burst.lastPost = Date.now();
        const sealed = await Promise.all(targets.map(to=>seal(to,conversationCode(f))));
        if (current !== burst || !lanSocial.showOnline || currentFriend()?.username !== burst.peer) return;
        const stillPaired = devices(currentFriend());
        if (!targets.every(to=>stillPaired.includes(to))) return;
        burst.posted = true;
        await post(burst.id,sealed);
      });
    },Math.max(250,burst.lastPost+4000-Date.now()));
  }
  async function open(hint,arrived) {
    if (!hint || typeof hint.from !== 'string' || !peerPin(hint.from) || typeof hint.box !== 'string' ||
        hint.box.length > 512 || !Number.isInteger(hint.ms) || hint.ms <= 0 || hint.ms > 8000) return;
    const bytes = unb64(hint.box), key = await sharedKey(hint.from);
    const plain = nacl.box.open.after(bytes.subarray(24),bytes.subarray(0,24),key);
    if (!plain) return;
    const raw = new TextDecoder().decode(plain);
    const [,origin,,,code,at] = JSON.parse(raw);
    if (!Number.isSafeInteger(at) || Math.abs(Date.now()-at) > 30000 ||
        typeof code !== 'string' || !/^[dtg][a-f0-9]{32}$/.test(code) ||
        !lanSignatureOrigins.includes(origin) || raw !== payload(hint.from,meAddress(),code,at,origin)) return;
    return {from:hint.from,code,until:arrived+hint.ms};
  }
  function render(f) {
    if (current && (!lanSocial.showOnline || f?.username !== current.peer || lanPrivacy.level(f) === 'high')) stop();
    const now = Date.now();
    const matches = f ? visible.filter(h=>h.until > now && h.code === conversationCode(f) &&
      devices(f).includes(h.from)) : [];
    const names = [...new Set(matches.map(h=>h.from.split(':')[0]))];
    const who = f?.group && names.length ? names[0]+(names.length > 1 ? ' 等 '+names.length+' 人' : '')+' ' : '';
    const text = matches.length ? who+'正在输入…' : '';
    status.hidden = !matches.length;
    document.getElementById('fanout').hidden = !!matches.length;
    if (status.textContent !== text) status.textContent = text;
    clearTimeout(expire);
    if (matches.length) expire = setTimeout(()=>render(currentFriend()),Math.min(...matches.map(h=>h.until))-now+1);
  }
  async function update(batch) {
    const id = ++version, arrived = Date.now();
    if (!Array.isArray(batch) || !batch.length) {
      visible = [];
      render(currentFriend());
      return;
    }
    const rows = await Promise.all((batch || []).map(h=>open(h,arrived).catch(()=>null)));
    if (id !== version) return;
    visible = rows.filter(Boolean);
    render(currentFriend());
  }
  input.addEventListener('input',changed);
  input.addEventListener('blur',stop);
  document.getElementById('send-form').addEventListener('submit',stop,true);
  document.addEventListener('visibilitychange',()=>{ if (document.hidden) stop(); });
  window.addEventListener('pagehide',stop);
  return {update,render};
})();
