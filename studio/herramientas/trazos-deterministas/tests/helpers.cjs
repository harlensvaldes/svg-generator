/* Shared fixtures and an independent path oracle for the tests. */
'use strict';
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const node = require('../src/node.js');

const kit = node.toolkit();
const {module: E} = node.editorDocument();

const stroke = (id, d, extra = {}) => ({id, d, width: 2, color: '#000000', outer: false, ...extra});
function drawing() {
  const doc = E.create(200, 160);
  doc.strokes = [
    stroke('s-line', 'M 10 10 L 60 10'),
    stroke('s-poly', 'M 20 30 L 40 50 L 60 30'),
    stroke('s-cubic', 'M 10 80 C 30 60 50 100 70 80', {width: 3, color: '#112233', outer: true}),
    stroke('s-pupil', 'M 150 40 A 20 20 0 1 0 110 40 A 20 20 0 1 0 150 40 Z', {width: 1.5}),
    stroke('s-closed', 'M 100 100 L 140 100 L 140 130 Z'),
    stroke('s-ellipse', 'M 100 150 A 30 10 20 0 1 150 140'),
  ];
  return E.validate(doc);
}
// Same text that StudioEditor.svg() writes for a document.
function svgOf(doc) {
  const paths = doc.strokes.map(s => `<path id="${s.id}" d="${s.d}" fill="none" stroke="${s.color}" stroke-width="${s.width}" stroke-linecap="round" stroke-linejoin="round"${s.outer ? ' data-outline="outer"' : ''}/>`).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="${doc.width}px" height="${doc.height}px" viewBox="0 0 ${doc.width} ${doc.height}">${paths}</svg>`;
}
const base64 = text => Buffer.from(text, 'utf8').toString('base64');
function projectOf(doc, source = doc) {
  return {
    format: 'trazo-studio', version: 1,
    source: {name: 'fixture.png', type: 'image/png', data: 'iVBORw0KGgo='},
    options: {'ink-mode': 'magenta', simplify: '3', 'show-hand': true, 'hand-size': '100'},
    result: {width: doc.width, height: doc.height, paths: doc.strokes.length, zip: 'UEsDBA==',
      files: {'trazos.svg': {data: base64(svgOf(doc)), type: 'image/svg+xml'}, 'color.png': {data: 'iVBORw0KGgo=', type: 'image/png'}}},
    colorEditor: null, ui: {view: 'result', zoom: 1},
    editor: {version: 1, document: doc, sourceStrokes: base64(svgOf(source)), maskApplied: [], appliedOptions: '{"simplify":"3"}', versions: [], title: 'Fixture', mode: 'traces'},
  };
}
const snapshot = (value, meta = {type: 'memoria'}) => kit.project.read(value, meta);
const clone = value => JSON.parse(JSON.stringify(value));
const created = [];
function temp() { const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'trazos-test-')); created.push(dir); return dir; }
process.on('exit', () => { for (const dir of created) fs.rmSync(dir, {recursive: true, force: true}); });
const ruleOf = (result, id) => result.rules.find(r => r.id === id);

// --- Independent oracle ------------------------------------------------
// Written separately from EditorDocument and from src/geometry.js: its own
// tokenizer, and arcs solved by choosing between the two candidate centres
// instead of the signed formula of the SVG implementation notes.
function oracleParse(d) {
  const tokens = d.trim().split(/\s+/), segments = [];
  let i = 0, current = null, start = null;
  const take = count => { const values = tokens.slice(i, i + count).map(Number); i += count; return values; };
  while (i < tokens.length) {
    const command = tokens[i++];
    if (command === 'M') { current = take(2); start = current; }
    else if (command === 'L') { const to = take(2); segments.push({type: 'L', from: current, to}); current = to; }
    else if (command === 'C') { const v = take(6); segments.push({type: 'C', from: current, c1: v.slice(0, 2), c2: v.slice(2, 4), to: v.slice(4)}); current = v.slice(4); }
    else if (command === 'A') { const v = take(7); segments.push({type: 'A', from: current, rx: v[0], ry: v[1], rotation: v[2], large: v[3], sweep: v[4], to: v.slice(5)}); current = v.slice(5); }
    else if (command === 'Z') { segments.push({type: 'L', from: current, to: start}); current = start; }
    else throw new Error(`oracle: unexpected token ${command}`);
  }
  return {start, segments: segments.filter(s => s.from[0] !== s.to[0] || s.from[1] !== s.to[1])};
}
function oracleArc(s) {
  const phi = s.rotation * Math.PI / 180, c = Math.cos(phi), n = Math.sin(phi);
  let {rx, ry} = s;
  const toUnit = p => [(c * p[0] + n * p[1]) / rx, (-n * p[0] + c * p[1]) / ry];
  let a = toUnit(s.from), b = toUnit(s.to), half = Math.hypot(b[0] - a[0], b[1] - a[1]) / 2;
  if (half > 1) { rx *= half; ry *= half; a = toUnit(s.from); b = toUnit(s.to); half = 1; }
  const mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], h = Math.sqrt(Math.max(0, 1 - half * half));
  const ux = (b[0] - a[0]) / (2 * half), uy = (b[1] - a[1]) / (2 * half);
  for (const side of [1, -1]) {
    const centre = [mid[0] - side * uy * h, mid[1] + side * ux * h];
    const t1 = Math.atan2(a[1] - centre[1], a[0] - centre[0]), t2 = Math.atan2(b[1] - centre[1], b[0] - centre[0]);
    let delta = t2 - t1;
    if (s.sweep === 1) { while (delta <= 0) delta += 2 * Math.PI; } else { while (delta >= 0) delta -= 2 * Math.PI; }
    if ((Math.abs(delta) > Math.PI + 1e-12) === (s.large === 1) || h < 1e-12) {
      return t => { const angle = t1 + delta * t, x = centre[0] + Math.cos(angle), y = centre[1] + Math.sin(angle); return [c * x * rx - n * y * ry, n * x * rx + c * y * ry]; };
    }
  }
  throw new Error('oracle: arc without a centre');
}
function oracleSegment(s) {
  if (s.type === 'L') return t => [s.from[0] + (s.to[0] - s.from[0]) * t, s.from[1] + (s.to[1] - s.from[1]) * t];
  if (s.type === 'C') return t => { const u = 1 - t; return [0, 1].map(k => u * u * u * s.from[k] + 3 * u * u * t * s.c1[k] + 3 * u * t * t * s.c2[k] + t * t * t * s.to[k]); };
  return oracleArc(s);
}
// Points at uniform parameter steps on each non-degenerate segment.
function oraclePoints(d, steps = 64) {
  const {segments} = oracleParse(d), points = [];
  for (const s of segments) { const at = oracleSegment(s); for (let i = 0; i <= steps; i++) points.push(at(i / steps)); }
  return points;
}
function oracleLength(d, steps = 20000) {
  let total = 0;
  for (const s of oracleParse(d).segments) {
    const at = oracleSegment(s); let previous = at(0);
    for (let i = 1; i <= steps; i++) { const p = at(i / steps); total += Math.hypot(p[0] - previous[0], p[1] - previous[1]); previous = p; }
  }
  return total;
}

module.exports = {kit, E, node, stroke, drawing, svgOf, base64, projectOf, snapshot, clone, temp, ruleOf, oracleParse, oraclePoints, oracleLength};
