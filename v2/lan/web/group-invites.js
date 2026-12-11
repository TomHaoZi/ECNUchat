'use strict';

// Control messages use the same verified per-device ratchet as group traffic.
// Only the guest can sign acceptance. Only the founding device can commit it.
const lanGroupInvites = (() => {
  const lifetime = 7 * 86400000;
  const encoder = new TextEncoder();
  const uuid = () => crypto.randomUUID().replace(/-/g,'');
  const token = value => typeof value === 'string' && /^[0-9a-f]{32}$/.test(value);
  const deviceName = value => typeof value === 'string' && /^[a-zA-Z0-9_.-]{1,64}$/.test(value);
  const address = value => typeof value === 'string' && /^[A-Za-z0-9_]{3,20}:[a-zA-Z0-9_.-]{1,64}$/.test(value);
  const contact = user => state.friends.find(f => f.username === user);
  const records = () => state.groupInvites || [];
  const listed = id => records().find(row => row.invite.id === id);
  const groupFor = i => lanGroups.find('#'+i.gid);
  const guestAddress = i => i.guest+':'+i.device;
  const expired = i => Date.now() >= i.expires;
  const fingerprint = (user,device) => {
    const f = contact(user);
    const entry = f && cachedDirectory(f)?.entries.find(e => e.device === device && trustedEntry(f,e));
    return entry?.fingerprint;
  };
  function fields(i) {
    const values = [i.id,i.gid,i.title,i.owner,i.ownerKey,i.inviter,i.guest,i.device,i.pin,i.created,i.expires];
    if (i.resetEpoch) values.push(i.resetEpoch);
    return values;
  }
  function valid(i) {
    return i && (i.resetEpoch ?? 0) === lanGroupEpoch && token(i.id) && token(i.gid) && lanGroups.validTitle(i.title) &&
      address(i.owner) && address(i.inviter) && typeof i.guest === 'string' && USER_RE.test(i.guest) &&
      deviceName(i.device) && typeof i.pin === 'string' && inviteFingerprint(i.pin) === i.pin &&
      /^[A-Za-z0-9+/]{43}=$/.test(i.ownerKey) && i.owner.split(':')[0] !== i.guest &&
      i.inviter.split(':')[0] !== i.guest && Number.isSafeInteger(i.created) &&
      Number.isSafeInteger(i.expires) && i.expires === i.created+lifetime;
  }
  function founderMatches(i,root) {
    return root && i.gid === root.id && i.title === root.title &&
      i.owner === root.signer+':'+root.device && i.ownerKey === root.publicKey;
  }
  function acceptance(i,at,origin=lanSiteOrigin) {
    return encoder.encode(JSON.stringify(['ECNUchat LAN accept invitation v2',origin,...fields(i),at]));
  }
  async function verifyAdmission(proof,root,guest) {
    const i = proof?.invite;
    if (!valid(i) || !founderMatches(i,root) || i.guest !== guest ||
        !Number.isSafeInteger(proof.at) || proof.at < i.created || proof.at >= i.expires ||
        !/^[A-Za-z0-9+/]{43}=$/.test(proof.key) || !/^[A-Za-z0-9+/]{86}==$/.test(proof.signature)) {
      throw Error('缺少有效的入群同意凭证');
    }
    const key = unb64(proof.key);
    const signature = unb64(proof.signature);
    if (await ECNUcrypto.fingerprintOf(key) !== i.pin ||
        !lanSignatureOrigins.some(origin => nacl.sign.detached.verify(acceptance(i,proof.at,origin),signature,key))) {
      throw Error('入群同意签名无效');
    }
    let pin = fingerprint(guest,i.device);
    if (guest === state.profile.username) {
      if (i.device === state.profile.device) pin = state.profile.fingerprint;
      else {
        const directory = await relayJson('/v1/directory?username='+encodeURIComponent(guest));
        const entry = directory.devices?.find(d => d.device === i.device && d.ik_sign_pub === proof.key);
        if (entry) pin = i.pin;
      }
    }
    if (pin !== i.pin) throw Object.assign(Error('请先配对群成员 '+guest+' 的签名设备 '+i.device),{waitingForPin:true});
  }
  function enqueue(row,to,control,extra = {}) {
    row.out.push({to,id:uuid(),wire:{},packet:{v:2,control,invite:row.invite,...extra}});
  }
  function notice(row,status) {
    if (row.invite.inviter !== meAddress()) enqueue(row,row.invite.inviter,'result',{status});
  }
  function pending(row) {
    return !expired(row.invite) && !['declined','joined','full'].includes(row.status);
  }
  function requireGuest(i) {
    if (fingerprint(i.guest,i.device) !== i.pin) throw Error('请先配对 '+i.guest+' 的受邀设备 '+i.device);
  }
  function requireSeats(group,guests) {
    const reserved = new Set(lanGroups.members(group));
    for (const row of records()) {
      if (row.invite.gid === group.chain[0].id && (row.status === 'accepted' ||
          row.status === 'offered' && !expired(row.invite))) reserved.add(row.invite.guest);
    }
    for (const guest of guests) reserved.add(guest);
    if (reserved.size > 8) throw Error('群成员及待确认邀请已达 8 人上限');
  }
  function prepare(group,guests,selectedDevices) {
    const root = group.chain[0], owner = root.signer+':'+root.device;
    if (owner === meAddress()) requireSeats(group,guests);
    if (owner !== meAddress() && !fingerprint(root.signer,root.device)) throw Error('请先配对群主创建此群的设备');
    const next = [];
    for (const guest of guests) {
      const existing = records().find(row => row.invite.gid === root.id && row.invite.guest === guest && pending(row));
      if (existing) continue;
      const device = selectedDevices?.get(guest) || routableDevices(contact(guest))[0];
      const pin = fingerprint(guest,device), created = Date.now();
      const invite = {id:uuid(),gid:root.id,title:root.title,owner,ownerKey:root.publicKey,inviter:meAddress(),
        guest,device,pin,created,expires:created+lifetime,...(lanGroupEpoch ? {resetEpoch:lanGroupEpoch} : {})};
      if (!valid(invite)) throw Error('请先核验受邀设备');
      const mine = owner === meAddress();
      const row = {invite,status:mine ? 'offered' : 'proposed',out:[]};
      enqueue(row,mine ? guestAddress(invite) : owner,mine ? 'offer' : 'proposal');
      next.push(row);
    }
    if (next.length) {
      (state.groupInvites ||= []).push(...next);
      try { persist(); } catch (e) { state.groupInvites.splice(-next.length); throw e; }
    }
  }
  function stage(previous,next) {
    const rows = state.groupInvites ||= [];
    if (previous) {
      const at = rows.indexOf(previous); rows[at] = next;
      return {undo:() => { rows[at] = previous; }};
    }
    rows.push(next);
    return {undo:() => { rows.splice(rows.indexOf(next),1); }};
  }
  async function receive(env,packet) {
    const i = packet.invite, from = env.sender_username+':'+env.sender_device;
    if (!valid(i)) throw Error('群邀请格式无效');
    if (!fingerprint(env.sender_username,env.sender_device)) throw Error('群邀请来自未核验的设备');
    if (expired(i) && !['answer','result'].includes(packet.control)) return {};
    const previous = listed(i.id);
    if (previous && JSON.stringify(fields(previous.invite)) !== JSON.stringify(fields(i))) throw Error('群邀请内容冲突');
    const group = groupFor(i), root = group?.chain[0];
    const row = previous ? {...previous,out:[...previous.out]} : {invite:i,out:[]};
    switch (packet.control) {
      case 'proposal':
        if (from !== i.inviter || i.owner !== meAddress() || !founderMatches(i,root) ||
            !lanGroups.members(group).includes(env.sender_username)) throw Error('邀请申请人不是本群成员');
        if (previous || lanGroups.members(group).includes(i.guest)) return {};
        row.status = 'review';
        break;
      case 'offer':
        if (from !== i.owner || meAddress() !== guestAddress(i) || state.profile.fingerprint !== i.pin ||
            fingerprint(env.sender_username,env.sender_device) !== await ECNUcrypto.fingerprintOf(unb64(i.ownerKey))) {
          throw Error('群邀请与已核验设备不符');
        }
        if (previous || group?.chain.at(-1).members.includes(i.guest)) return {};
        row.status = 'invited';
        break;
      case 'answer':
        if (from !== guestAddress(i) || meAddress() !== i.owner || !founderMatches(i,root) ||
            !previous || typeof packet.yes !== 'boolean') throw Error('群邀请答复无效');
        if (previous.status !== 'offered') return {};
        if (packet.yes) {
          const proof = {...packet.proof,invite:i};
          await verifyAdmission(proof,root,i.guest);
          row.status = 'accepted'; row.proof = proof;
        } else {
          row.status = 'declined'; notice(row,'declined');
        }
        break;
      case 'result':
        if (from !== i.owner || !previous || !['declined','offered','joined','full'].includes(packet.status) ||
            !(meAddress() === i.inviter || meAddress() === guestAddress(i) && packet.status === 'full')) throw Error('群邀请状态无效');
        if (!['proposed','offered','replied'].includes(previous.status)) return {};
        row.status = packet.status;
        break;
      default: throw Error('未知群邀请操作');
    }
    return stage(previous,row);
  }
  async function decide(id,yes) {
    await withRatchet(async () => {
      const previous = listed(id);
      if (!previous || expired(previous.invite)) throw Error('邀请已过期，请重新邀请');
      const i = previous.invite, row = {...previous,out:[...previous.out]};
      if (row.status === 'review' && i.owner === meAddress()) {
        if (yes) {
          requireGuest(i);
          const group = groupFor(i);
          if (!group || !lanGroups.members(group).includes(i.inviter.split(':')[0]) || lanGroups.members(group).length >= 8) {
            throw Error('群成员已变化，无法邀请');
          }
          requireSeats(group,[i.guest]);
          row.status = 'offered'; enqueue(row,guestAddress(i),'offer');
        } else row.status = 'declined';
        notice(row,row.status);
      } else if (row.status === 'invited' && meAddress() === guestAddress(i)) {
        let proof;
        if (yes) {
          const at = Date.now(), keys = myIdentity().ikSign;
          if (at < i.created) throw Error('请核对设备时间后重试');
          proof = {at,key:b64(keys.publicKey),signature:b64(nacl.sign.detached(acceptance(i,at),keys.secretKey))};
        }
        row.status = yes ? 'replied' : 'declined';
        enqueue(row,i.owner,'answer',{yes,proof});
      } else return;
      const changed = stage(previous,row);
      try { persist(); } catch (e) { changed.undo(); throw e; }
      await flush();
      renderAll();
    });
  }
  function hasWork() {
    return records().some(row => row.out.length || row.status === 'accepted');
  }
  async function flush() {
    for (const row of records()) {
      const i = row.invite;
      try {
        if (row.status === 'accepted' && i.owner === meAddress()) {
          const group = groupFor(i);
          if (!group) continue;
          const members = lanGroups.members(group);
          if (members.length >= 8 && !members.includes(i.guest)) {
            row.status = 'full'; enqueue(row,guestAddress(i),'result',{status:'full'});
          } else {
            await lanGroups.commit(group,i.title,row.proof,i.gid);
            row.status = 'joined';
          }
          notice(row,row.status); persist();
        }
        while (row.out.length) {
          const job = row.out[0], [user,device] = job.to.split(':');
          if (expired(i) && ['offer','proposal'].includes(job.packet.control)) { row.out.shift(); persist(); continue; }
          if (!contact(user)) break;
          await sendWithDirectory(contact(user),JSON.stringify(job.packet),'group_meta',device,null,job);
          row.out.shift(); persist();
        }
      } catch (e) {
        if (e.storageFailure) throw e;
        lanChat.notify('群邀请待处理：'+e.message);
      }
    }
  }
  const el = id => document.getElementById(id);
  const statuses = {review:'待群主审批',proposed:'等待群主审批',offered:'等待对方同意',invited:'待你确认',
    replied:'已同意，等待群主设备同步',accepted:'正在更新群名单',declined:'已拒绝',joined:'已入群',full:'群已满，未加入'};
  let lastView;
  function render() {
    const rows = records().slice().reverse().map(row => {
      const i = row.invite;
      const admitted = groupFor(i)?.chain.some(s => s.admission?.invite.id === i.id);
      const status = admitted ? 'joined' : expired(i) && ['invited','review','offered','proposed'].includes(row.status) ? 'expired' : row.status;
      return {i,status,waiting:row.out.length > 0 && !expired(i)};
    });
    const count = rows.filter(r => ['invited','review'].includes(r.status)).length;
    const button = el('group-requests-button');
    button.hidden = !rows.length;
    button.textContent = '群聊邀请与申请'+(count ? '（'+count+' 待处理）' : '');
    const mobile = el('mobile-group-request');
    mobile.hidden = !count;
    mobile.textContent = count+' 条群聊邀请与申请待处理';
    if (!el('group-requests').open) { lastView = null; return; }
    const snapshot = JSON.stringify(rows);
    if (snapshot === lastView) return;
    lastView = snapshot;
    el('group-requests-list').replaceChildren(...rows.map(({i,status,waiting}) => {
      const article = document.createElement('article'), title = document.createElement('strong'), info = document.createElement('p');
      title.textContent = i.title+' · '+(statuses[status] || '已过期');
      info.textContent = i.inviter.split(':')[0]+' 邀请 '+i.guest+' 入群 · 群主 '+i.owner.split(':')[0]+
        ' · 受邀设备 '+i.device+(waiting ? ' · 等待发送' : '');
      article.append(title,info);
      if (status === 'review' || status === 'invited') {
        for (const yes of [true,false]) {
          const action = document.createElement('button');
          action.className = yes ? 'primary' : 'secondary';
          action.textContent = yes ? (status === 'review' ? '同意邀请' : '同意入群') : '拒绝';
          action.onclick = async () => {
            action.disabled = true; el('group-request-error').textContent = '';
            try { await decide(i.id,yes); } catch (e) { el('group-request-error').textContent = e.message; }
            finally { action.disabled = false; render(); }
          };
          article.append(action);
        }
      }
      return article;
    }));
  }
  el('mobile-group-request').onclick = el('group-requests-button').onclick = () => {
    el('group-request-error').textContent = ''; el('group-requests').showModal(); render();
  };
  return {prepare,receive,flush,hasWork,render,verifyAdmission};
})();
