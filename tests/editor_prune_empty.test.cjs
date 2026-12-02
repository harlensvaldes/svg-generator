'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const E = require('../studio/static/editor-document.js');

function drawing() {
  const doc = E.create(240, 180);
  doc.zones = [
    {id: 'empty-before', name: 'Vacía anterior', manual: false},
    {id: 'used-b', name: 'B', manual: true, bounds: [20, 10, 40, 30], custom: {keep: 'zone'}},
    {id: 'empty-middle', name: 'Vacía central', manual: true},
    {id: 'used-a', name: 'A', manual: false},
    {id: 'empty-after', name: 'Vacía posterior', manual: false},
  ];
  doc.strokes = [
    {id: 'micro', d: 'M 10 20 L 10.001 20', width: 0.1, color: '#AAbb09', outer: false, zone: 'used-a', zonePinned: false, pass: 'micro', passPinned: true, exterior: false, custom: {keep: [1, 'micro']}},
    {id: 'curve', d: 'm 90 60 c -10 -20 -30 20 -40 0', width: 3, color: '#112233', outer: true, zone: 'used-b', zonePinned: true, pass: 'main', passPinned: false, exterior: true},
    {id: 'free', d: 'M 40 40 A 10 5 30 0 1 50 50 Z', width: 2, color: '#000000', outer: false, zone: null, zonePinned: false, pass: 'detail', passPinned: false, exterior: false},
  ];
  doc.groups = [
    {id: 'empty-group-a', name: 'Vacío A', members: []},
    {id: 'overlap-b', name: 'Solapado B', members: ['curve', 'micro'], custom: {keep: true}},
    {id: 'empty-group-b', name: 'Vacío B', members: []},
    {id: 'overlap-a', name: 'Solapado A', members: ['free', 'curve']},
  ];
  doc.manualOrder = ['free', 'curve', 'micro'];
  doc.orderPolicy = 'objects';
  doc.zoneGrid = {width: 12, height: 9};
  doc.maskEdits = [{mode: 'remove', size: 3, points: [[10, 20], [20, 20]]}];
  doc.custom = {keep: ['document', {value: 7}]};
  return doc;
}
function expected(doc) {
  const next = E.clone(doc);
  next.zones = next.zones.filter(zone => ['used-b', 'used-a'].includes(zone.id));
  next.groups = next.groups.filter(group => ['overlap-b', 'overlap-a'].includes(group.id));
  return next;
}
function freeze(value) {
  if (value && typeof value === 'object') { Object.values(value).forEach(freeze); Object.freeze(value); }
  return value;
}

test('pruneEmpty removes exclusively unused zones and memberless groups, preserving exact strokes and overlap', () => {
  const doc = drawing(), before = E.clone(doc), next = E.pruneEmpty(freeze(doc));
  assert.deepEqual(next, expected(before));
  assert.deepEqual(doc, before);
  assert.deepEqual(next.strokes, before.strokes);
  assert.deepEqual(next.manualOrder, before.manualOrder);
  assert.deepEqual(next.groups.map(group => group.members), [['curve', 'micro'], ['free', 'curve']]);
  assert.deepEqual(E.validate(next), next);
});

test('pruneEmpty returns a detached copy, including preserved nested values', () => {
  const doc = drawing(), before = E.clone(doc), next = E.pruneEmpty(doc);
  next.strokes[0].custom.keep[0] = 9;
  next.zones[0].custom.keep = 'changed';
  next.groups[0].members.reverse();
  next.custom.keep[1].value = 8;
  assert.deepEqual(doc, before);
});

test('pruneEmpty is deterministic and idempotent; a no-op remains a distinct copy', () => {
  const doc = drawing(), first = E.pruneEmpty(doc), second = E.pruneEmpty(first);
  assert.deepEqual(E.pruneEmpty(doc), first);
  assert.deepEqual(second, first);
  assert.notEqual(second, first);
  assert.notEqual(second.strokes, first.strokes);
});

test('pruneEmpty preserves literal optional fields and does not apply validator defaults', () => {
  const doc = drawing();
  delete doc.manualOrder; delete doc.orderPolicy; delete doc.orderStale; delete doc.zoneGrid;
  delete doc.strokes[0].pass; delete doc.strokes[0].zonePinned; delete doc.strokes[0].passPinned;
  delete doc.strokes[1].exterior; delete doc.strokes[2].zone;
  doc.strokes[0].group = null;
  const next = E.pruneEmpty(doc);
  assert.deepEqual(next, expected(doc));
  assert.ok(!Object.hasOwn(next, 'manualOrder'));
  assert.ok(!Object.hasOwn(next.strokes[0], 'pass'));
  assert.ok(Object.hasOwn(next.strokes[0], 'group'));
  const noZones = E.clone(next); delete noZones.zones;
  noZones.strokes.forEach(stroke => delete stroke.zone);
  assert.deepEqual(E.pruneEmpty(noZones), noZones, 'an absent zones field stays absent');
});

