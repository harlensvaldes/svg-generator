'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {kit, E, drawing, projectOf, snapshot, clone, svgOf} = require('./helpers.cjs');
const {project, capture} = kit;

// Minimal stand-in for window.StudioEditor that counts what is called on it.
function fakeStudio(doc, behaviour = {}) {
  const calls = [], state = {document: doc, title: 'Fixture', mode: 'traces'};
  return {
    calls, state,
    serialize() { calls.push('serialize'); behaviour.onSerialize?.(state, calls.filter(c => c === 'serialize').length);
      return {version: 1, document: clone(state.document), sourceStrokes: 'PHN2Zz48L3N2Zz4=', maskApplied: [], appliedOptions: '{}', versions: [], title: state.title, mode: state.mode}; },
    geometry() { calls.push('geometry'); if (behaviour.geometry) return behaviour.geometry(state);
      return state.document.strokes.map(s => ({id: s.id, points: [[0, 0], [1, 1]], width: s.width, length: 1.5, start: [0, 0], end: [1, 1], closed: false})); },
    select() { calls.push('select'); }, restore() { calls.push('restore'); }, setMode() { calls.push('setMode'); }, analyzeGroups() { calls.push('analyzeGroups'); },
  };
}

test('each container is recognised and keeps its source type apart', () => {
  const doc = drawing();
  const saved = project.read(projectOf(doc), {label: 'a.trazo'}), editor = project.read(projectOf(doc).editor), bare = project.read(doc);
  assert.deepEqual([saved.source.container, editor.source.container, bare.source.container], ['proyecto', 'editor', 'documento']);
  assert.ok([saved, editor, bare].every(s => s.source.type === 'offline-documento' && s.status.complete && !s.status.stale));
  assert.equal(new Set([saved, editor, bare].map(s => s.fingerprint.value)).size, 1);
  // Only a saved project carries the protected context.
  assert.equal(saved.context.scope, 'contexto-proyecto');
  assert.equal(editor.context, null);
  assert.equal(bare.context, null);
  assert.equal(project.read({hello: 1}).status.problems[0].code, 'FORMATO_NO_RECONOCIDO');
});

test('the fingerprint is reproducible and sensitive to array order and to the last decimal', () => {
  const doc = drawing(), again = snapshot(clone(doc));
  assert.equal(snapshot(doc).fingerprint.value, again.fingerprint.value);
  const reordered = clone(doc); reordered.strokes.reverse();
  assert.notEqual(snapshot(reordered).fingerprint.value, again.fingerprint.value);
  const nudged = clone(doc); nudged.strokes[0].d = 'M 10 10 L 60 10.0000001';
  assert.notEqual(snapshot(nudged).fingerprint.value, again.fingerprint.value);
});

test('incomplete or unsupported documents are reported, not completed silently', () => {
  const missing = drawing(); delete missing.strokes[1].d;
  const a = snapshot(missing);
  assert.equal(a.status.complete, false);
  assert.equal(a.document, null);
  assert.equal(a.status.problems[0].code, 'DATOS_INCOMPLETOS');
  assert.deepEqual(a.status.problems[0].fields, ['strokes[1]']);
  const legacy = drawing(); legacy.version = 1;
  assert.equal(snapshot(legacy).status.problems[0].code, 'VERSION_NO_RECONOCIDA');
  const noEditor = projectOf(drawing()); delete noEditor.editor;
  assert.equal(project.read(noEditor).status.problems[0].code, 'EDICION_AUSENTE');
  assert.throws(() => kit.inspector.inspect(a), /no está completo/);
});

test('a live capture only reads: serialize and geometry, nothing else', () => {
  const studio = fakeStudio(drawing()), before = JSON.stringify(studio.state);
  const raw = capture.fromStudio(studio, {}, {now: '2026-12-02T00:00:00Z', href: 'http://127.0.0.1:8765/', userAgent: 'test'});
  assert.deepEqual(studio.calls, ['serialize', 'geometry', 'serialize']);
  assert.equal(JSON.stringify(studio.state), before);
  const shot = project.read(raw);
  assert.equal(shot.source.type, 'activo');
  assert.equal(shot.status.complete && !shot.status.stale, true);
  assert.equal(shot.renderer.geometry.length, 6);
  assert.equal(shot.fingerprint.value, snapshot(drawing()).fingerprint.value);
  assert.equal(shot.context, null, 'una captura viva no acredita el contexto del proyecto');
});

