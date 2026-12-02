'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {kit, E, drawing, snapshot, clone, ruleOf, oraclePoints} = require('./helpers.cjs');
const {inversions, integrity} = kit;

// reversePath is checked against things it did not produce: expectations
// written by hand, and the points of an independent evaluator read backwards.
const HAND_WRITTEN = [
  ['line', 'M 0 0 L 10 0', 'M 10 0 L 0 0'],
  ['polyline', 'M 0 0 L 10 0 L 10 10 L 30 10', 'M 30 10 L 10 10 L 10 0 L 0 0'],
  ['cubic', 'M 10 20 C 20 30 40 50 60 70', 'M 60 70 C 40 50 20 30 10 20'],
  ['cubic then line', 'M 10 20 C 20 30 40 50 60 70 L 80 70', 'M 80 70 L 60 70 C 40 50 20 30 10 20'],
  ['arc', 'M 10 0 A 10 10 0 0 1 0 10', 'M 0 10 A 10 10 0 0 0 10 0'],
  ['large elliptical arc', 'M 100 150 A 30 10 20 1 0 150 140', 'M 150 140 A 30 10 20 1 1 100 150'],
  ['closed polygon, implicit closing side', 'M 0 0 L 10 0 L 10 10 Z', 'M 0 0 L 10 10 L 10 0 L 0 0 Z'],
  ['closed polygon, explicit closing side', 'M 0 0 L 10 0 L 10 10 L 0 0 Z', 'M 0 0 L 10 10 L 10 0 L 0 0 Z'],
  ['closed pupil', 'M 15 10 A 5 5 0 1 0 5 10 A 5 5 0 1 0 15 10 Z', 'M 15 10 A 5 5 0 1 1 5 10 A 5 5 0 1 1 15 10 Z'],
  ['closed with a curve', 'M 0 0 C 10 -10 20 -10 30 0 L 15 20 Z', 'M 0 0 L 15 20 L 30 0 C 20 -10 10 -10 0 0 Z'],
];

test('reversePath matches hand-written reversals of lines, cubics, arcs, open and closed paths', () => {
  for (const [name, d, expected] of HAND_WRITTEN) assert.equal(E.reversePath(d), expected, name);
});

test('a reversed path traces the same points backwards, by an independent evaluator', () => {
  const extra = ['M 5 5 L 20 5 C 30 5 30 25 20 25 A 8 12 35 0 0 5 5', 'M 0 0 A 5 5 0 0 1 40 0 L 40 30', 'M 0 0 C 0 0 50 50 50 50'];
  for (const d of [...HAND_WRITTEN.map(row => row[1]), ...extra]) {
    const forward = oraclePoints(d), backward = oraclePoints(E.reversePath(d)).reverse();
    assert.equal(forward.length, backward.length, d);
    forward.forEach((p, i) => assert.ok(Math.hypot(p[0] - backward[i][0], p[1] - backward[i][1]) < 1e-9, `${d}: point ${i}`));
    const a = kit.geometry.describe(d), b = kit.geometry.describe(E.reversePath(d));
    assert.ok(Math.abs(a.length - b.length) < 1e-9, `${d}: length`);
    a.bounds.forEach((v, i) => assert.ok(Math.abs(v - b.bounds[i]) < 1e-9, `${d}: box`));
    if (!a.closed) assert.deepEqual([b.start, b.end], [a.end, a.start], `${d}: endpoints`);
    else assert.deepEqual(b.start, a.start, `${d}: a closed path keeps its starting point`);
  }
});

test('repeated reversals: open paths return to the same text; closed paths keep the curve but not the text', () => {
  const open = 'M 10 20 C 20 30 40 50 60 70 L 80 70';
  assert.equal(E.reversePath(E.reversePath(open)), open);
  const closed = 'M 0 0 L 10 0 L 10 10 Z', once = E.reversePath(closed), twice = E.reversePath(once), thrice = E.reversePath(twice);
  assert.notEqual(twice, closed, 'the closing side becomes explicit');
  assert.equal(twice, 'M 0 0 L 10 0 L 10 10 L 0 0 Z');
  assert.equal(thrice, once);
  const forward = oraclePoints(closed), again = oraclePoints(twice);
  forward.forEach((p, i) => assert.ok(Math.hypot(p[0] - again[i][0], p[1] - again[i][1]) < 1e-9));
});

