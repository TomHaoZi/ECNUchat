'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

test('a moved LAN identity finds its exact original directory and ratchet scope', () => {
  const original = 'https://192.168.0.105:8443';
  const stable = 'https://ecnuchat-test.local:8443';
  const state = {profile:{fingerprint:'device fingerprint'},mode:'relay',lanOriginMoveSource:original};
  const ctx = vm.createContext({state,lanProfile:{},relayBase:()=>stable,meAddress:()=>'alice:phone'});
  vm.runInContext(fs.readFileSync(path.join(__dirname,'../pwa/directory.js'),'utf8'),ctx);
  const scope = url => JSON.stringify([url,'alice:phone','device fingerprint']);
  const directory = {scope:scope(original), entries:[]};
  assert.equal(ctx.cachedDirectory({directory}),directory);
  delete state.lanOriginMoveSource;
  assert.equal(ctx.cachedDirectory({directory}),null);
  assert.equal(ctx.directoryScope(),scope(stable));
  ctx.lanProfile = null;
  state.lanOriginMoveSource = original;
  assert.equal(ctx.directoryScope(),scope(stable));
});
