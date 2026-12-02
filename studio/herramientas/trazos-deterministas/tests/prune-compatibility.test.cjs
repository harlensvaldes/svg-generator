'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {kit, E, node, drawing, projectOf, svgOf, snapshot, clone, ruleOf} = require('./helpers.cjs');

function populated() {
  const doc = drawing();
  doc.zones = [{id: 'empty-before', name: 'Vacía', manual: false}, {id: 'used', name: 'Usada', manual: true}, {id: 'empty-after', name: 'Otra vacía', manual: true}];
  doc.strokes[0].zone = 'used';
  doc.groups = [{id: 'empty-group', name: 'Vacío', members: []}, {id: 'one', name: 'Uno', members: ['s-line', 's-poly']}, {id: 'two', name: 'Dos', members: ['s-poly', 's-cubic']}];
  doc.manualOrder = doc.strokes.map(stroke => stroke.id).reverse();
  return doc;
}

test('the rc.4 pinned dependency preserves pure pruning without changing the validator contract', () => {
  assert.equal(kit.tool.version, '0.1.0-rc.4');
  assert.equal(kit.tool.contract, 1);
  assert.equal(kit.editorDocument.matches, true);
  assert.equal(typeof E.pruneEmpty, 'function');
  const original = populated(), before = clone(original), next = E.pruneEmpty(original);
  assert.deepEqual(next.strokes, before.strokes);
  assert.deepEqual(next.manualOrder, before.manualOrder);
  assert.deepEqual(next.groups, before.groups.slice(1));
  assert.deepEqual(original, before);
  assert.deepEqual(E.pruneEmpty(next), next);
  const result = kit.integrity.compare(snapshot(original), snapshot(next));
  assert.equal(result.documentVerdict, 'PASS');
  assert.equal(result.verdict, 'INDETERMINADO', 'document-only input cannot accredit project context');
  const inventory = kit.inspector.inspect(snapshot(next));
  assert.deepEqual([inventory.counts.emptyZones, inventory.counts.emptyGroups], [0, 0]);
});

test('pruning preserves literal input fields instead of normalizing a v2 document', () => {
  const doc = populated();
  delete doc.strokes[0].passPinned;
  doc.strokes[0].group = null;
  delete doc.manualOrder;
  const expected = clone(doc);
  expected.zones = [expected.zones[1]];
  expected.groups.shift();
  assert.deepEqual(E.pruneEmpty(doc), expected);
});

test('pruning a saved-project fixture keeps every existing D0/Df invariant effective', () => {
  const project = projectOf(populated()), before = snapshot(project), cleaned = clone(project);
  cleaned.editor.document = E.pruneEmpty(cleaned.editor.document);
  // Pruning does not change any stroke, so the existing embedded SVG stays exact.
  const result = kit.integrity.compare(before, snapshot(cleaned));
  assert.equal(result.verdict, 'PASS');
  assert.equal(result.rules.length, 19);
  const changes = [
    [copy => { copy.editor.document.strokes[0].d = 'M 10 10 L 61 10'; }, 'geometria.por-id'],
    [copy => { copy.editor.document.strokes[0].width += 1; }, 'apariencia.atributos'],
    [copy => { copy.editor.document.strokes[0].zone = 'missing'; }, 'referencias.zonas'],
    [copy => { copy.editor.document.groups[0].members.push('missing'); }, 'referencias.grupos'],
    [copy => { copy.editor.document.manualOrder.pop(); }, 'secuencia.permutacion'],
  ];
  for (const [change, rule] of changes) {
    const altered = clone(cleaned); change(altered);
    const invalid = kit.integrity.compare(before, snapshot(altered));
    assert.equal(invalid.verdict, 'FAIL');
    assert.equal(ruleOf(invalid, rule).status, 'FAIL', rule);
  }
});

test('pruning rejects invalid references even when all other removable entities are empty', () => {
  const doc = populated();
  doc.groups[0].members.push('absent');
  const before = clone(doc);
  assert.throws(() => E.pruneEmpty(doc), /no son válidos/);
  assert.deepEqual(doc, before);
  const history = E.history(populated());
  const pruned = E.pruneEmpty(history.present);
  assert.equal(E.commit(history, 'Limpiar vacías', pruned), true);
  assert.equal(E.commit(history, 'Limpiar vacías', E.pruneEmpty(history.present)), false);
  assert.equal(history.past.length, 1);
  E.undo(history);
  assert.equal(history.present.zones.length, 3);
  E.redo(history);
  assert.deepEqual(history.present, pruned);
});

const maniqui = path.join(node.ROOT, '..', '..', '..', 'docs', 'assets', 'tutorial-trazos', 'maniqui-ejemplo.trazo');
test('maniquí pruning passes D0/Df at saved-project scope without rewriting the source file', {skip: fs.existsSync(maniqui) ? false : 'archivo no disponible'}, () => {
  const bytes = fs.readFileSync(maniqui), project = JSON.parse(bytes.toString('utf8'));
  const before = snapshot(project), cleaned = clone(project), doc = cleaned.editor.document;
  assert.deepEqual([doc.strokes.length, doc.zones.length, doc.groups.length], [138, 14, 2]);
  cleaned.editor.document = E.pruneEmpty(doc);
  assert.deepEqual([cleaned.editor.document.strokes.length, cleaned.editor.document.zones.length, cleaned.editor.document.groups.length], [138, 13, 2]);
  assert.deepEqual(cleaned.editor.document.strokes, doc.strokes);
  assert.equal(svgOf(cleaned.editor.document), svgOf(doc));
  const result = kit.integrity.compare(before, snapshot(cleaned));
  assert.equal(result.verdict, 'PASS', JSON.stringify(result.rules.filter(rule => rule.status !== 'PASS')));
  assert.ok(fs.readFileSync(maniqui).equals(bytes));
});
