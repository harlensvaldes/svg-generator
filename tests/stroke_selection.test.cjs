const {test}=require('node:test');
const assert=require('node:assert/strict');
test('closing a lasso at its start or repeating a vertex preserves its interior',()=>{
  const S=require('../studio/static/stroke-selection.js'),g=[{id:'outside',points:[[8,8],[9,9]]},{id:'inside',points:[[1,1],[2,2]]}];
  for(const polygon of [[[0,0],[10,0],[0,10],[0,0]],[[0,0],[10,0],[10,0],[0,10]]])
    for(const criterion of ['majority','touch'])assert.deepEqual(S.select(g,polygon,criterion),['inside']);
});
const S=require('../studio/static/stroke-selection.js');
const box=[[0,0],[10,0],[10,10],[0,10]];
test('length weighting is independent of vertex density',()=>{
  const geometry=[{id:'line',points:[[-20,5],[0,5],[1,5],[2,5],[3,5],[4,5],[5,5],[20,5]]}];
  const result=S.measure(geometry[0].points,box);
  assert.equal(result.insideLength,10);assert.equal(result.totalLength,40);
  assert.deepEqual(S.select(geometry,box,'majority'),[]);assert.deepEqual(S.select(geometry,box,'touch'),['line']);
});
test('majority is strict and preserves complete stroke identities',()=>{
  const geometry=[{id:'inside',points:[[1,5],[9,5]]},{id:'half',points:[[-10,5],[10,5]]}];
  assert.deepEqual(S.select(geometry,box,'majority'),['inside']);
  assert.deepEqual(S.select(geometry,box,'touch'),['inside','half']);
});
test('concave polygons sum multiple inside spans',()=>{
  const polygon=[[0,0],[10,0],[10,10],[7,10],[7,3],[3,3],[3,10],[0,10]];
  const result=S.measure([[-1,5],[11,5]],polygon);
  assert.equal(result.insideLength,6);assert.equal(result.totalLength,12);
});
test('boundary-only contact is selectable by touch but not majority',()=>{
  const geometry=[{id:'touch',points:[[-5,-5],[0,0]]}];
  assert.deepEqual(S.select(geometry,box,'touch'),['touch']);assert.deepEqual(S.select(geometry,box,'majority'),[]);
});
test('self-crossing lasso uses even-odd interiors and collinear gestures select nothing',()=>{
  const bow=[[0,0],[10,10],[0,10],[10,0]];
  assert.equal(S.measure([[4,2],[6,2]],bow).insideLength,2);
  assert.deepEqual(S.select([{id:'a',points:[[0,0],[5,5]]}],[[0,0],[5,5],[10,10]],'touch'),[]);
});
test('add/remove selection combines IDs once and never mutates baseline',()=>{
  const before=['a','b'];assert.deepEqual(S.combine(before,['b','c'],'add'),['a','b','c']);
  assert.deepEqual(S.combine(before,['b'],'remove'),['a']);assert.deepEqual(before,['a','b']);
});
