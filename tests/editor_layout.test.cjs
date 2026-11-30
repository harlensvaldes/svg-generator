const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

const source = fs.readFileSync(path.join(__dirname, '../studio/static/app.js'), 'utf8');

test('los editores reservan espacio lateral o inferior según el ancho del lienzo', () => {
  const classes = new Set(), properties = {};
  const zone = {clientWidth:800, clientHeight:600,
    classList:{toggle:(name,on)=>on?classes.add(name):classes.delete(name)},
    style:{setProperty:(name,value)=>properties[name]=value}};
  const color = {hidden:false, offsetHeight:180}, mask = {hidden:true, offsetHeight:200};
  const artboard = {style:{}};
  const elements = {'#drop-zone':zone, '#color-groups-panel':color,
    '#mask-panel':mask, '#artboard':artboard};
  const context = vm.createContext({$:selector=>elements[selector],
    state:{width:400,height:600}, updateAnimationHandSize() {}});
  const start=source.indexOf('function fitCanvas()');
  const end=source.indexOf("window.addEventListener('resize'",start);
  vm.runInContext(source.slice(start,end),context);

  context.fitCanvas();
  assert.ok(classes.has('color-editor-docked'));
  assert.ok(!classes.has('color-editor-bottom'));
  assert.equal(properties['--editor-height'],'0px');
  assert.equal(parseFloat(artboard.style.height),540);

  zone.clientWidth=400;
  context.fitCanvas();
  assert.ok(!classes.has('color-editor-docked'));
  assert.ok(classes.has('color-editor-bottom'));
  assert.equal(properties['--editor-height'],'180px');
  assert.equal(parseFloat(artboard.style.height),378);

  color.hidden=true; mask.hidden=false;
  context.fitCanvas();
  assert.equal(properties['--editor-height'],'200px');
  assert.equal(parseFloat(artboard.style.height),360);

  mask.hidden=true;
  context.fitCanvas();
  assert.ok(!classes.has('color-editor-docked'));
  assert.ok(!classes.has('color-editor-bottom'));
  assert.equal(properties['--editor-height'],'0px');
  assert.equal(parseFloat(artboard.style.height),540);
});

test('al reorganizar el panel con zoom manual no se modifica el zoom', () => {
  const classes=new Set(), zone={clientWidth:400,classList:{toggle:(name,on)=>on?classes.add(name):classes.delete(name)},
    style:{setProperty(){}}};
  const elements={'#drop-zone':zone,'#color-groups-panel':{hidden:true},'#mask-panel':{hidden:false,offsetHeight:200}};
  const state={zoom:1.5};
  const context=vm.createContext({$:selector=>elements[selector],state});
  const start=source.indexOf('function updateEditorLayout()');
  const end=source.indexOf("window.addEventListener('resize'",start);
  vm.runInContext(source.slice(start,end),context);
  context.updateEditorLayout();
  assert.equal(state.zoom,1.5);
  assert.ok(classes.has('color-editor-bottom'));
});

test('en Studio la paleta del visor reserva espacio sin mover el panel de mascara',()=>{
  const classes=new Set(),props={};
  const zone={clientWidth:800,clientHeight:600,classList:{toggle:(name,on)=>on?classes.add(name):classes.delete(name)},style:{setProperty:(name,value)=>props[name]=value}};
  const results={hidden:false,offsetHeight:180},mask={hidden:false,offsetHeight:200},artboard={style:{}};
  const elements={'#drop-zone':zone,'#editor-color-results':results,'#mask-panel':mask,'#artboard':artboard};
  const context=vm.createContext({$:selector=>elements[selector],StudioEditor:{dockedInspector:true},state:{width:400,height:600},updateAnimationHandSize(){}});
  const start=source.indexOf('function fitCanvas()'),end=source.indexOf("window.addEventListener('resize'",start);
  vm.runInContext(source.slice(start,end),context);
  context.fitCanvas();assert.ok(classes.has('color-editor-docked'));assert.equal(props['--editor-height'],'0px');
  zone.clientWidth=400;context.fitCanvas();assert.ok(classes.has('color-editor-bottom'));assert.equal(props['--editor-height'],'180px');
  results.hidden=true;context.fitCanvas();assert.ok(!classes.has('color-editor-bottom'));assert.ok(!classes.has('color-editor-docked'));
});
