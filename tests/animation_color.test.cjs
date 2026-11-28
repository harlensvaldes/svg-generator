const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(require('node:path').join(__dirname, '../studio/static/app.js'), 'utf8');
const code = source.slice(source.indexOf('function stopAnimation()'), source.indexOf("$('#show-hand').addEventListener"));

function animation(color = true) {
  let callback;
  const classes = new Set();
  const artboard = {classList:{add:v=>classes.add(v), remove:v=>classes.delete(v), contains:v=>classes.has(v)}};
  const hand = {classList:{add(){}, remove(){}}, style:{}};
  const button = {textContent:''};
  const path = {style:{}, getTotalLength:()=>100, getPointAtLength:()=>({x:0,y:0})};
  const svg = {querySelectorAll:()=>[path], viewBox:{baseVal:{width:100,height:100}}};
  const els = {'#artboard':artboard,'#drawing-hand':hand,'#play-animation':button,'#view-animation':svg,'#show-hand':{checked:false}};
  const context = vm.createContext({$:(s)=>els[s], state:{urls:{color:color?'blob:color':null}},
    animationFrame:0,animationPaths:[],animationStarted:0,animationDuration:1000,
    cancelAnimationFrame(){},requestAnimationFrame(f){callback=f;return 1;},performance:{now:()=>0},toast(){}});
  vm.runInContext(code,context);
  return {context, classes, frame:t=>callback(t), button};
}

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