test('degenerate cases: observed behaviour of the pinned EditorDocument', () => {
  assert.equal(E.reversePath('M 5 5 L 5 5'), 'M 5 5 L 5 5');
  assert.equal(E.reversePath('M 5 5 A 10 10 0 0 1 5 5'), 'M 5 5 A 10 10 0 0 0 5 5');
  assert.equal(E.reversePath('M 0 0 L 10 0 L 0 0 Z'), 'M 0 0 L 10 0 L 0 0 Z');
  // Known limit, documented and not corrected here: a closed path with no
  // segment before Z is accepted by validate but cannot be reversed.
  assert.doesNotThrow(() => E.pathSegments('M 0 0 Z'));
  assert.throws(() => E.reversePath('M 0 0 Z'), TypeError);
});

function reversed(doc, ids) { const next = clone(doc); for (const s of next.strokes) if (ids.includes(s.id)) s.d = E.reversePath(s.d); return next; }

test('a recorded reversal is accepted only when replaying it gives the final text exactly', () => {
  const d0 = drawing(), df = reversed(d0, ['s-cubic', 's-closed']), log = inversions.create(snapshot(d0).fingerprint);
  inversions.record(log, 'invertir', ['s-cubic', 's-closed'], d0, df);
  const ok = integrity.compare(snapshot(d0), snapshot(df), {inversions: log});
  assert.equal(ruleOf(ok, 'geometria.por-id').status, 'PASS');
  assert.equal(ruleOf(ok, 'inversiones.registro').status, 'PASS');
  assert.equal(ok.documentVerdict, 'PASS');
  // The same document without the log is not accepted on resemblance.
  const bare = integrity.compare(snapshot(d0), snapshot(df));
  assert.equal(ruleOf(bare, 'geometria.por-id').status, 'INDETERMINADO');
  assert.equal(ruleOf(bare, 'geometria.por-id').cause, 'INVERSION_NO_REGISTRADA');
  assert.deepEqual(ruleOf(bare, 'inversiones.registro').affected, ['s-cubic', 's-closed']);
  assert.equal(bare.documentVerdict, 'INDETERMINADO');
  // A log that declares a reversal the final document does not contain fails.
  const lying = integrity.compare(snapshot(d0), snapshot(d0), {inversions: log});
  assert.equal(ruleOf(lying, 'inversiones.registro').status, 'FAIL');
  assert.deepEqual(ruleOf(lying, 'geometria.por-id').affected, ['s-cubic', 's-closed']);
});

test('the log is not reduced to parity: two reversals of a closed path differ from none', () => {
  const d0 = drawing(), once = reversed(d0, ['s-closed']), twice = reversed(once, ['s-closed']);
  assert.notEqual(twice.strokes[4].d, d0.strokes[4].d);
  const log = inversions.create(snapshot(d0).fingerprint);
  inversions.record(log, 'invertir', ['s-closed'], d0, once);
  inversions.record(log, 'invertir', ['s-closed'], once, twice);
  assert.equal(integrity.compare(snapshot(d0), snapshot(twice), {inversions: log}).documentVerdict, 'PASS');
  assert.equal(ruleOf(integrity.compare(snapshot(d0), snapshot(d0), {inversions: log}), 'inversiones.registro').status, 'FAIL');
});

test('undo and redo recover the recorded states through EditorDocument history', () => {
  const d0 = drawing(), history = E.history(d0), log = inversions.create(snapshot(d0).fingerprint);
  const step = (action, ids, change) => { const before = clone(history.present); change(); inversions.record(log, action, ids, before, history.present); };
  step('invertir', ['s-closed'], () => E.commit(history, 'Invertir dirección', reversed(history.present, ['s-closed'])));
  step('invertir', ['s-cubic', 's-pupil'], () => E.commit(history, 'Invertir dirección', reversed(history.present, ['s-cubic', 's-pupil'])));
  step('deshacer', ['s-cubic', 's-pupil'], () => E.undo(history));
  assert.equal(history.present.strokes[2].d, d0.strokes[2].d, 'undo restores the exact previous text');
  assert.equal(integrity.compare(snapshot(d0), snapshot(history.present), {inversions: log}).documentVerdict, 'PASS');
  step('deshacer', ['s-closed'], () => E.undo(history));
  assert.deepEqual(history.present, d0, 'undoing everything returns to D0, not to a double reversal');
  assert.equal(integrity.compare(snapshot(d0), snapshot(history.present), {inversions: log}).documentVerdict, 'PASS');
  step('rehacer', ['s-closed'], () => E.redo(history));
  step('rehacer', ['s-cubic', 's-pupil'], () => E.redo(history));
  const final = integrity.compare(snapshot(d0), snapshot(history.present), {inversions: log});
  assert.equal(final.documentVerdict, 'PASS');
  assert.equal(ruleOf(final, 'inversiones.registro').evidence.touched.length, 3);
  assert.equal(log.events.length, 6);
});

