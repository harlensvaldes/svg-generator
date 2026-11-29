const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const html = fs.readFileSync(path.join(__dirname, '../studio/static/index.html'), 'utf8');

function tag(id) {
  const found = html.match(new RegExp(`<[^>]+\\bid="${id}"[^>]*>`));
  assert.ok(found, `No existe ${id}`);
  return found[0];
}

test('los avisos accesibles de análisis no duplican los indicadores visuales',()=>{
  for(const id of ['mask-analysis-overlay','color-analysis-overlay']) {
    assert.match(tag(id),/aria-hidden="true"/);
    assert.doesNotMatch(tag(id),/role="status"|aria-live=/);
  }
  for(const id of ['mask-live-status','color-groups-status']) {
    assert.match(tag(id),/role="status"/);
    assert.match(tag(id),/aria-live="polite"/);
  }
  assert.match(tag('color-groups-status'),/tabindex="-1"/);
});

test('el progreso de exportación tiene nombre accesible',()=>{
  assert.match(tag('animation-export-progress'),/aria-label="[^"]+"/);
});
