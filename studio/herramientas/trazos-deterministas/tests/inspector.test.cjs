'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {kit, E, drawing, projectOf, snapshot, clone} = require('./helpers.cjs');
const {inspector, project} = kit;

function organised() {
  let doc = E.createZone(drawing(), ['s-line', 's-poly', 's-ellipse'], 'Cabeza');
  doc = E.createZone(doc, ['s-pupil'], 'Ojo');
  doc = E.setPass(doc, ['s-line'], 'main');
  doc = E.setPass(doc, ['s-pupil'], 'micro');
  doc = E.group(doc, ['s-line', 's-pupil'], 'Rasgos');
  return E.group(doc, ['s-pupil', 's-closed'], 'Cerrados');
}

test('the inventory lists every stroke with its real identifier, organisation and geometry', () => {
  const doc = organised(), inventory = inspector.inspect(snapshot(doc));
  assert.deepEqual(inventory.strokes.map(s => s.id), doc.strokes.map(s => s.id));
  assert.deepEqual(inventory.strokes.map(s => s.position), [1, 2, 3, 4, 5, 6]);
  const pupil = inventory.strokes[3];
  assert.deepEqual({id: pupil.id, d: pupil.d, width: pupil.width, color: pupil.color, outer: pupil.outer, zone: pupil.zone, zoneName: pupil.zoneName, zonePinned: pupil.zonePinned, pass: pupil.pass, passPinned: pupil.passPinned, groups: pupil.groups},
    {id: 's-pupil', d: doc.strokes[3].d, width: 1.5, color: '#000000', outer: false, zone: 'zone-user-2', zoneName: 'Ojo', zonePinned: true, pass: 'micro', passPinned: true, groups: ['group-1', 'group-2']});
  assert.equal(pupil.geometry.closed, true);
  assert.ok(Math.abs(pupil.geometry.length - 2 * Math.PI * 20) < 1e-9);
  assert.deepEqual(pupil.geometry.inkBounds.map(v => Math.round(v * 1000) / 1000), [109.25, 19.25, 150.75, 60.75]);
  assert.deepEqual(inventory.counts, {strokes: 6, zones: 2, groups: 2, closed: 2, unzoned: 2, emptyZones: 0, emptyGroups: 0, pinnedZone: 4, pinnedPass: 2});
  assert.deepEqual(inventory.passes, {main: 1, detail: 4, micro: 1});
  assert.deepEqual(inventory.unzoned, ['s-cubic', 's-closed']);
  assert.deepEqual(inventory.collections, {exterior: ['s-cubic'], micro: ['s-pupil']});
  assert.equal(inventory.snapshot.fingerprint.value, snapshot(doc).fingerprint.value);
  assert.equal(inventory.snapshot.defaultsApplied, false);
  assert.deepEqual(Object.keys(inventory.provenance), ['exacta', 'calculada', 'aproximada', 'dependienteDelRenderizador']);
});

test('zone and group summaries: members in sequence order, contiguity and bounds', () => {
  const inventory = inspector.inspect(snapshot(organised()));
  const [head, eye] = inventory.zones;
  assert.deepEqual([head.name, head.count, head.members, head.contiguous, head.firstPosition, head.lastPosition], ['Cabeza', 3, ['s-line', 's-poly', 's-ellipse'], false, 1, 6]);
  assert.deepEqual(head.passes, {main: 1, detail: 2, micro: 0});
  assert.deepEqual([eye.count, eye.contiguous, eye.manual], [1, true, true]);
  eye.bounds.forEach((v, i) => assert.ok(Math.abs(v - [110, 20, 150, 60][i]) < 1e-9));
  const [features, closed] = inventory.groups;
  assert.deepEqual([features.members, features.contiguous, features.zones], [['s-line', 's-pupil'], false, ['zone-user-1', 'zone-user-2']]);
  assert.deepEqual([closed.members, closed.contiguous], [['s-pupil', 's-closed'], true]);
});

test('sequence jumps are measured between the end of a stroke and the start of the next', () => {
  const inventory = inspector.inspect(snapshot(drawing()));
  assert.equal(inventory.strokes[0].geometry.jumpFromPrevious, null);
  assert.equal(inventory.strokes[1].geometry.jumpFromPrevious, Math.hypot(20 - 60, 30 - 10));
  assert.equal(inventory.sequence.largestJumps[0].distance, Math.max(...inventory.strokes.slice(1).map(s => s.geometry.jumpFromPrevious)));
  assert.ok(Math.abs(inventory.sequence.travel - inventory.strokes.slice(1).reduce((n, s) => n + s.geometry.jumpFromPrevious, 0)) < 1e-9);
  // Reordering changes the travel, not the ink.
  const moved = inspector.inspect(snapshot(E.move(drawing(), ['s-ellipse'], 's-line')));
  assert.ok(Math.abs(moved.sequence.inkLength - inventory.sequence.inkLength) < 1e-9);
  assert.notEqual(moved.sequence.travel, inventory.sequence.travel);
});

test('values filled in by EditorDocument are marked, and unknown fields are kept apart', () => {
  const raw = clone(drawing());
  for (const key of ['zone', 'zonePinned', 'pass', 'passPinned', 'exterior']) delete raw.strokes[0][key];
  raw.strokes[1].note = 'x';
  const inventory = inspector.inspect(snapshot(raw));
  assert.deepEqual(inventory.strokes[0].defaulted, ['zone', 'zonePinned', 'pass', 'passPinned', 'exterior']);
  assert.equal(inventory.strokes[0].pass, 'detail');
  assert.deepEqual(inventory.strokes[1].defaulted, []);
  assert.deepEqual(inventory.strokes[1].extra, {note: 'x'});
  assert.equal(inventory.snapshot.defaultsApplied, true);
  assert.notEqual(inventory.snapshot.fingerprint.value, inventory.snapshot.validatedFingerprint.value);
});

