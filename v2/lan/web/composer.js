'use strict';

const lanComposer = (() => {
  const el = id => document.getElementById(id);
  const hold = el('hold-talk'), toggle = el('voice-mode');
  const transfers = new Map();
  let capture = null, choosingFor = null, staged = null, player = null, playback = 0;
  const say = message => lanChat.notify(message);
  function showTools(open) {
    el('chat-tools').hidden = !open;
    el('tools-button').setAttribute('aria-expanded',String(open));
    if (open) { el('emoji-panel').hidden = true; el('emoji-button').setAttribute('aria-expanded','false'); }
  }
  function setVoiceMode(enabled) {
    if (!enabled) cancelRecording();
    toggle.setAttribute('aria-pressed',String(enabled));
    toggle.setAttribute('aria-label',enabled ? '切换到键盘' : '切换到语音');
    toggle.querySelector('use').setAttribute('href',enabled ? '#i-keyboard' : '#i-mic');
    hold.hidden = !enabled; el('message-text').hidden = enabled;
    lanChat.updateComposer();
  }
  toggle.onclick = () => {
    showTools(false); el('emoji-panel').hidden = true; el('emoji-button').setAttribute('aria-expanded','false');
    setVoiceMode(hold.hidden);
    if (hold.hidden) el('message-text').focus();
  };
  el('tools-button').onclick = () => showTools(el('chat-tools').hidden);
  el('pick-file').onclick = () => {
    choosingFor = currentFriend();
    if (!routableDevices(choosingFor).length) return say('请先核验好友设备');
    showTools(false); el('file-input').click();
  };
  async function submit(friend, file, voice, caption) {
    if (!friend || currentFriend()?.username !== friend.username) return;
    progress(friend.username,'正在准备发送…');
    try { await lanMedia.stage(friend,file,voice,caption); }
    catch (e) { say('发送未完成：'+e.message); }
    finally { refreshDraft(); }
  }
  function clearStaged() {
    staged = null;
    el('pending-file').hidden = true;
    el('pending-name').textContent = el('pending-target').textContent = el('file-caption').value = '';
  }
  function choose(friend,file) {
    if (!friend || friend.username !== lanChat.peer || !file) return;
    if (!routableDevices(friend).length) return say('请先核验好友设备');
    if (file.size > lanMedia.limit) return say('单个文件最大 256 MiB');
    clearStaged(); staged = {friend,file};
    el('pending-name').textContent = file.name;
    el('pending-target').textContent = '发给 '+(friend.title || friend.username)+' · '+lanMedia.sizeText(file.size);
    el('pending-file').hidden = false;
  }
  el('file-input').onchange = ev => {
    const file = ev.target.files[0], friend = choosingFor;
    choosingFor = null; ev.target.value = '';
    choose(friend,file);
  };
  el('cancel-file').onclick = clearStaged;
  el('confirm-file').onclick = () => {
    if (!staged || staged.friend.username !== lanChat.peer) return clearStaged();
    const caption = el('file-caption').value.trim();
    if (new TextEncoder().encode(caption).length > 2000) return say('附件说明过长（最多 2000 字节）');
    const {friend,file} = staged;
    clearStaged(); submit(friend,file,undefined,caption);
  };
  const conversation = el('conversation');
  conversation.addEventListener('dragover',ev => {
    if (ev.dataTransfer.types.includes('Files')) ev.preventDefault();
  });
  function chooseFirst(files) {
    if (files.length > 1) say('一次发送一个文件，已选择第一个');
    choose(currentFriend(),files[0]);
  }
  conversation.addEventListener('drop',ev => {
    if (!ev.dataTransfer.files.length) return;
    ev.preventDefault(); chooseFirst(ev.dataTransfer.files);
  });
  conversation.addEventListener('paste',ev => {
    if (!ev.clipboardData?.files.length) return;
    ev.preventDefault(); chooseFirst(ev.clipboardData.files);
  });
  function progress(peer, text) {
    transfers.set(peer,text);
    if (peer !== lanChat.peer) return;
    el('transfer').hidden = false; el('transfer-text').textContent = text;
    el('resume-file').hidden = el('discard-file').hidden = true;
  }
  async function refreshDraft() {
    const peer = lanChat.peer;
    if (!peer) { el('transfer').hidden = true; return; }
    if (lanMedia.running.has(peer)) { progress(peer,transfers.get(peer) || '正在准备发送…'); return; }
    let exists;
    try { exists = await lanMedia.pending(peer); } catch { return; }
    if (lanChat.peer !== peer || lanMedia.running.has(peer)) return;
    transfers.delete(peer);
    el('transfer').hidden = !exists;
    el('transfer-text').textContent = exists ? '有一份附件尚未发完' : '';
    el('resume-file').hidden = el('discard-file').hidden = !exists;
  }
  el('resume-file').onclick = async () => {
    try { await lanMedia.upload(currentFriend()); }
    catch (e) { say('续传未完成：'+e.message); }
  };
  el('discard-file').onclick = async () => {
    try { await lanMedia.discard(lanChat.peer); await refreshDraft(); }
    catch (e) { say(e.message); }
  };
  function hint(text, cancel=false) {
    el('rec-feedback').hidden = !text;
    el('rec-feedback').classList.toggle('cancel',cancel);
    el('rec-feedback').textContent = text;
  }
  function stopTracks(stream) { stream?.getTracks().forEach(track => track.stop()); }
  function finish(cancel) {
    const ctx = capture;
    if (!ctx) return;
    capture = null;
    clearInterval(ctx.timer);
    ctx.cancel = cancel || ctx.cancel;
    ctx.end = performance.now();
    hint(''); hold.textContent = '按住说话';
    if (ctx.rec?.state === 'recording') ctx.rec.stop();
    stopTracks(ctx.stream);
  }
  function cancelRecording() { finish(true); }
  function updateHint(ctx) {
    const sec = Math.floor((performance.now()-ctx.start)/1000);
    if (sec >= 60) { finish(ctx.cancel); return; }
    hint(ctx.cancel ? '松开取消' : '录音中 '+sec+'″ · 上滑取消',ctx.cancel);
  }
  async function start(id, y) {
    const friend = currentFriend();
    if (capture || !friend || hold.disabled) return;
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) return say('此浏览器无法录音，请用支持录音的浏览器打开 HTTPS 聊天页');
    if (voice?.call) return say('请先结束实时通话');
    stopPlayback();
    const ctx = {id,y,friend,cancel:false};
    capture = ctx; hint('正在启用麦克风，请按住');
    try {
      const stream = await navigator.mediaDevices.getUserMedia({audio:true});
      if (capture !== ctx) {
        stopTracks(stream);
        if (!capture && currentFriend() === friend && !document.hidden && !voice?.call && !hold.hidden)
          say('麦克风已就绪，请重新按住说话');
        return;
      }
      ctx.stream = stream;
      const mime = ['audio/mp4','audio/webm;codecs=opus','audio/ogg;codecs=opus','audio/webm']
        .find(t => MediaRecorder.isTypeSupported(t));
      if (!mime) throw Error('浏览器没有支持的录音格式');
      ctx.rec = new MediaRecorder(stream,{mimeType:mime,audioBitsPerSecond:32000});
      const parts = [];
      ctx.rec.ondataavailable = evt => { if (evt.data.size) parts.push(evt.data); };
      ctx.rec.onerror = () => { ctx.cancel = true; if (capture === ctx) cancelRecording(); say('录音中断，请重试'); };
      ctx.rec.onstop = () => {
        stopTracks(stream);
        if (capture === ctx) finish(true);
        if (ctx.cancel || !parts.length) return;
        const ms = ctx.end-ctx.start;
        if (ms < 500) return say('说话时间太短，请按住后再说');
        const blob = new Blob(parts,{type:mime});
        submit(friend,blob,{mime,duration:Math.max(1,Math.min(60,Math.round(ms/1000)))});
      };
      ctx.rec.start(); ctx.start = performance.now(); hold.textContent = '松开发送';
      updateHint(ctx); ctx.timer = setInterval(() => updateHint(ctx),200);
    } catch (e) {
      if (capture !== ctx) return;
      cancelRecording();
      say(e.name === 'NotAllowedError' ? '请在系统和本站设置中允许麦克风，然后再次按住说话' : '录音失败：'+e.message);
    }
  }
  hold.onpointerdown = ev => {
    if (ev.button !== 0 || !ev.isPrimary || capture) return;
    ev.preventDefault(); hold.setPointerCapture(ev.pointerId); start(ev.pointerId,ev.clientY);
  };
  hold.onpointermove = ev => {
    if (!capture || capture.id !== ev.pointerId) return;
    capture.cancel = capture.y-ev.clientY >= 45;
    if (capture.start) updateHint(capture);
  };
  hold.onpointerup = ev => { if (capture?.id === ev.pointerId) finish(capture.y-ev.clientY >= 45); };
  hold.onpointercancel = hold.onlostpointercapture = ev => { if (capture?.id === ev.pointerId) cancelRecording(); };
  hold.oncontextmenu = ev => ev.preventDefault();
  hold.onkeydown = ev => { if (ev.key === ' ' || ev.key === 'Enter') { ev.preventDefault(); if (!ev.repeat) start('key',0); } };
  hold.onkeyup = ev => { if (capture?.id === 'key' && (ev.key === ' ' || ev.key === 'Enter')) { ev.preventDefault(); finish(false); } };
  document.addEventListener('keydown',ev => { if (ev.key === 'Escape') cancelRecording(); });
  window.addEventListener('pagehide',cancelRecording);
  document.addEventListener('visibilitychange',() => { if (document.hidden) cancelRecording(); });
  hold.onblur = () => { if (capture?.id === 'key') cancelRecording(); };

  function stopPlayback() {
    playback++;
    if (!player) return;
    player.audio.pause(); URL.revokeObjectURL(player.url);
    player.button.textContent = '▶  '+player.duration+'″'; player = null;
  }
  const jobs = new Set(), viewer = el('media-view');
  const decoderTypes = new Set(['image/png','image/jpeg','image/gif','image/webp','image/bmp','image/avif',
    'video/mp4','video/webm','video/ogg','video/quicktime','video/x-msvideo','video/mpeg']);
  let viewerJob;
  function startRead(owner,peer) {
    const controller = new AbortController();
    const job = {owner,peer,signal:controller.signal,close() {
      controller.abort(); jobs.delete(job);
    }};
    jobs.add(job);
    return job;
  }
  function checkRead(job) {
    if (job.signal.aborted || !job.owner.isConnected && !job.keepOnRender) throw new DOMException('已取消','AbortError');
  }
  async function decodePreview(m,job,onProgress) {
    const read = await lanMedia.openReader(m);
    const head = await read(0,job.signal);
    checkRead(job);
    const mime = lanMedia.mediaMime(head.slice(0,1024));
    if (!decoderTypes.has(mime)) throw Error('文件不是支持预览的图片或视频');
    const video = mime.startsWith('video/');
    const node = document.createElement(video ? 'video' : 'img');
    if (video && !node.canPlayType(mime)) throw Error('此浏览器无法播放这种视频');
    let url;
    function failed(error) {
      if (job.signal.aborted) return;
      if (viewerJob === job) el('media-status').textContent = '预览失败：'+error.message;
      node.remove();
      job.close();
    }
    if (video) {
      url = await lanVideo.open(m.size,mime,head,read,job.signal,failed);
      checkRead(job);
    } else {
      const blob = await lanMedia.download(m,onProgress,undefined,{...job,previewHead:head});
      checkRead(job);
      url = URL.createObjectURL(blob.slice(0,blob.size,mime));
    }
    let released = false;
    const release = () => {
      if (released) return;
      released = true;
      if (video) node.pause();
      node.removeAttribute('src');
      if (video) node.load();
      else URL.revokeObjectURL(url);
    };
    job.signal.addEventListener('abort',release,{once:true});
    try {
      if (video) {
        node.playsInline = true; node.preload = 'metadata';
        await new Promise((resolve,reject) => {
          const timeout = setTimeout(() => done(Error('视频解码超时')),30000);
          function done(err) {
            clearTimeout(timeout); node.onloadeddata = node.onerror = null;
            job.signal.removeEventListener('abort',onAbort);
            if (err) reject(err); else resolve();
          }
          const onAbort = () => done(new DOMException('已取消','AbortError'));
          job.signal.addEventListener('abort',onAbort,{once:true});
          node.onloadeddata = () => done(node.videoWidth && node.videoHeight ? null : Error('文件没有可播放的视频画面'));
          node.onerror = () => done(Error('此浏览器无法解码这段视频'));
          node.src = url;
        });
        node.onerror = () => failed(Error('此浏览器无法继续解码这段视频'));
      } else {
        node.alt = m.name; node.src = url;
        await node.decode();
        if (!node.naturalWidth || !node.naturalHeight) throw Error('图片无法解码');
      }
      checkRead(job);
      return node;
    } catch (e) {
      job.signal.removeEventListener('abort',release); release(); throw e;
    }
  }
  function clearViewer() {
    viewerJob?.close(); viewerJob = null;
    el('media-content').replaceChildren(); el('media-status').textContent = el('media-title').textContent = '';
  }
  // Native dialog close events run in a later animation frame. Revoke the
  // capability as soon as the open attribute disappears, including for Esc.
  new MutationObserver(() => { if (!viewer.open) clearViewer(); })
    .observe(viewer,{attributes:true,attributeFilter:['open']});
  function closeViewer() { if (viewer.open) viewer.close(); clearViewer(); }
  async function view(m,peer) {
    clearViewer();
    el('media-title').textContent = m.name;
    el('media-status').textContent = '正在读取…';
    viewer.showModal();
    const job = viewerJob = startRead(viewer,peer);
    try {
      const node = await decodePreview(m,job,p => { if (viewerJob === job) el('media-status').textContent = '正在读取 '+p+'%'; });
      if (!viewer.open || viewerJob !== job) return job.close();
      if (node.tagName === 'VIDEO') node.controls = true;
      if (lanPrivacy.forMedia(peer,m) === 'high') {
        node.draggable = false;
        node.addEventListener('contextmenu',ev => ev.preventDefault());
        if (node.tagName === 'VIDEO') {
          node.setAttribute('controlslist','nodownload noremoteplayback');
          node.disablePictureInPicture = node.disableRemotePlayback = true;
        }
      }
      el('media-content').replaceChildren(node); el('media-status').textContent = '';
    } catch (e) {
      if (viewerJob === job && e.name !== 'AbortError') el('media-status').textContent = '预览失败：'+e.message;
      job.close();
    }
  }
  const thumbnails = new WeakMap();
  const visible = new IntersectionObserver(entries => {
    for (const entry of entries) {
      const container = entry.target;
      if (!entry.isIntersecting) continue;
      visible.unobserve(container);
      const {m,peer,open} = thumbnails.get(container);
      if (!container.isConnected || lanPrivacy.forMedia(peer,m) === 'high') continue;
      const job = startRead(container,peer);
      decodePreview(m,job,() => {}).then(node => {
        if (job.signal.aborted || !container.isConnected || lanPrivacy.forMedia(peer,m) === 'high') return job.close();
        node.className = 'media-thumbnail'; open.prepend(node);
      }).catch(() => job.close());
    }
  });
  const removed = new MutationObserver(records => {
    for (const record of records) for (const node of record.removedNodes) {
      if (node.nodeType !== 1 || node.isConnected) continue;
      if (thumbnails.has(node)) visible.unobserve(node);
      for (const child of node.querySelectorAll('.media-card')) visible.unobserve(child);
    }
    for (const job of jobs) if (!job.owner.isConnected && !job.keepOnRender) job.close();
  });
  removed.observe(el('messages'),{subtree:true,childList:true});
  removed.observe(el('file-list'),{subtree:true,childList:true});
  el('files').addEventListener('close',() => el('file-list').replaceChildren());
  function card(m,peer=lanChat.peer,inline=true) {
    const container = document.createElement('div'), button = document.createElement('button');
    button.type = 'button'; container.className = 'media-card';
    const spoken = m.type === 'voice';
    if (!spoken) {
      const title = document.createElement('strong'), size = document.createElement('small');
      title.textContent = m.name; size.textContent = lanMedia.sizeText(m.size);
      container.append(title,size);
      if (m.caption) {
        const caption = document.createElement('span'); caption.textContent = m.caption; container.append(caption);
      }
      const kind = lanMedia.mediaKind(m);
      if (kind) {
        const open = document.createElement('button');
        open.type = 'button'; open.textContent = kind === 'video' ? '查看视频' : '查看图片';
        open.setAttribute('aria-label','查看 '+m.name); open.onclick = () => view(m,peer);
        container.append(open);
        if (lanPrivacy.forMedia(peer,m) === 'high') return container;
        if (inline && m.size <= 32*1024*1024) {
          thumbnails.set(container,{m,peer,open}); visible.observe(container);
        }
      }
    }
    const initial = spoken ? '▶  '+m.duration+'″' : '保存文件';
    button.textContent = initial;
    button.setAttribute('aria-label',spoken ? '播放语音 '+m.duration+' 秒' : '保存 '+m.name);
    button.onclick = async () => {
      if (spoken && voice?.call) return say('请先结束实时通话');
      if (spoken && player?.id === m.id && !player.audio.paused) {
        player.audio.pause(); player.button = button; button.textContent = '继续播放'; return;
      }
      if (spoken && player?.id === m.id && player.audio.paused) {
        try { player.button = button; await player.audio.play(); button.textContent = '暂停  '+m.duration+'″'; } catch (e) { say('无法播放：'+e.message); }
        return;
      }
      if (spoken) stopPlayback();
      const version = playback;
      const job = startRead(button,peer);
      job.keepOnRender = !spoken;
      button.disabled = true;
      try {
        let sink;
        if (!spoken && m.size >= 32*1024*1024 && typeof window.showSaveFilePicker === 'function') {
          try {
            const handle = await window.showSaveFilePicker({suggestedName:m.name});
            sink = await handle.createWritable();
          } catch (e) { if (e.name !== 'SecurityError' && e.name !== 'NotSupportedError') throw e; }
        }
        const blob = await lanMedia.download(m,p => { button.textContent = '正在读取 '+p+'%'; },sink,
          {peer,signal:job.signal,exporting:!spoken});
        checkRead(job);
        if (spoken) {
          if (playback !== version || !button.isConnected) return;
          const url = URL.createObjectURL(blob), audio = new Audio(url);
          player = {id:m.id,audio,url,button,duration:m.duration};
          audio.onended = () => { if (player?.audio === audio) stopPlayback(); };
          audio.onerror = () => { if (player?.audio === audio) { stopPlayback(); say('当前浏览器无法解码这条语音'); } };
          try { await audio.play(); button.textContent = '暂停  '+m.duration+'″'; }
          catch { button.textContent = '点此播放'; }
        } else if (blob) {
          const url = URL.createObjectURL(blob), link = document.createElement('a');
          link.href = url; link.download = m.name; document.body.append(link); link.click(); link.remove();
          setTimeout(() => URL.revokeObjectURL(url),60000);
          say('已交给浏览器保存');
        } else say('文件已保存');
      } catch (e) { if (e.name !== 'AbortError') say('读取失败：'+e.message); }
      finally { job.close(); button.disabled = false; if (!spoken || player?.button !== button) button.textContent = initial; }
    };
    container.append(button);
    return container;
  }
  function showFiles() {
    const list = el('file-list'), seen = new Set();
    list.replaceChildren();
    el('files-status').textContent = '';
    for (const msg of [...state.messages].reverse()) {
      const m = msg.attachment;
      if (m?.type !== 'file' || seen.has(m.id)) continue;
      seen.add(m.id); const who = document.createElement('small');
      const name = lanGroups.find(msg.peer)?.title || lanThreads.find(msg.peer)?.title || msg.peer;
      who.textContent = (msg.dir === 'in' ? '收到' : '发出')+' · '+name+' · '+new Date(msg.ts).toLocaleString('zh-CN');
      list.append(who,card(m,msg.peer,false));
    }
    if (!seen.size) list.textContent = '还没有收发过文件';
  }
  async function privacyChanged(peer,raised=false) {
    if (viewerJob?.peer === peer) closeViewer();
    for (const job of jobs) if (job.peer === peer) job.close();
    stopPlayback();
    if (el('files').open) showFiles();
    await lanMedia.restrict(peer,raised || lanPrivacy.level(peer) === 'high');
  }
  function leave() {
    choosingFor = null; clearStaged(); closeViewer();
    for (const job of jobs) job.close();
    cancelRecording(); stopPlayback(); showTools(false); el('transfer').hidden = true;
  }
  window.addEventListener('pagehide',leave);
  for (const button of document.querySelectorAll('.logout')) button.addEventListener('click',leave,{capture:true});
  window.addEventListener('storage',ev => { if (ev.key === 'ecnu-lan-login-change') leave(); });
  document.addEventListener('visibilitychange',() => { if (document.hidden && viewer.open) closeViewer(); });
  return {card,leave,refreshDraft,progress,showFiles,showTools,setVoiceMode,cancelRecording,stopPlayback,privacyChanged};
})();