test('the capture script is self-contained and equivalent to the direct call', () => {
  const studio = fakeStudio(drawing());
  const viaScript = new Function('globalThis', 'location', 'navigator', `return ${capture.script()}`)({StudioEditor: studio}, {href: 'h'}, {userAgent: 'u'});
  assert.equal(viaScript.kind, 'trazos-captura');
  assert.deepEqual(viaScript.documentBefore, drawing());
  assert.equal(capture.fromStudio(null).error, 'StudioEditor no está disponible en esta página.');
  assert.ok(/^[\x00-\x7f]*$/.test(capture.script({points: true})), 'the script survives any channel encoding');
  assert.deepEqual(project.read(capture.fromStudio(null)).status.problems.map(p => p.code), ['CAPTURA_FALLIDA', 'DOCUMENTO_AUSENTE']);
});

test('a document that changes during capture is retried and, if it keeps changing, marked stale', () => {
  // Changes once, between the first pair of reads: the retry gets a coherent set.
  const settles = fakeStudio(drawing(), {onSerialize: (state, n) => { if (n === 2) state.document.strokes.reverse(); }});
  const first = capture.fromStudio(settles);
  assert.equal(first.attempts, 2);
  assert.equal(project.read(first).status.stale, false);
  // Changes on every read: never coherent.
  const restless = fakeStudio(drawing(), {onSerialize: state => { state.document.strokes.push(state.document.strokes.shift()); }});
  const raw = capture.fromStudio(restless, {retries: 1});
  assert.equal(raw.attempts, 2);
  const shot = project.read(raw);
  assert.equal(shot.status.stale, true);
  assert.equal(shot.status.problems[0].code, 'CAPTURA_OBSOLETA');
});

test('geometry for other identifiers is discarded; unavailable geometry is a notice', () => {
  const partial = fakeStudio(drawing(), {geometry: state => state.document.strokes.slice(1).map(s => ({id: s.id, points: [], length: 0, start: [0, 0], end: [0, 0], closed: false}))});
  const a = project.read(capture.fromStudio(partial));
  assert.equal(a.renderer, null);
  assert.equal(a.status.stale, true);
  assert.equal(a.status.problems[0].code, 'GEOMETRIA_INCOMPLETA');
  const notReady = fakeStudio(drawing(), {geometry: () => { throw new Error('Los trazos no están listos para seleccionar.'); }});
  const b = project.read(capture.fromStudio(notReady));
  assert.equal(b.status.complete && !b.status.stale, true);
  assert.equal(b.status.problems[0].level, 'aviso');
});

test('the restricted SVG reader accepts what Studio writes and rejects anything else', () => {
  const doc = drawing(), parsed = project.svgPaths(svgOf(doc));
  assert.equal(parsed.supported, true);
  assert.deepEqual(parsed.paths.map(p => p.id), doc.strokes.map(s => s.id));
  assert.equal(parsed.paths[2]['data-outline'], 'outer');
  assert.equal(parsed.root.viewBox, '0 0 200 160');
  for (const text of ['<svg><g><path d="M 0 0 L 1 1"/></g></svg>', "<svg><path d='M 0 0 L 1 1'/></svg>", '<svg><path d="M 0 0 L 1 1"/><script>1</script></svg>', 'not svg', '<svg><path d="M 0 0"/>'])
    assert.equal(project.svgPaths(text).supported, false, text);
  assert.equal(project.decodeBase64(Buffer.from('añ€', 'utf8').toString('base64')), 'añ€');
});

test('reading does not modify its input', () => {
  const value = projectOf(drawing()), before = JSON.stringify(value);
  const shot = project.read(value);
  kit.inspector.inspect(shot);
  kit.integrity.compare(shot, shot);
  kit.render.view(kit.inspector.inspect(shot), {labels: 'all'});
  assert.equal(JSON.stringify(value), before);
  assert.equal(E.validate(value.editor.document).strokes.length, 6);
});
