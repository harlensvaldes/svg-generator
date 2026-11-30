const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
const E=require('../studio/static/editor-document.js');
const source=fs.readFileSync(path.join(__dirname,'../studio/static/studio-editor.js'),'utf8');
test('a background click following lasso or pan preserves the completed selection',()=>{
  let handler,cleared=0;const screen={addEventListener:(name,fn)=>handler=fn};
  const context=vm.createContext({screen,tool:'lasso',select:()=>cleared++});
  const line=source.split('\n').find(line=>line.includes("screen.addEventListener('click'"));vm.runInContext(line,context);
  handler({target:screen,shiftKey:false});context.tool='pan';handler({target:screen,shiftKey:false});assert.equal(cleared,0);
  context.tool='select';handler({target:screen,shiftKey:false});assert.equal(cleared,1);
});

function controls(){
  let document=E.create(100,80),messages=[];
  document.groups=[{id:'face',name:'Cara',members:['a','b','c']}];
  document.strokes=['a','b','c','d'].map((id,i)=>({id,d:`M ${10+i} 10 L 20 20`,width:2,color:'#000000',outer:false}));
  const context=vm.createContext({E,doc:()=>document,selected:new Set(['b']),toast:message=>messages.push(message),change:(label,next)=>document=next});
  vm.runInContext(source.slice(source.indexOf('  function requestMove('),source.indexOf('  function renderProperties(')),context);
  return {context,order:()=>document.strokes.map(s=>s.id),members:()=>document.groups[0].members,messages};
}

test('moving down into the last slot of a group keeps the selected trace in that group',()=>{
  const ui=controls();ui.context.moveSelection(1);
  assert.deepEqual(ui.order(),['a','c','b','d']);assert.deepEqual(ui.messages,[]);
});

test('moving one member outside its group preserves its membership',()=>{
  const ui=controls();ui.context.requestMove(['b'],null);
  assert.deepEqual(ui.order(),['a','c','d','b']);assert.deepEqual(ui.messages,[]);assert.deepEqual(ui.members(),['a','b','c']);
});

test('moving an entire group after another trace preserves member order',()=>{
  const ui=controls();ui.context.requestMove(['a','b','c'],null);
  assert.deepEqual(ui.order(),['d','a','b','c']);assert.deepEqual(ui.messages,[]);
});
