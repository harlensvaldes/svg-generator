'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const shared=require('../studio/herramientas/trazos-deterministas/src/deletion-panel.js');
const merge=require('../studio/herramientas/trazos-deterministas/src/merge-panel.js');
function harness(){let ids=['a','b'],reverseIds=[],expected={documentId:'s:1',revision:0,fingerprint:'a'.repeat(64)},applied=0,resolve,finish;
 const api={getDocument:()=>({status:'ok',expected:{...expected}}),simulateMergeStrokes:r=>new Promise(done=>{resolve=()=>done({status:'simulated',impact:{mapping:{from:r.ids,to:'a'}}});}),mergeStrokes:r=>{applied++;assert.deepEqual(r.reverseIds,reverseIds);return new Promise(done=>{finish=()=>done({status:'applied'});});}};
 const c=merge.createController(()=>api,()=>ids,()=>reverseIds);return {c,resolve:()=>resolve(),finish:()=>finish(),select:x=>ids=x,reverse:x=>reverseIds=x,edit:()=>expected={...expected,revision:expected.revision+1},count:()=>applied};}
test('merge workflow reuses shared simulation and explicit application with reversal evidence',async()=>{assert.equal(typeof shared.attachWorkflow,'function');const h=harness();h.reverse(['b']);const p=h.c.simulate({});h.resolve();await p;assert.deepEqual(h.c.preview.reverseIds,['b']);assert.equal(h.count(),0);const applied=h.c.apply('r');assert.equal(h.c.phase,'applying');h.finish();assert.equal((await applied).status,'applied');assert.equal(h.count(),1);});
test('changing reversal, selection or expected invalidates a merge preview',async()=>{for(const change of [h=>h.reverse(['a']),h=>h.select(['a','c']),h=>h.edit()]){const h=harness(),p=h.c.simulate({});h.resolve();await p;change(h);assert.equal(h.c.canApply(),false);await assert.rejects(h.c.apply('r'),/simulación vigente/);assert.equal(h.count(),0);}});
test('merge requires exactly two selected strokes before contacting the service',async()=>{for(const ids of [[],['a'],['a','b','c']]){const h=harness();h.select(ids);await assert.rejects(h.c.simulate({}),/dos recorridos/);}});
test('late simulations and selection changes cannot replace a pending merge transaction',async()=>{const h=harness(),p=h.c.simulate({});h.c.cancel();h.resolve();assert.equal((await p).status,'discarded');const next=h.c.simulate({});h.resolve();await next;const applied=h.c.apply('r');h.select(['b','c']);h.c.refresh();assert.equal(h.c.busy,true);assert.equal(h.c.cancel(),false);await assert.rejects(h.c.simulate({}),/en curso/);h.finish();await applied;assert.equal(h.c.busy,false);});
test('turn policy is an explicit detached configuration choice and clearing it restores the strict default',()=>{const original={inkCells:4096},enabled=merge.withTurnPolicy(original,true);assert.deepEqual(enabled,{inkCells:4096,junctionPolicy:'round-opaque-explicit'});assert.deepEqual(original,{inkCells:4096});assert.deepEqual(merge.withTurnPolicy(enabled,false),original);});

