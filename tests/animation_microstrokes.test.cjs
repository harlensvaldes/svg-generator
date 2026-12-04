const {test}=require('node:test');
const assert=require('node:assert/strict');
const R=require('../studio/static/animation-renderer.js');
const items=[{id:'m0',length:1},{id:'a',length:4},{id:'m1',length:1},{id:'m2',length:1},{id:'b',length:6},{id:'m3',length:1}];
const passesById={m0:'micro',m1:'micro',m2:'micro',m3:'micro'};
test('mixed reveal preserves sequence, redistributes drawing time and has no micro hand targets',()=>{
 const p=R.prepare(items,{microstrokes:'reveal',passesById});
 assert.deepEqual(p.sample(0).fractions,[1,0,0,0,0,0]);
 assert.deepEqual(p.sample(.4).fractions,[1,1,1,1,0,0]);
 assert.equal(p.sample(.7).active.index,4);assert.ok(Math.abs(p.sample(.7).active.distance-3)<1e-12);
 assert.deepEqual(p.sample(1).fractions,[1,1,1,1,1,1]);assert.equal(p.sample(1).active,null);
 assert.deepEqual(p.sample(0).fractions,[1,0,0,0,0,0]);
});
test('all micro fallback retains cumulative event positions, with no hand',()=>{
 const p=R.prepare([{id:'x',length:1},{id:'y',length:3}],{microstrokes:'reveal',passesById:{x:'micro',y:'micro'}});
 assert.deepEqual(p.sample(0),{fractions:[1,0],active:null});assert.deepEqual(p.sample(.25),{fractions:[1,1],active:null});
});
test('draw is the unchanged default; reveal without classified micro is identical',()=>{
 for(const progress of [0,.001,.1,.4,.7,1])assert.deepEqual(R.prepare(items).sample(progress),R.prepare(items,{microstrokes:'reveal'}).sample(progress));
 assert.equal(R.prepare(items,{passesById}).sample(.01).active.index,0);
 assert.deepEqual(R.prepare([]).sample(.5),{fractions:[],active:null});
});
test('SVG and Canvas share reveal fractions and backward seeking; same SVG can change mode and classification',()=>{
 const vm=require('node:vm'),fs=require('node:fs');
 class Path{
  constructor(attrs={}){this.attrs=attrs;this.style={};}getAttribute(k){return this.attrs[k]??null;}hasAttribute(k){return k in this.attrs;}setAttribute(k,v){this.attrs[k]=v;}
  getTotalLength(){return 10;}getPointAtLength(distance){return {x:distance,y:0};}
 }
 const original=['m','a','n','b','last'].map(id=>new Path({id,d:'M0 0L10 0',stroke:'#123456','stroke-width':'2',fill:'none'}));
 const contexts=[];const document={createElementNS:()=>new Path(),createElement:()=>{const ops=[],ctx={ops,setTransform(){},clearRect(){ops.length=0;},fillRect(){},setLineDash(v){this.dash=v;},stroke(shape){ops.push({shape,offset:this.lineDashOffset});},save(){},restore(){},drawImage(){}};contexts.push(ctx);return {getContext:()=>ctx};}};
 const context=vm.createContext({document,DOMParser:class{parseFromString(){return {documentElement:{getAttribute:()=> '0 0 10 10'},querySelectorAll:()=>original};}},Path2D:class{constructor(d){this.d=d;}}});
 vm.runInContext(fs.readFileSync(require('node:path').join(__dirname,'../studio/static/animation-renderer.js'),'utf8'),context);
 const drawing={children:[],setAttribute(){},append(p){this.children.push(p);},replaceChildren(){this.children=[];}},hand={style:{}},color={style:{}},stage={getBoundingClientRect:()=>({width:100,height:100})};
 const opts={microstrokes:'reveal',passesById:{m:'micro',n:'micro',last:'micro'}};
 const dom=context.AnimationRenderer.create({drawing,hand,color,stage});dom.load('<svg/>',opts);
 const canvas=context.AnimationRenderer.createCanvas({svg:{viewBox:{baseVal:{x:0,y:0,width:10,height:10}},querySelectorAll:()=>original},width:100,height:100,...opts});
 for(const progress of [0,.2,.5,.75,1,.1,0]){
  const a=dom.render({drawingProgress:progress,colorProgress:.5},{enabled:true}),b=canvas.draw(progress,.5);
  assert.deepEqual(JSON.parse(JSON.stringify(a)),JSON.parse(JSON.stringify(b)));
  drawing.children.forEach((p,i)=>{assert.equal(p.style.visibility,a.fractions[i]>0?'visible':'hidden');assert.equal(p.style.strokeDashoffset,10*(1-a.fractions[i]));});
  assert.equal(contexts[1].ops.length,a.fractions.filter(f=>f>0).length);assert.equal(hand.hidden,!a.active);assert.equal(color.style.opacity,'0.5');
 }
 dom.configure({microstrokes:'draw',passesById:opts.passesById});assert.equal(dom.render({drawingProgress:.1}).fractions[0],.5);
 dom.configure({microstrokes:'reveal',passesById:{a:'micro'}});assert.deepEqual(JSON.parse(JSON.stringify(dom.render({drawingProgress:0}).fractions)),[0,0,0,0,0]);
});
