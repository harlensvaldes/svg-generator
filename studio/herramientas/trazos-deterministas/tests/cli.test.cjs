'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {spawnSync} = require('node:child_process');
const {kit, E, drawing, projectOf, clone, temp, base64, svgOf, node} = require('./helpers.cjs');

const CLI = path.join(node.ROOT, 'bin', 'trazos.js');
const run = (...args) => { const r = spawnSync(process.execPath, [CLI, ...args], {encoding: 'utf8'}); return {code: r.status, out: r.stdout, err: r.stderr, json: () => JSON.parse(r.stdout)}; };
function files() {
  const dir = temp(), d0 = drawing(), base = projectOf(d0);
  const write = (name, value) => { const file = path.join(dir, name); fs.writeFileSync(file, JSON.stringify(value)); return file; };
  const organised = E.setOrderPolicy(E.setPass(E.createZone(d0, ['s-line', 's-poly'], 'Cabeza'), ['s-line'], 'main'), 'objects');
  const good = clone(base); good.editor.document = organised; good.result.files['trazos.svg'].data = base64(svgOf(organised));
  const bad = clone(good); bad.editor.document.strokes[0].width = 9;
  return {dir, d0: write('d0.trazo', base), df: write('df.trazo', good), bad: write('bad.trazo', bad), doc: write('doc.json', organised), write};
}

test('fingerprint and inspect report the same document identity', () => {
  const f = files(), fp = run('fingerprint', f.df).json(), out = path.join(f.dir, 'inv.json'), csv = path.join(f.dir, 'inv.csv');
  const summary = run('inspect', f.df, '--out', out, '--csv', csv);
  assert.equal(summary.code, 0, summary.err);
  const inventory = JSON.parse(fs.readFileSync(out, 'utf8'));
  assert.equal(inventory.snapshot.fingerprint.value, fp.fingerprint.value);
  assert.equal(inventory.strokes.length, 6);
  assert.equal(summary.json().counts.strokes, 6);
  assert.equal(typeof summary.json().strokes, 'string', 'the console summary does not dump every stroke');
  assert.equal(fs.readFileSync(csv, 'utf8').trim().split('\n').length, 7);
  assert.equal(fp.source.file.sha256, kit.canonical.sha256(fs.readFileSync(f.df)));
});

test('validate exit codes follow the verdict', () => {
  const f = files(), out = path.join(f.dir, 'result.json');
  const pass = run('validate', '--d0', f.d0, '--df', f.df, '--out', out);
  assert.equal(pass.code, 0, pass.out + pass.err);
  assert.equal(pass.json().verdict, 'PASS');
  assert.equal(JSON.parse(fs.readFileSync(out, 'utf8')).rules.length, 19);
  const fail = run('validate', '--d0', f.d0, '--df', f.bad);
  assert.equal(fail.code, 1);
  assert.deepEqual(fail.json().rules.filter(r => r.status === 'FAIL').map(r => r.id), ['apariencia.atributos', 'contexto.trazos-derivados']);
  const unknown = run('validate', '--d0', f.d0, '--df', f.doc);
  assert.equal(unknown.code, 2);
  assert.deepEqual([unknown.json().verdict, unknown.json().documentVerdict], ['INDETERMINADO', 'PASS']);
  assert.equal(run('validate', '--d0', f.d0, '--df', f.df, '--expect-d0', '0'.repeat(64)).code, 2);
});

test('validate reads a reversal log', () => {
  const f = files(), d0 = drawing(), df = clone(d0); df.strokes[1].d = E.reversePath(df.strokes[1].d);
  const a = f.write('a.json', d0), b = f.write('b.json', df), log = kit.inversions.create(kit.project.read(d0).fingerprint);
  kit.inversions.record(log, 'invertir', ['s-poly'], d0, df);
  const withLog = run('validate', '--d0', a, '--df', b, '--inversions', f.write('log.json', log)).json();
  assert.equal(withLog.documentVerdict, 'PASS');
  assert.equal(run('validate', '--d0', a, '--df', b).json().documentVerdict, 'INDETERMINADO');
});

