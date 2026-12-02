'use strict';
/* Cases found by an independent review of the first version: inputs that
   must not obtain a PASS, crash the tools, hang them or reach the viewer as
   markup. */
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {spawnSync} = require('node:child_process');
const {kit, E, node, drawing, projectOf, snapshot, clone, temp, base64, svgOf, ruleOf} = require('./helpers.cjs');
const {project, integrity, inspector, render, inversions} = kit;

const CLI = path.join(node.ROOT, 'bin', 'trazos.js');
const run = (...args) => spawnSync(process.execPath, [CLI, ...args], {encoding: 'utf8', timeout: 20000});
const notPassing = result => result.rules.filter(r => r.status !== 'PASS').map(r => `${r.id}:${r.status}`);

test('a document that EditorDocument rejects is never drawn, so its values cannot become markup', () => {
  const hostile = clone(drawing()); hostile.width = '200"><image href="x" onerror="alert(1)"/><rect width="200';
  const shot = snapshot(hostile), inventory = inspector.inspect(shot);
  assert.equal(shot.status.complete, true, 'the reader accepts it as readable');
  assert.equal(inventory.validation.ok, false);
  assert.throws(() => render.view(inventory), /no es válido/);
  const dir = temp(), file = path.join(dir, 'hostile.json'), out = path.join(dir, 'view.svg');
  fs.writeFileSync(file, JSON.stringify(hostile));
  assert.equal(run('render', file, '--out', out).status, 65);
  assert.equal(fs.existsSync(out), false);
  // Names are free text in a valid document: they are escaped.
  const named = E.createZone(drawing(), ['s-line'], '"><script>alert(1)</script>');
  const svg = render.view(inspector.inspect(snapshot(named)), {colorBy: 'zone', interactive: true}).svg;
  assert.ok(!svg.includes('<script>') && svg.includes('&lt;script&gt;'));
});

test('no output path can reach a file the command reads', () => {
  const dir = temp(), input = path.join(dir, 'in.trazo'), link = path.join(dir, 'link.trazo'), editor = path.join(dir, 'editor-document.js');
  fs.writeFileSync(input, JSON.stringify(projectOf(drawing())));
  fs.linkSync(input, link);
  const before = fs.readFileSync(input);
  const viaLink = run('inspect', input, '--out', link, '--force');
  assert.equal(viaLink.status, 64, viaLink.stderr);
  assert.ok(fs.readFileSync(input).equals(before), 'a hard link to the input is the input');
  // The EditorDocument given with --editor-document is an input too.
  fs.copyFileSync(node.editorDocument().file, editor);
  const source = fs.readFileSync(editor);
  assert.equal(run('capture-script', '--editor-document', editor, '--out', editor, '--force').status, 64);
  assert.ok(fs.readFileSync(editor).equals(source));
  assert.equal(run('inspect', input, '--editor-document', editor, '--out', path.join(dir, 'ok.json')).status, 0);
});

test('a snapshot is a frozen copy: changing the source afterwards does not change the evidence', () => {
  const value = projectOf(drawing()), d0 = project.read(value);
  assert.ok(Object.isFrozen(d0.document) && Object.isFrozen(d0.document.strokes[0]) && Object.isFrozen(d0.context.sections[1].value));
  value.editor.document.strokes[0].color = '#ff0000';
  value.result.files['trazos.svg'].data = base64(svgOf(value.editor.document));
  assert.equal(d0.document.strokes[0].color, '#000000');
  const result = integrity.compare(d0, project.read(value), {expected: {d0: d0.fingerprint.value}});
  assert.deepEqual(notPassing(result), ['apariencia.atributos:FAIL']);
  // A snapshot object whose content no longer matches its fingerprint is not trusted.
  const forged = {...d0, document: clone(value.editor.document)};
  const distrusted = integrity.compare(forged, project.read(value));
  assert.equal(ruleOf(distrusted, 'snapshot.vigencia').status, 'INDETERMINADO');
  assert.match(ruleOf(distrusted, 'snapshot.vigencia').detail, /ya no corresponde a su huella/);
  assert.equal(distrusted.summary.PASS, 1, 'only the tool identity');
});

