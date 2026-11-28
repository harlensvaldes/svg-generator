const assert = require('node:assert/strict');
const {test} = require('node:test');
const {loadSidebars, saveSidebars, STORAGE_KEY} = require('../studio/static/workspace-layout.js');

test('first use defaults to a collapsed right panel on narrow screens', () => {
  const empty = {getItem: () => null};
  assert.deepEqual(loadSidebars(empty, false), {leftCollapsed:false, rightCollapsed:false});
  assert.deepEqual(loadSidebars(empty, true), {leftCollapsed:false, rightCollapsed:true});
});

test('saved panels override responsive defaults and exclude focus mode', () => {
  let serialized;
  const store = {setItem:(key, value) => {assert.equal(key, STORAGE_KEY); serialized=value;},
    getItem:() => serialized};
  saveSidebars(store, {leftCollapsed:true, rightCollapsed:false, focus:true});
  assert.deepEqual(JSON.parse(serialized), {leftCollapsed:true, rightCollapsed:false});
  assert.deepEqual(loadSidebars(store, true), {leftCollapsed:true, rightCollapsed:false});
});

test('storage failure and malformed data fall back safely', () => {
  const broken = {getItem:()=>{throw Error('blocked');}, setItem:()=>{throw Error('blocked');}};
  assert.deepEqual(loadSidebars(broken, true), {leftCollapsed:false, rightCollapsed:true});
  assert.doesNotThrow(() => saveSidebars(broken, {leftCollapsed:true, rightCollapsed:true}));
  assert.deepEqual(loadSidebars({getItem:()=>'{invalid'}, false), {leftCollapsed:false, rightCollapsed:false});
});
