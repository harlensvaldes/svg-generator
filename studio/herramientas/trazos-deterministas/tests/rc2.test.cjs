'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {kit, E, drawing, projectOf, snapshot, clone, base64, svgOf, ruleOf} = require('./helpers.cjs');
const compare = (a, b = a) => kit.integrity.compare(snapshot(a), snapshot(b));

for (const [name, change, status] of [
  ['A unknown project version', p => {p.version = 999;}, 'INDETERMINADO'],
  ['B source without evidence', p => {p.source = {};}, 'INDETERMINADO'],
  ['C empty original strokes', p => {p.editor.sourceStrokes = '';}, 'INDETERMINADO'],
  ['D malformed base64 original strokes', p => {p.editor.sourceStrokes = 'not base64';}, 'FAIL'],
  ['E wrong derived SVG media type', p => {p.result.files['trazos.svg'].type = 'text/plain';}, 'FAIL'],
]) test(`architect ${name}: self-comparison cannot certify invalid evidence`, () => {
  const good = projectOf(drawing()), bad = clone(good); change(bad);
  assert.equal(compare(bad).verdict, status);
  assert.equal(compare(bad).documentVerdict, 'PASS');
  assert.equal(compare(good, bad).verdict, 'FAIL');
});

test('evidence validity is independent of equality and assessed on both inputs', () => {
  const good = projectOf(drawing());
  for (const change of [
    p => {p.editor.version = 999;}, p => {p.source.data = '';},
    p => {p.options = [];}, p => {p.editor.maskApplied = {};},
    p => {p.editor.sourceStrokes = base64('not SVG');},
    p => {p.editor.sourceStrokes = base64('<svg xmlns="urn:wrong"></svg>');},
    p => {p.editor.sourceStrokes = base64(svgOf(drawing()).replace('viewBox="0 0 200 160"', 'viewBox="0 0 400 320"'));},
    p => {p.editor.appliedOptions = {};},
    p => {p.result.width = 999;},
  ]) {
    const bad = clone(good); change(bad);
    assert.notEqual(compare(bad).verdict, 'PASS');
    assert.notEqual(ruleOf(compare(bad, good), 'contexto.evidencia').status, 'PASS');
  }
});

test('actual Studio mime and the existing type envelope are checked without conflating them', () => {
  const good = projectOf(drawing());
  const real = clone(good); real.result.files['trazos.svg'].mime = 'image/svg+xml'; delete real.result.files['trazos.svg'].type;
  assert.equal(compare(real).verdict, 'PASS');
  const empty = clone(real); delete empty.result.files['trazos.svg'].mime;
  assert.equal(compare(empty).verdict, 'INDETERMINADO');
  const bad = clone(real); bad.result.files['trazos.svg'].mime = 'text/plain';
  assert.equal(ruleOf(compare(bad), 'contexto.trazos-derivados').status, 'FAIL');
  const conflicting = clone(real); conflicting.result.files['trazos.svg'].type = 'text/plain';
  assert.equal(compare(conflicting).verdict, 'FAIL');
});

test('unknown metadata of a derived file stays protected while its data can change', () => {
  const p = projectOf(drawing()); p.result.files['trazos.svg'].custom = {keep: true};
  const changed = clone(p); changed.result.files['trazos.svg'].custom.keep = false;
  assert.equal(ruleOf(compare(p, changed), 'contexto.protegido').status, 'FAIL');
  assert.equal(compare(p).verdict, 'PASS');
});

