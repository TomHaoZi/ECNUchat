'use strict';

(() => {
  const el = id => document.getElementById(id);
  const user = el('login-user'), password = el('login-password'), confirm = el('confirm-password');
  const submit = el('submit-login'), toggle = el('toggle-signup'), status = el('login-status');
  let signup = false;

  async function showStableSite() {
    const response = await fetch('/lan-site.json',{cache:'no-store'});
    if (!response.ok) return;
    const site = await response.json();
    if (site.legacy_origin !== location.origin || site.origin === location.origin) return;
    const target = new URL(site.origin);
    if (target.origin !== site.origin || target.protocol !== 'https:' || target.port !== location.port ||
        !/^[a-z0-9-]+\.local$/.test(target.hostname)) return;
    const link = el('stable-site');
    link.href = target.origin+'/';
    link.textContent = '日常登录请收藏固定网址 '+target.host+'。已有旧账号可先在本页登录并迁移。';
    link.hidden = false;
    el('stable-ca').hidden = false;
  }
  showStableSite().catch(() => {});
  el('resume-move').hidden = !Object.keys(localStorage).some(k => {
    if (!/^ecnu-chat-v2-lan-dev-[a-f0-9]{16}-move$/.test(k)) return false;
    try { return ['sourceSealed','destSealed','copying','prepared'].includes(JSON.parse(localStorage.getItem(k))?.phase); }
    catch { return false; }
  });

  function setMode(register) {
    signup = register;
    confirm.hidden = confirm.labels[0].hidden = el('signup-hint').hidden = !register;
    confirm.required = register;
    confirm.value = '';
    password.autocomplete = register ? 'new-password' : 'current-password';
    password.minLength = register ? 6 : 1;
    user.pattern = register ? '[A-Za-z0-9_]{3,20}' : '.{3,20}';
    submit.textContent = register ? '注册并登录' : '登录';
    toggle.textContent = register ? '返回登录' : '注册账号';
    status.textContent = '';
  }
  const errors = {
    NAME_TAKEN: '用户名已注册。已有账号请登录，或换一个用户名。',
    LOGIN_FAILED: '用户名或密码不正确。',
    INVALID_SIGNUP: '请检查用户名和密码长度。',
    INVALID_CREDENTIALS: '请输入有效的用户名和密码。',
    TOO_MANY_ATTEMPTS: '操作较频繁，请稍后再试。',
    DEVICE_MOVED: '这台设备已迁到固定网址，请用同一浏览器打开固定网址登录。',
    DEVICE_KEY_MISMATCH: '当前设备密钥与账号绑定的密钥不符。请用原浏览器打开原网址，并保留站点数据。',
    DEVICE_REVOKED: '这台设备已被移除，请联系主机为新设备签发凭据。',
    EXPIRED_CHALLENGE: '本次登录已过期，请重新登录。'
  };
  async function post(action, body) {
    const response = await fetch('/auth/' + action, {method: 'POST',
      headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)});
    const data = await response.json();
    if (!response.ok) throw new Error(errors[data.error] || '登录请求失败，请重试。');
    return data;
  }
  async function prove(challenge, username) {
    const {device, publicKey} = challenge;
    const message = ['ECNUchat-LAN device login v1', location.origin, username, device, challenge.challenge].join('\n');
    if (challenge.username !== username || !/^dev-[a-f0-9]{16}$/.test(device) ||
        !/^[A-Za-z0-9_-]{43}$/.test(challenge.challenge) || challenge.message !== message) {
      throw new Error('登录信息无效，请重新打开局域网地址。');
    }
    const storageKey = 'ecnu-chat-v2-lan-' + device;
    const saved = JSON.parse(localStorage.getItem(storageKey) || '{}');
    const pendingPrefix = storageKey + '-enrolling-';
    let profile = saved.profile || (publicKey && JSON.parse(localStorage.getItem(pendingPrefix + publicKey)));
    if (publicKey && !profile) {
      const configured = await lanOriginGuard.site().catch(() => null);
      if (configured?.origin === location.origin) {
        throw new Error('密码已通过。请用原浏览器打开保存聊天记录的旧网址，登录后从“设置”选择“把本机聊天迁到固定网址”。');
      }
      throw new Error('密码已通过。当前网址在此浏览器中找不到原设备密钥。同一手机换网址或使用无痕模式也会出现这个提示。请保留站点数据，用原浏览器打开原网址。若要在此网址继续用原用户名，可请主机为它签发新的设备凭据。');
    }
    if (!profile) {
      const id = ECNUcrypto.generateIdentity(username);
      profile = {username, device, identity: ECNUcrypto.serializeIdentity(id),
        fingerprint: await ECNUcrypto.fingerprintOf(id.ikSign.publicKey), createdAt: Date.now(), lanRegistrationPending: true};
      // Stage under this exact public key. Concurrent first logins cannot
      // overwrite each other, and a lost finish response can be retried.
      localStorage.setItem(pendingPrefix + profile.identity.ik_sign_pub, JSON.stringify(profile));
    }
    if (profile.username !== username || profile.device !== device || (publicKey && publicKey !== profile.identity.ik_sign_pub)) {
      throw new Error(errors.DEVICE_KEY_MISMATCH);
    }
    const id = ECNUcrypto.parseIdentity(profile.identity);
    const sig = ECNUcrypto.edSign(id.ikSign.secretKey, new TextEncoder().encode(message));
    await post('finish', {challenge: challenge.challenge, publicKey: profile.identity.ik_sign_pub,
      signature: btoa(String.fromCharCode(...sig))});
    if (!saved.profile || challenge.needsBundle) {
      const current = JSON.parse(localStorage.getItem(storageKey) || '{}');
      if (current.profile && current.profile.identity.ik_sign_pub !== profile.identity.ik_sign_pub) {
        throw new Error(errors.DEVICE_KEY_MISMATCH);
      }
      profile = current.profile || profile;
      if (challenge.needsBundle) profile.lanRegistrationPending = true;
      localStorage.setItem(storageKey, JSON.stringify({...current, profile}));
      localStorage.removeItem(pendingPrefix + profile.identity.ik_sign_pub);
    }
  }
  toggle.onclick = () => setMode(!signup);
  el('show-password').onchange = ev => { password.type = confirm.type = ev.target.checked ? 'text' : 'password'; };
  el('login-form').onsubmit = async ev => {
    ev.preventDefault();
    if (submit.disabled) return;
    if (signup && password.value !== confirm.value) { status.textContent = '两次密码不一致。'; return; }
    const username = user.value.trim();
    submit.disabled = toggle.disabled = true;
    try {
      if (!crypto.subtle) throw new Error('请用受信任的局域网 HTTPS 地址打开。');
      status.textContent = signup ? '正在注册…' : '正在登录…';
      const data = await post(signup ? 'register' : 'login', {username, password: password.value});
      setMode(false); // Registration succeeded. A retry uses the same credential and identity.
      status.textContent = '正在验证本机身份…';
      await lanOriginGuard.shared(data.device, () => navigator.locks
        ? navigator.locks.request('ecnu-login-' + data.device, () => prove(data, username))
        : prove(data, username));
      password.value = '';
      localStorage.setItem('ecnu-lan-login-change', crypto.randomUUID());
      location.replace('/');
    } catch (error) {
      status.textContent = error instanceof TypeError ? '连接失败，请确认仍在同一局域网。' : error.message;
    } finally { submit.disabled = toggle.disabled = false; }
  };
  window.addEventListener('pageshow', event => { if (event.persisted) location.reload(); });
})();
