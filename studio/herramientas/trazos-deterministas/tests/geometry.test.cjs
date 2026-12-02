'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {kit, oracleLength, oraclePoints} = require('./helpers.cjs');
const G = kit.geometry;
const close = (actual, expected, tolerance, message) => assert.ok(Math.abs(actual - expected) <= tolerance, `${message || ''} ${actual} vs ${expected}`);

test('lines: length is the sum of segments and the box contains the vertices', () => {
  const g = G.describe('M 10 10 L 40 50 L 10 50');
  assert.equal(g.length, 80);
  assert.equal(g.lengthMethod, 'suma-de-segmentos');
  assert.deepEqual(g.bounds, [10, 10, 40, 50]);
  assert.deepEqual([g.start, g.end, g.closed], [[10, 10], [10, 50], false]);
  assert.deepEqual(g.commands, {M: 1, L: 2, C: 0, A: 0, Z: 0});
});

test('closed paths include the closing segment and end where they start', () => {
  const g = G.describe('M 100 100 L 140 100 L 140 130 Z');
  assert.equal(g.length, 40 + 30 + 50);
  assert.deepEqual([g.start, g.end, g.closed], [[100, 100], [100, 100], true]);
});

test('circular arcs: exact length and box of a full pupil and of a quarter', () => {
  const pupil = G.describe('M 150 40 A 20 20 0 1 0 110 40 A 20 20 0 1 0 150 40 Z');
  close(pupil.length, 2 * Math.PI * 20, 1e-9, 'circumference');
  pupil.bounds.forEach((v, i) => close(v, [110, 20, 150, 60][i], 1e-9, 'pupil box'));
  const quarter = G.describe('M 10 0 A 10 10 0 0 1 0 10');
  close(quarter.length, Math.PI * 5, 1e-9, 'quarter');
  quarter.bounds.forEach((v, i) => close(v, [0, 0, 10, 10][i], 1e-9, 'quarter box'));
  // The large arc between the same points goes the other way round.
  const large = G.describe('M 10 0 A 10 10 0 1 0 0 10');
  close(large.length, Math.PI * 15, 1e-9, 'three quarters');
  large.bounds.forEach((v, i) => close(v, [-10, -10, 10, 10][i], 1e-9, 'large box'));
});

test('curves and elliptical arcs agree with an independent dense polyline', () => {
  for (const d of [
    'M 10 80 C 30 60 50 100 70 80',
    'M 0 0 C 100 0 100 100 0 100',
    'M 0 0 C 0 0 50 50 50 50',
    'M 100 150 A 30 10 20 0 1 150 140',
    'M 100 150 A 30 10 20 1 0 150 140',
    'M 0 0 A 5 5 0 0 1 40 0',
    'M 5 5 L 20 5 C 30 5 30 25 20 25 A 8 12 35 0 0 5 5',
  ]) {
    const g = G.describe(d), expected = oracleLength(d);
    close(g.length, expected, expected * 1e-6, d);
    // Radii too small for the chord are scaled up to a circle, whose length is exact.
    assert.equal(g.lengthMethod, d === 'M 0 0 A 5 5 0 0 1 40 0' ? 'suma-de-segmentos' : 'cuadratura-adaptativa');
    const points = oraclePoints(d, 2000), slack = 1e-6;
    for (const p of points) assert.ok(p[0] >= g.bounds[0] - slack && p[0] <= g.bounds[2] + slack && p[1] >= g.bounds[1] - slack && p[1] <= g.bounds[3] + slack, `${d}: point outside box`);
    // The box is tight: some sampled point comes close to each side.
    const tight = [Math.min(...points.map(p => p[0])), Math.min(...points.map(p => p[1])), Math.max(...points.map(p => p[0])), Math.max(...points.map(p => p[1]))];
    tight.forEach((v, i) => close(v, g.bounds[i], 1e-3, `${d}: box side ${i}`));
  }
});

test('degenerate segments are measured without failing', () => {
  assert.equal(G.describe('M 5 5 L 5 5').length, 0);
  assert.equal(G.describe('M 5 5 A 10 10 0 0 1 5 5').length, 0);
  assert.equal(G.describe('M 0 0 A 0 10 0 0 1 30 40').length, 50);
  assert.deepEqual(G.describe('M 0 0 Z').bounds, [0, 0, 0, 0]);
  assert.equal(G.describe('M 0 0 C 0 0 0 0 0 0').length, 0);
});

test('relative commands are measured after the conversion that EditorDocument makes', () => {
  assert.equal(G.describe('m 10 20 l 30 40').length, 50);
  close(G.describe('m 10 20 c 2 3 4 5 6 7 l 8 9').length, G.describe('M 10 20 C 12 23 14 25 16 27 L 24 36').length, 1e-12);
});

test('the walker gives the mid-length point and the direction of travel', () => {
  const straight = G.walker('M 0 0 L 100 0');
  assert.deepEqual(straight.at(0.5).point, [50, 0]);
  assert.deepEqual(straight.at(1).direction, [1, 0]);
  const corner = G.walker('M 0 0 L 100 0 L 100 100');
  assert.deepEqual(corner.at(0.75).point, [100, 50]);
  assert.deepEqual(corner.at(1).direction, [0, 1]);
  const circle = G.walker('M 150 40 A 20 20 0 1 0 110 40 A 20 20 0 1 0 150 40 Z', 0.5);
  close(circle.total, 2 * Math.PI * 20, 0.01, 'polyline length');
  const half = circle.at(0.5).point;
  close(half[0], 110, 0.05); close(half[1], 40, 0.05);
});

test('invalid geometry is rejected by EditorDocument, not interpreted here', () => {
  for (const d of ['M 0 0 L 1 1 M 5 5 L 6 6', 'M 0 0 Q 1 1 2 2', 'L 1 1', '']) assert.throws(() => G.describe(d));
});
