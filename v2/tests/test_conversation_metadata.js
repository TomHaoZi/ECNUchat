'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const {buildInnerMessage, parseInnerMessage} = require('../pwa/crypto.js');

function decode(message, sharedClient = true) {
  return parseInnerMessage(JSON.stringify(message), {kind: message.kind}, sharedClient);
}

test('ordinary direct messages stay readable on the original client', () => {
  const frame = buildInnerMessage('ordinary', 'chat', 'low');
  assert.equal(frame.v, 1);
  assert.equal(decode(frame, false).text, 'ordinary');
});

test('private media, group messages and named chats require client support', () => {
  const thread = {tid: 'f'.repeat(32), title: '课堂笔记'};
  for (const frame of [
    buildInnerMessage('media', 'file', 'high'),
    buildInnerMessage('membership', 'group_meta', 'group'),
    buildInnerMessage('message in thread', 'chat', 'low', thread),
  ]) {
    assert.equal(frame.v, 2);
    assert.throws(() => decode(frame, false), /Unsupported inner message version/);
    assert.deepEqual(decode(frame), frame);
  }
});

test('invalid thread identifiers and unsafe display names are rejected', () => {
  const valid = {tid: '0'.repeat(32), title: '实验'};
  for (const thread of [{...valid, tid: 'bad'}, {...valid, title: ' '},
                        {...valid, title: 'a\u202eb'}, {...valid, title: '群'.repeat(65)}]) {
    assert.throws(() => decode(buildInnerMessage('message', 'chat', 'low', thread)), /conversation metadata/);
  }
});
