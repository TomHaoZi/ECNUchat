'use strict';

// Only the two configured, top-level HTTPS pages exchange data. A password
// challenge proves the destination serves the original registered device key.
(() => {
  const $ = id => document.getElementById(id);
  const {key, mark, site} = lanOriginGuard;
  const setMark = (device, value) => localStorage.setItem(key(device) + '-move', JSON.stringify(value));
  const status = text => { $('move-status').textContent = text; };
  const closed = '迁移连接已中断。请保留两个网址的站点数据，重新打开迁移页面继续。';
  const occupied = '固定网址已有设备资料或正在使用的账号。请保留现有数据，检查是否已完成迁移。';
  const busy = '请关闭这个设备在同一网址打开的其他聊天或迁移标签页，再重试。';
  const userPattern = /^[A-Za-z0-9_.-]{3,20}$/;
  const devicePattern = /^dev-[a-f0-9]{16}$/;
  const stores = ['drafts', 'chunks'];
  let info;
  const requireValue = (valid, message) => { if (!valid) throw Error(message); };
  const id = () => crypto.randomUUID();
  const change = () => localStorage.setItem('ecnu-lan-login-change', id());
  const inviteKeys = device => Object.keys(localStorage).filter(k =>
    k.startsWith(key(device) + '-invite-') && /^[0-9a-f]{64}$/.test(k.slice((key(device) + '-invite-').length)));

  async function validated(raw, account) {
    const state = JSON.parse(raw), p = state?.profile;
    requireValue(p && devicePattern.test(account.device) && userPattern.test(account.username) &&
      p.username === account.username && p.device === account.device && p.identity &&
      (!p.identity.username || p.identity.username === p.username),
      '保存的身份和当前账号不一致。');
    const keys = ECNUcrypto.parseIdentity(p.identity);
    const probe = crypto.getRandomValues(new Uint8Array(32));
    requireValue(ECNUcrypto.edVerify(probe, ECNUcrypto.edSign(keys.ikSign.secretKey, probe), keys.ikSign.publicKey) &&
      ECNUcrypto.edVerify(new Uint8Array([...keys.spk.publicKey, ...new TextEncoder().encode(p.username)]),
        keys.spkSignature, keys.ikSign.publicKey) && await ECNUcrypto.fingerprintOf(keys.ikSign.publicKey) === p.fingerprint,
      '设备密钥或指纹校验失败。');
    return state;
  }

  function media(device) {
    return new Promise((resolve, reject) => {
      const req = indexedDB.open(key(device) + '-media', 1);
      req.onupgradeneeded = () => { for (const name of stores) req.result.createObjectStore(name); };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error);
    });
  }
  function operation(db, name, mode, run) {
    return new Promise((resolve, reject) => {
      const tx = db.transaction(name, mode, mode === 'readwrite' ? {durability:'strict'} : {});
      const req = run(tx.objectStore(name));
      tx.oncomplete = () => resolve(req.result);
      tx.onabort = () => reject(tx.error || Error('附件存储操作失败。'));
    });
  }
  async function copyMedia(device, nonce, request) {
    const db = await media(device);
    const counts = {};
    try {
      for (const name of stores) {
        counts[name] = 0;
        let last;
        for (;;) {
          const row = await operation(db, name, 'readonly', store =>
            store.openCursor(last === undefined ? null : IDBKeyRange.lowerBound(last, true)));
          if (!row) break;
          last = row.key;
          // Apply backpressure even for a long history of megabyte-sized chunks.
          await request('entry', {nonce, name, k:last, value:row.value});
          counts[name]++;
        }
      }
    } finally { db.close(); }
    return counts;
  }
  async function verifyMedia(db, counts) {
    for (const name of stores) {
      requireValue(counts?.[name] === await operation(db, name, 'readonly', store => store.count()),
        '附件或草稿的数量不符，请保留两个网址的数据。');
    }
  }

  // Authentication and application writes at this origin also hold -use.
  // The original release already used -state and ecnu-login- for ratchets and proofs.
  function exclusive(device, run) {
    return navigator.locks.request(key(device) + '-use', {ifAvailable:true}, lock => {
      requireValue(lock, busy);
      return navigator.locks.request('ecnu-login-' + device, () =>
        navigator.locks.request(key(device) + '-state', run));
    });
  }

  // Each request resolves only after the peer has completed the operation
  // (including IndexedDB transaction completion for an attachment or draft).
  function channel(port, handle) {
    let sequence = 0;
    const pending = new Map();
    port.onmessage = async ({data}) => {
      if (data.reply !== undefined) {
        const item = pending.get(data.reply);
        if (!item) return;
        clearTimeout(item.timer);
        pending.delete(data.reply);
        if (data.error) item.reject(Error(data.error)); else item.resolve(data.value);
        return;
      }
      try { port.postMessage({reply:data.n, value:await handle(data.action, data.value)}); }
      catch (e) { port.postMessage({reply:data.n, error:e.message || closed}); }
    };
    return (action, value) => new Promise((resolve, reject) => {
      const n = ++sequence;
      const timer = setTimeout(() => { pending.delete(n); reject(Error(closed)); }, action === 'copy' ? 600000 : 30000);
      pending.set(n, {resolve, reject, timer});
      port.postMessage({n, action, value});
    });
  }

  function accountMarks(phases) {
    return Object.keys(localStorage).filter(k => /^ecnu-chat-v2-lan-dev-[a-f0-9]{16}-move$/.test(k))
      .map(k => JSON.parse(localStorage.getItem(k))).filter(r => phases.includes(r?.phase));
  }
  function choices(accounts, select) {
    const field = $('move-choice');
    for (const account of accounts) field.add(new Option(account.username, account.device));
    field.hidden = field.labels[0].hidden = accounts.length < 2;
    field.onchange = () => select(accounts[field.selectedIndex]);
    if (accounts.length) select(accounts[0]);
  }

  async function source(session) {
    const accounts = accountMarks(['sourceSealed', 'sourceDone']);
    if (session && !accounts.some(a => a.device === session.device))
      accounts.unshift({username:session.user, device:session.device});
    if (!accounts.length) { status('请先在这个旧网址登录原账号，再从设置进入迁移。'); return; }
    let selected, popup, offer, inProgress = false;
    choices(accounts, account => {
      selected = account;
      const sealed = mark(account.device);
      $('move-context').textContent = account.username + ' 的固定网址为 ' + info.origin +
        '。两个标签页须使用同一浏览器。迁移完成后，请在固定网址继续聊天。';
      $('move-open').hidden = sealed?.phase === 'sourceDone';
      $('move-home').href = '/'; $('move-home').textContent = '返回聊天'; status('');
      if (sealed?.phase === 'sourceDone') {
        status('这个账号已迁移。'); $('move-home').href = info.origin; $('move-home').textContent = '打开固定网址';
      }
    });

    $('move-open').onclick = () => {
      try {
        const saved = mark(selected.device);
        requireValue(!saved || saved.to === info.origin, '这个设备已有其他迁移记录。');
        offer = saved || {...selected, phase:'offering', from:location.origin, to:info.origin, id:id()};
        if (!saved) setMark(offer.device, offer);
        popup = window.open(info.origin + '/move.html', '_blank');
        requireValue(popup, '请允许本页打开固定网址的标签页，再点一次。');
        status('请在固定网址输入原账号密码。');
      } catch (e) { status(e.message); }
    };
    window.addEventListener('message', ev => {
      if (!popup || popup !== ev.source || ev.origin !== info.origin || ev.data !== 'ecnu-move-ready' || !offer) return;
      const {port1, port2} = new MessageChannel();
      const account = offer;
      const request = channel(port1, async (action, receiver) => {
        requireValue(action === 'copy' && !inProgress, '无效的迁移请求。');
        inProgress = true;
        try {
          await exclusive(account.device, async () => {
            let record = mark(account.device);
            requireValue(record?.id === account.id && record.to === info.origin, '迁移记录已变化。');
            if (record.phase === 'sourceDone') throw Error('已经迁移过此设备。');
            if (record.phase === 'offering') {
              requireValue(session?.device === account.device, '请重新登录旧网址。');
              // Signal previously deployed tabs to unload, while holding their
              // original ratchet lock so they cannot race the snapshot.
              change();
              const raw = localStorage.getItem(key(account.device));
              const state = await validated(raw, account);
              requireValue(state.profile.identity.ik_sign_pub === receiver.publicKey, '原设备与固定网址绑定的密钥不同。');
              const invites = inviteKeys(account.device).map(k => [k, localStorage.getItem(k)]);
              const nonce = await request('begin', {raw, invites});
              const counts = await copyMedia(account.device, nonce, request);
              await request('prepared', {nonce, counts});
              // Destination data is now durable and fenced. Seal the source
              // before giving the destination permission to authenticate it.
              record = {...record, phase:'sourceSealed', nonce};
              setMark(account.device, record);
              status('本机数据已复制，正在固定网址验证原设备。');
            } else {
              requireValue(record.phase === 'sourceSealed' && record.nonce === receiver.nonce,
                '固定网址原先接收的数据已不可用，无法重放旧设备状态。');
            }
            const raw = localStorage.getItem(key(account.device));
            if (JSON.parse(raw)?.profile) {
              // Even a cached older login/script cannot load this namespace
              // as a live device. Keep the original for interruption recovery.
              localStorage.setItem(key(account.device), '{"movedDevice":' + raw + '}');
            }
            await request('activate', {nonce:record.nonce});
            setMark(account.device, {...record, phase:'sourceDone'});
            $('move-open').hidden = true;
            $('move-home').href = info.origin;
            $('move-home').textContent = '打开固定网址';
            status('迁移完成。请在固定网址继续聊天。');
          });
        } catch (e) { status(e.message); throw e; }
        finally { inProgress = false; }
      });
      popup.postMessage({type:'ecnu-move-offer', id:account.id, device:account.device, username:account.username},
        info.origin, [port2]);
    });
  }

  async function post(action, body) {
    const r = await fetch('/auth/' + action, {method:'POST', redirect:'error',
      headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)});
    const data = await r.json();
    if (!r.ok) throw Error(({LOGIN_FAILED:'用户名或密码不正确。', TOO_MANY_ATTEMPTS:'操作较频繁，请稍后再试。',
      EXPIRED_CHALLENGE:'验证已过期，请再次输入密码继续。', DEVICE_KEY_MISMATCH:'主机拒绝了这个设备的密钥。',
      DEVICE_REVOKED:'主机已撤销这台设备。'})[data.error] || '主机没有通过设备验证，请检查账号和局域网连接。');
    return data;
  }

  async function challengeFor(account) {
    const c = await post('login', {username:account.username, password:$('move-password').value, moveFrom:account.from});
    const expected = ['ECNUchat-LAN device login v1', location.origin, account.username, account.device,
      c.challenge, 'move-from', account.from].join('\n');
    requireValue(c.username === account.username && c.device === account.device && c.publicKey && !c.needsBundle &&
      /^[A-Za-z0-9_-]{43}$/.test(c.challenge) && c.message === expected, '固定网址未找到原设备，请核对主机和原账号。');
    return c;
  }

  async function activate(account, nonce, db) {
    let record = mark(account.device);
    requireValue(record?.id === account.id && nonce === record.nonce && record.from === account.from, closed);
    if (record.phase === 'done') return;
    requireValue(['prepared', 'destSealed'].includes(record.phase), closed);
    await verifyMedia(db, record.counts);
    record = {...record, phase:'destSealed'};
    setMark(account.device, record);
    const state = await validated(localStorage.getItem(key(account.device)), account);
    const c = await challengeFor(account);
    const p = state.profile;
    requireValue(p.identity.ik_sign_pub === c.publicKey, '固定网址绑定的设备密钥不同。');
    const signing = ECNUcrypto.parseIdentity(p.identity).ikSign;
    const signature = ECNUcrypto.edSign(signing.secretKey, new TextEncoder().encode(c.message));
    await post('finish', {challenge:c.challenge, publicKey:c.publicKey,
      signature:btoa(String.fromCharCode(...signature)), moveFrom:account.from});
    setMark(account.device, {...record, phase:'done'});
    change();
  }

  async function destination(session) {
    let account, request, currentKey, db, copying = false;
    function form(a) {
      account = a;
      $('move-user').value = a.username;
      $('move-form').hidden = false;
      $('move-context').textContent = '将 ' + a.from + ' 保存的身份、好友、聊天记录和附件迁入 ' + location.origin + '。';
    }
    const pending = accountMarks(['destSealed']);
    if (pending.length) {
      choices(pending, form);
      status('本机数据已复制，请验证原账号以完成上次迁移。');
    }
    if (window.opener && !window.opener.closed) {
      const opener = window.opener;
      window.addEventListener('message', ev => {
        const a = ev.data;
        if (request || $('move-submit').disabled || ev.source !== opener || ev.origin !== info.legacy_origin || a?.type !== 'ecnu-move-offer' ||
            !devicePattern.test(a.device) || !userPattern.test(a.username) || !ev.ports[0]) return;
        $('move-choice').hidden = $('move-choice').labels[0].hidden = true;
        form({device:a.device, username:a.username, id:a.id, from:info.legacy_origin, to:location.origin});
        status('请验证原账号，以接收这个设备的聊天记录。');
        request = channel(ev.ports[0], async (action, data) => {
          requireValue(copying, '请先在固定网址验证设备账号。');
          if (action === 'begin') {
            const r = mark(account.device);
            requireValue(!r || r.id === account.id && ['copying','prepared'].includes(r.phase), occupied);
            const state = await validated(data.raw, account);
            requireValue(state.profile.identity.ik_sign_pub === currentKey && Array.isArray(data.invites), '设备密钥不一致。');
            const prefix = key(account.device) + '-invite-';
            for (const [k, value] of data.invites) {
              requireValue(k.startsWith(prefix) && /^[0-9a-f]{64}$/.test(k.slice(prefix.length)) && typeof value === 'string', '邀请码数据无效。');
            }
            const nonce = id();
            setMark(account.device, {...account, phase:'copying', nonce});
            // Only a marker created on an empty namespace permits a retry.
            for (const name of stores) await operation(db, name, 'readwrite', store => store.clear());
            for (const k of inviteKeys(account.device)) localStorage.removeItem(k);
            for (const [k, value] of data.invites) localStorage.setItem(k, value);
            state.lanOriginMoveSource = account.from;
            localStorage.setItem(key(account.device), JSON.stringify(state));
            return nonce;
          }
          const record = mark(account.device);
          requireValue(record?.id === account.id && record.nonce === data.nonce, closed);
          if (action === 'entry') {
            requireValue(record.phase === 'copying' && stores.includes(data.name), '附件数据无效。');
            await operation(db, data.name, 'readwrite', store => store.add(data.value, data.k));
            return;
          }
          if (action === 'prepared') {
            requireValue(record.phase === 'copying', closed);
            await verifyMedia(db, data.counts);
            setMark(account.device, {...record, phase:'prepared', counts:data.counts});
            return;
          }
          requireValue(action === 'activate', '无效的迁移请求。');
          await activate(account, data.nonce, db);
        });
      });
      opener.postMessage('ecnu-move-ready', info.legacy_origin);
      if (!pending.length) status('正在连接原网址…');
    } else if (!pending.length) {
      status('请在原网址登录后，从设置选择“把本机聊天迁到固定网址”。');
      return;
    }
    $('move-form').onsubmit = async ev => {
      ev.preventDefault();
      const button = $('move-submit');
      if (button.disabled) return;
      button.disabled = true;
      try {
        await exclusive(account.device, async () => {
          const r = mark(account.device);
          requireValue(!session || session.device === account.device && r?.id === account.id, occupied);
          requireValue(!r || r.id === account.id && r.from === account.from, occupied);
          db = await media(account.device);
          if (!r) {
            requireValue(!Object.keys(localStorage).some(k => k === key(account.device) || k.startsWith(key(account.device) + '-')), occupied);
            for (const name of stores) requireValue(!await operation(db, name, 'readonly', store => store.count()), occupied);
          }
          if (request) {
            const c = await challengeFor(account);
            currentKey = c.publicKey;
            status('正在复制本机数据，请保留两个标签页。');
            copying = true;
            await request('copy', {publicKey:c.publicKey, nonce:r?.nonce});
          } else {
            requireValue(r?.phase === 'destSealed', closed);
            await activate(account, r.nonce, db);
          }
        });
        $('move-password').value = '';
        $('move-form').hidden = true;
        status('迁移完成。');
        location.replace('/');
      } catch (e) { status(e.message || closed); }
      finally { copying = false; db?.close(); button.disabled = false; }
    };
  }

  (async () => {
    requireValue(window.top === window && navigator.locks && crypto.subtle && window.indexedDB,
      '请在支持安全存储的浏览器里直接打开受信任的 HTTPS 网址。');
    info = await site();
    // SameSite=Strict cookies may be omitted on the cross-site popup's first
    // navigation. This same-origin read sees its actual authenticated session.
    const response = await fetch('/move.html', {redirect:'error', cache:'no-store'});
    requireValue(response.ok, '无法读取这个网址的设备信息。');
    const html = new DOMParser().parseFromString(await response.text(), 'text/html');
    const session = html.querySelector('meta[name="ecnu-lan-device"]')?.dataset;
    if (location.origin === info.legacy_origin) await source(session); else await destination(session);
  })().catch(e => status(e.message));
})();
