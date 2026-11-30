const {test}=require('node:test');
const assert=require('node:assert/strict');
const L=require('../studio/static/stroke-lasso.js');
function setup(){
  const handlers={},keyboard={},commits=[],previews=[];let token=1;
  const surface={ownerDocument:{createElementNS:()=>({setAttribute(){},remove(){}}),addEventListener:(name,fn)=>keyboard[name]=fn},viewBox:{baseVal:{width:100}},getBoundingClientRect:()=>({width:100}),append(){},addEventListener:(name,fn)=>handlers[name]=fn,setPointerCapture(){},hasPointerCapture:()=>true,releasePointerCapture(){}};
  const controller=L.attach({surface,active:()=>true,geometry:()=>[{id:'line',points:[[2,5],[8,5]]}],selection:()=>['old'],commit:ids=>commits.push(ids),preview:ids=>previews.push(ids),operation:()=> 'replace',criterion:()=> 'majority',token:()=>token,point:e=>[e.clientX,e.clientY],requestFrame:()=>1,cancelFrame(){}});
  const emit=(name,id,x,y,extra={})=>handlers[name]({pointerId:id,button:0,clientX:x,clientY:y,preventDefault(){},stopPropagation(){},...extra});
  return {controller,commits,previews,emit,keyboard,changeToken:()=>token++};
}
function rectangle(ui,id=1){ui.emit('pointerdown',id,0,0);ui.emit('pointermove',id,10,0);ui.emit('pointermove',id,10,10);ui.emit('pointermove',id,0,10);}
test('lasso commits whole stroke IDs after a closed gesture',()=>{const ui=setup();rectangle(ui);ui.emit('pointerup',1,0,0);assert.deepEqual(ui.commits,[['line']]);});
test('cancel and Escape leave the prior selection untouched',()=>{const ui=setup();rectangle(ui);ui.emit('pointercancel',1,0,0);assert.equal(ui.commits.length,0);assert.equal(ui.previews.at(-1),null);rectangle(ui);ui.keyboard.keydown({code:'Escape',key:'Escape',preventDefault(){},stopPropagation(){}});assert.equal(ui.commits.length,0);});
test('a second pointer cannot replace an active lasso',()=>{const ui=setup();ui.emit('pointerdown',1,0,0);ui.emit('pointerdown',2,80,80);ui.emit('pointermove',1,10,0);ui.emit('pointermove',1,10,10);ui.emit('pointermove',1,0,10);ui.emit('pointerup',1,0,0);assert.deepEqual(ui.commits,[['line']]);});
test('a changed document cannot receive stale selection',()=>{const ui=setup();rectangle(ui);ui.changeToken();ui.emit('pointerup',1,0,0);assert.equal(ui.commits.length,0);});
test('Shift adds and Alt subtracts from the selection captured at gesture start',()=>{const ui=setup();ui.emit('pointerdown',1,0,0,{shiftKey:true});ui.emit('pointermove',1,10,0);ui.emit('pointermove',1,10,10);ui.emit('pointermove',1,0,10);ui.emit('pointerup',1,0,0);assert.deepEqual(ui.commits,[['old','line']]);});
