'use strict';

const lanMedia = (() => {
  const chunk = 1024 * 1024, limit = 256 * chunk;
  const idPattern = /^[0-9a-f]{32}$/;
  const audioTypes = /^audio\/(?:webm|ogg|mp4)(?:;\s*codecs=["a-zA-Z0-9., -]+)?$/i;
  const running = new Set();
  const privateDrafts = new Map();
  const activeManifests = new Map();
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
        (m.privacy !== undefined && !['low','high'].includes(m.privacy)) ||
        (m.caption !== undefined && (typeof m.caption !== 'string' || new TextEncoder().encode(m.caption).length > 2000)) ||
        !['file','voice'].includes(m.type) || (m.type === 'voice' && (!audioTypes.test(m.mime) ||
          !Number.isInteger(m.duration) || m.duration < 1 || m.duration > 60 || !m.size || m.size > 4*chunk))) {
      throw Error('附件信息未通过校验');
    }
    return {v:1, id:m.id, name:nameOf(m.name), size:m.size, key:m.key, type:m.type,
      ...(m.privacy ? {privacy:m.privacy} : {}), ...(m.caption ? {caption:m.caption} : {}),
      ...(m.type === 'voice' ? {mime:m.mime, duration:m.duration} :
        /^(image|video)\/[a-z0-9.+-]{1,64}$/i.test(m.mime) ? {mime:m.mime.toLowerCase()} : {})};
  }
  function mediaKind(m) {
    if (m.type !== 'file') return '';
    if (m.mime?.startsWith('image/') || /\.(png|apng|jpe?g|jpe|jfif|gif|webp|bmp|avif|heic|heif|tiff?|svgz?|ico)$/i.test(m.name)) return 'image';
    if (m.mime?.startsWith('video/') || /\.(mp4|m4v|mov|webm|mkv|ogv|avi|wmv|flv|mpeg|mpg|3gp|3g2|ts|m2ts)$/i.test(m.name)) return 'video';
    return '';
  }
  // This bounded signature check only chooses a decoder. Display also requires
  // that decoder to produce a real image or video frame from verified bytes.
  function mediaMime(data) {
    const b = new Uint8Array(data), text = String.fromCharCode(...b.subarray(0,1024));
    if (text.startsWith('\x89PNG\r\n\x1a\n')) return 'image/png';
    if (b[0] === 255 && b[1] === 216 && b[2] === 255) return 'image/jpeg';
    if (text.startsWith('GIF87a') || text.startsWith('GIF89a')) return 'image/gif';
    if (text.startsWith('BM')) return 'image/bmp';
    if (text.startsWith('RIFF') && text.slice(8,12) === 'WEBP') return 'image/webp';
    if (text.startsWith('II\x2a\0') || text.startsWith('MM\0\x2a')) return 'image/tiff';
    if (text.startsWith('\0\0\x01\0') && (b[4] || b[5])) return 'image/x-icon';
    if (text.startsWith('8BPS')) return 'image/vnd.adobe.photoshop';
    if (text.startsWith('\0\0\0\x0cjP  ')) return 'image/jp2';
    if (/^(?:\xef\xbb\xbf)?\s*(?:<\?xml[^>]*>\s*)?(?:<!--[\s\S]*?-->\s*)*<svg[\s>]/i.test(text)) return 'image/svg+xml';
    if (text.startsWith('\x1a\x45\xdf\xa3')) return 'video/webm';
    if (text.startsWith('OggS') && text.includes('theora')) return 'video/ogg';
    if (text.startsWith('RIFF') && text.slice(8,12) === 'AVI ') return 'video/x-msvideo';
    if (text.startsWith('FLV\x01')) return 'video/x-flv';
    if (text.startsWith('\0\0\x01\xba') || text.startsWith('\0\0\x01\xb3')) return 'video/mpeg';
    if (text.slice(4,8) === 'ftyp') {
      if (/^(avif|avis)/.test(text.slice(8))) return 'image/avif';
      if (/^(heic|heix|hevc|mif1)/.test(text.slice(8))) return 'image/heic';
      if (/^(M4A |M4B |M4P )/.test(text.slice(8))) return '';
      if (text.slice(8,12) === 'qt  ') return 'video/quicktime';
      return 'video/mp4';
    }
    return '';
  }
  function label(m) { return m.type === 'voice' ? '[语音] ' + m.duration + ' 秒' : '[文件] ' + m.name; }
  function sizeText(n) { return n < 1024 ? n+' B' : n < chunk ? Math.ceil(n/1024)+' KiB' : (n/chunk).toFixed(1)+' MiB'; }
  const count = m => Math.max(1, Math.ceil(m.size/chunk));
  const importKey = m => crypto.subtle.importKey('raw', unb64(m.key), 'AES-GCM', false, ['encrypt','decrypt']);
  function cipherParams(m, index, iv) {
    const aad = new TextEncoder().encode(JSON.stringify(['ecnu-lan-file-v1',m.id,m.size,index,count(m)]));
    return {name:'AES-GCM', iv, additionalData:aad};
  }
  async function request(m, index, data, signal) {
    const headers = {'X-ECNU-Device':lanProfile.device,'X-ECNU-Group-Epoch':String(lanGroupEpoch)};
    if (data) headers['Content-Type'] = 'application/octet-stream';
    const response = await fetch('/v1/files/'+m.id+'/'+index, {method:data ? 'POST' : 'GET', headers, body:data, cache:'no-store',signal});
    if (response.status === 401) { location.replace('/'); throw Error('请重新登录'); }
    if (!response.ok) throw Error('文件分片传输失败（'+response.status+'）');
    if (data) return null;
    const expected = Math.min(chunk,m.size-index*chunk)+28;
    if (Number(response.headers.get('Content-Length')) !== expected) throw Error('附件分片长度不符');
    return response.arrayBuffer();
  }
  async function encryptPart(m, key, file, index) {
    const bytes = await file.slice(index*chunk,(index+1)*chunk).arrayBuffer();
    const iv = crypto.getRandomValues(new Uint8Array(12));
    const cipher = await crypto.subtle.encrypt(cipherParams(m,index,iv),key,bytes);
    return new Blob([iv,cipher]);
  }
  async function decryptPart(m,key,index,encrypted) {
    const buf = new Uint8Array(encrypted);
    if (buf.length !== Math.min(chunk,m.size-index*chunk)+28) throw Error('附件分片长度不符');
    try {
      return await crypto.subtle.decrypt(cipherParams(m,index,buf.subarray(0,12)),key,buf.subarray(12));
    } catch { throw Error('附件完整性校验失败，请重试'); }
  }
  async function openReader(m) {
    const key = await importKey(m);
    return async (index,signal) => {
      if (!Number.isSafeInteger(index) || index < 0 || index >= count(m)) throw Error('附件分片超出范围');
      signal.throwIfAborted();
      const encrypted = await request(m,index,undefined,signal);
      signal.throwIfAborted();
      const plain = await decryptPart(m,key,index,encrypted);
      signal.throwIfAborted();
      return plain;
    };
  }
  async function makeDraft(m,file) {
    const key = await importKey(m), parts = [];
    for (let i=0; i<count(m); i++) parts.push(await encryptPart(m,key,file,i));
    return {m,encrypted:new Blob(parts)};
  }
  async function stage(friend, file, voice, caption) {
    if (!routableDevices(friend).length) throw Error('请先核验好友设备');
    if (file.size > limit) throw Error('单个文件最大 256 MiB');
    const peer = friend.username, privacy = lanPrivacy.level(peer);
    const mime = voice?.mime || mediaMime(await file.slice(0,1024).arrayBuffer()) || file.type;
    const id = crypto.randomUUID().replace(/-/g, '');
    const m = parse(JSON.stringify({v:1,id,key:b64(crypto.getRandomValues(new Uint8Array(32))),size:file.size,
      name:voice ? (voice.mime.startsWith('audio/mp4') ? '语音.m4a' : voice.mime.startsWith('audio/ogg') ? '语音.ogg' : '语音.webm') : file.name,
      type:voice ? 'voice' : 'file', ...voice, mime, caption, privacy}), id);
    if (running.has(peer)) throw Error('这个会话正在发送附件');
    activeManifests.set(peer,m); running.add(peer);
    try {
      await withDraftLock(peer,async () => {
        if (await pending(peer)) throw Error('请先继续或取消上一份未发完的附件');
        if (lanPrivacy.level(peer) === 'high') m.privacy = 'high';
        if (m.privacy === 'high' && (voice || mediaKind(m))) privateDrafts.set(peer,{m,file});
        else {
          const draft = await makeDraft(m,file);
          try {
            if (m.privacy === 'high' && (voice || mediaKind(m))) privateDrafts.set(peer,{m,file});
            else await local('drafts','add',draft,peer);
          }
          catch (e) {
            if (e.name === 'ConstraintError') throw Error('请先继续或取消上一份未发完的附件');
            throw Error('无法保存发送草稿，请检查浏览器可用存储空间');
          }
        }
        await uploadDraft(friend);
      });
    } finally { activeManifests.delete(peer); running.delete(peer); lanComposer.refreshDraft(); }
  }
  async function upload(friend) {
    const peer = friend.username;
    if (running.has(peer)) return;
    running.add(peer);
    try {
      return await withDraftLock(peer, () => uploadDraft(friend));
    } finally { activeManifests.delete(peer); running.delete(peer); lanComposer.refreshDraft(); }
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
    const draft = privateDrafts.get(peer) || await local('drafts','get',peer);
    if (!draft) return;
    const {m,file,encrypted} = draft;
    if (activeManifests.get(peer)?.privacy === 'high' || lanPrivacy.level(peer) === 'high') m.privacy = 'high';
    activeManifests.set(peer,m);
    const key = encrypted ? null : await importKey(m);
    const received = new Set((await relayJson('/v1/files',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({id:m.id,size:m.size,...(friend.group ? {group:true} : {})})})).received);
    for (let i=0; i<count(m); i++) {
      if (received.has(i)) continue;
      lanComposer.progress(peer, '正在发送 '+m.name+' · '+Math.floor(i/count(m)*100)+'%');
      const part = encrypted ? encrypted.slice(i*(chunk+28),(i+1)*(chunk+28)) : await encryptPart(m,key,file,i);
      await request(m,i,part);
    }
    if (lanPrivacy.level(peer) === 'high' || privateDrafts.get(peer)?.m.privacy === 'high') m.privacy = 'high';
    await sendViaRelay(friend,label(m),m);
    privateDrafts.delete(peer);
    await local('drafts','delete',peer);
    lanChat.notify(m.type === 'voice' ? '语音已发送' : '文件已发送');
  }
  async function pending(peer) { return privateDrafts.has(peer) || !!(await local('drafts','getKey',peer)); }
  async function discard(peer) {
    if (!running.has(peer)) await withDraftLock(peer, async () => {
      privateDrafts.delete(peer);
      await local('drafts','delete',peer);
    });
  }
  const clearChunks = m => local('chunks','delete',IDBKeyRange.bound([m.id,0],[m.id,count(m)]));
  async function clearGroupStorage(groupFiles, privateFiles) {
    for (const [peer,draft] of privateDrafts) {
      if (peer.startsWith('#')) { groupFiles.add(draft.m.id); privateDrafts.delete(peer); }
      else privateFiles.add(draft.m.id);
    }
    const conn = await db();
    return new Promise((resolve,reject) => {
      const tx = conn.transaction(['chunks','drafts'],'readwrite');
      const cursor = tx.objectStore('drafts').openCursor();
      cursor.onsuccess = () => {
        const entry = cursor.result;
        if (entry) {
          const id = entry.value?.m?.id;
          if (typeof entry.key === 'string' && entry.key.startsWith('#')) {
            if (id) groupFiles.add(id);
            entry.delete();
          } else if (id) privateFiles.add(id);
          entry.continue();
          return;
        }
        const chunks = tx.objectStore('chunks');
        for (const id of groupFiles) {
          if (!privateFiles.has(id)) chunks.delete(IDBKeyRange.bound([id,0],[id,Infinity]));
        }
      };
      tx.oncomplete = resolve;
      tx.onabort = () => reject(tx.error || Error('群附件缓存清理失败'));
    });
  }
  async function restrict(peer,protectDraft) {
    const active = activeManifests.get(peer);
    if (active && protectDraft) active.privacy = 'high';
    const media = state.messages.filter(row => row.peer === peer && row.attachment &&
      (protectDraft || row.attachment.privacy === 'high')).map(row => row.attachment);
    for (const m of media) await clearChunks(m);
    if (!protectDraft) return;
    // Also handle resumable plaintext drafts created by older clients.
    const draft = await local('drafts','get',peer);
    if (!draft) return;
    const restrictedMedia = draft.m.type === 'voice' || mediaKind(draft.m);
    if (draft.m.privacy === 'high' && draft.encrypted && !restrictedMedia) return;
    draft.m.privacy = 'high';
    const replacement = restrictedMedia ? null : draft.file ? await makeDraft(draft.m,draft.file) : draft;
    const conn = await db();
    await new Promise((resolve,reject) => {
      const tx = conn.transaction('drafts','readwrite');
      const store = tx.objectStore('drafts'), get = store.get(peer);
      get.onsuccess = () => {
        if (get.result?.m.id !== draft.m.id) return;
        if (replacement) store.put(replacement,peer);
        else { privateDrafts.set(peer,draft); store.delete(peer); }
      };
      tx.oncomplete = resolve; tx.onabort = () => reject(tx.error);
    });
  }
  async function download(m, onProgress, sink, {peer,signal,exporting=false,previewHead}={}) {
    const key = await importKey(m);
    const parts = [];
    const high = () => lanPrivacy.forMedia(peer,m) === 'high';
    const check = () => {
      if (signal?.aborted) throw new DOMException('已取消','AbortError');
      if (exporting && high() && mediaKind(m)) throw Error('私密媒体仅可临时查看');
    };
    try {
      for (let i=0; i<count(m); i++) {
        check();
        if (i === 0 && previewHead && !sink && !exporting) {
          parts.push(previewHead);
          onProgress(Math.round(100/count(m)));
          continue;
        }
        const id = [m.id,i];
        let encrypted = !high() && await local('chunks','get',id);
        const cached = !!encrypted;
        if (!cached) encrypted = await request(m,i,undefined,signal);
        let plain;
        try { plain = await decryptPart(m,key,i,encrypted); }
        catch (error) {
          if (cached) await local('chunks','delete',id);
          throw error;
        }
        check();
        if (i === 0 && exporting && high() && mediaMime(plain)) throw Error('私密媒体仅可临时查看');
        if (!cached && !high()) {
          // Retain verified ciphertext for a retry when space permits.
          try { await local('chunks','put',encrypted,id); } catch { /* The transfer can still finish. */ }
        }
        check();
        if (sink) await sink.write(plain); else parts.push(plain);
        onProgress(Math.round((i+1)/count(m)*100));
      }
      check();
      if (sink) await sink.close();
    } catch (e) { if (sink) await sink.abort().catch(() => {}); throw e; }
    if (m.type !== 'voice' && !high()) await clearChunks(m).catch(() => {});
    return sink ? null : new Blob(parts,{type:m.type === 'voice' ? m.mime : 'application/octet-stream'});
  }
  return {stage,upload,pending,discard,parse,label,sizeText,download,openReader,chunk,running,mediaMime,mediaKind,restrict,clearGroupStorage,limit};
})();