test('a project that lacks the evidence it should carry does not get an integral PASS', () => {
  const bare = projectOf(drawing());
  delete bare.source; delete bare.options; delete bare.editor.sourceStrokes; delete bare.editor.maskApplied; delete bare.editor.appliedOptions;
  const result = integrity.compare(project.read(bare), project.read(bare));
  assert.equal(result.verdict, 'INDETERMINADO');
  assert.equal(result.documentVerdict, 'PASS');
  assert.deepEqual(notPassing(result), ['contexto.evidencia:INDETERMINADO', 'contexto.protegido:INDETERMINADO']);
  assert.deepEqual(ruleOf(result, 'contexto.protegido').evidence, ['fuente', 'opciones', 'editor.sourceStrokes', 'editor.maskApplied', 'editor.appliedOptions']);
  // A null where data is expected is absent too.
  const nulled = projectOf(drawing()); nulled.editor.sourceStrokes = null;
  assert.equal(ruleOf(integrity.compare(project.read(nulled), project.read(nulled)), 'contexto.protegido').status, 'INDETERMINADO');
  // A proven difference still wins over a missing section.
  const changed = clone(bare); changed.result.zip = 'AAAA';
  assert.equal(ruleOf(integrity.compare(project.read(bare), project.read(changed)), 'contexto.protegido').status, 'FAIL');
});

test('the embedded stroke SVG must be exactly what Studio writes for the document', () => {
  const doc = drawing(), base = projectOf(doc), text = svgOf(doc);
  const withSvg = svg => { const next = clone(base); next.result.files['trazos.svg'].data = base64(svg); return project.read(next); };
  const verdict = svg => ruleOf(integrity.compare(project.read(base), withSvg(svg)), 'contexto.trazos-derivados');
  assert.equal(verdict(text).status, 'PASS');
  for (const [name, altered] of [
    ['a transform moves a stroke', text.replace('<path id="s-line"', '<path transform="translate(100 0)" id="s-line"')],
    ['a fill repaints it', text.replace('fill="none"', 'fill="red"')],
    ['another view box rescales everything', text.replace('viewBox="0 0 200 160"', 'viewBox="0 0 400 320"')],
    ['another canvas size', text.replace('width="200px"', 'width="100px"')],
    ['an attribute on the root', text.replace('<svg ', '<svg opacity="0.1" ')],
    ['another line cap', text.replace('stroke-linecap="round"', 'stroke-linecap="butt"')],
    ['an opacity on a stroke', text.replace('<path id="s-poly"', '<path opacity="0" id="s-poly"')],
    ['a stroke without colour is not drawn', text.replace(' stroke="#000000"', '')],
    ['an empty colour', text.replace(' stroke="#000000"', ' stroke=""')],
    ['a stroke without identifier', text.replace(' id="s-line"', '')],
    ['a root that is not SVG', text.replace('http://www.w3.org/2000/svg', 'http://www.w3.org/1999/xhtml')],
    ['a root without namespace', text.replace(' xmlns="http://www.w3.org/2000/svg"', '')],
  ]) { assert.notEqual(altered, text, name); assert.equal(verdict(altered).status, 'FAIL', name); }
  assert.deepEqual(verdict(text.replace('<path id="s-line"', '<path transform="translate(100 0)" id="s-line"')).evidence, [{index: 0, svg: 's-line', document: 's-line', unexpected: ['transform']}]);
});

test('a project whose path text is not normalised is still coherent with itself', () => {
  const doc = drawing(); doc.strokes[0].d = 'm 10 10 l 50 0';
  const shot = project.read(projectOf(doc));
  assert.equal(integrity.compare(shot, shot).verdict, 'PASS');
});

test('arc radii far too small for their chord are scaled, not turned into NaN', () => {
  const tiny = kit.geometry.describe('M 0 0 A 1e-200 1e-200 0 0 1 10 0');
  assert.ok(Math.abs(tiny.length - 5 * Math.PI) < 1e-9);
  tiny.bounds.forEach((v, i) => assert.ok(Math.abs(v - [0, -5, 10, 0][i]) < 1e-9, 'a half circle of radius 5 through the positive-angle side'));
  const elliptical = kit.geometry.describe('M 0 0 A 1e-200 2e-200 0 0 1 10 0'), reference = kit.geometry.describe('M 0 0 A 5 10 0 0 1 10 0');
  assert.ok(Math.abs(elliptical.length - reference.length) < 1e-6);
  // A complete tiny arc keeps its centre: a sixth of a circle, not a half.
  const sixth = kit.geometry.describe('M 0 0 A 1e-200 1e-200 0 0 1 1e-200 0');
  assert.ok(Math.abs(sixth.length / 1e-200 - Math.PI / 3) < 1e-9);
  const huge = kit.geometry.describe('M 0 0 A 1000000 1000000 0 0 1 10 0');
  assert.ok(Math.abs(huge.length - 10) < 1e-6, 'the largest radius EditorDocument accepts gives an almost flat arc');
  // Values that cannot be computed fail at once instead of recursing.
  const started = Date.now();
  assert.throws(() => kit.geometry.describe('M 0 0 A 1e-320 2e-320 0 0 1 10 0'), /no finitos/);
  assert.ok(Date.now() - started < 2000);
  const doc = drawing(); doc.strokes[5].d = 'M 0 0 A 1e-320 2e-320 0 0 1 10 0';
  const inventory = inspector.inspect(snapshot(doc));
  assert.deepEqual(inventory.issues.map(i => [i.code, i.ids]), [['GEOMETRIA_NO_VALIDA', ['s-ellipse']]]);
  assert.equal(inventory.strokes[5].geometry, null);
  assert.doesNotThrow(() => render.view(inventory, {labels: 'all', markers: 'all'}));
});