test('merge UI configuration defaults to exact and validates proximity bounds before the service',async()=>{
 assert.deepEqual(merge.mergeConfig({inkCells:64}),{inkCells:64,mode:'exact',maxGap:1,maxTangentAngle:30,maxConnectorAngle:30,maxIntersectionChecks:20000});
 for(const config of [{mode:'automatic'},{maxGap:0},{maxGap:Infinity},{maxTangentAngle:-1},{maxConnectorAngle:181},{maxIntersectionChecks:0},{maxIntersectionChecks:1.5}]){
  let called=false;const c=merge.createController(()=>({getDocument:()=>({status:'ok',expected:{}}),simulateMergeStrokes:()=>{called=true;}}),()=>['a','b']);
  await assert.rejects(c.simulate(config),/Configuración/);assert.equal(called,false);
 }
 assert.equal(merge.mergeConfig({mode:'proximity',maxTangentAngle:0,maxConnectorAngle:180}).maxConnectorAngle,180);
});
test('merge preview captures detached tolerances and becomes stale when live mode or tolerances change',async()=>{
 for(const change of [c=>c.mode='exact',c=>c.maxGap=2,c=>c.maxTangentAngle=45,c=>c.maxConnectorAngle=10,c=>c.maxIntersectionChecks=10]){
  let config={mode:'proximity',maxGap:1,maxTangentAngle:30,maxConnectorAngle:30,maxIntersectionChecks:20000},request,resolve,applied=0;
  const api={getDocument:()=>({status:'ok',expected:{documentId:'s',revision:0,fingerprint:'f'}}),simulateMergeStrokes:r=>{request=r;return new Promise(done=>{resolve=()=>done({status:'simulated',impact:{}});});},mergeStrokes:()=>{applied++;}};
  const controller=merge.createController(()=>api,()=>['a','b'],()=>[],()=>config),pending=controller.simulate(config);resolve();await pending;assert.equal(controller.canApply(),true);
  change(config);assert.equal(request.config.mode,'proximity');assert.equal(request.config.maxGap,1);assert.equal(controller.canApply(),false);await assert.rejects(controller.apply('r'),/simulación vigente/);assert.equal(applied,0);
 }
});
test('merge impact distinguishes the actual mode, connector ink and unresolved geometry',()=>{
 const lines=merge.describeImpact({config:{mode:'proximity'},geometry:{mode:'exact',addedLength:0},connectorCoverage:{status:'partial',connectorInkArea:null,exclusiveInkArea:null},intersectionAssessment:{status:'unresolved'}}).join(' ');
 assert.match(lines,/Modalidad real: exacta/);assert.match(lines,/solicitada: proximidad/);
 const partial=merge.describeImpact({geometry:{mode:'proximity'},connectorCoverage:{status:'partial',connectorInkArea:null,exclusiveInkArea:null},intersectionAssessment:{status:'indeterminate'}}).join(' ');
 assert.match(partial,/PARCIAL/);assert.match(partial,/no disponible/);assert.match(partial,/indeterminate/);
 const proximity=merge.describeImpact({geometry:{mode:'proximity',addedLength:0.5,connector:{start:[1,2],end:[1.5,2],angles:{incoming:0,outgoing:5}}},connectorCoverage:{status:'complete',connectorInkArea:4,exclusiveInkArea:2}}).join(' ');
 assert.match(proximity,/0\.500 px/);assert.match(proximity,/4\.000 px²/);assert.match(proximity,/2\.000 px²/);assert.match(proximity,/\[1,2\]/);assert.match(proximity,/incoming/);
});
test('proximity partial evidence remains inspectable but cannot enable application',async()=>{
 for(const geometryMode of ['exact','proximity']){
  const c=merge.createController(()=>({getDocument:()=>({status:'ok',expected:{documentId:'s',revision:0,fingerprint:'f'}}),simulateMergeStrokes:async()=>({status:'simulated',impact:{geometry:{mode:geometryMode},coverage:{status:'partial'},connectorCoverage:{status:'partial'}}})}),()=>['a','b']);
  await c.simulate({mode:'proximity'});assert.equal(c.canInspect(),true);assert.equal(c.canApply(),geometryMode==='exact');
 }
});
test('proximity unresolved intersections cannot enable application even with complete coverage',async()=>{
 for(const status of ['clear','blocked','indeterminate']){
  const c=merge.createController(()=>({getDocument:()=>({status:'ok',expected:{documentId:'s',revision:0,fingerprint:'f'}}),simulateMergeStrokes:async()=>({status:'simulated',impact:{status:'complete',geometry:{mode:'proximity'},coverage:{status:'complete'},connectorCoverage:{status:'complete'},intersectionAssessment:{status}}})}),()=>['a','b']);
  await c.simulate({mode:'proximity'});assert.equal(c.canApply(),status==='clear');
 }
});
test('proximity missing overall evidence status is not treated as complete',async()=>{
 const c=merge.createController(()=>({getDocument:()=>({status:'ok',expected:{documentId:'s',revision:0,fingerprint:'f'}}),simulateMergeStrokes:async()=>({status:'simulated',impact:{geometry:{mode:'proximity'},coverage:{status:'complete'},connectorCoverage:{status:'complete'},intersectionAssessment:{status:'clear'}}})}),()=>['a','b']);
 await c.simulate({mode:'proximity'});assert.equal(c.canApply(),false);
});

