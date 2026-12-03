const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../studio/static/app.js'), 'utf8');

test('la máscara usa los controles actuales y descarta respuestas anteriores', async () => {
  const fields=['threshold','auto-threshold','ink-mode','preprocessing','suppress-dark-texture','pupils'];
  const elements={};
  for(const id of fields) {
    const check=['auto-threshold','suppress-dark-texture'].includes(id);
    elements[`#${id}`]={type:check?'checkbox':'text',checked:false,value:'',disabled:false};
  }
  elements['#threshold'].value='90'; elements['#ink-mode'].value='neutral';
  elements['#preprocessing'].value='none'; elements['#pupils'].value='trace';
  for(const id of ['#threshold-value','#mask-threshold-help','#mask-live-status','#view-mask','#mask-analysis-overlay']) elements[id]={};
  const active={dataset:{view:'mask'}}, tasks=[], requests=[], revoked=[];
  class Form { constructor(){this.values={};} append(k,v){this.values[k]=v;} }
  const context=vm.createContext({
    state:{file:{name:'image.png'},sequence:1,width:20,height:10}, liveMaskFields:fields,
    maskLiveRequest:0,maskLiveTimer:null,maskLiveAbort:null,maskLiveUrl:null,
    $:s=>s==='.tab.active'?active:elements[s], FormData:Form,AbortController,
    setTimeout:fn=>{tasks.push(fn);return fn;},clearTimeout(){},
    fetch:(_url,options)=>new Promise(resolve=>requests.push({resolve,options})),
    strokeControlValues:()=>({'threshold':elements['#threshold'].value}),
    StrokePresets:{strokeRequestValues:v=>({threshold:v.threshold,ink_mode:elements['#ink-mode'].value,
      preprocessing:'none',suppress_dark_texture:false,pupils:'trace'})},
    blobUrl:value=>`blob:${value}`, URL:{revokeObjectURL:url=>revoked.push(url)}
  });
  const start=source.indexOf('function syncLiveMaskControls()');
  const end=source.indexOf('\nfor(const id of liveMaskFields) {',start);
  vm.runInContext(source.slice(start,end),context);
  context.syncLiveMaskControls();
  assert.match(elements['#mask-threshold-help'].textContent,/mayor/);
  context.scheduleLiveMask(); const first=tasks.shift()();
  assert.equal(elements['#mask-analysis-overlay'].hidden,false);
  assert.equal(requests[0].options.body.values.threshold,'90');
  elements['#threshold'].value='130'; context.syncLiveMaskControls();
  context.scheduleLiveMask(); const second=tasks.shift()();
  assert.equal(requests[0].options.signal.aborted,true);
  assert.equal(requests[1].options.body.values.threshold,'130');
  requests[0].resolve({ok:true,json:async()=>({mask_preview_png:'old',width:20,height:10})});
  await first; assert.equal(elements['#mask-analysis-overlay'].hidden,false);
  requests[1].resolve({ok:true,json:async()=>({mask_preview_png:'new',width:20,height:10})});
  await second; assert.equal(elements['#view-mask'].src,'blob:new');
  assert.equal(elements['#mask-analysis-overlay'].hidden,true);
  assert.match(elements['#mask-live-status'].textContent,/Generar capas/);
  assert.deepEqual(revoked,[]);
  context.scheduleLiveMask(); const failed=tasks.shift()();
  requests[2].resolve({ok:false,json:async()=>({detail:'Error de máscara'})});
  await failed; assert.equal(elements['#mask-analysis-overlay'].hidden,true);
  assert.equal(elements['#mask-live-status'].textContent,'Error de máscara');
  context.scheduleLiveMask(); assert.equal(elements['#mask-analysis-overlay'].hidden,false);
  context.cancelLiveMask(); assert.equal(elements['#mask-analysis-overlay'].hidden,true);
});

