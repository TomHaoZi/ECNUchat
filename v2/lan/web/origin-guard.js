'use strict';

const lanOriginGuard = (() => {
  const key = device => 'ecnu-chat-v2-lan-' + device;
  const mark = device => JSON.parse(localStorage.getItem(key(device) + '-move'));
  function check(device) {
    const record = mark(device);
    if (record && !['offering', 'done'].includes(record.phase)) {
      location.replace('/move.html');
      throw Error('请先完成设备迁移。');
    }
  }
  function shared(device, run) {
    const enter = () => { check(device); return run(); };
    return navigator.locks ? navigator.locks.request(key(device) + '-use', {mode:'shared'}, enter) : enter();
  }
  async function site() {
    const resp = await fetch('/lan-site.json', {cache:'no-store', redirect:'error'});
    if (!resp.ok) throw Error('主机尚未启用固定局域网地址。');
    const info = await resp.json();
    const fixed = new URL(info.origin), old = new URL(info.legacy_origin);
    if (fixed.protocol !== 'https:' || old.protocol !== 'https:' || fixed.origin !== info.origin ||
        old.origin !== info.legacy_origin || !/^[a-z0-9-]+\.local$/.test(fixed.hostname) ||
        ![fixed.origin, old.origin].includes(location.origin) || fixed.origin === old.origin) {
      throw Error('请使用主机提供的局域网地址。');
    }
    return info;
  }
  let ready, active = false;
  if (document.getElementById('workspace')) {
    const device = document.querySelector('meta[name="ecnu-lan-device"]').dataset.device;
    // Script declarations still load synchronously with the document. Activate
    // UI, polls, and writers only while holding this tab's lifetime shared lock.
    ready = new Promise((resolve, reject) => {
      function enter(lock) {
        if (!lock) { location.replace('/move.html'); throw Error('设备正在迁移。'); }
        check(device);
        active = true;
        resolve();
        return new Promise(() => {});
      }
      if (navigator.locks) navigator.locks.request(key(device) + '-use', {mode:'shared', ifAvailable:true}, enter).catch(reject);
      else enter(true);
    });
    ready.catch(() => {});
    site().then(info => { document.getElementById('move-device').hidden = location.origin !== info.legacy_origin; }).catch(() => {});
  }
  return {key, mark, shared, site, ready, get active() { return active; }};
})();