test('render writes views, pages and filtered sets', () => {
  const f = files(), out = path.join(f.dir, 'view.svg');
  const one = run('render', f.df, '--out', out, '--zone', 'Cabeza', '--frame', 'focus', '--labels', 'focus', '--color-by', 'zone', '--background');
  assert.equal(one.code, 0, one.err);
  const svg = fs.readFileSync(out, 'utf8');
  assert.match(svg, /resaltados: 2 \(zona Cabeza\)/);
  assert.match(svg, /<image [^>]*href="data:image\/png;base64,/);
  assert.deepEqual(one.json().views[0].strokes, {total: 6, drawn: 6, focus: 2});
  const paged = run('render', f.df, '--out', path.join(f.dir, 'map.svg'), '--labels', 'all', '--per-page', '4', '--page', 'all');
  assert.deepEqual(paged.json().views.map(v => [path.basename(v.file), v.labels.labelled]), [['map-p1.svg', 4], ['map-p2.svg', 2]]);
  assert.equal(run('render', f.doc, '--out', path.join(f.dir, 'x.svg'), '--background').code, 64, 'no source image outside a saved project');
  assert.equal(run('render', f.df, '--out', path.join(f.dir, 'y.svg'), '--zone', 'Cola').code, 64);
});

test('inputs are never overwritten and existing outputs need --force', () => {
  const f = files(), before = fs.readFileSync(f.df);
  const self = run('inspect', f.df, '--out', f.df, '--force');
  assert.equal(self.code, 64);
  assert.match(self.err, /es una entrada/);
  assert.equal(run('validate', '--d0', f.d0, '--df', f.df, '--out', f.d0, '--force').code, 64);
  assert.ok(fs.readFileSync(f.df).equals(before));
  const out = path.join(f.dir, 'inv.json');
  assert.equal(run('inspect', f.df, '--out', out).code, 0);
  const again = run('inspect', f.df, '--out', out);
  assert.equal(again.code, 64);
  assert.match(again.err, /ya existe/);
  assert.equal(run('inspect', f.df, '--out', out, '--force').code, 0);
});

test('usage and data errors are distinguished', () => {
  const f = files();
  assert.equal(run('help').code, 0);
  assert.match(run('help').out, /trazos validate --d0/);
  assert.equal(run('explode').code, 64);
  assert.equal(run('inspect', path.join(f.dir, 'missing.trazo')).code, 64);
  assert.equal(run('render', f.df).code, 64);
  const broken = path.join(f.dir, 'broken.trazo'); fs.writeFileSync(broken, '{not json');
  assert.equal(run('inspect', broken).code, 65);
  assert.equal(run('inspect', f.write('other.json', {hello: 1})).code, 65);
  assert.equal(run('fingerprint', f.write('other2.json', {hello: 1})).code, 65);
});

test('capture-script prints an expression that only reads from StudioEditor', () => {
  const script = run('capture-script').out;
  assert.match(script, /studio\.serialize\(\)/);
  assert.match(script, /studio\.geometry\(\)/);
  for (const forbidden of ['.select(', '.restore(', '.setMode(', '.analyzeGroups(', 'document.', 'fetch(', 'localStorage', 'appendChild', 'innerHTML'])
    assert.ok(!script.includes(forbidden), `the capture script must not use ${forbidden}`);
  const dir = temp(), raw = path.join(dir, 'raw.json'), doc = drawing(), saved = path.join(dir, 'captura.js');
  assert.equal(run('capture-script', '--out', saved).code, 0);
  assert.equal(fs.readFileSync(saved, 'utf8'), `${kit.capture.script({points: false})}\n`);
  fs.writeFileSync(raw, JSON.stringify(kit.capture.fromStudio({serialize: () => ({version: 1, document: doc, sourceStrokes: null, maskApplied: [], appliedOptions: '', versions: [], title: 't', mode: 'traces'}), geometry: () => doc.strokes.map(s => ({id: s.id, points: [], length: 1, start: [0, 0], end: [0, 0], closed: false}))})));
  const imported = run('import-capture', raw);
  assert.equal(imported.code, 0, imported.err);
  assert.deepEqual([imported.json().source.type, imported.json().rendererGeometry, imported.json().strokes], ['activo', true, 6]);
});