test('malformed lists are reported as findings, not as exceptions', () => {
  const cases = {
    'zones: [null]': d => { d.zones = [null]; }, 'groups: [null]': d => { d.groups = [null]; },
    'group with members: {}': d => { d.groups = [{id: 'group-1', name: 'G', members: {}}]; },
    'manualOrder as text': d => { d.manualOrder = 'abcdef'; }, 'zones as text': d => { d.zones = 'no'; },
    'zone without id': d => { d.zones = [{name: 'x', manual: true}]; }, 'stroke zone as object': d => { d.strokes[0].zone = {}; },
  };
  for (const [name, change] of Object.entries(cases)) {
    const broken = clone(drawing()); change(broken);
    const shot = snapshot(broken);
    assert.equal(shot.status.complete, true, name);
    let inventory, result;
    assert.doesNotThrow(() => { inventory = inspector.inspect(shot); result = integrity.compare(snapshot(drawing()), shot); }, name);
    assert.equal(inventory.validation.ok, false, name);
    assert.equal(ruleOf(result, 'estructura.documentos').status, 'FAIL', name);
    assert.equal(result.documentVerdict, 'FAIL', name);
    assert.doesNotThrow(() => inspector.csv(inventory), name);
  }
  const groups = clone(drawing()); groups.groups = [null, {id: 'group-1', name: 'G', members: {}}];
  assert.equal(ruleOf(integrity.compare(snapshot(drawing()), snapshot(groups)), 'referencias.grupos').status, 'FAIL');
  for (const [name, value] of [['a group without id', [{name: 'G', members: ['s-line']}]], ['a numeric group id', [{id: 3, name: 'G', members: ['s-line']}]], ['groups: null', null]]) {
    const broken = clone(drawing()); broken.groups = value;
    assert.equal(ruleOf(integrity.compare(snapshot(drawing()), snapshot(broken)), 'referencias.grupos').status, 'FAIL', name);
  }
  const zones = clone(drawing()); zones.zones = [null];
  assert.match(ruleOf(integrity.compare(snapshot(drawing()), snapshot(zones)), 'referencias.zonas').detail, /1 entradas de zona mal formadas/);
});

test('sizes that are not finite are refused or clamped; nothing loops', () => {
  const dir = temp(), file = path.join(dir, 'doc.json');
  fs.writeFileSync(file, JSON.stringify(drawing()));
  for (const width of ['Infinity', 'NaN', '50', '1e9']) assert.equal(run('render', file, '--out', path.join(dir, `w-${width}.svg`), '--width', width, '--ids', 's-line', '--route').status, 64, width);
  assert.equal(run('render', file, '--out', path.join(dir, 'p.svg'), '--per-page', 'Infinity').status, 64);
  const inventory = inspector.inspect(snapshot(drawing())), started = Date.now();
  const clamped = render.view(inventory, {width: Infinity, perPage: NaN, page: Infinity, focus: ['s-line'], route: true, labels: 'all'});
  assert.deepEqual([clamped.meta.width, clamped.meta.labels.perPage, clamped.meta.labels.page], [1200, 40, 1]);
  assert.equal(render.view(inventory, {width: 1e9}).meta.width, 20000);
  assert.ok(Date.now() - started < 2000);
});

test('an exact unrecorded reversal is INDETERMINADO even when it also looks like a rewriting', () => {
  const d0 = drawing(); d0.strokes[0].d = 'm 10 10 l 0 0';
  const df = clone(d0); df.strokes[0].d = E.reversePath(d0.strokes[0].d);
  assert.equal(df.strokes[0].d, 'M 10 10 L 10 10');
  const geometry = ruleOf(integrity.compare(snapshot(d0), snapshot(df)), 'geometria.por-id');
  assert.deepEqual([geometry.status, geometry.evidence.unregistered], ['INDETERMINADO', [{id: 's-line', code: 'INVERSION_NO_REGISTRADA', reversals: 1}]]);
  // A rewriting that is not a reversal stays a FAIL.
  const rewritten = clone(drawing()); rewritten.strokes[1].d = 'M 20 30 l 20 20 l 20 -20';
  assert.deepEqual(ruleOf(integrity.compare(snapshot(drawing()), snapshot(rewritten)), 'geometria.por-id').evidence.changed, [{id: 's-poly', code: 'ESCRITURA_DISTINTA'}]);
});

