const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const source=['animation-timeline','animation-renderer','animation-preview'].map(name=>fs.readFileSync(require('node:path').join(__dirname,`../studio/static/${name}.js`),'utf8')).join('\n');
test('la vista previa pausa, reinicia y actualiza la geometria sin cambiar el dibujo',()=>{
  const nodes={};let now=0,nextId=0;const frames=new Map();
  function node(){return {hidden:false,style:{},handlers:{},children:[],classList:{add(){},remove(){}},setAttribute(){},addEventListener(name,fn){this.handlers[name]=fn},append(child){this.children.push(child)},replaceChildren(){this.children=[]},getBoundingClientRect(){return {left:0,top:0}},offsetWidth:200,offsetHeight:150,getTotalLength(){return 10}};}
  const panel=node();panel.querySelector=selector=>nodes[selector]||(nodes[selector]=node());
  const zone=node();zone.clientWidth=600;zone.clientHeight=400;zone.clientLeft=0;zone.clientTop=0;
  const path={hasAttribute:n=>n==='d',getAttribute:()=> 'M 0 0 L 10 0'};
  const document={createElement:()=>panel,createElementNS:()=>node()};
  const context=vm.createContext({document,DOMParser:class{parseFromString(){return {documentElement:{getAttribute:()=> '0 0 10 10'},querySelectorAll:()=>[path]}}},ResizeObserver:class{observe(){}},performance:{now:()=>now},requestAnimationFrame:fn=>{frames.set(++nextId,fn);return nextId},cancelAnimationFrame:id=>frames.delete(id)});
  vm.runInContext(source,context);let current='first',closed=0;
  const preview=context.AnimationPreview.attach(zone,{available:()=>true,source:()=>current,duration:()=>1000,onClose:()=>closed++});
  preview.show();assert.equal(panel.hidden,false);assert.equal(nodes['.preview-play'].textContent,'Pausar');assert.equal(frames.size,1);
  now=400;const step=frames.values().next().value;frames.clear();step(now);assert.equal(nodes.svg.children[0].style.strokeDashoffset,6);
  nodes['.preview-play'].handlers.click();assert.equal(frames.size,0);assert.equal(nodes['.preview-play'].textContent,'Reproducir');
  nodes['.preview-restart'].handlers.click();assert.equal(nodes.svg.children[0].style.strokeDashoffset,10);assert.equal(frames.size,1);
  current='second';preview.setSource(current);assert.equal(frames.size,0);assert.equal(nodes.svg.children.length,1);
  preview.close();assert.equal(panel.hidden,true);assert.equal(closed,1);
});
