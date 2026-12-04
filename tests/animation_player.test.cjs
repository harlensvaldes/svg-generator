const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const source=['animation-timeline','animation-renderer','animation-player'].map(name=>fs.readFileSync(require('node:path').join(__dirname,`../studio/static/${name}.js`),'utf8')).join('\n');

function fixture({color=true,hand=false,decode=()=>Promise.resolve(),pathIds=['a'],playback={microstrokes:'draw',passesById:{}}}={}){
  let now=0,id=0,released=0,errors=[];const frames=new Map(),nodes={};
  class Node{
    constructor(){this.style={setProperty(k,v){this[k]=v;}};this.handlers={};this.attrs={};this.children=[];this.open=false;this.value='0';}
    setAttribute(k,v){this.attrs[k]=v;}getAttribute(k){return this.attrs[k]??null;}hasAttribute(k){return k in this.attrs;}
    removeAttribute(k){delete this.attrs[k];}append(...els){this.children.push(...els);}replaceChildren(){this.children=[];}
    addEventListener(k,f){this.handlers[k]=f;}querySelector(k){return nodes[k]??=new Node();}
    showModal(){this.open=true;}close(){this.open=false;this.handlers.close?.();}getTotalLength(){return 100;}
    decode(){return decode();}
    getBoundingClientRect(){return {width:100,height:100};}getPointAtLength(n){return {x:n,y:0};}
  }
  const dialog=new Node(),paths=pathIds.map(id=>{const path=new Node();path.attrs={id,d:'M 0 0 L 100 0',stroke:'#000',fill:'none','stroke-width':'2'};return path;});
  const context=vm.createContext({document:{body:new Node(),createElement:()=>dialog,createElementNS:()=>new Node()},
    DOMParser:class{parseFromString(){return {documentElement:{getAttribute:()=> '0 0 100 100'},querySelectorAll:()=>paths};}},
    performance:{now:()=>now},requestAnimationFrame:f=>{frames.set(++id,f);return id;},cancelAnimationFrame:id=>frames.delete(id)});
  vm.runInContext(source,context);
  const player=context.AnimationPlayer.attach({available:()=>true,source:()=>'<svg/>',duration:()=>1000,
    playback:()=>playback,setPlaybackSettings:s=>{playback.microstrokes=s.microstrokes;player.refreshSettings();},
    color:()=>({url:color?'blob:color':null,release:()=>released++}),hand:()=>({enabled:hand,size:100}),onError:e=>errors.push(e),onProgress:()=>{}});
  return {player,dialog,nodes,frames,errors,released:()=>released,frame(t){now=t;const jobs=[...frames.values()];frames.clear();for(const f of jobs)f(t);}};
}

