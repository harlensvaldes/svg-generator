/* Writes the small example files of examples/ from the test fixture.
   Run again only when the fixture or the output shapes change:

     node scripts/build-examples.cjs
*/
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {kit, E, drawing, projectOf, clone, base64, svgOf} = require('../tests/helpers.cjs');

const OUT = path.join(__dirname, '..', 'examples');
const write = (name, value) => fs.writeFileSync(path.join(OUT, name), `${JSON.stringify(value, null, 1)}\n`);
// A project as Studio saves it after editing: document and embedded stroke SVG change together.
function saved(base, doc, title) {
  const next = clone(base);
  next.editor.document = doc; next.editor.title = title;
  next.result.files['trazos.svg'].data = base64(svgOf(doc)); next.result.paths = doc.strokes.length;
  return next;
}

const original = drawing(), base = projectOf(original);
base.editor.title = 'Ejemplo original';

// Organised: two zones, passes, an overlapping pair of groups and order by object.
let organised = E.createZone(original, ['s-pupil', 's-ellipse'], 'Ojo');
organised = E.createZone(organised, ['s-line', 's-poly', 's-cubic'], 'Contorno');
organised = E.setPass(organised, ['s-line', 's-cubic'], 'main');
organised = E.setPass(organised, ['s-ellipse'], 'micro');
organised = E.group(organised, ['s-line', 's-poly'], 'Trazos rectos');
organised = E.group(organised, ['s-poly', 's-closed'], 'Con esquinas');
organised = E.moveZone(organised, 'zone-user-2', 'zone-user-1');
organised = E.setOrderPolicy(organised, 'objects');

// The same organisation with one stroke reversed and the event recorded.
const reversed = clone(organised), log = kit.inversions.create(kit.project.read(base).fingerprint);
reversed.strokes.find(s => s.id === 's-cubic').d = E.reversePath(organised.strokes.find(s => s.id === 's-cubic').d);
kit.inversions.record(log, 'invertir', ['s-cubic'], organised, reversed);

// A final document with a silent change: one stroke moved by a pixel.
const altered = clone(organised);
altered.strokes.find(s => s.id === 's-poly').d = 'M 21 30 L 41 50 L 61 30';

write('original.trazo', base);
write('organizado.trazo', saved(base, organised, 'Ejemplo organizado'));
write('organizado-con-inversion.trazo', saved(base, reversed, 'Ejemplo organizado con inversión'));
write('inversiones.json', log);
write('alterado.trazo', saved(base, altered, 'Ejemplo alterado'));
console.log(fs.readdirSync(OUT).join('\n'));
