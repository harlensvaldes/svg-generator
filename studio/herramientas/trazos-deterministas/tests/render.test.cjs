'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {kit, E, drawing, snapshot} = require('./helpers.cjs');
const {inspector, render} = kit;

function many(count) {
  const doc = E.create(600, 400);
  doc.strokes = Array.from({length: count}, (_, i) => ({id: `stroke-${String(i + 1).padStart(4, '0')}`, d: `M ${20 + (i % 20) * 28} ${20 + Math.floor(i / 20) * 30} L ${40 + (i % 20) * 28} ${30 + Math.floor(i / 20) * 30}`, width: 2, color: '#000000', outer: false}));
  return E.validate(doc);
}
const inventoryOf = doc => inspector.inspect(snapshot(doc));
const meta = svg => JSON.parse(/<desc>([^<]*)<\/desc>/.exec(svg)[1].replace(/&quot;/g, '"').replace(/&amp;/g, '&'));
const ids = svg => [...svg.matchAll(/<path data-id="([^"]+)" d=/g)].map(m => m[1]);
const texts = svg => [...svg.matchAll(/<text [^>]*text-anchor="middle"[^>]*>([^<]*)<\/text>/g)].map(m => m[1]);

test('the full view draws every stroke once, in sequence order, with its real identifier', () => {
  const inventory = inventoryOf(drawing()), {svg, meta: info} = render.view(inventory);
  assert.deepEqual(ids(svg), inventory.strokes.map(s => s.id));
  assert.deepEqual(info.frame, [0, 0, 200, 160]);
  assert.equal(info.fingerprint, inventory.snapshot.fingerprint.value);
  assert.deepEqual(meta(svg).strokes, {total: 6, drawn: 6, focus: null});
  assert.ok(svg.startsWith('<svg xmlns="http://www.w3.org/2000/svg"') && svg.endsWith('</svg>'));
  assert.equal((svg.match(/<svg/g) || []).length, 1);
  for (const tag of ['g', 'text', 'clipPath', 'desc']) assert.equal((svg.match(new RegExp(`<${tag}[ >]`, 'g')) || []).length, (svg.match(new RegExp(`</${tag}>`, 'g')) || []).length, tag);
});

test('labels are real identifiers, paged, and every stroke is labelled on exactly one page', () => {
  const inventory = inventoryOf(many(130)), first = render.view(inventory, {labels: 'all', perPage: 40});
  assert.equal(first.meta.labels.pages, 4);
  const seen = [];
  for (let page = 1; page <= first.meta.labels.pages; page++) {
    const {svg, meta: info} = render.view(inventory, {labels: 'all', perPage: 40, page});
    assert.equal(info.labels.page, page);
    assert.deepEqual(texts(svg), info.labels.labelled.map(id => id.slice('stroke-'.length)));
    assert.ok(info.labels.labelled.length <= 40);
    seen.push(...info.labels.labelled);
  }
  assert.deepEqual(seen, inventory.strokes.map(s => s.id));
  assert.equal(first.meta.labels.prefix, 'stroke-');
  assert.match(first.svg, /sufijo del identificador real; prefijo «stroke-»/);
  // Full identifiers and sequence positions are available on request.
  assert.deepEqual(texts(render.view(inventory, {labels: 'all', perPage: 3, labelText: 'id'}).svg), ['stroke-0001', 'stroke-0002', 'stroke-0003']);
  assert.deepEqual(texts(render.view(inventory, {labels: 'all', perPage: 3, page: 2, labelText: 'position'}).svg), ['4·0004', '5·0005', '6·0006'], 'the position goes before the identifier, never instead of it');
  assert.equal(render.view(inventory, {labels: 'all', page: 99}).meta.labels.page, 4, 'a page beyond the last is clamped');
});

test('labels do not overlap each other when there is room, and overflow is reported', () => {
  const roomy = render.view(inventoryOf(many(30)), {labels: 'all', perPage: 30, width: 1400});
  assert.deepEqual(roomy.meta.labels.overlapped, []);
  const boxes = [...roomy.svg.matchAll(/<rect x="([-\d.]+)" y="([-\d.]+)" width="([-\d.]+)" height="([-\d.]+)" rx=/g)].map(m => m.slice(1).map(Number));
  assert.equal(boxes.length, 30);
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const [a, b] = [boxes[i], boxes[j]];
    assert.ok(a[0] + a[2] <= b[0] || b[0] + b[2] <= a[0] || a[1] + a[3] <= b[1] || b[1] + b[3] <= a[1], `labels ${i} and ${j} overlap`);
  }
  const crowded = render.view(inventoryOf(many(130)), {labels: 'all', perPage: 130, width: 300});
  assert.ok(crowded.meta.labels.overlapped.length > 0, 'too many labels for the space are counted, not hidden');
  assert.equal(crowded.meta.labels.labelled.length, 130);
});

test('the public Studio label layer contains only the shared labels and their connectors', () => {
  const inventory = inventoryOf(many(10)), options = {labels: 'all', labelText: 'id', perPage: 3, page: 2, markers: 'all', route: true};
  const rendered = render.view(inventory, options);
  const groups = [...rendered.svg.matchAll(/<g data-trazos-labels="true">([\s\S]*?)<\/g>/g)];
  assert.equal(groups.length, 1);
  const labels = groups[0][1];
  assert.deepEqual(texts(labels), rendered.meta.labels.labelled);
  assert.equal((labels.match(/<rect /g) || []).length, 3);
  assert.equal((labels.match(/<path /g) || []).length, 3);
  assert.equal((labels.match(/<circle /g) || []).length, 3);
  assert.deepEqual(ids(labels), [], 'document strokes belong to the editor canvas');
  assert.ok(!labels.includes('Fuente:') && !labels.includes('#c1121f') && !labels.includes('#0a8f3c'));
  assert.match(render.view(inventory, {labels: 'none'}).svg, /<g data-trazos-labels="true"><\/g>/);
});

