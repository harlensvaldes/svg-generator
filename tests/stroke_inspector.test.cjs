const test=require('node:test'),assert=require('node:assert/strict');
const E=require('../studio/static/editor-document.js');
const kit=require('../studio/herramientas/trazos-deterministas/src/index.js').create(E);
const {createReader}=require('../studio/static/stroke-inspector.js');
function fixture(){const d=E.create(100,100);d.strokes=[{id:'stroke-0001',d:'M 1 2 L 10 20',width:2,color:'#000000',outer:false,zone:null,pass:'main'}];return E.validate(d);}
test('active inventory is read-only, cached by content, refreshed after same-object edits and undo',()=>{
 const d=fixture(),before=JSON.stringify(d),r=createReader(kit,()=>d);const first=r.read();
 assert.equal(r.read(),first);assert.equal(r.builds,1);assert.equal(JSON.stringify(d),before);
 d.strokes[0].pass='detail';assert.equal(r.read().strokes[0].pass,'detail');assert.equal(r.builds,2);
 d.strokes[0].pass='main';assert.equal(r.read().strokes[0].pass,'main');assert.equal(r.builds,3);
});
test('incoherent captures retry twice then reject instead of serving prior inventory',()=>{
 let unstable=false,n=0;const a=fixture(),b=fixture();b.strokes[0].width=3;
 const r=createReader(kit,()=>unstable?(++n%2?a:b):a);r.read();unstable=true;
 assert.throws(()=>r.read(),/coherente/);assert.equal(n,4);
 unstable=false;assert.equal(r.read().strokes[0].width,2);
});
test('invalid active references are reported and never presented as valid inventory',()=>{
 const d=fixture(),r=createReader(kit,()=>d);r.read();d.strokes[0].zone='missing';assert.throws(()=>r.read());
});
test('shared renderer exposes its existing label layer for the Studio canvas',()=>{
 const inventory=kit.inspector.inspect(kit.project.read(fixture()));
 const result=kit.render.view(inventory,{labels:'all',labelText:'id'});
 assert.match(result.svg,/<g data-trazos-labels="true">/);assert.match(result.svg,/stroke-0001<\/text>/);
});
