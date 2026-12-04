const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(require('node:path').join(__dirname, '../studio/static/app.js'), 'utf8');
const code = source.slice(source.indexOf('function stopAnimation()'), source.indexOf("$('#show-hand').addEventListener"));

function animation(color = true) {
  let callback,frameId=0;
  const classes = new Set();
  const artboard = {classList:{add:v=>classes.add(v), remove:v=>classes.delete(v), contains:v=>classes.has(v)}};
  const hand = {classList:{add(){}, remove(){},toggle(){}}, style:{}};
  const button = {textContent:''};
  const path = {setAttribute(){},hasAttribute:k=>k==='d',getAttribute:k=>k==='d'?'M 0 0 L 100 0':null,style:{}, getTotalLength:()=>100, getPointAtLength:()=>({x:0,y:0})};
  const svg = {setAttribute(){},append(){},replaceChildren(){},querySelectorAll:()=>[path], viewBox:{baseVal:{width:100,height:100}}};
  const colorElement = {removeAttribute(){}};
  const els = {'#artboard':artboard,'#drawing-hand':hand,'#play-animation':button,'#view-animation':svg,'#show-hand':{checked:false},'#animation-color':colorElement};
  const context = vm.createContext({$:(s)=>els[s], state:{urls:{color:color?'blob:color':null}},
    getPlaybackSettings:()=>({microstrokes:'draw'}),StudioEditor:{playbackPasses:()=>({})},XMLSerializer:class{serializeToString(){return '<svg/>';}},DOMParser:class{parseFromString(){return {documentElement:{getAttribute:()=> '0 0 100 100'},querySelectorAll:()=>[path]};}},document:{createElementNS:()=>path},animationFrame:0,animationPaths:[],animationStarted:0,animationDuration:1000,animationColorSnapshot:null,
    animationColorIsReady:()=>true,animationColorUnavailableMessage:()=> 'Espera la actualización del margen.',syncAnimationColor(){context.animationColorSnapshot={url:context.state.urls.color,release(){}};},
    cancelAnimationFrame(id){if(id===frameId)callback=null;},requestAnimationFrame(f){callback=f;return ++frameId;},performance:{now:()=>0},toast(){}});
  vm.runInContext(fs.readFileSync(require('node:path').join(__dirname,'../studio/static/animation-renderer.js'),'utf8')+'\n'+code,context);
  return {context, classes, frame:t=>{const next=callback;callback=null;if(next)next(t);}, button};
}

test('completion callback runs after the last stroke and is canceled with playback',()=>{
  const a=animation();let completed=0;a.context.playAnimation(()=>completed++);a.frame(500);assert.equal(completed,0);a.frame(1000);assert.equal(completed,1);
  a.context.playAnimation(()=>completed++);a.frame(500);a.context.stopAnimation();a.frame(1000);assert.equal(completed,1);
});

test('ordinary playback click events do not become completion callbacks',()=>{
  const a=animation();a.context.playAnimation({type:'click'});assert.doesNotThrow(()=>a.frame(1000));
});

test('el color aparece tras terminar los trazos y se oculta al reiniciar',()=>{
  const a=animation(); a.context.playAnimation(); a.frame(500);
  assert.equal(a.classes.has('reveal-animation-color'),false);
  a.frame(1000); assert.equal(a.classes.has('reveal-animation-color'),true);
  assert.equal(a.button.textContent,'Reproducir dibujo');
  a.context.playAnimation(); assert.equal(a.classes.has('reveal-animation-color'),false);
  a.frame(1000); a.context.stopAnimation(); assert.equal(a.classes.has('reveal-animation-color'),false);
});

test('la animación termina sin mostrar color si no existe capa',()=>{
  const a=animation(false); a.context.playAnimation(); a.frame(1000);
  assert.equal(a.classes.has('reveal-animation-color'),false);
});

test('un margen pendiente detiene la animación y descarta el color anterior',()=>{
  const a=animation(); let released=false, notice='';
  a.context.animationColorSnapshot={url:'blob:anterior',release(){released=true;}};
  a.context.animationColorIsReady=()=>false; a.context.toast=value=>{notice=value;};
  a.context.playAnimation();
  assert.equal(released,true); assert.equal(a.context.animationColorSnapshot,null);
  assert.match(notice,/margen/); assert.equal(a.classes.has('reveal-animation-color'),false);
});

test('la animación usa una copia limpia de la paleta y no un grupo resaltado',async()=>{
  const originals=[{fill:'#ff8800',d:'M 1 1 Z'},{fill:'#2277cc',d:'M 2 2 Z'}];
  class Element {
    constructor(attrs){this.attrs={...attrs};}
    getAttribute(name){return this.attrs[name];}
    setAttribute(name,value){this.attrs[name]=value;}
  }
  class Parser {parseFromString(value){return {documentElement:{children:JSON.parse(value).map(attrs=>new Element(attrs))}};}}
  class Serializer {serializeToString(doc){return JSON.stringify(doc.documentElement.children.map(path=>path.attrs));}}
  const blobs=[], revoked=[];
  const urls={createObjectURL(blob){blobs.push(blob);return `blob:${blobs.length}`;},revokeObjectURL(url){revoked.push(url);}};
  const inset={value:'2'}, image={src:'',removeAttribute(){this.src='';}};
  const context=vm.createContext({DOMParser:Parser,XMLSerializer:Serializer,atob,
    Blob,URL:urls,$:s=>s==='#color-groups-inset'?inset:image,
    state:{urls:{color:'blob:original'}},colorGroups:null,colorGroupsBusy:false,animationColorSnapshot:null,
    selectedColorGroup:'#ff8800'});
  const functions=source.slice(source.indexOf('function editedColorDocument()'),source.indexOf('function updateColorGroupsPreview()'));
  vm.runInContext(functions,context);
  let snap=context.snapshotAnimationColor();assert.equal(snap.url,'blob:original');snap.release();
  context.colorGroups={svg:Buffer.from(JSON.stringify(originals)).toString('base64'),inset:2,colors:{'#ff8800':'#11aa22'}};
  snap=context.snapshotAnimationColor();
  assert.deepEqual(JSON.parse(await blobs[0].text()),[{fill:'#11aa22',d:'M 1 1 Z'},originals[1]]);
  snap.release();assert.deepEqual(revoked,['blob:1']);
  context.syncAnimationColor();assert.equal(image.src,'blob:2');
  context.syncAnimationColor();assert.equal(image.src,'blob:3');assert.ok(revoked.includes('blob:2'));
  inset.value='3';assert.throws(()=>context.snapshotAnimationColor(),/margen/);
  inset.value='2';context.colorGroupsBusy=true;assert.throws(()=>context.snapshotAnimationColor(),/margen/);
});
