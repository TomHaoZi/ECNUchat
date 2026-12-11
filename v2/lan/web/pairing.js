'use strict';

// The code locates a sealed offer. Each direction signs the entire pairing
// transcript and encrypts it for the peer's identity-signed X25519 prekey.
const lanPairing = (() => {
  const $ = id => document.getElementById(id);
  const utf8 = new TextEncoder();
  const encode = bytes => b64(bytes).replace(/=/g, '').replace(/\+/g, '-').replace(/\//g, '_');
  const decode = value => unb64(value.replace(/-/g, '+').replace(/_/g, '/'));
  const post = (action, body) => relayJson('/v1/pair/' + action, {method:'POST',
    headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
  const failure = {
    OWN_INVITE: '这是本机的邀请码，请输入对方的邀请码。',
    INVITE_USED: '这个邀请码已使用，请对方生成新码。',
    INVITE_UNAVAILABLE: '邀请码无效或已过期，请核对或请对方生成新码。',
    INVITE_LIMIT: '还有多个有效邀请码，请使用已生成的邀请码或稍后重试。',
    INVITE_NOT_FOR_DEVICE: '这个邀请码只限指定账号的指定设备使用。',
    TARGET_CHANGED: '对方设备密钥已变更，请重新核对指纹。',
    DEVICE_NOT_READY: '设备尚未启用，请先登录聊天。'
  };
  const describe = error => failure[error.code] || (error instanceof TypeError ? '连接失败，请检查局域网后重试。' : error.message);

  async function identifier(code) {
    if (!/^[A-Za-z0-9_-]{22}$/.test(code) || encode(decode(code)) !== code) {
      throw new Error('请粘贴新版的 22 位邀请码。');
    }
    const digest = await crypto.subtle.digest('SHA-256', utf8.encode('ECNUchat invite lookup v1\n' + code));
    return Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, '0')).join('');
  }
  const slot = id => STORE_KEY + '-invite-' + id;
  const loadEntry = id => JSON.parse(localStorage.getItem(slot(id)));
  const storeEntry = (id, e) => localStorage.setItem(slot(id), JSON.stringify(e));
  async function clearExpired() {
    const prefix = slot('');
    const candidates = Object.keys(localStorage).filter(k =>
      k.startsWith(prefix) && JSON.parse(localStorage.getItem(k))?.createdAt < Date.now() - 600000);
    if (!candidates.length) return;
    // A code may have been used just before expiry while this browser was
    // offline. Keep its local secret until the server confirms delivery.
    const {ids} = await relayJson('/v1/pair/active');
    const keep = new Set(ids);
    for (const k of candidates) if (!keep.has(k.slice(prefix.length))) localStorage.removeItem(k);
  }
  const identityFields = p => [p.username, p.device, p.fingerprint];
  function binding(id, code, role, from, to, origin=lanSiteOrigin) {
    return utf8.encode(JSON.stringify(['ECNUchat sealed pairing v1', origin, id, code, role,
      identityFields(from), identityFields(to)]));
  }
  async function verifiedBundle(peer) {
    const query = new URLSearchParams({username:peer.username, device:peer.device});
    const bundle = ECNUcrypto.parseBundle(await relayJson('/v1/pair/bundle?' + query), peer.username);
    if (await ECNUcrypto.fingerprintOf(bundle.ik_sign_pub) !== peer.fingerprint) throw new Error(failure.TARGET_CHANGED);
    return bundle; // parseBundle has verified the Ed25519 signature on spk_pub.
  }
  function seal(message, recipient) {
    const ephemeral = nacl.box.keyPair();
    const nonce = crypto.getRandomValues(new Uint8Array(nacl.box.nonceLength));
    const signed = nacl.sign(message, myIdentity().ikSign.secretKey);
    const cipher = nacl.box(signed, nonce, recipient.spk_pub, ephemeral.secretKey);
    return encode(new Uint8Array([...ephemeral.publicKey, ...nonce, ...cipher]));
  }
  function verifySeal(proof, sender, id, code, role, from, to) {
    const bytes = decode(proof);
    const signed = nacl.box.open(bytes.slice(56), bytes.slice(32,56), bytes.slice(0,32), myIdentity().spk.secretKey);
    const actual = signed && nacl.sign.open(signed, sender.ik_sign_pub);
    const origin = actual && lanSignatureOrigins.find(site => nacl.verify(actual,binding(id,code,role,from,to,site)));
    if (!origin) throw new Error('邀请签名或密文核验失败。');
    return origin;
  }
  async function claim(code) {
    const id = await identifier(code);
    const offer = await post('resolve', {id});
    const peer = offer.peer;
    const bundle = await verifiedBundle(peer);
    const origin = verifySeal(peer.proof,bundle,id,code,'owner',peer,state.profile);
    let entry = loadEntry(id);
    if (!entry) {
      entry = {role:'guest', code, peer:identityFields(peer), createdAt:Date.now(),
        proof:seal(binding(id, code, 'guest', state.profile, peer, origin), bundle)};
      storeEntry(id, entry);
    }
    if (entry.role !== 'guest' || JSON.stringify(entry.peer) !== JSON.stringify(identityFields(peer))) {
      throw new Error('邀请中的设备已变更。');
    }
    return post('claim', {id, proof:entry.proof});
  }
  async function verifyDevice(peer) {
    const invite = {username:peer.username, device:peer.device, relay:location.origin, fingerprint:peer.fingerprint};
    let friend = state.friends.find(f => f.username === peer.username);
    const fresh = !friend;
    if (fresh) { friend = {...invite, devices:[]}; state.friends.push(friend); }
    try { await readFriendDirectory(friend, invite); }
    catch (error) {
      if (fresh) { state.friends = state.friends.filter(f => f !== friend); persist(); renderAll(); }
      throw error;
    }
  }
  async function apply(event) {
    const entry = loadEntry(event.id);
    const peer = event.peer;
    if (!entry || entry.role !== event.role || !peer || !USER_RE.test(peer.username) ||
        !/^[\w.-]{1,64}$/.test(peer.device) || !inviteFingerprint(peer.fingerprint) ||
        !/^[A-Za-z0-9_-]{180,1800}$/.test(peer.proof) ||
        JSON.stringify(entry.peer) !== JSON.stringify(identityFields(peer))) throw new Error('邀请记录无法核验，请重新配对。');
    const other = entry.role === 'owner' ? 'guest' : 'owner';
    verifySeal(peer.proof,await verifiedBundle(peer),event.id,entry.code,other,peer,state.profile);
    if (!entry.applied) {
      await verifyDevice(peer);
      // Save the pin before releasing any mail. An interrupted ACK can be
      // retried without adding back a contact the user has since removed.
      entry.applied = true; storeEntry(event.id, entry);
    }
    await post('ack', {id:event.id});
    localStorage.removeItem(slot(event.id));
    return peer.username;
  }
  async function sync(events) {
    let acknowledged = false;
    for (const event of events) {
      try {
        await withRatchet(async () => {
          if (!loadEntry(event.id)) return; // A re-pair with this device can release held mail.
          const name = await apply(event);
          acknowledged = true;
          lanView.notify('已与 ' + name + ' 互加好友');
        });
      } catch (error) { lanView.notify('好友配对尚未完成：' + describe(error)); }
    }
    return acknowledged;
  }
  async function generate(button) {
    button.disabled = true;
    try {
      const code = encode(crypto.getRandomValues(new Uint8Array(16)));
      const target = targets.find(t => t.device === $('target-device').value);
      if (!target) throw new Error('请先选择对方设备。');
      const id = await identifier(code);
      const proof = seal(binding(id, code, 'owner', state.profile, target), await verifiedBundle(target));
      storeEntry(id, {code, role:'owner', peer:identityFields(target), createdAt:Date.now()});
      let result;
      try {
        result = await post('create', {id, proof, target:target.username + ':' + target.device, targetKey:target.fingerprint});
      } catch (error) { localStorage.removeItem(slot(id)); throw error; }
      if (!targets.includes(target) || $('target-device').value !== target.device) return;
      const until = new Date(result.expires * 1000).toLocaleTimeString('zh-CN', {hour:'2-digit', minute:'2-digit'});
      $('issued-target').textContent = '仅供 ' + target.username + ' 的 ' + target.device + ' 使用，' + until + ' 前有效。';
      $('issued-code').value = code;
      $('issued-panel').hidden = false;
      lanView.notify('邀请码已生成，10 分钟内有效，仅供一台设备使用。');
    } catch (error) { lanView.notify(describe(error)); }
    finally { button.disabled = false; }
  }
  async function redeem(code, button) {
    if (button.disabled) return;
    button.disabled = true;
    try {
      const name = await withRatchet(async () => apply(await claim(code)));
      $('invite').value = '';
      $('pair').close();
      lanView.showChats();
      lanView.notify('已添加 ' + name + '，对方上线后会自动收到好友和消息。');
    } catch (error) { lanView.notify(describe(error)); }
    finally { button.disabled = false; }
  }
  let targets = [];
  function resetTargets() {
    targets = [];
    $('target-panel').hidden = $('issued-panel').hidden = true;
    $('issued-code').value = '';
  }
  function showTarget() {
    const target = targets.find(t => t.device === $('target-device').value);
    $('target-pin').textContent = target ? target.fingerprint : '';
    $('generate-code').disabled = !target;
    $('issued-panel').hidden = true;
  }
  $('target-user').oninput = resetTargets;
  $('find-target').onclick = async () => {
    resetTargets();
    const user = $('target-user').value.trim();
    if (!USER_RE.test(user)) { lanView.notify('请输入对方的用户名。'); return; }
    try {
      const data = await relayJson('/v1/directory?username=' + encodeURIComponent(user));
      const rows = await Promise.all(data.devices.filter(d => d.ik_sign_pub && d.device !== state.profile.device)
        .map(async d => ({username:user, device:d.device, fingerprint:await ECNUcrypto.fingerprintOf(unb64(d.ik_sign_pub))})));
      if ($('target-user').value.trim() !== user) return;
      if (!rows.length) { lanView.notify('没有可邀请的设备，请确认对方已注册并登录。'); return; }
      targets = rows;
      $('target-device').replaceChildren(...rows.map(t => new Option(t.device, t.device)));
      if (rows.length > 1) $('target-device').prepend(new Option('请选择对方设备', '', true, true));
      $('target-panel').hidden = false; $('pair-status').textContent = '';
      showTarget();
    } catch (error) { lanView.notify(describe(error)); }
  };
  $('target-device').onchange = showTarget;
  $('generate-code').onclick = ev => generate(ev.currentTarget);
  $('copy-code').onclick = async () => {
    try { await navigator.clipboard.writeText($('issued-code').value); lanView.notify('已复制邀请码'); }
    catch { $('issued-code').focus(); $('issued-code').select(); lanView.notify('请复制选中的邀请码'); }
  };
  return {redeem, sync, clearExpired};
})();
