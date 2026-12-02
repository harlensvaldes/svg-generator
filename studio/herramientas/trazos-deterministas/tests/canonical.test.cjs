'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const {kit, node} = require('./helpers.cjs');
const {canonical} = kit;

test('canonical JSON ignores key order, keeps array order and does not round numbers', () => {
  assert.equal(canonical.canonicalize({b: 1, a: [3, 1, 2]}), '{"a":[3,1,2],"b":1}');
  assert.equal(canonical.fingerprint({a: 1, b: {d: 2, c: 3}}).value, canonical.fingerprint({b: {c: 3, d: 2}, a: 1}).value);
  assert.notEqual(canonical.fingerprint([1, 2]).value, canonical.fingerprint([2, 1]).value);
  assert.notEqual(canonical.fingerprint({x: 713.447}).value, canonical.fingerprint({x: 713.4470000001}).value);
  assert.equal(canonical.canonicalize(0.1 + 0.2), '0.30000000000000004');
});

test('canonical JSON refuses values that cannot be represented', () => {
  for (const value of [NaN, Infinity, undefined, () => 1, {a: undefined}, [1, , 3]]) assert.throws(() => canonical.canonicalize(value));
});

test('SHA-256 matches node:crypto for text and bytes of many sizes', () => {
  const reference = input => crypto.createHash('sha256').update(input).digest('hex');
  for (const text of ['', 'abc', 'ñandú €😀', 'M 713.447 522.462 L 702.121 543.909']) assert.equal(canonical.sha256(text), reference(text));
  for (const size of [1, 55, 56, 57, 63, 64, 65, 119, 120, 1000, 65537, 300000]) {
    const bytes = crypto.randomBytes(size);
    assert.equal(canonical.sha256(bytes), reference(bytes), `size ${size}`);
  }
});

test('differences locates changed values and summarises long ones by hash', () => {
  const before = {a: 1, list: [1, 2, 3], text: 'x'.repeat(200)}, after = {a: 2, list: [1, 9, 3], text: 'y'.repeat(200), extra: true};
  const found = canonical.differences(before, after);
  assert.deepEqual(found.map(d => d.path), ['/a', '/extra', '/list/1', '/text']);
  assert.equal(found[3].before.type, 'texto');
  assert.equal(found[3].before.sha256, canonical.sha256('x'.repeat(200)));
  assert.deepEqual(canonical.differences(before, JSON.parse(JSON.stringify(before))), []);
});

test('the pinned hash matches the EditorDocument in use and the package version is consistent', () => {
  const {identity, file} = node.editorDocument();
  assert.equal(identity.matches, true, 'studio/static/editor-document.js cambió: revisar el módulo y volver a fijar la huella');
  assert.equal(kit.editorDocument.sha256Lf, node.LOCK.sha256Lf);
  assert.equal(Buffer.byteLength(fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n')), node.LOCK.bytesLf);
  const pkg = JSON.parse(fs.readFileSync(path.join(node.ROOT, 'package.json'), 'utf8'));
  assert.equal(pkg.version, kit.tool.version);
  assert.deepEqual(pkg.dependencies, {});
  const vendored = path.join(node.ROOT, 'vendor', 'editor-document.js');
  if (fs.existsSync(vendored)) assert.equal(node.sourceHash(vendored), node.LOCK.sha256Lf);
});
