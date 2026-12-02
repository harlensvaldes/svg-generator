'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {kit, E, drawing, projectOf, snapshot, clone, ruleOf, base64, svgOf, stroke} = require('./helpers.cjs');
const {integrity, project, capture} = kit;

const compareDocs = (a, b, options) => integrity.compare(snapshot(a), snapshot(b), options);
const compareProjects = (a, b, options) => integrity.compare(project.read(a), project.read(b), options);
const failing = result => result.rules.filter(r => r.status === 'FAIL').map(r => r.id);
const unknown = result => result.rules.filter(r => r.status === 'INDETERMINADO').map(r => r.id);
// In-memory documents have no project context; these look only at document rules.
const unknownInDocument = result => result.rules.filter(r => r.status === 'INDETERMINADO' && r.scope !== 'proyecto').map(r => r.id);
// A reorganised project as Studio would save it: document edited and the
// embedded stroke SVG rebuilt from it; everything else untouched.
function saved(base, doc, change = () => {}) {
  const next = clone(base); next.editor.document = doc;
  next.result.files['trazos.svg'].data = base64(svgOf(doc)); next.result.paths = doc.strokes.length;
  change(next); return next;
}

test('legitimate reorganisations are accepted: order, zones, passes, groups and policies', () => {
  const d0 = drawing(), base = projectOf(d0);
  let doc = E.createZone(d0, ['s-line', 's-poly'], 'Cabeza');
  doc = E.createZone(doc, ['s-cubic', 's-pupil'], 'Cuerpo');
  doc = E.assignZone(doc, ['s-closed'], 'zone-user-1');
  doc = E.setPass(doc, ['s-line', 's-closed'], 'main');
  doc = E.setPass(doc, ['s-pupil'], 'micro');
  doc = E.group(doc, ['s-line', 's-pupil'], 'Ojos');
  doc = E.group(doc, ['s-pupil', 's-ellipse'], 'Detalles');
  doc = E.moveZone(doc, 'zone-user-2', 'zone-user-1');
  doc = E.setOrderPolicy(doc, 'objects');
  doc.zones[0].name = 'Cuerpo y cola';
  const byObjects = compareProjects(base, saved(base, doc, p => { p.editor.title = 'Entrega'; p.ui.zoom = 2; p.options['show-hand'] = false; }));
  assert.equal(byObjects.verdict, 'PASS', JSON.stringify(byObjects.rules.filter(r => r.status !== 'PASS')));
  assert.equal(byObjects.summary.PASS, byObjects.rules.length);
  assert.notDeepEqual(doc.strokes.map(s => s.id), d0.strokes.map(s => s.id), 'the policy really reordered the fixture');
  const changes = byObjects.observations.find(o => o.id === 'cambios.organizativos').evidence;
  assert.deepEqual([changes.zoneChanged, changes.passChanged, changes.zones.after, changes.groups.after], [5, 3, 2, 2]);
  assert.deepEqual(byObjects.observations.filter(o => o.id.startsWith('contexto.')).map(o => o.id).sort(), ['contexto.editor.title', 'contexto.reproduccion', 'contexto.ui']);

  const byPasses = E.setOrderPolicy(doc, 'passes'), manual = E.move(E.ungroup(byPasses, ['s-pupil']), ['s-ellipse'], 's-line');
  assert.equal(compareProjects(base, saved(base, byPasses)).verdict, 'PASS');
  assert.equal(compareProjects(base, saved(base, manual)).verdict, 'PASS');
  assert.equal(manual.orderPolicy, 'manual');
});

test('loss, duplication and substitution of identifiers', () => {
  const d0 = drawing();
  const lost = clone(d0); lost.strokes.splice(2, 1);
  const a = compareDocs(d0, lost);
  assert.deepEqual(failing(a), ['identidad.conjunto', 'identidad.cardinalidad', 'secuencia.permutacion']);
  assert.deepEqual(ruleOf(a, 'identidad.conjunto').evidence.lost, ['s-cubic']);

  const duplicated = clone(d0); duplicated.strokes.push(clone(duplicated.strokes[0]));
  const b = compareDocs(d0, duplicated);
  assert.deepEqual(failing(b), ['estructura.documentos', 'identidad.ids-unicos', 'identidad.cardinalidad', 'secuencia.permutacion']);
  assert.deepEqual(ruleOf(b, 'identidad.ids-unicos').affected, ['s-line']);

  // Same count, one identifier replaced: a count or a length check would not see it.
  const swapped = clone(d0); swapped.strokes[1].id = 's-other';
  const c = compareDocs(d0, swapped);
  assert.equal(ruleOf(c, 'identidad.cardinalidad').status, 'PASS');
  assert.deepEqual(failing(c), ['identidad.conjunto', 'secuencia.permutacion']);
  assert.deepEqual(ruleOf(c, 'identidad.conjunto').evidence, {lost: ['s-poly'], foreign: ['s-other']});

  // Duplicate that replaces another stroke: still six strokes.
  const shadow = clone(d0); shadow.strokes[5] = clone(shadow.strokes[0]);
  assert.deepEqual(failing(compareDocs(d0, shadow)), ['estructura.documentos', 'identidad.ids-unicos', 'identidad.conjunto', 'secuencia.permutacion']);
});

