'use strict';

const lanSocial = (() => {
  const $ = id => document.getElementById(id);
  const api = (path,body) => relayJson('/v1/social/'+path,body === undefined ? undefined : {
    method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)
  });
  const palette = ['珊瑚红','草绿','麦黄','天蓝','玫红','藤紫','青绿','橘色'];
  let model, lastRead = 0, loading, avatarToken = '', results = [];
  const cards = new Map();
  const node = (tag,text) => Object.assign(document.createElement(tag),{textContent:text});
  const card = user => cards.get(user) || {username:user,display_name:user,bio:'',avatar:''};
  function personHeading(person) {
    const head = document.createElement('div');
    head.className = 'social-person';
    const avatar = node('span',person.display_name.slice(0,1).toUpperCase());
    avatar.className = 'avatar';
    avatar.setAttribute('aria-hidden','true');
    if (person.avatar.startsWith('jpeg:')) {
      const image = new Image();
      image.src = 'data:image/jpeg;base64,'+person.avatar.slice(5);
      image.alt = ''; avatar.replaceChildren(image);
    } else if (/^preset:[0-7]$/.test(person.avatar)) {
      avatar.style.backgroundColor = ['#E17076','#7BC862','#E5CA77','#65AADD','#EE7AAE','#A695E7','#6EC9CB','#FAA774'][Number(person.avatar.slice(-1))];
    }
    head.append(avatar,node('h3',person.display_name));
    return head;
  }
  const status = (dialog,text) => { $(dialog).querySelector('output').textContent = text; };
  function show(id) {
    document.querySelectorAll('dialog[open]').forEach(d => { if (d.id !== id) d.close(); });
    if (!$(id).open) $(id).showModal();
    status(id,'');
  }
  async function readState() {
    if (loading) return loading;
    loading = api('state').then(data => {
      model = data;
      cards.clear();
      for (const c of [model.profile,...model.friends]) cards.set(c.username,c);
      lastRead = Date.now();
      renderAll();
      return data;
    }).finally(() => { loading = null; });
    return loading;
  }
  function refreshSoon() {
    if (!loading && Date.now()-lastRead > 20000) {
      lastRead = Date.now();
      readState().catch(() => {});
    }
  }
  function showError(id,error) {
    const message = {SOCIAL_UNAVAILABLE:'内容不可见或已删除，请刷新。',ALREADY_PAIRED:'你们已经是好友。',
      INVALID_SOCIAL_INPUT:'内容无效，请检查文字长度或图片格式。'}[error.code];
    status(id,message || (error instanceof TypeError ? '连接失败，请重试。' : error.message));
  }
  async function action(id,button,run) {
    if (button.disabled) return;
    button.disabled = true;
    try { status(id,''); await run(); } catch (e) { showError(id,e); }
    finally { button.disabled = false; }
  }
  function addButton(parent,label,dialog,run) {
    const b = node('button',label);
    b.type = 'button'; b.className = 'link';
    b.onclick = () => action(dialog,b,run);
    parent.append(b);
    return b;
  }
  async function photo(file,maxEdge,limit) {
    if (!file) return '';
    const url = URL.createObjectURL(file);
    try {
      const img = new Image();
      img.src = url;
      await img.decode();
      const canvas = document.createElement('canvas');
      for (let edge = maxEdge; edge >= 16; edge = Math.floor(edge*.75)) {
        const factor = Math.min(1,edge/Math.max(img.width,img.height));
        canvas.width = Math.max(1,Math.round(img.width*factor));
        canvas.height = Math.max(1,Math.round(img.height*factor));
        const ctx = canvas.getContext('2d');
        ctx.fillStyle = '#fff'; ctx.fillRect(0,0,canvas.width,canvas.height);
        ctx.drawImage(img,0,0,canvas.width,canvas.height);
        for (const quality of [.8,.55,.35]) {
          const data = canvas.toDataURL('image/jpeg',quality).split(',')[1];
          if (data.length <= limit) return data;
        }
      }
      throw Error('图片过大，请选择较小的图片。');
    } finally { URL.revokeObjectURL(url); }
  }
  $('social-avatar').append(new Option('默认头像',''),...palette.map((label,i) => new Option(label,'preset:'+i)));
  $('social-avatar').onchange = () => {
    avatarToken = $('social-avatar').value === 'photo' ? model.profile.avatar : $('social-avatar').value;
    $('avatar-photo').value = '';
  };
  $('open-profile').onclick = async () => {
    const id = 'social-profile';
    show(id);
    for (const form of [ $('profile-editor'), $('privacy-editor') ]) form.inert = true;
    try {
      const {profile,privacy} = await readState();
      $('social-name').value = profile.display_name;
      $('social-bio').value = profile.bio;
      avatarToken = profile.avatar;
      $('social-avatar').querySelector('option[value="photo"]')?.remove();
      if (avatarToken.startsWith('jpeg:')) $('social-avatar').append(new Option('已上传的头像','photo'));
      $('social-avatar').value = avatarToken.startsWith('jpeg:') ? 'photo' : avatarToken;
      $('avatar-photo').value = '';
      $('social-approval').checked = privacy.require_approval;
      $('social-online').checked = privacy.show_online;
      $('social-searchable').checked = privacy.searchable;
      $('social-visibility').value = privacy.moments_visibility;
      for (const form of [ $('profile-editor'), $('privacy-editor') ]) form.inert = false;
    } catch (e) { showError(id,e); }
  };
  $('profile-editor').onsubmit = ev => {
    ev.preventDefault();
    action('social-profile',ev.submitter,async () => {
      const file = $('avatar-photo').files[0];
      if (file) avatarToken = 'jpeg:'+await photo(file,48,1195);
      await api('profile',{display_name:$('social-name').value,bio:$('social-bio').value,avatar:avatarToken});
      await readState();
      status('social-profile','资料已保存');
    });
  };
  $('privacy-editor').onsubmit = ev => {
    ev.preventDefault();
    action('social-profile',ev.submitter,async () => {
      await api('privacy',{require_approval:$('social-approval').checked,searchable:$('social-searchable').checked,
        show_online:$('social-online').checked,moments_visibility:$('social-visibility').value});
      await readState();
      status('social-profile','隐私设置已保存');
    });
  };
  const momentsDialog = 'social-moments';
  let feedVersion = 0, lastFeed = '', feedTimer;
  async function feed() {
    const version = ++feedVersion;
    const {moments} = await api('feed');
    if (version !== feedVersion || !$(momentsDialog).open) return;
    const list = $('moment-feed');
    const snapshot = JSON.stringify(moments);
    if (lastFeed === snapshot) return;
    lastFeed = snapshot;
    const drafts = new Map(Array.from(list.querySelectorAll('input'),el => [el.dataset.post,el.value]));
    list.replaceChildren();
    if (!moments.length) list.append(node('p','还没有可见的动态'));
    for (const m of moments) {
      const post = document.createElement('article');
      post.append(personHeading(m),node('small',
        '@'+m.author+' · '+new Date(m.created*1000).toLocaleString('zh-CN')+' · '+(m.visibility==='private'?'仅自己可见':'好友可见')));
      if (m.body) post.append(node('p',m.body));
      if (m.image) {
        const img = new Image(); img.alt = '动态配图'; img.loading = 'lazy';
        img.src = 'data:image/jpeg;base64,'+m.image; post.append(img);
      }
      const liked = m.likes.includes(state.profile.username);
      addButton(post,liked?'取消赞':'赞',momentsDialog,async () => {
        await api('like',{id:m.id,liked:!liked}); await feed();
      }).setAttribute('aria-pressed',String(liked));
      if (m.likes.length) post.append(node('small','点赞 · '+m.likes.join('、')));
      if (m.mine) addButton(post,'删除动态',momentsDialog,async () => {
        if (confirm('删除这条动态及其评论？')) { await api('delete',{id:m.id}); await feed(); }
      });
      for (const c of m.comments) post.append(node('p',c.author+' · '+c.body));
      const form = document.createElement('form'), input = document.createElement('input'), send = node('button','评论');
      input.maxLength = 200; input.required = true; input.placeholder = '写评论'; input.setAttribute('aria-label','评论内容');
      input.dataset.post = m.id; input.value = drafts.get(m.id) || '';
      send.className = 'secondary';
      form.className = 'comment-form';
      form.onsubmit = ev => { ev.preventDefault(); action(momentsDialog,send,async () => {
        await api('comment',{id:m.id,body:input.value}); input.value = ''; await feed();
      }); };
      form.append(input,send); post.append(form); list.append(post);
    }
  }
  $('open-moments').onclick = () => {
    show(momentsDialog); lastFeed = ''; $('moment-feed').replaceChildren();
    feed().catch(e => showError(momentsDialog,e));
    clearInterval(feedTimer);
    feedTimer = setInterval(() => {
      if (!document.hidden && !$('moment-feed').contains(document.activeElement)) feed().catch(() => {});
    },15000);
  };
  $(momentsDialog).addEventListener('close',() => { clearInterval(feedTimer); });
  $('refresh-moments').onclick = ev => action(momentsDialog,ev.currentTarget,feed);
  $('moment-editor').onsubmit = ev => {
    ev.preventDefault();
    action(momentsDialog,ev.submitter,async () => {
      const body = $('moment-body').value.trim(), image = await photo($('moment-image').files[0],320,18000);
      if (!body && !image) throw Error('写点字，或加一张图。');
      await api('post',{body,image,visibility:$('moment-visibility').value});
      $('moment-editor').reset(); await feed(); status(momentsDialog,'已发布');
    });
  };
  const peopleDialog = 'social-people';
  async function changeContact(op,peer,extra) {
    await api(op,{peer,...extra});
    await readState(); drawPeople();
  }
  function openPair(peer) {
    $(peopleDialog).close(); $('new-chat').click();
    $('target-user').value = peer;
    $('target-user').dispatchEvent(new Event('input'));
    $('find-target').click();
  }
  function drawPeople() {
    if (!model || !$(peopleDialog).open) return;
    const matches = $('people-results'), requests = $('people-requests'), blocks = $('people-blocked');
    matches.replaceChildren(); requests.replaceChildren(); blocks.replaceChildren();
    for (const u of results) {
      if (model.blocked.includes(u.username)) continue;
      const row = document.createElement('article');
      row.append(personHeading(u),node('p','@'+u.username+(u.bio?' · '+u.bio:'')));
      if (!model.requests.some(r => r.sender===u.username || r.target===u.username) && !model.friends.some(f => f.username===u.username)) {
        const greeting = document.createElement('input');
        greeting.maxLength = 60; greeting.placeholder = '验证消息（可选）'; greeting.setAttribute('aria-label','验证消息');
        row.append(greeting);
        addButton(row,'发送申请',peopleDialog,() => changeContact('request',u.username,{greeting:greeting.value}));
      }
      matches.append(row);
    }
    if (model.requests.length) requests.append(node('h3','好友申请'));
    for (const r of model.requests) {
      const incoming = r.target===model.profile.username;
      const peer = incoming?r.sender:r.target;
      const row = document.createElement('article');
      row.append(node('strong',peer),node('p',({pending:incoming?'请求添加你':'等待对方同意',approved:'已同意，等待配对',rejected:'申请未通过'})[r.status]));
      if (r.greeting) row.append(node('p',r.greeting));
      if (r.status==='pending' && incoming) {
        addButton(row,'同意',peopleDialog,() => changeContact('approve',peer));
        addButton(row,'拒绝',peopleDialog,() => changeContact('reject',peer));
      }
      if (r.status==='approved') addButton(row,'核验设备',peopleDialog,() => openPair(peer));
      if (!incoming) {
        if (r.status==='rejected') addButton(row,'再次申请',peopleDialog,() => changeContact('request',peer,{greeting:r.greeting}));
        addButton(row,'取消申请',peopleDialog,() => changeContact('cancel',peer));
      } else addButton(row,'拉黑',peopleDialog,() => changeContact('block',peer));
      requests.append(row);
    }
    if (model.blocked.length) blocks.append(node('h3','黑名单'));
    for (const name of model.blocked) {
      const row = document.createElement('div'); row.append(node('span',name));
      addButton(row,'取消拉黑',peopleDialog,() => changeContact('unblock',name)); blocks.append(row);
    }
    if (!model.requests.length && !model.blocked.length) requests.append(node('p','暂无申请或黑名单记录'));
  }
  $('open-people').onclick = () => {
    show(peopleDialog); results = []; $('people-search').reset(); drawPeople();
    readState().then(drawPeople).catch(e => showError(peopleDialog,e));
  };
  $('refresh-people').onclick = ev => action(peopleDialog,ev.currentTarget,async () => { await readState(); drawPeople(); });
  $('people-search').onsubmit = ev => {
    ev.preventDefault(); action(peopleDialog,ev.submitter,async () => {
      results = (await api('search?q='+encodeURIComponent($('people-query').value))).users;
      drawPeople(); if (!results.length) status(peopleDialog,'没有找到匹配的用户');
    });
  };
  $('block-friend').onclick = async () => {
    const f = lanThreads.contact(currentFriend());
    if (!f || !confirm('拉黑 '+f.username+' 并停止双方的消息投递？')) return;
    try {
      await api('block',{peer:f.username});
      await removeFriend(f); $('details').close(); await readState();
    } catch (e) { $('peer-social-card').textContent = e.message; }
  };
  async function syncRemoved(peers) {
    if (!peers.some(name => state.friends.some(f => f.username === name))) return;
    let ended;
    await withRatchet(async () => {
      // A pairing can finish while an older inbox response is in flight.
      const fresh = (await api('removed')).peers;
      if (!fresh.some(name => state.friends.some(f => f.username === name))) return;
      state.friends = state.friends.filter(f => !fresh.includes(f.username));
      for (const name of fresh) cards.delete(name);
      persist();
      ended = fresh.includes(voice?.snapshot()?.peer?.split(':')[0]);
      renderAll();
    });
    if (ended) await voice.hangup().catch(() => {});
  }
  return {card,refreshSoon,syncRemoved,remove:peer=>api('remove',{peer}),
    get showOnline() { return model?.privacy?.show_online === true; }};
})();