test('empty zones and groups appear as issues', () => {
  let doc = E.createZone(drawing(), ['s-line'], 'A'); doc = E.createZone(doc, ['s-line'], 'B');
  doc = E.removeStrokes(E.group(doc, ['s-poly'], 'G'), ['s-poly']);
  const inventory = inspector.inspect(snapshot(doc));
  assert.deepEqual(inventory.issues.map(i => [i.code, i.ids]), [['ZONAS_VACIAS', ['zone-user-1']], ['GRUPOS_VACIOS', ['group-1']]]);
  assert.deepEqual([inventory.counts.emptyZones, inventory.counts.emptyGroups], [1, 1]);
  assert.equal(inventory.zones[0].bounds, null);
});

test('selection by identifier, zone, group and pass, in sequence order', () => {
  const inventory = inspector.inspect(snapshot(organised()));
  assert.deepEqual(inspector.select(inventory, {zones: ['Cabeza']}), ['s-line', 's-poly', 's-ellipse']);
  assert.deepEqual(inspector.select(inventory, {zones: ['zone-user-1', 'Ojo'], passes: ['main', 'micro']}), ['s-line', 's-pupil']);
  assert.deepEqual(inspector.select(inventory, {groups: ['Cerrados']}), ['s-pupil', 's-closed']);
  assert.deepEqual(inspector.select(inventory, {unzoned: true}), ['s-cubic', 's-closed']);
  assert.deepEqual(inspector.select(inventory, {ids: ['s-closed', 's-line']}), ['s-line', 's-closed']);
  assert.deepEqual(inspector.select(inventory, {ids: ['pupil']}), ['s-pupil']);
  assert.deepEqual(inspector.select(inventory, {}), inventory.strokes.map(s => s.id));
  assert.throws(() => inspector.select(inventory, {zones: ['Cola']}), /No existe ninguna zona «Cola»/);
  assert.throws(() => inspector.select(inventory, {ids: ['nope']}), /no existe/);
  assert.throws(() => inspector.select(inventory, {passes: ['outline']}), /pasada/);
});

test('numeric suffixes resolve only when they are unambiguous', () => {
  const doc = E.create(50, 50);
  doc.strokes = ['stroke-0007', 'stroke-0017', 'stroke-0107'].map((id, i) => ({id, d: `M ${i} 0 L ${i} 9`, width: 1, color: '#000000', outer: false}));
  const inventory = inspector.inspect(snapshot(E.validate(doc)));
  assert.deepEqual(inspector.select(inventory, {ids: ['0017']}), ['stroke-0017']);
  assert.deepEqual(inspector.select(inventory, {ids: ['7']}), ['stroke-0007']);
  assert.deepEqual(inspector.select(inventory, {ids: ['107']}), ['stroke-0107']);
});

test('correspondence with the engine strokes: identical, reversed, different and missing', () => {
  const source = drawing(), now = E.move(clone(source), ['s-ellipse'], 's-line');
  now.strokes.find(s => s.id === 's-cubic').d = E.reversePath(source.strokes[2].d);
  const same = inspector.inspect(project.read(projectOf(source))).extraction;
  assert.deepEqual([same.available, same.supported, same.paths, same.geometry.identical, same.sameSequence], [true, true, 6, 6, true]);
  const changed = inspector.inspect(project.read(projectOf(now, source))).extraction;
  assert.deepEqual([changed.geometry.identical, changed.geometry.reversed, changed.geometry.different, changed.sameSequence], [5, ['s-cubic'], [], false]);
  assert.deepEqual(changed.sequence, source.strokes.map(s => s.id));
  const edited = clone(now); edited.strokes[0].d = 'M 0 0 L 1 1'; edited.strokes[1].width = 9;
  const worse = inspector.inspect(project.read(projectOf(E.removeStrokes(edited, ['s-poly']), source))).extraction;
  assert.deepEqual([worse.geometry.different, worse.appearanceDifferent, worse.missingInDocument], [['s-ellipse'], ['s-line'], ['s-poly']]);
  assert.equal(inspector.inspect(snapshot(source)).extraction.available, false);
});

test('renderer measurements are kept apart from computed ones', () => {
  const doc = drawing();
  const raw = kit.capture.fromStudio({
    serialize: () => ({version: 1, document: clone(doc), sourceStrokes: null, maskApplied: [], appliedOptions: '', versions: [], title: 't', mode: 'traces'}),
    geometry: () => doc.strokes.map(s => ({id: s.id, points: [[0, 0], [1, 1]], width: s.width, length: kit.geometry.describe(s.d).length + 0.01, start: [0, 0], end: [1, 1], closed: false})),
  });
  const inventory = inspector.inspect(project.read(raw));
  assert.ok(Math.abs(inventory.strokes[0].renderer.lengthDifference - 0.01) < 1e-9);
  assert.ok(Math.abs(inventory.renderer.maxLengthDifference - 0.01) < 1e-9);
  assert.equal(inventory.strokes[0].geometry.length, 50);
  assert.equal(inspector.inspect(snapshot(doc)).renderer, null);
});

test('CSV has one row per stroke and quotes what needs quoting', () => {
  const doc = organised(); doc.zones[0].name = 'Cabeza, "cara"';
  const lines = inspector.csv(inspector.inspect(snapshot(doc))).trim().split('\n');
  assert.equal(lines.length, 7);
  assert.ok(lines[0].startsWith('position,id,zone,zoneName,pass'));
  assert.ok(lines[1].startsWith('1,s-line,zone-user-1,"Cabeza, ""cara""",main,true,true,group-1,2,#000000,false,false,false,50,10,10,60,10,'));
});
