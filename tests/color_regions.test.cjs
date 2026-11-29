const {test} = require('node:test');
const assert = require('node:assert/strict');
const {splitPath} = require('../studio/static/color-regions.js');

const a = 'M 0 0 L 20 0 L 20 20 L 0 20 Z';
const hole = 'M 5 5 L 15 5 L 15 15 L 5 15 Z';
const island = 'M 7 7 L 10 7 L 10 10 L 7 10 Z';
const b = 'M 30 0 L 50 0 L 50 20 L 30 20 Z';

test('extracts one disconnected shape with its hole and keeps other islands', () => {
  const result = splitPath([a, hole, island, b].join(' '), 2, 2);
  assert.equal(result.selected, [a, hole].join(' '));
  assert.equal(result.remaining, [island, b].join(' '));
  assert.equal(splitPath([a, hole, island, b].join(' '), 6, 6), null);
  assert.equal(splitPath([a, hole, island, b].join(' '), 8, 8).selected, island);
  assert.equal(splitPath([a, hole, island, b].join(' '), 35, 5).selected, b);
});

test('ignores unsupported geometry and empty areas', () => {
  assert.equal(splitPath('M 0 0 C 1 2 3 4 5 6 Z', 1, 1), null);
  assert.equal(splitPath('m 0 0 l 10 0 l 0 10 z', 2, 2), null);
  assert.equal(splitPath(a, 100, 100), null);
});