test('record refuses an undo or a redo that the recorded history does not allow', () => {
  const d0 = drawing(), reversed = clone(d0); reversed.strokes[1].d = E.reversePath(d0.strokes[1].d);
  const log = inversions.create(snapshot(d0).fingerprint);
  assert.throws(() => inversions.record(log, 'deshacer', ['s-poly'], d0, d0), /no corresponde/, 'nothing to undo yet');
  inversions.record(log, 'invertir', ['s-poly'], d0, reversed);
  assert.throws(() => inversions.record(log, 'deshacer', ['s-poly'], reversed, reversed), /no corresponde/, 'no undo was observed');
  assert.throws(() => inversions.record(log, 'deshacer', ['s-line'], reversed, reversed), /no corresponde/, 'another stroke');
  assert.throws(() => inversions.record(log, 'rehacer', ['s-poly'], reversed, reversed), /no corresponde/, 'nothing to redo');
  assert.equal(log.events.length, 1);
  inversions.record(log, 'deshacer', ['s-poly'], reversed, d0);
  inversions.record(log, 'rehacer', ['s-poly'], d0, reversed);
  assert.equal(integrity.compare(snapshot(d0), snapshot(reversed), {inversions: log}).documentVerdict, 'PASS');
  const unhashed = {...inversions.create('x'), events: [{seq: 1, action: 'invertir', ids: ['s-poly']}]};
  assert.throws(() => inversions.record(unhashed, 'deshacer', ['s-poly'], reversed, d0), /sin huellas/);
});

test('rules are not accredited on evidence that cannot be trusted', () => {
  const d0 = drawing(), good = snapshot(d0);
  const restless = kit.capture.fromStudio({serialize: (() => { let n = 0; return () => ({version: 1, document: n++ % 2 ? E.move(d0, ['s-line'], null) : clone(d0), sourceStrokes: null, maskApplied: [], appliedOptions: '', versions: [], title: 't', mode: 'traces'}); })(), geometry: () => []}, {retries: 0});
  const stale = integrity.compare(good, project.read(restless));
  assert.deepEqual(stale.rules.filter(r => r.status === 'PASS').map(r => r.id), ['herramienta.editor-document']);
  assert.equal(ruleOf(stale, 'geometria.por-id').cause, 'SNAPSHOT_OBSOLETO');
  assert.match(ruleOf(stale, 'geometria.por-id').detail, /^No acreditado, porque el snapshot no es vigente\. Con el contenido leído: /);
  // A proven violation in what was read is still a FAIL.
  const moved = clone(restless); moved.documentBefore.strokes[0].width = 9;
  assert.equal(ruleOf(integrity.compare(good, project.read(moved)), 'apariencia.atributos').status, 'FAIL');
  // Repeated identifiers: comparing by identifier is not well defined.
  const twins = clone(d0); twins.strokes[1].id = 's-line';
  const ambiguous = integrity.compare(snapshot(twins), snapshot(twins));
  for (const id of ['geometria.por-id', 'inversiones.registro', 'apariencia.atributos']) assert.deepEqual([ruleOf(ambiguous, id).status, ruleOf(ambiguous, id).cause], ['INDETERMINADO', 'IDS_AMBIGUOS'], id);
});

test('zones and groups are matched by their exact name', () => {
  let doc = E.createZone(drawing(), ['s-line'], 'A'); doc = E.createZone(doc, ['s-poly'], 'a');
  const inventory = inspector.inspect(snapshot(doc));
  assert.deepEqual(inspector.select(inventory, {zones: ['A']}), ['s-line']);
  assert.deepEqual(inspector.select(inventory, {zones: ['a']}), ['s-poly']);
  const single = inspector.inspect(snapshot(E.createZone(drawing(), ['s-line'], 'cabeza')));
  assert.throws(() => inspector.select(single, {zones: ['Cabeza']}), /No existe ninguna zona «Cabeza»/);
});

test('an option that needs a value does not swallow the next flag', () => {
  const dir = temp(), file = path.join(dir, 'doc.json');
  fs.writeFileSync(file, JSON.stringify(drawing()));
  const result = spawnSync(process.execPath, [CLI, 'inspect', file, '--out', '--force'], {encoding: 'utf8', cwd: dir});
  assert.equal(result.status, 64);
  assert.match(result.stderr, /Falta el valor de --out/);
  assert.deepEqual(fs.readdirSync(dir), ['doc.json']);
  assert.equal(run('render', file, '--out', path.join(dir, 'b.svg'), '--background').status, 64, 'an optional value may be omitted; here the input has no image');
});