test('zoom de máscara mantiene el punto del cursor y respeta los límites', () => {
  const state={zoom:1}, offset={x:0,y:0}, center={x:300,y:200};
  const board={getBoundingClientRect:()=>({left:center.x+offset.x-100*state.zoom,top:center.y+offset.y-50*state.zoom,width:200*state.zoom,height:100*state.zoom})};
  const context=vm.createContext({state,maskZoomOffset:offset,$:()=>board,setZoom:v=>{state.zoom=v;}});
  const start=source.indexOf('function zoomMaskAtPoint('), end=source.indexOf('\nfunction fitCanvas()',start);
  vm.runInContext(source.slice(start,end),context);
  const point={x:360,y:225};
  context.zoomMaskAtPoint(point.x,point.y,1.5);
  assert.equal(center.x+offset.x+(point.x-center.x)*state.zoom,point.x);
  assert.equal(center.y+offset.y+(point.y-center.y)*state.zoom,point.y);
  context.zoomMaskAtPoint(point.x,point.y,10); assert.equal(state.zoom,2);
  context.zoomMaskAtPoint(point.x,point.y,0); assert.equal(state.zoom,.5);
});

test('los controles de selección de tinta existen una sola vez en Máscara', () => {
  const html=fs.readFileSync(path.join(__dirname,'../studio/static/index.html'),'utf8');
  const mask=html.slice(html.indexOf('id="mask-panel"'),html.indexOf('id="mask-analysis-overlay"'));
  const strokes=html.slice(html.indexOf('id="settings-strokes"'),html.indexOf('id="settings-color"'));
  for(const id of ['threshold','auto-threshold','ink-mode','preprocessing','suppress-dark-texture','pupils']) {
    assert.equal((html.match(new RegExp(`id="${id}"`,'g'))||[]).length,1,id);
    assert.ok(mask.includes(`id="${id}"`),id);
    assert.ok(!strokes.includes(`id="${id}"`),id);
  }
  assert.ok(strokes.includes('id="simplify"'));
});

test('un pincel con máscara base válida evita peticiones y cancela respuestas antiguas',()=>{
  let scheduled=0, aborted=0;
  const elements={'#mask-analysis-overlay':{hidden:false},'#mask-live-status':{}};
  const context=vm.createContext({
    state:{file:{},sequence:1},$:s=>s==='.tab.active'?{dataset:{view:'mask'}}:elements[s],
    maskLiveRequest:1,maskLiveTimer:1,maskLiveAbort:{abort(){aborted++;}},maskLiveUrl:null,
    StudioEditor:{refreshMaskPreview:()=>{elements['#mask-live-status'].textContent='Vista actualizada. Pulsa Generar capas para aplicar los ajustes.';return true;}},
    clearTimeout(){},setTimeout(){scheduled++;},
  });
  const start=source.indexOf('function cancelLiveMask()'),end=source.indexOf('\nfor(const id of liveMaskFields) {',start);
  vm.runInContext(source.slice(start,end),context);
  context.scheduleLiveMask();
  assert.equal(scheduled,0,'local brushing must not wait or contact the server');
  assert.equal(aborted,1);assert.equal(elements['#mask-analysis-overlay'].hidden,true);
  assert.match(elements['#mask-live-status'].textContent,/Vista actualizada/);
});

test('el editor comunica la máscara local vacía y restaura el estado al añadir tinta',()=>{
  const editor=fs.readFileSync(path.join(__dirname,'../studio/static/studio-editor.js'),'utf8');
  const status={}, pixels=new Uint8Array([0,0]);
  const localMask={pixels,render:()=>null};
  const file={};
  const context=vm.createContext({localMask,maskBaseFile:file,maskBaseKey:'v2',maskLoaded:false,
    processingSourceFile:()=>file,maskOptionsKey:()=> 'v2',painting:false,
    drawMaskPixels(){},doc:()=>({maskEdits:[]}),syncVisibility(){},$:()=>status});
  const start=editor.indexOf('  function refreshMaskPreview('),end=editor.indexOf('\n  function maskPreview(',start);
  vm.runInContext(editor.slice(start,end),context);
  assert.equal(context.refreshMaskPreview(),true);
  assert.match(status.textContent,/No se ha seleccionado tinta/);
  pixels[0]=1;
  assert.equal(context.refreshMaskPreview(),true);
  assert.match(status.textContent,/Vista actualizada/);
  context.maskOptionsKey=()=> 'classic';
  assert.equal(context.refreshMaskPreview(),false,'switching detector must invalidate the cached mask');
});