class PanelElement {
 constructor(tag){this.tagName=tag;this.children=[];this.style={};this.attributes={};this.listeners={};this.value='';this.checked=false;this.disabled=false;this.textContent='';}
 append(...nodes){this.children.push(...nodes);}
 insertBefore(node,before){this.children.splice(this.children.indexOf(before),0,node);}
 replaceChildren(...nodes){this.children=[...nodes];}
 setAttribute(key,value){this.attributes[key]=value;}
 addEventListener(type,fn){(this.listeners[type]??=[]).push(fn);}
 dispatchEvent(event){for(const fn of this.listeners[event.type]||[])fn(event);return true;}
 querySelectorAll(selector){const result=[];for(const child of this.children){if(!(child instanceof PanelElement))continue;if(child.tagName===selector)result.push(child);result.push(...child.querySelectorAll(selector));}return result;}
 querySelector(selector){return this.querySelectorAll(selector)[0]||null;}
}
test('visible merge controls synchronize with JSON and require fresh simulation after tolerance edits',async()=>{
 const saved=global.document;global.document={createElement:tag=>new PanelElement(tag),createTextNode:text=>({textContent:text})};
 try{
  const container=new PanelElement('div'),requests=[],expected={documentId:'s',revision:0,fingerprint:'f'},api={getDocument:()=>({status:'ok',expected,history:{}}),simulateMergeStrokes:async r=>{requests.push(r);return {status:'simulated',impact:{status:'complete',geometry:{mode:r.config.mode},coverage:{status:'complete'},connectorCoverage:{status:'complete'},intersectionAssessment:{status:'clear'},renders:{}}};}};
  const panel=merge.attach(container,{api:()=>api,selection:()=>['a','b']}),get=label=>container.querySelectorAll('input').concat(container.querySelectorAll('select')).find(n=>n.attributes['aria-label']===label),config=container.querySelector('textarea');
  const mode=get('Modalidad de fusión'),gap=get('Separación máxima (px)'),tangent=get('Tolerancia de continuidad tangente (grados)'),connector=get('Tolerancia de dirección del conector (grados)');
  assert.equal(mode.value,'exact');assert.equal(gap.value,'1');assert.equal(tangent.min,'0');assert.equal(tangent.max,'180');assert.equal(connector.max,'180');
  mode.value='proximity';mode.dispatchEvent(new Event('change'));gap.value='0.5';gap.dispatchEvent(new Event('input'));
  const buttons=container.querySelectorAll('button'),simulate=buttons.find(b=>b.textContent==='Simular fusión'),apply=buttons.find(b=>b.textContent==='Aplicar fusión');
  await simulate.onclick();assert.equal(requests[0].config.mode,'proximity');assert.equal(requests[0].config.maxGap,0.5);assert.equal(apply.disabled,false);
  tangent.value='40';tangent.dispatchEvent(new Event('input'));assert.equal(apply.disabled,true);assert.equal(panel.impact,null);
  config.value=JSON.stringify({...JSON.parse(config.value),mode:'exact',maxGap:0.25,maxConnectorAngle:180,junctionPolicy:'round-opaque-explicit'});config.dispatchEvent(new Event('input'));
  assert.equal(mode.value,'exact');assert.equal(gap.value,'0.25');assert.equal(connector.value,'180');assert.equal(get('Evaluar unión redonda opaca con giro').checked,true);
  gap.value='0';gap.dispatchEvent(new Event('input'));await simulate.onclick();assert.equal(requests.length,1);assert.equal(apply.disabled,true);
 }finally{global.document=saved;}
});
test('native shared raster comparison never reads highlighted connector or isolated originals',async()=>{
 const saved={document:global.document,Image:global.Image,ImageData:global.ImageData,create:URL.createObjectURL,revoke:URL.revokeObjectURL},read=[];
 try{
  URL.createObjectURL=blob=>{read.push(blob);return 'blob:'+read.length;};URL.revokeObjectURL=()=>{};
  global.Image=class {async decode(){}};global.ImageData=class {constructor(pixels,width,height){Object.assign(this,{pixels,width,height});}};
  global.document={createElement:()=>({getContext:()=>({drawImage(){},getImageData:()=>({data:new Uint8ClampedArray([0,0,0,255])}),putImageData(){}}),toDataURL:()=> 'data:image/png;base64,test'})};
  const view=svg=>({svg,meta:{width:1,drawingHeight:1,frame:[0,0,1,1]}}),renders={before:view('<svg>native before</svg>'),after:view('<svg>native after</svg>')};
  for(const key of ['connector','originalA','originalB'])Object.defineProperty(renders,key,{get(){throw Error('highlighted/isolated diagnostic render must not enter native raster');}});
  const result=await shared.rasterViews(renders);assert.equal(result.changedPixels,0);assert.equal(read.length,2);assert.equal(await read[0].text(),renders.before.svg);assert.equal(await read[1].text(),renders.after.svg);
 }finally{global.document=saved.document;global.Image=saved.Image;global.ImageData=saved.ImageData;URL.createObjectURL=saved.create;URL.revokeObjectURL=saved.revoke;}
});
