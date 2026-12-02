'use strict';
/* Checks on existing documents. They are skipped when the files are not
   present, for example in a distributed package outside the repository. */
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {kit, E, node, clone, ruleOf} = require('./helpers.cjs');

const CASES = [
  {name: 'maniquí del tutorial', file: path.join(node.ROOT, '..', '..', '..', 'docs', 'assets', 'tutorial-trazos', 'maniqui-ejemplo.trazo'),
    expect: {strokes: 138, zones: 14, groups: 2, policy: 'manual', passes: {main: 37, detail: 87, micro: 14}}},
  {name: 'cabra paracaidista', file: process.env.TRAZOS_CABRA || path.join(os.homedir(), 'Downloads', 'cabra-paracaidista-basico.trazo'),
    expect: {strokes: 166, zones: 10, groups: 0, policy: 'objects', passes: {main: 68, detail: 62, micro: 36}}},
];

for (const item of CASES) {
  const available = fs.existsSync(item.file);
  test(`${item.name}: inventory, self-consistency and detection on a real document`, {skip: available ? false : 'archivo no disponible'}, () => {
    const bytes = fs.readFileSync(item.file), shot = node.readFile(item.file), inventory = kit.inspector.inspect(shot);
    assert.equal(shot.status.complete && !shot.status.stale, true);
    assert.deepEqual({strokes: inventory.counts.strokes, zones: inventory.counts.zones, groups: inventory.counts.groups, policy: inventory.order.policy, passes: inventory.passes}, item.expect);
    assert.equal(new Set(inventory.strokes.map(s => s.id)).size, item.expect.strokes);
    assert.ok(inventory.strokes.every(s => s.geometry && s.geometry.length >= 0 && s.geometry.bounds.every(Number.isFinite)));
    assert.equal(inventory.validation.ok, true);
    assert.equal(inventory.order.stale, false);

    // The engine strokes kept in the project correspond to the document by identifier.
    assert.deepEqual([inventory.extraction.supported, inventory.extraction.paths, inventory.extraction.missingInDocument, inventory.extraction.absentFromSource], [true, item.expect.strokes, [], []]);
    assert.equal(inventory.extraction.geometry.identical + inventory.extraction.geometry.reversed.length + inventory.extraction.geometry.different.length, item.expect.strokes);

    // The saved project is consistent with itself, context included.
    const self = kit.integrity.compare(shot, shot);
    assert.equal(self.verdict, 'PASS', JSON.stringify(self.rules.filter(r => r.status !== 'PASS')));

    // A legitimate reorganisation made in memory passes at document level…
    const original = shot.document, shuffled = E.setOrderPolicy(E.setPass(original, [original.strokes[0].id], 'micro'), 'passes');
    const ok = kit.integrity.compare(shot, kit.project.read(shuffled, {type: 'memoria'}));
    assert.equal(ok.documentVerdict, 'PASS');
    assert.equal(ok.verdict, 'INDETERMINADO', 'without a saved final project the context is not accredited');
    // …and a silent one-pixel shift of a single stroke does not.
    const nudged = clone(shuffled), target = nudged.strokes[Math.floor(nudged.strokes.length / 2)];
    target.d = target.d.replace(/^M (\S+) /, (all, x) => `M ${Number(x) + 1} `);
    const bad = kit.integrity.compare(shot, kit.project.read(nudged, {type: 'memoria'}));
    assert.deepEqual(ruleOf(bad, 'geometria.por-id').affected, [target.id]);
    assert.equal(bad.documentVerdict, 'FAIL');

    // Views cover every identifier exactly once across label pages.
    const first = kit.render.view(inventory, {labels: 'all', perPage: 40}), seen = [];
    for (let page = 1; page <= first.meta.labels.pages; page++) seen.push(...kit.render.view(inventory, {labels: 'all', perPage: 40, page}).meta.labels.labelled);
    assert.deepEqual(seen, inventory.strokes.map(s => s.id));

    assert.ok(fs.readFileSync(item.file).equals(bytes), 'the file was only read');
  });
}