test('replay rejects events that Studio history could not have produced', () => {
  const d0 = drawing(), event = (seq, action, ids) => ({seq, action, ids});
  const run = events => inversions.replay(d0, {kind: 'trazos-inversiones', schema: 1, d0Fingerprint: 'x', events}).problems.map(p => p.code);
  assert.deepEqual(run([event(1, 'deshacer', ['s-line'])]), ['ORDEN_DE_HISTORIAL']);
  assert.deepEqual(run([event(1, 'invertir', ['s-line']), event(2, 'invertir', ['s-poly']), event(3, 'deshacer', ['s-line'])]), ['ORDEN_DE_HISTORIAL']);
  assert.deepEqual(run([event(1, 'invertir', ['s-line']), event(2, 'deshacer', ['s-line']), event(3, 'invertir', ['s-poly']), event(4, 'rehacer', ['s-line'])]), ['ORDEN_DE_HISTORIAL']);
  assert.deepEqual(run([event(1, 'invertir', ['nope'])]), ['ID_DESCONOCIDO']);
  assert.deepEqual(run([event(2, 'invertir', ['s-line']), event(2, 'invertir', ['s-line'])]), ['EVENTO_INVALIDO']);
  assert.deepEqual(run([event(1, 'girar', ['s-line'])]), ['EVENTO_INVALIDO']);
  assert.deepEqual(run([{seq: 1, action: 'invertir', ids: ['s-line'], before: {'s-line': 'bad'}}]), ['HUELLA_ANTERIOR']);
  assert.deepEqual(inversions.replay(d0, {events: []}).problems.map(p => p.code), ['REGISTRO_INVALIDO']);
});

test('a path that reversePath cannot handle is left as it is and reported', () => {
  const d0 = drawing(); d0.strokes.push({...d0.strokes[0], id: 's-dot', d: 'M 0 0 Z'});
  assert.throws(() => inversions.record(inversions.create('x'), 'invertir', ['s-dot'], d0, d0), /no admite/);
  const replay = inversions.replay(d0, {kind: 'trazos-inversiones', schema: 1, d0Fingerprint: 'x', events: [{seq: 1, action: 'invertir', ids: ['s-dot']}]});
  assert.deepEqual(replay.problems.map(p => p.code), ['INVERSION_NO_SOPORTADA']);
  assert.deepEqual(replay.touched, []);
});

test('record refuses a wrong record when it is made', () => {
  const d0 = drawing(), df = reversed(d0, ['s-cubic']), log = inversions.create('x');
  assert.throws(() => inversions.record(log, 'invertir', ['s-line'], d0, df), /no declarados/);
  const moved = clone(d0); moved.strokes[0].d = 'M 11 10 L 61 10';
  assert.throws(() => inversions.record(log, 'invertir', ['s-line'], d0, moved), /no coincide/);
  assert.equal(log.events.length, 0);
});

test('a log bound to another D0 does not accredit this one', () => {
  const d0 = drawing(), df = reversed(d0, ['s-cubic']), log = inversions.create('0'.repeat(64));
  inversions.record(log, 'invertir', ['s-cubic'], d0, df);
  const result = integrity.compare(snapshot(d0), snapshot(df), {inversions: log});
  assert.equal(ruleOf(result, 'inversiones.registro').status, 'INDETERMINADO');
  assert.equal(ruleOf(result, 'inversiones.registro').cause, 'SNAPSHOT_OBSOLETO');
  assert.equal(ruleOf(result, 'geometria.por-id').status, 'INDETERMINADO');
});