test('mode changes and pass-only changes replan at current progress through pause, seek and restart',async()=>{
 const playback={microstrokes:'draw',passesById:{m:'micro'}},f=fixture({hand:true,pathIds:['m','a'],playback});await f.player.show();f.frame(250);
 const paths=f.nodes.svg.children;assert.equal(paths[0].style.strokeDashoffset,50);assert.equal(paths[1].style.visibility,'hidden');
 const select=f.nodes['#animation-microstrokes'];select.value='reveal';select.handlers.change();
 assert.equal(paths[0].style.strokeDashoffset,0);assert.equal(paths[1].style.strokeDashoffset,75);assert.equal(f.nodes['.player-hand'].hidden,false);
 f.nodes['.player-play'].handlers.click();f.nodes['.player-seek'].value='500';f.nodes['.player-seek'].handlers.input();assert.equal(paths[1].style.strokeDashoffset,25);
 playback.passesById={a:'micro'};f.player.refreshSettings();assert.equal(paths[0].style.strokeDashoffset,25);assert.equal(paths[1].style.visibility,'hidden');
 f.nodes['.player-seek'].value='0';f.nodes['.player-seek'].handlers.input();assert.equal(paths[0].style.visibility,'hidden');assert.equal(f.nodes['.player-hand'].hidden,true);
 f.nodes['.player-restart'].handlers.click();f.frame(1250);assert.equal(paths[1].style.visibility,'visible');assert.equal(f.nodes['.player-hand'].hidden,true);assert.equal(f.nodes['.player-color'].style.opacity,'0');
 f.frame(1500);assert.equal(f.nodes['.player-color'].style.opacity,'0.5');
});
test('modal draws first, then fades color over exactly 500ms',async()=>{
  const f=fixture();await f.player.show();assert.equal(f.dialog.open,true);
  f.frame(999);assert.equal(Number(f.nodes['.player-color'].style.opacity),0);
  f.frame(1000);assert.equal(Number(f.nodes['.player-color'].style.opacity),0);
  assert.equal(f.nodes['svg'].children[0].style.strokeDashoffset,0);
  f.frame(1250);assert.equal(Number(f.nodes['.player-color'].style.opacity),.5);
  f.frame(1500);assert.equal(Number(f.nodes['.player-color'].style.opacity),1);assert.equal(f.frames.size,0);
});
test('pause during fade, resume, restart and close do not leak playback or color',async()=>{
  const f=fixture();await f.player.show();f.frame(1250);f.nodes['.player-play'].handlers.click();
  f.frame(2000);assert.equal(Number(f.nodes['.player-color'].style.opacity),.5);
  f.nodes['.player-play'].handlers.click();f.frame(2250);assert.equal(Number(f.nodes['.player-color'].style.opacity),1);
  f.nodes['.player-restart'].handlers.click();assert.equal(Number(f.nodes['.player-color'].style.opacity),0);
  f.player.close();assert.equal(f.frames.size,0);assert.equal(f.released(),1);assert.equal(f.dialog.open,false);
});
test('a drawing without color finishes without a fade',async()=>{
  const f=fixture({color:false});await f.player.show();f.frame(1000);assert.equal(f.frames.size,0);assert.equal(Number(f.nodes['.player-color'].style.opacity),0);
});
test('closing while color loads cannot restart the player',async()=>{
  let resolve;const f=fixture({decode:()=>new Promise(r=>resolve=r)});const opening=f.player.show();
  f.player.close();resolve();await opening;assert.equal(f.frames.size,0);assert.equal(f.dialog.open,false);assert.equal(f.released(),1);
});
test('color decode failures close the dialog and report the failure',async()=>{
  const f=fixture({decode:()=>Promise.reject(new Error('decode failed'))});await f.player.show();
  assert.equal(f.dialog.open,false);assert.equal(f.frames.size,0);assert.equal(f.released(),1);assert.equal(f.errors.length,1);
});
test('2x speed halves drawing time but keeps the full 500ms color fade',async()=>{
  const f=fixture();await f.player.show();f.nodes['[data-player-speed="2"]'].handlers.click();
  f.frame(500);assert.equal(Number(f.nodes['.player-color'].style.opacity),0);assert.equal(f.nodes['svg'].children[0].style.strokeDashoffset,0);
  f.frame(750);assert.equal(Number(f.nodes['.player-color'].style.opacity),.5);
  f.frame(1000);assert.equal(Number(f.nodes['.player-color'].style.opacity),1);
});
test('changing duration/speed preserves drawing progress and rejects invalid seconds',async()=>{
  const f=fixture();await f.player.show();f.frame(250);
  const field=f.nodes['.player-duration'];field.value='4';field.handlers.change();
  assert.equal(f.nodes['svg'].children[0].style.strokeDashoffset,75);
  f.nodes['[data-player-speed="5"]'].handlers.click();
  assert.equal(f.nodes['svg'].children[0].style.strokeDashoffset,75);
  field.value='';field.handlers.change();assert.equal(field.value,'4');
  field.value='2.5';field.handlers.change();assert.equal(field.value,'4');
  f.frame(850);assert.equal(f.nodes['svg'].children[0].style.strokeDashoffset,0);
  f.frame(1100);assert.equal(Number(f.nodes['.player-color'].style.opacity),.5);
});
test('existing drawing hand follows strokes and disappears before color reveal',async()=>{
  const f=fixture({hand:true});await f.player.show();f.frame(500);
  assert.equal(f.nodes['.player-hand'].hidden,false);assert.equal(f.nodes['.player-hand'].style.left,'50px');
  f.frame(1000);assert.equal(f.nodes['.player-hand'].hidden,true);
});

test('hand controls toggle and resize the hand without restarting playback',async()=>{
  const f=fixture({hand:true});await f.player.show();f.frame(500);
  f.nodes['.player-show-hand'].checked=false;f.nodes['.player-show-hand'].handlers.change();
  assert.equal(f.nodes['.player-hand'].hidden,true);assert.equal(f.nodes['.player-hand-size'].disabled,true);
  f.nodes['.player-show-hand'].checked=true;f.nodes['.player-show-hand'].handlers.change();
  f.nodes['.player-hand-size'].value='140';f.nodes['.player-hand-size'].handlers.input();
  assert.equal(f.nodes['.player-hand'].hidden,false);assert.ok(Math.abs(parseFloat(f.nodes['.player-hand'].style.height)-154)<.001);
  assert.equal(f.nodes['svg'].children[0].style.strokeDashoffset,50);
});

test('drawing duration excludes independently adjustable color fade',async()=>{
  const f=fixture();await f.player.show();
  const fade=f.nodes['.player-color-duration'];fade.value='2';fade.handlers.change();
  assert.equal(f.nodes['.player-total'].textContent,'Trazado: 1 s');
  f.frame(1000);assert.equal(Number(f.nodes['.player-color'].style.opacity),0);
  f.frame(2000);assert.equal(Number(f.nodes['.player-color'].style.opacity),.5);
  assert.equal(f.nodes['.player-clock'].textContent,'1 / 1 s');
  f.frame(3000);assert.equal(Number(f.nodes['.player-color'].style.opacity),1);
});
