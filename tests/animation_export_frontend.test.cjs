const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../studio/static/animation-export.js'), 'utf8');

test('el progreso visual se actualiza en cada paso y los anuncios se espacian',()=>{
  const progress={value:0},announcements=[];
  const status={set textContent(value){announcements.push(value);}};
  const context=vm.createContext({progress,status});
  vm.runInContext('let lastAnnouncedProgress=-1;\n'+source.slice(source.indexOf('  function update('),source.indexOf('  function gifFrame(')),context);
  for(let value=0;value<=100;value++) context.update(value,`Progreso ${value}`);
  assert.equal(progress.value,100);
  assert.deepEqual(announcements,Array.from({length:11},(_,i)=>`Progreso ${i*10}`));
});

test('el GIF comienza avanzado, completa los trazos y termina con color',()=>{
  const context=vm.createContext({});
  vm.runInContext(source.slice(source.indexOf('  function gifFrame('),source.indexOf('  async function loadColorImage(')),context);
  for(const count of [60,120,200]) {
    const frames=Array.from({length:count},(_,index)=>context.gifFrame(index,count,true));
    assert.ok(frames[0].drawing>0);assert.equal(frames[0].color,0);
    assert.equal(frames.at(-1).drawing,1);assert.equal(frames.at(-1).color,1);
    assert.ok(frames.some(frame=>frame.color>0&&frame.color<1));
    assert.ok(frames.every((frame,index)=>!index||frame.drawing>=frames[index-1].drawing));
    assert.ok(frames.filter(frame=>frame.color>0).every(frame=>frame.drawing===1));
    const noColor=context.gifFrame(count-1,count,false);
    assert.equal(noColor.drawing,1);assert.equal(noColor.color,0);
  }
});

test('el color aparece bajo los trazos y no tapa el contorno',()=>{
  const canvases=[], operations=[];
  function createCanvas(){
    const canvas={};const ctx={fillRect(){},clearRect(){},setTransform(){},setLineDash(){},stroke(){},save(){},restore(){},
      drawImage(image,...args){operations.push({image,alpha:this.globalAlpha,args});}};
    canvas.getContext=()=>ctx;canvases.push(canvas);return canvas;
  }
  const pathElement={getTotalLength:()=>20,getAttribute:key=>({d:'M 0 0 L 20 0',stroke:'#000','stroke-width':'2'}[key]),getPointAtLength:()=>({x:0,y:0})};
  const svg={viewBox:{baseVal:{x:0,y:0,width:100,height:80}},querySelectorAll:()=>[pathElement]};
  const elements={'#view-animation':svg,'#drawing-hand':{},'#hand-size':{value:'100'}};
  const color={name:'color'};
  const context=vm.createContext({$:key=>elements[key],getPlaybackSettings:()=>({microstrokes:'draw'}),StudioEditor:{playbackPasses:()=>({})},document:{createElement:createCanvas},Path2D:class {}});
  vm.runInContext(fs.readFileSync(path.join(__dirname,'../studio/static/animation-renderer.js'),'utf8'),context);
  vm.runInContext(source.slice(source.indexOf('  function dimensions('),source.indexOf('  const nextFrame')),context);
  const render=context.renderer(100,false,color);render.draw(1,.5);
  assert.equal(operations[0].image,color);assert.equal(operations[0].alpha,.5);
  assert.equal(operations[1].image,canvases[1]);
  assert.deepEqual(operations[0].args,[0,0,100,80]);
});

test('la exportación envía la duración elegida y los fotogramas del color',async()=>{
  const frames=[], calls=[];
  class FakeFormData {append(...args){frames.push(args);}}
  const context=vm.createContext({FormData:FakeFormData,check(){},asPng:async()=>new Blob(['frame']),
    nextFrame:async()=>{},update(){},fetch:async(_url,options)=>options?.method==='POST'?{ok:true,blob:async()=>new Blob(['gif'])}:{ok:true},Blob});
  vm.runInContext(source.slice(source.indexOf('  function gifFrame('),source.indexOf('  async function loadColorImage(')),context);
  vm.runInContext(source.slice(source.indexOf('  async function exportGif('),source.indexOf('  async function exportMp4(')),context);
  await context.exportGif({canvas:{},draw:(drawing,color)=>calls.push({drawing,color})},6,{},true);
  assert.equal(calls.length,60);assert.equal(frames.filter(entry=>entry[0]==='frames').length,60);
  assert.ok(calls[0].drawing>0);assert.equal(calls.at(-1).color,1);
});

test('cancelar interrumpe la carga de la capa de color',async()=>{
  class FakeImage {set src(value){this.url=value;}}
  const context=vm.createContext({Image:FakeImage,DOMException,check(signal){if(signal.aborted) throw new DOMException('Cancelado','AbortError');}});
  vm.runInContext(source.slice(source.indexOf('  async function loadColorImage('),source.indexOf('  async function exportGif(')),context);
  const controller=new AbortController();
  const pending=context.loadColorImage('blob:color',controller.signal);
  controller.abort();
  await assert.rejects(pending,error=>error.name==='AbortError');
});

test('el GIF descarta resultados si cambian proyecto, trazos o margen durante la exportación',()=>{
  const state={sequence:1,revision:2}; let ready=true;
  const context=vm.createContext({state,outerRevision:3,animationColorIsReady:()=>ready});
  vm.runInContext(source.slice(source.indexOf('  function checkGifSnapshot('),source.indexOf('  function update(')),context);
  const snapshot={sequence:1,revision:2,strokesRevision:3};
  assert.doesNotThrow(()=>context.checkGifSnapshot(snapshot));
  state.revision++;assert.throws(()=>context.checkGifSnapshot(snapshot),/proyecto cambió/);state.revision--;
  state.sequence++;assert.throws(()=>context.checkGifSnapshot(snapshot),/proyecto cambió/);state.sequence--;
  context.outerRevision++;assert.throws(()=>context.checkGifSnapshot(snapshot),/proyecto cambió/);context.outerRevision--;
  ready=false;assert.throws(()=>context.checkGifSnapshot(snapshot),/proyecto cambió/);
});