test('geometry changes: edit, translation, rewriting and unrecorded reversal', () => {
  const d0 = drawing();
  const edited = clone(d0); edited.strokes[2].d = 'M 10 80 C 30 60 50 101 70 80';
  const a = compareDocs(d0, edited);
  assert.deepEqual(failing(a), ['geometria.por-id']);
  assert.deepEqual(ruleOf(a, 'geometria.por-id').evidence.changed, [{id: 's-cubic', code: 'GEOMETRIA_MODIFICADA'}]);

  const moved = clone(d0); moved.strokes[0].d = 'M 15 7 L 65 7'; moved.strokes[5].d = 'M 105 147 A 30 10 20 0 1 155 137';
  const b = compareDocs(d0, moved);
  assert.deepEqual(ruleOf(b, 'geometria.por-id').evidence.changed, [{id: 's-line', code: 'TRASLACION', offset: [5, -3]}, {id: 's-ellipse', code: 'TRASLACION', offset: [5, -3]}]);
  assert.equal(ruleOf(b, 'geometria.por-id').status, 'FAIL');

  // Same curve written differently is still a change of the stored text.
  const rewritten = clone(d0); rewritten.strokes[0].d = 'M 10 10 l 50 0';
  assert.deepEqual(ruleOf(compareDocs(d0, rewritten), 'geometria.por-id').evidence.changed, [{id: 's-line', code: 'ESCRITURA_DISTINTA'}]);

  const flipped = clone(d0); flipped.strokes[1].d = E.reversePath(flipped.strokes[1].d);
  const c = compareDocs(d0, flipped);
  assert.deepEqual(failing(c), []);
  assert.deepEqual(unknownInDocument(c), ['geometria.por-id', 'inversiones.registro']);
  assert.deepEqual(ruleOf(c, 'geometria.por-id').evidence.unregistered, [{id: 's-poly', code: 'INVERSION_NO_REGISTRADA', reversals: 1}]);

  // A reversal next to a real edit: the edit decides.
  flipped.strokes[2].d = edited.strokes[2].d;
  assert.equal(ruleOf(compareDocs(d0, flipped), 'geometria.por-id').status, 'FAIL');
});

test('width, colour and other graphic attributes', () => {
  const d0 = drawing();
  for (const [field, value] of [['width', 2.5], ['color', '#ff00ff'], ['outer', true]]) {
    const changed = clone(d0); changed.strokes[0][field] = value;
    const result = compareDocs(d0, changed);
    assert.deepEqual(failing(result), ['apariencia.atributos'], field);
    assert.deepEqual(ruleOf(result, 'apariencia.atributos').evidence[0].fields, [field]);
  }
  // A field this module does not know is protected too, in both directions.
  const added = clone(d0); added.strokes[3].dash = '4 2';
  assert.deepEqual(failing(compareDocs(d0, added)), ['apariencia.atributos']);
  assert.deepEqual(failing(compareDocs(added, d0)), ['apariencia.atributos']);
  assert.equal(compareDocs(added, added).documentVerdict, 'PASS');
});

test('canvas dimensions', () => {
  const d0 = drawing(), resized = clone(d0); resized.width = 400;
  const result = compareDocs(d0, resized);
  assert.deepEqual(failing(result), ['lienzo.dimensiones']);
  assert.match(ruleOf(result, 'lienzo.dimensiones').detail, /width 200 → 400/);
});