test('pruneEmpty preserves all order policies and stale state without reordering', () => {
  for (const orderPolicy of ['manual', 'objects', 'passes']) for (const orderStale of [false, true]) {
    const doc = drawing(); Object.assign(doc, {orderPolicy, orderStale});
    assert.deepEqual(E.pruneEmpty(doc), expected(doc));
  }
});

test('pruneEmpty can remove all empty entities from a document with no strokes', () => {
  const doc = E.create(10, 10);
  doc.zones = [{id: 'empty', name: 'Vacía', manual: true}];
  doc.groups = [{id: 'empty-group', name: 'Vacío', members: []}];
  const next = E.pruneEmpty(doc);
  assert.deepEqual(next, E.create(10, 10));
  assert.equal(next.manualOrder, null);
});

test('one cleanup commits one history entry; undo and redo restore the complete states', () => {
  const history = E.history(drawing()), before = E.clone(history.present);
  const next = E.pruneEmpty(history.present);
  assert.equal(E.commit(history, 'Limpiar vacías', next), true);
  assert.equal(history.past.length, 1);
  assert.equal(history.past[0].label, 'Limpiar vacías');
  assert.deepEqual(history.present, next);
  assert.equal(E.undo(history), true);
  assert.deepEqual(history.present, before);
  assert.equal(E.redo(history), true);
  assert.deepEqual(history.present, next);
  assert.equal(E.commit(history, 'Limpiar vacías', E.pruneEmpty(history.present)), false);
  assert.equal(history.past.length, 1);
});

test('a no-op cleanup neither adds history nor discards a pending redo', () => {
  const history = E.history(E.pruneEmpty(drawing()));
  E.commit(history, 'Pasada', E.setPass(history.present, ['curve'], 'detail'));
  E.undo(history);
  const before = E.clone(history);
  assert.equal(E.commit(history, 'Limpiar vacías', E.pruneEmpty(history.present)), false);
  assert.deepEqual(history, before);
});

test('pruneEmpty rejects invalid references before any removal and leaves input unchanged', () => {
  const corruptions = [
    doc => { doc.strokes[0].zone = 'missing-zone'; },
    doc => { doc.groups[0].members = ['missing-stroke']; },
    doc => { doc.groups[1].members.push('curve'); },
    doc => { doc.manualOrder[0] = 'missing-stroke'; },
    doc => { doc.strokes[0].group = 'missing-group'; },
    doc => { doc.zones[0].id = doc.zones[1].id; },
    doc => { doc.groups[0].id = doc.groups[1].id; },
  ];
  for (const corrupt of corruptions) {
    const doc = drawing(); corrupt(doc); const before = E.clone(doc);
    assert.throws(() => E.pruneEmpty(freeze(doc)), /no son válidos/);
    assert.deepEqual(doc, before);
  }
});

test('invalid empty entities and malformed strokes are rejected, not silently repaired', () => {
  for (const corrupt of [
    doc => { doc.zones[0].name = ''; },
    doc => { delete doc.groups[0].members; },
    doc => { doc.groups[0].name = ''; },
    doc => { doc.strokes[0].d = 'M 0 0 X 1 1'; },
  ]) {
    const doc = drawing(); corrupt(doc); const before = E.clone(doc);
    assert.throws(() => E.pruneEmpty(doc), /no son válidos/);
    assert.deepEqual(doc, before);
  }
});

test('legacy documents must be explicitly upgraded before pruning', () => {
  const doc = {version: 1, width: 40, height: 40, maskEdits: [], groups: [{id: 'empty', name: 'Vacío'}],
    strokes: [{id: 'a', d: 'M 0 0 L 10 10', width: 2, color: '#000000', outer: false, group: null}]};
  const before = E.clone(doc);
  assert.throws(() => E.pruneEmpty(doc), /versión 2/);
  assert.deepEqual(doc, before);
  assert.equal(E.pruneEmpty(E.upgrade(doc)).groups.length, 0);
});

const maniqui = path.join(__dirname, '..', 'docs', 'assets', 'tutorial-trazos', 'maniqui-ejemplo.trazo');
test('the real maniquí loses exactly its one empty zone and retains every stroke and group', {skip: fs.existsSync(maniqui) ? false : 'archivo no disponible'}, () => {
  const bytes = fs.readFileSync(maniqui), doc = JSON.parse(bytes.toString('utf8')).editor.document;
  const before = E.clone(doc), used = new Set(doc.strokes.map(stroke => stroke.zone));
  const empty = doc.zones.filter(zone => !used.has(zone.id));
  assert.deepEqual([doc.strokes.length, doc.zones.length, doc.groups.length, empty.length], [138, 14, 2, 1]);
  const next = E.pruneEmpty(doc), wanted = E.clone(doc);
  wanted.zones = wanted.zones.filter(zone => !empty.some(item => item.id === zone.id));
  assert.deepEqual(next, wanted);
  assert.deepEqual(E.pruneEmpty(next), next);
  assert.deepEqual(doc, before);
  assert.ok(fs.readFileSync(maniqui).equals(bytes));
});
