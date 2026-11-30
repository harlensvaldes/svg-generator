const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
const E=require('../studio/static/editor-document.js');
const source=fs.readFileSync(path.join(__dirname,'../studio/static/studio-editor.js'),'utf8');

function controls(){
  let document=E.create(100,80),messages=[];
  document.groups=[{id:'face',name:'Cara'}];
  document.strokes=['a','b','c','d'].map((id,i)=>({id,d:`M ${10+i} 10 L 20 20`,width:2,color:'#000000',outer:false,group:i<3?'face':null}));
  const context=vm.createContext({E,doc:()=>document,selected:new Set(['b']),toast:message=>messages.push(message),change:(label,next)=>document=next});
  vm.runInContext(source.slice(source.indexOf('  function requestMove('),source.indexOf('  function renderProperties(')),context);
  return {context,order:()=>document.strokes.map(s=>s.id),messages};
}

test('moving down into the last slot of a group keeps the selected trace in that group',()=>{
  const ui=controls();ui.context.moveSelection(1);
  assert.deepEqual(ui.order(),['a','c','b','d']);assert.deepEqual(ui.messages,[]);
});

test('moving one member outside its group requires explicit ungrouping',()=>{
  const ui=controls();ui.context.requestMove(['b'],null);
  assert.deepEqual(ui.order(),['a','b','c','d']);assert.equal(ui.messages.length,1);
});

test('moving an entire group after another trace preserves member order',()=>{
  const ui=controls();ui.context.requestMove(['a','b','c'],null);
  assert.deepEqual(ui.order(),['d','a','b','c']);assert.deepEqual(ui.messages,[]);
});