test('incomplete order and invalid references', () => {
  const d0 = E.setOrderPolicy(E.createZone(drawing(), ['s-line'], 'Zona'), 'objects');
  const short = clone(d0); short.manualOrder = short.manualOrder.slice(1);
  assert.deepEqual(failing(compareDocs(d0, short)), ['estructura.documentos', 'secuencia.permutacion']);
  const repeated = clone(d0); repeated.manualOrder[0] = repeated.manualOrder[1];
  assert.deepEqual(ruleOf(compareDocs(d0, repeated), 'secuencia.permutacion').affected.sort(), [d0.manualOrder[0], d0.manualOrder[1]].sort());

  const dangling = clone(d0); dangling.strokes[0].zone = 'zone-missing';
  const a = compareDocs(d0, dangling);
  assert.deepEqual(failing(a), ['estructura.documentos', 'referencias.zonas']);
  assert.deepEqual(ruleOf(a, 'referencias.zonas').affected, [dangling.strokes[0].id]);

  const group = E.group(d0, ['s-line', 's-poly'], 'G');
  const ghost = clone(group); ghost.groups[0].members.push('s-ghost');
  assert.deepEqual(failing(compareDocs(d0, ghost)), ['estructura.documentos', 'referencias.grupos']);
  const twice = clone(group); twice.groups[0].members.push('s-line');
  assert.deepEqual(ruleOf(compareDocs(d0, twice), 'referencias.grupos').evidence.groups, [{group: 'group-1', unknown: [], repeated: ['s-line']}]);

  const pass = clone(d0); pass.strokes[2].pass = 'outline';
  assert.deepEqual(failing(compareDocs(d0, pass)), ['estructura.documentos', 'clasificacion.pasadas-fijaciones']);
  const pin = clone(d0); pin.strokes[2].passPinned = 'yes';
  assert.deepEqual(ruleOf(compareDocs(d0, pin), 'clasificacion.pasadas-fijaciones').affected, ['s-cubic']);
});

test('final order state: a pending order is not a finished organisation', () => {
  const ordered = E.setOrderPolicy(E.createZone(drawing(), ['s-line'], 'Zona'), 'objects'), pending = E.setPass(ordered, ['s-poly'], 'main');
  assert.equal(pending.orderStale, true);
  const result = compareDocs(drawing(), pending);
  assert.deepEqual(failing(result), ['orden.estado-final']);
  assert.equal(compareDocs(drawing(), E.setOrderPolicy(pending, 'objects')).documentVerdict, 'PASS');
});

test('non-organisational document fields are protected', () => {
  const d0 = drawing(); d0.flatColorSnapshot = {current: 'a'};
  const masked = clone(d0); masked.maskEdits.push({mode: 'add', size: 4, points: [[1, 1]]});
  assert.deepEqual(failing(compareDocs(d0, masked)), ['documento.campos-protegidos']);
  const recoloured = clone(d0); recoloured.flatColorSnapshot.current = 'b';
  assert.deepEqual(ruleOf(compareDocs(d0, recoloured), 'documento.campos-protegidos').evidence[0].differences.map(d => d.path), ['/current']);
  const dropped = clone(d0); delete dropped.flatColorSnapshot;
  assert.deepEqual(failing(compareDocs(d0, dropped)), ['documento.campos-protegidos']);
});

test('protected project context: source, extraction options, layers, colour and sourceStrokes', () => {
  const d0 = drawing(), base = projectOf(d0);
  const cases = [
    ['fuente', p => { p.source.data = 'AAAA'; }], ['opciones', p => { p.options.simplify = '5'; }], ['resultado', p => { p.result.files['color.png'].data = 'AAAA'; }],
    ['resultado', p => { p.result.zip = 'AAAA'; }], ['colorEditor', p => { p.colorEditor = {svg: '<svg/>', inset: 2, colors: {}}; }], ['flatColor', p => { p.flatColor = {version: 1}; }],
    ['editor.sourceStrokes', p => { p.editor.sourceStrokes = base64('<svg></svg>'); }], ['editor.maskApplied', p => { p.editor.maskApplied = [{mode: 'add', size: 4, points: [[1, 1]]}]; }],
    ['editor.appliedOptions', p => { p.editor.appliedOptions = '{}'; }], ['otros', p => { p.extension = {a: 1}; }],
  ];
  for (const [section, change] of cases) {
    const result = compareProjects(base, saved(base, d0, change));
    assert.deepEqual(failing(result), section === 'editor.sourceStrokes' ? ['contexto.evidencia', 'contexto.protegido'] : ['contexto.protegido'], section);
    assert.deepEqual(ruleOf(result, 'contexto.protegido').evidence.map(e => e.section), [section]);
    assert.equal(result.documentVerdict, 'PASS', 'the document itself is intact');
  }
});

test('the embedded stroke SVG must correspond to the final document', () => {
  const d0 = drawing(), base = projectOf(d0), reordered = E.move(d0, ['s-ellipse'], 's-line');
  const stale = clone(base); stale.editor.document = reordered;
  const a = compareProjects(base, stale);
  assert.deepEqual(failing(a), ['contexto.trazos-derivados']);
  const wrongCount = saved(base, reordered, p => { p.result.paths = 5; });
  assert.deepEqual(failing(compareProjects(base, wrongCount)), ['contexto.trazos-derivados']);
  const unreadable = saved(base, reordered, p => { p.result.files['trazos.svg'].data = base64('<svg><g/></svg>'); });
  assert.deepEqual(unknown(compareProjects(base, unreadable)), ['contexto.evidencia', 'contexto.trazos-derivados']);
});