test('focus highlights a set and dims or hides the rest', () => {
  const inventory = inventoryOf(drawing()), focus = ['s-cubic', 's-pupil'];
  const dim = render.view(inventory, {focus});
  assert.deepEqual(ids(dim.svg), inventory.strokes.map(s => s.id));
  assert.equal((dim.svg.match(/opacity="0.22"/g) || []).length, 4);
  assert.deepEqual(dim.meta.strokes, {total: 6, drawn: 6, focus: 2});
  const hide = render.view(inventory, {focus, rest: 'hide'});
  assert.deepEqual(ids(hide.svg), focus);
  const normal = render.view(inventory, {focus, rest: 'normal'});
  assert.equal((normal.svg.match(/opacity="0.22"/g) || []).length, 0);
  // Unknown identifiers are ignored rather than invented.
  assert.equal(render.view(inventory, {focus: ['s-cubic', 'ghost']}).meta.strokes.focus, 1);
});

test('framing a selection zooms on it without touching coordinates', () => {
  const inventory = inventoryOf(drawing()), {svg, meta: info} = render.view(inventory, {focus: ['s-pupil'], frame: 'focus', labels: 'focus'});
  const [x, y, w, h] = info.frame;
  assert.ok(x < 110 && y < 20 && x + w > 150 && y + h > 60, 'the frame contains the stroke');
  assert.ok(w < 200 && h < 160, 'and is smaller than the canvas');
  assert.match(svg, / d="M 150 40 A 20 20 0 1 0 110 40 A 20 20 0 1 0 150 40 Z"/, 'the path data is the document text');
  assert.deepEqual(info.labels.labelled, ['s-pupil']);
  const crop = render.view(inventory, {frame: [100, 90, 60, 50]});
  assert.deepEqual(crop.meta.frame, [100, 90, 60, 50]);
  assert.equal(crop.meta.drawingHeight, Math.round(1200 * 50 / 60));
  // Extreme proportions are padded, never stretched.
  const strip = render.view(inventory, {frame: [0, 0, 200, 10]});
  assert.equal(strip.meta.frame[2], 200);
  assert.equal(strip.meta.frame[3], 80);
});

test('start and end marks follow the direction of the stroke', () => {
  const inventory = inventoryOf(drawing()), forward = render.view(inventory, {focus: ['s-line'], rest: 'hide'}).svg;
  assert.match(forward, /<circle cx="10" cy="10" r="[\d.]+" fill="#0a8f3c"/);
  assert.match(forward, /<path d="M 60 10 L [\d.]+ [\d.]+ L [\d.]+ [\d.]+ Z" fill="#c1121f"/);
  const doc = drawing(); doc.strokes[0].d = E.reversePath(doc.strokes[0].d);
  const backward = render.view(inventoryOf(doc), {focus: ['s-line'], rest: 'hide'}).svg;
  assert.match(backward, /<circle cx="60" cy="10" r="[\d.]+" fill="#0a8f3c"/);
  assert.match(backward, /<path d="M 10 10 L /);
  assert.equal((render.view(inventory, {markers: 'all'}).svg.match(/fill="#0a8f3c"/g) || []).length, 6);
  assert.equal((render.view(inventory, {focus: ['s-line'], markers: 'none'}).svg.match(/fill="#0a8f3c"/g) || []).length, 0);
  assert.ok((render.view(inventory, {focus: ['s-pupil'], route: true, frame: 'focus'}).svg.match(/fill="#111111"/g) || []).length >= 3, 'route marks along the path');
});

test('colour by zone or pass adds a legend with real names and counts', () => {
  let doc = E.createZone(drawing(), ['s-line', 's-poly'], 'Cabeza & <cara>'); doc = E.setPass(doc, ['s-line'], 'main');
  const inventory = inventoryOf(doc), byZone = render.view(inventory, {colorBy: 'zone'}).svg;
  assert.match(byZone, /Cabeza &amp; &lt;cara&gt; \(2\)/);
  assert.match(byZone, /Sin zona \(4\)/);
  assert.ok(!byZone.includes('<cara>'), 'names are escaped');
  const byPass = render.view(inventory, {colorBy: 'pass'}).svg;
  assert.match(byPass, /Principal \(1\)/);
  assert.match(byPass, /Interior y detalles \(5\)/);
});

test('interactive views add hit areas; plain views do not', () => {
  const inventory = inventoryOf(drawing());
  assert.equal((render.view(inventory, {interactive: true}).svg.match(/class="hit"/g) || []).length, 6);
  assert.equal((render.view(inventory).svg.match(/class="hit"/g) || []).length, 0);
});

test('rendering is deterministic and leaves the inventory untouched', () => {
  const inventory = inventoryOf(many(60)), before = JSON.stringify(inventory), options = {labels: 'all', colorBy: 'zone', markers: 'all', focus: ['stroke-0003'], frame: 'focus'};
  assert.equal(render.view(inventory, options).svg, render.view(inventory, options).svg);
  assert.equal(JSON.stringify(inventory), before);
});