test('legitimate empty applied options, empty drawings and extraction SVG without editor-only attributes remain valid evidence', () => {
  const p = projectOf(E.create(200, 160)); p.editor.appliedOptions = '';
  assert.equal(compare(p).verdict, 'PASS');
  const original = projectOf(drawing());
  original.editor.sourceStrokes = base64(svgOf(drawing()).replace(/ id="[^"]*"/g, '').replace(/ stroke-linecap="round"/g, ''));
  assert.equal(compare(original).verdict, 'PASS');
});

test('review 16: every serialized mandatory SVG attribute and root namespace is independently required', () => {
  const p = projectOf(drawing()), text = svgOf(drawing());
  for (const attr of ['id', 'd', 'fill', 'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin']) {
    const q = clone(p); q.result.files['trazos.svg'].data = base64(text.replace(new RegExp(` ${attr}="[^"]*"`), ''));
    assert.notEqual(compare(q).verdict, 'PASS', attr);
  }
  for (const attr of ['xmlns', 'version', 'width', 'height', 'viewBox']) {
    const q = clone(p); q.result.files['trazos.svg'].data = base64(text.replace(new RegExp(` ${attr}="[^"]*"`), ''));
    assert.notEqual(compare(q).verdict, 'PASS', attr);
  }
});

test('review 17: malformed group identifiers and metadata are failures of the group rule', () => {
  for (const group of [null, {}, {id: 3}, {id: ''}, {id: 'bad space'}, {id: 'ok', name: ''}, {id: 'ok', members: [null]}]) {
    const d = drawing(); d.groups = [group && {name: 'Group', members: ['s-line'], ...group}];
    assert.equal(ruleOf(compare(d), 'referencias.grupos').status, 'FAIL', JSON.stringify(group));
  }
  const d = drawing(); d.groups = null;
  assert.equal(ruleOf(compare(d), 'referencias.grupos').status, 'FAIL');
});

test('review 18: tiny circular arcs agree with an analytic oracle across flags and scales', () => {
  for (const r of [1e-200, 1e-160, 1e-20, 1]) for (const large of [0, 1]) for (const sweep of [0, 1]) {
    const d = `M 0 0 A ${r} ${r} 37 ${large} ${sweep} ${r} 0`;
    const g = kit.geometry.describe(d), expectedAngle = large ? 5 * Math.PI / 3 : Math.PI / 3;
    assert.ok(Math.abs(g.length / r - expectedAngle) < 1e-12, `${d}: ${g.length / r}`);
    assert.ok(g.bounds.every(Number.isFinite));
    const reversed = kit.geometry.describe(E.reversePath(d));
    assert.ok(Math.abs(reversed.length / r - expectedAngle) < 1e-12);
  }
});

test('review rc2: JavaScript-only numeric forms are not SVG widths', () => {
  const good = projectOf(drawing());
  for (const width of ['0x2', '0b10', '0o2']) {
    const bad = clone(good); bad.result.files['trazos.svg'].data = base64(svgOf(drawing()).replace('stroke-width="2"', `stroke-width="${width}"`));
    assert.equal(compare(bad).verdict, 'FAIL', width);
    assert.equal(compare(good, bad).verdict, 'FAIL', width);
  }
  for (const width of ['2.0', '2e0', '+2']) {
    const p = clone(good); p.result.files['trazos.svg'].data = base64(svgOf(drawing()).replace('stroke-width="2"', `stroke-width="${width}"`));
    assert.equal(compare(p).verdict, 'PASS', width);
  }
});

test('review rc2: attributes require XML whitespace separators', () => {
  const good = projectOf(drawing()), bad = clone(good);
  bad.result.files['trazos.svg'].data = base64(svgOf(drawing()).replace('" d=', '"d='));
  assert.notEqual(compare(bad).verdict, 'PASS');
  assert.notEqual(compare(bad, good).verdict, 'PASS');
  for (const space of ['\u00a0', '\v', '\f']) for (const [from, to] of [['" d=', `"${space}d=`], [' d=', ` d${space}=`], ['/>', `${space}/>`]]) {
    const invalid = clone(good); invalid.result.files['trazos.svg'].data = base64(svgOf(drawing()).replace(from, to));
    assert.notEqual(compare(invalid).verdict, 'PASS');
  }
  for (const space of [' ', '\t', '\r', '\n']) {
    const valid = clone(good); valid.result.files['trazos.svg'].data = base64(svgOf(drawing()).replace('" d=', `"${space}d=`));
    assert.equal(compare(valid).verdict, 'PASS');
  }
});

test('review rc2: original derived envelope must carry a readable SVG and a numeric count', () => {
  const good = projectOf(drawing());
  for (const mutate of [p => { delete p.result.paths; }, p => {p.result.paths = 'invalid';}, p => {p.result.paths = -1;},
    p => {p.result.files['trazos.svg'].data = base64('not SVG');}]) {
    const bad = clone(good); mutate(bad);
    assert.notEqual(ruleOf(compare(bad, good), 'contexto.evidencia').status, 'PASS');
  }
});