test('without the saved project, context is INDETERMINADO and there is no integral PASS', () => {
  const d0 = drawing(), reordered = E.move(d0, ['s-ellipse'], 's-line');
  const result = integrity.compare(project.read(projectOf(d0)), snapshot(reordered));
  assert.deepEqual(unknown(result), ['contexto.evidencia', 'contexto.protegido', 'contexto.trazos-derivados']);
  assert.equal(result.verdict, 'INDETERMINADO');
  assert.equal(result.documentVerdict, 'PASS');
  assert.equal(ruleOf(result, 'contexto.protegido').cause, 'CONTEXTO_NO_DISPONIBLE');
});

test('stale snapshots and insufficient data never pass', () => {
  const d0 = drawing(), good = snapshot(d0);
  const raw = capture.fromStudio({serialize: (() => { let n = 0; return () => ({version: 1, document: n++ % 2 ? E.move(d0, ['s-line'], null) : clone(d0), sourceStrokes: null, maskApplied: [], appliedOptions: '', versions: [], title: 't', mode: 'traces'}); })(), geometry: () => []}, {retries: 0});
  const stale = integrity.compare(good, project.read(raw));
  assert.equal(ruleOf(stale, 'snapshot.vigencia').status, 'INDETERMINADO');
  assert.equal(ruleOf(stale, 'snapshot.vigencia').cause, 'SNAPSHOT_OBSOLETO');
  assert.notEqual(stale.documentVerdict, 'PASS');

  // The snapshot is not the one that was recorded when the work started.
  const other = integrity.compare(good, good, {expected: {d0: 'f'.repeat(64)}});
  assert.equal(ruleOf(other, 'snapshot.vigencia').cause, 'SNAPSHOT_OBSOLETO');
  assert.equal(integrity.compare(good, good, {expected: {d0: good.fingerprint.value, df: good.fingerprint.value}}).documentVerdict, 'PASS');

  const broken = clone(d0); delete broken.strokes[0].id;
  const insufficient = integrity.compare(good, snapshot(broken));
  assert.equal(insufficient.verdict, 'INDETERMINADO');
  // Only the tool-identity rule can pass when the documents cannot be read.
  assert.deepEqual(insufficient.rules.filter(r => r.status === 'PASS').map(r => r.id), ['herramienta.editor-document']);
  assert.ok(insufficient.rules.slice(1).every(r => r.cause === 'DATOS_INSUFICIENTES'));
  assert.equal(integrity.compare(snapshot({nothing: true}), good).verdict, 'INDETERMINADO');
  const legacy = clone(d0); legacy.version = 1;
  assert.equal(integrity.compare(good, snapshot(legacy)).verdict, 'INDETERMINADO');
});

test('an invalid D0 is not a reference; an invalid Df fails', () => {
  const d0 = drawing(), bad = clone(d0); bad.strokes[0].width = -1;
  assert.equal(ruleOf(compareDocs(bad, d0), 'estructura.documentos').status, 'INDETERMINADO');
  assert.equal(ruleOf(compareDocs(d0, bad), 'estructura.documentos').status, 'FAIL');
});

test('an EditorDocument that is not the pinned one cannot give an integral PASS', () => {
  const unpinned = require('../src/index.js').create(E, {origin: 'indicado', matches: false});
  const result = unpinned.integrity.compare(snapshot(drawing()), snapshot(drawing()));
  assert.equal(ruleOf(result, 'herramienta.editor-document').status, 'INDETERMINADO');
  assert.equal(result.documentVerdict, 'INDETERMINADO');
  assert.equal(require('../src/index.js').create(E).integrity.compare(snapshot(drawing()), snapshot(drawing())).documentVerdict, 'INDETERMINADO');
});

test('empty zones and groups are reported as observations, not as failures', () => {
  let doc = E.createZone(drawing(), ['s-line'], 'A'); doc = E.createZone(doc, ['s-line'], 'B');
  doc = E.removeStrokes(E.group(doc, ['s-poly'], 'G'), ['s-poly']);
  const base = E.removeStrokes(drawing(), ['s-poly']);
  const result = compareDocs(base, doc);
  assert.equal(result.documentVerdict, 'PASS');
  assert.deepEqual(result.observations.find(o => o.id === 'entidades.vacias').evidence, {zones: ['zone-user-1'], groups: ['group-1']});
});

test('comparison is by content: equal hashes are never the argument', () => {
  // Two different strokes swap their geometry: same multiset of paths, same counts.
  const d0 = drawing(), crossed = clone(d0);
  [crossed.strokes[0].d, crossed.strokes[1].d] = [crossed.strokes[1].d, crossed.strokes[0].d];
  const result = compareDocs(d0, crossed);
  assert.deepEqual(ruleOf(result, 'geometria.por-id').affected, ['s-line', 's-poly']);
  assert.equal(stroke('x', 'M 0 0 L 1 1').width, 2);
});
