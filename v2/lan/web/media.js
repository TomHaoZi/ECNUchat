'use strict';

const lanMedia = (() => {
  const chunk = 1024 * 1024, limit = 256 * chunk;
  const idPattern = /^[0-9a-f]{32}$/;
  const audioTypes = /^audio\/(?:webm|ogg|mp4)(?:;\s*codecs=["a-zA-Z0-9., -]+)?$/i;
  const running = new Set();
  let database;
  function db() {
    if (!database) database = new Promise((resolve, reject) => {
      const req = indexedDB.open(STORE_KEY + '-media', 1);
      req.onupgradeneeded = () => { req.result.createObjectStore('drafts'); req.result.createObjectStore('chunks'); };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => { database = null; reject(req.error); };
    });
    return database;
  }
  async function local(store, op, ...args) {
    const conn = await db();
    return new Promise((resolve, reject) => {
      const tx = conn.transaction(store, op === 'get' || op === 'getKey' ? 'readonly' : 'readwrite');
      const req = tx.objectStore(store)[op](...args);
      tx.oncomplete = () => resolve(req.result);
      tx.onabort = () => reject(tx.error || req.error);
    });
  }
  function nameOf(name) {
    return String(name || '').replace(/[\\/<>:"|?*\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/g, '_')
      .trim().slice(0, 120).replace(/^[. ]+|[. ]+$/g, '') || '附件';
  }
  function parse(text, expected) {
    const m = JSON.parse(text);
    if (m?.v !== 1 || !idPattern.test(m.id) || m.id !== expected || typeof m.name !== 'string' ||
        !Number.isSafeInteger(m.size) || m.size < 0 || m.size > limit || !/^[A-Za-z0-9+/]{43}=$/.test(m.key) ||
        !['file','voice'].includes(m.type) || (m.type === 'voice' && (!audioTypes.test(m.mime) ||
          !Number.isInteger(m.duration) || m.duration < 1 || m.duration > 60 || !m.size || m.size > 4*chunk))) {
      throw Error('附件信息未通过校验');
    }
    return {v:1, id:m.id, name:nameOf(m.name), size:m.size, key:m.key, type:m.type,
      ...(m.type === 'voice' ? {mime:m.mime, duration:m.duration} : {})};
  }
  function label(m) { return m.type === 'voice' ? '[语音] ' + m.duration + ' 秒' : '[文件] ' + m.name; }
  function sizeText(n) { return n < 1024 ? n+' B' : n < chunk ? Math.ceil(n/1024)+' KiB' : (n/chunk).toFixed(1)+' MiB'; }
  const count = m => Math.max(1, Math.ceil(m.size/chunk));
  const importKey = m => crypto.subtle.importKey('raw', unb64(m.key), 'AES-GCM', false, ['encrypt','decrypt']);
  function cipherParams(m, index, iv) {
    const aad = new TextEncoder().encode(JSON.stringify(['ecnu-lan-file-v1',m.id,m.size,index,count(m)]));
    return {name:'AES-GCM', iv, additionalData:aad};
  }
  async function request(m, index, data) {
    const headers = {'X-ECNU-Device':lanProfile.device};
    if (data) headers['Content-Type'] = 'application/octet-stream';
    const response = await fetch('/v1/files/'+m.id+'/'+index, {method:data ? 'POST' : 'GET', headers, body:data, cache:'no-store'});
    if (response.status === 401) { location.replace('/'); throw Error('请重新登录'); }
    if (!response.ok) throw Error('文件分片传输失败（'+response.status+'）');
    if (data) return null;
    const expected = Math.min(chunk,m.size-index*chunk)+28;
    if (Number(response.headers.get('Content-Length')) !== expected) throw Error('附件分片长度不符');
    return response.arrayBuffer();
  }
  async function stage(friend, file, voice) {
    if (!routableDevices(friend).length) throw Error('请先核验好友设备');
    if (file.size > limit) throw Error('单个文件最大 256 MiB');
    const id = crypto.randomUUID().replace(/-/g, '');
    const m = parse(JSON.stringify({v:1,id,key:b64(crypto.getRandomValues(new Uint8Array(32))),size:file.size,
      name:voice ? (voice.mime.startsWith('audio/mp4') ? '语音.m4a' : voice.mime.startsWith('audio/ogg') ? '语音.ogg' : '语音.webm') : file.name,
      type:voice ? 'voice' : 'file', ...voice}), id);
    try { await local('drafts','add',{m,file},friend.username); }
    catch (e) {
      if (e.name === 'ConstraintError') throw Error('请先继续或取消上一份未发完的附件');
      throw Error('无法保存发送草稿，请检查浏览器可用存储空间');
    }
    return upload(friend);
  }
  async function upload(friend) {
    const peer = friend.username;
    if (running.has(peer)) return;
    running.add(peer);
    try {
      return await withDraftLock(peer, () => uploadDraft(friend));
    } finally { running.delete(peer); lanComposer.refreshDraft(); }
  }
  function withDraftLock(peer, operation) {
    if (!navigator.locks) return operation();
    return navigator.locks.request(STORE_KEY+'-file-'+peer,{ifAvailable:true},lock => {
      if (!lock) throw Error('另一个标签页正在发送这个会话的附件');
      return operation();
    });
  }
  async function uploadDraft(friend) {
    const peer = friend.username;
    const draft = await local('drafts','get',peer);
    if (!draft) return;
    const {m,file} = draft;
    const key = await importKey(m);
    const received = new Set((await relayJson('/v1/files',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({id:m.id,size:m.size})})).received);
    for (let i=0; i<count(m); i++) {
      if (received.has(i)) continue;
      lanComposer.progress(peer, '正在发送 '+m.name+' · '+Math.floor(i/count(m)*100)+'%');
      const bytes = await file.slice(i*chunk,(i+1)*chunk).arrayBuffer();
      const iv = crypto.getRandomValues(new Uint8Array(12));
      const cipher = await crypto.subtle.encrypt(cipherParams(m,i,iv),key,bytes);
      await request(m,i,new Blob([iv,cipher]));
    }
    await sendViaRelay(friend,label(m),m);
    await local('drafts','delete',peer);
    lanChat.notify(m.type === 'voice' ? '语音已发送' : '文件已发送');
  }
  async function pending(peer) { return !!(await local('drafts','getKey',peer)); }
  async function discard(peer) {
    if (!running.has(peer)) await withDraftLock(peer, () => local('drafts','delete',peer));
  }
  async function download(m, onProgress, sink) {
    const key = await importKey(m);
    const parts = [];
    try {
      for (let i=0; i<count(m); i++) {
        const id = [m.id,i];
        let encrypted = await local('chunks','get',id);
        const cached = !!encrypted;
        if (!cached) encrypted = await request(m,i);
        const buf = new Uint8Array(encrypted);
        if (buf.length !== Math.min(chunk, m.size-i*chunk)+28) throw Error('附件分片长度不符');
        let plain;
        try { plain = await crypto.subtle.decrypt(cipherParams(m,i,buf.subarray(0,12)), key, buf.subarray(12)); }
        catch {
          if (cached) await local('chunks','delete',id);
          throw Error('附件完整性校验失败，请重试');
        }
        if (!cached) {
          // Retain verified ciphertext for a retry when space permits.
          try { await local('chunks','put',encrypted,id); } catch { /* The transfer can still finish. */ }
        }
        if (sink) await sink.write(plain); else parts.push(plain);
        onProgress(Math.round((i+1)/count(m)*100));
      }
      if (sink) await sink.close();
    } catch (e) { if (sink) await sink.abort().catch(() => {}); throw e; }
    if (m.type !== 'voice') await local('chunks','delete',IDBKeyRange.bound([m.id,0],[m.id,count(m)])).catch(() => {});
    return sink ? null : new Blob(parts,{type:m.type === 'voice' ? m.mime : 'application/octet-stream'});
  }
  return {stage,upload,pending,discard,parse,label,sizeText,download,running};
})();
