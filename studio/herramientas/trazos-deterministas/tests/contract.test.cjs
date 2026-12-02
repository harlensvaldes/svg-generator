'use strict';
/* The documented shapes and examples must match what the code produces. */
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {spawnSync} = require('node:child_process');
const {kit, E, drawing, projectOf, snapshot, node} = require('./helpers.cjs');

const schema = name => JSON.parse(fs.readFileSync(path.join(node.ROOT, 'schemas', `${name}.schema.json`), 'utf8'));
// Small JSON Schema checker covering the keywords the schemas use.
function check(value, rule, root, where = '$') {
  const errors = [];
  if (rule.$ref) return check(value, root.$defs[rule.$ref.split('/').at(-1)], root, where);
  if (rule.anyOf && !rule.anyOf.some(option => !check(value, option, root, where).length)) errors.push(`${where}: no alternative matches`);
  const type = value === null ? 'null' : Array.isArray(value) ? 'array' : Number.isInteger(value) ? 'integer' : typeof value;
  if (rule.type) { const allowed = [].concat(rule.type); if (!allowed.includes(type) && !(type === 'integer' && allowed.includes('number'))) errors.push(`${where}: type ${type}, expected ${allowed}`); }
  if ('const' in rule && value !== rule.const) errors.push(`${where}: expected ${JSON.stringify(rule.const)}`);
  if (rule.enum && !rule.enum.includes(value)) errors.push(`${where}: ${JSON.stringify(value)} is not one of the listed values`);
  if (rule.pattern && typeof value === 'string' && !new RegExp(rule.pattern).test(value)) errors.push(`${where}: pattern`);
  if (rule.minimum !== undefined && typeof value === 'number' && value < rule.minimum) errors.push(`${where}: below minimum`);
  if (type === 'array') {
    if (rule.minItems !== undefined && value.length < rule.minItems) errors.push(`${where}: too few items`);
    if (rule.maxItems !== undefined && value.length > rule.maxItems) errors.push(`${where}: too many items`);
    if (rule.uniqueItems && new Set(value.map(v => JSON.stringify(v))).size !== value.length) errors.push(`${where}: repeated items`);
    if (rule.items) value.forEach((item, i) => errors.push(...check(item, rule.items, root, `${where}[${i}]`)));
  }
  if (type === 'object') {
    for (const key of rule.required || []) if (!(key in value)) errors.push(`${where}: missing ${key}`);
    for (const [key, sub] of Object.entries(rule.properties || {})) if (key in value) errors.push(...check(value[key], sub, root, `${where}.${key}`));
    if (rule.additionalProperties && typeof rule.additionalProperties === 'object') for (const [key, item] of Object.entries(value)) if (!(rule.properties && key in rule.properties)) errors.push(...check(item, rule.additionalProperties, root, `${where}.${key}`));
  }
  return errors;
}
const conforms = (value, name) => { const rule = schema(name); assert.deepEqual(check(JSON.parse(JSON.stringify(value)), rule, rule), [], name); };

test('outputs conform to their schemas', () => {
  const doc = E.setOrderPolicy(E.group(E.createZone(drawing(), ['s-line', 's-pupil'], 'Zona'), ['s-line'], 'Grupo'), 'objects');
  const studio = {serialize: () => ({version: 1, document: doc, sourceStrokes: null, maskApplied: [], appliedOptions: '', versions: [], title: 't', mode: 'traces'}),
    geometry: () => doc.strokes.map(s => ({id: s.id, points: [[0, 0], [1, 1]], width: s.width, length: 1, start: [0, 0], end: [1, 1], closed: false}))};
  const raw = kit.capture.fromStudio(studio, {points: true}, {now: '2026-12-02T00:00:00Z', href: 'http://127.0.0.1:8765/', userAgent: 'test'});
  conforms(raw, 'captura');
  conforms(kit.inspector.inspect(kit.project.read(projectOf(doc))), 'inventario');
  conforms(kit.inspector.inspect(kit.project.read(raw)), 'inventario');
  const reversed = JSON.parse(JSON.stringify(doc)); reversed.strokes[0].d = E.reversePath(reversed.strokes[0].d);
  const log = kit.inversions.create(snapshot(doc).fingerprint); kit.inversions.record(log, 'invertir', [reversed.strokes[0].id], doc, reversed);
  conforms(log, 'inversiones');
  conforms(kit.integrity.compare(snapshot(doc), snapshot(reversed), {inversions: log}), 'validacion');
  conforms(kit.integrity.compare(kit.project.read(projectOf(drawing())), kit.project.read(projectOf(doc))), 'validacion');
  conforms(kit.integrity.compare(snapshot({nothing: 1}), snapshot(doc)), 'validacion');
});

test('the schema checker itself rejects wrong shapes', () => {
  const rule = schema('inversiones');
  assert.deepEqual(check({kind: 'trazos-inversiones', schema: 1, d0Fingerprint: null, events: []}, rule, rule), []);
  assert.ok(check({kind: 'otro', schema: 1, d0Fingerprint: null, events: []}, rule, rule).length);
  assert.ok(check({kind: 'trazos-inversiones', schema: 1, d0Fingerprint: null, events: [{seq: 0, action: 'girar', ids: []}]}, rule, rule).length >= 3);
  assert.ok(check({kind: 'trazos-inversiones', schema: 1, events: []}, rule, rule).length);
});

test('every rule documented in the contract exists, and the other way round', () => {
  const contract = fs.readFileSync(path.join(node.ROOT, 'CONTRACT.md'), 'utf8');
  const produced = kit.integrity.compare(snapshot(drawing()), snapshot(drawing())).rules.map(r => r.id);
  const documented = [...contract.matchAll(/^\| `([a-z-]+\.[a-z-]+)` \| (?:herramienta|documento|proyecto) \|/gm)].map(m => m[1]);
  assert.deepEqual(documented, produced);
  assert.deepEqual(schema('validacion').properties.rules.items.properties.id.enum, produced);
  assert.match(contract, new RegExp(`# Contrato de trazos-deterministas ${kit.tool.version.replace(/\./g, '\\.')}`));
});

test('the examples give the documented results', () => {
  const run = (...args) => spawnSync(process.execPath, [path.join(node.ROOT, 'bin', 'trazos.js'), ...args], {encoding: 'utf8'});
  const example = name => path.join(node.ROOT, 'examples', name);
  assert.equal(run('validate', '--d0', example('original.trazo'), '--df', example('organizado.trazo')).status, 0);
  assert.equal(run('validate', '--d0', example('original.trazo'), '--df', example('organizado-con-inversion.trazo')).status, 2);
  assert.equal(run('validate', '--d0', example('original.trazo'), '--df', example('organizado-con-inversion.trazo'), '--inversions', example('inversiones.json')).status, 0);
  const altered = run('validate', '--d0', example('original.trazo'), '--df', example('alterado.trazo'));
  assert.equal(altered.status, 1);
  assert.deepEqual(JSON.parse(altered.stdout).rules.filter(r => r.status === 'FAIL').map(r => r.id), ['geometria.por-id']);
  const inventory = kit.inspector.inspect(node.readFile(example('organizado.trazo')));
  assert.deepEqual([inventory.counts.zones, inventory.counts.groups, inventory.order.policy, inventory.zones.map(z => z.name)], [2, 2, 'objects', ['Contorno', 'Ojo']]);
});
