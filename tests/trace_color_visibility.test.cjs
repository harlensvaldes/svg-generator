const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const source=fs.readFileSync(path.join(__dirname,'../studio/static/studio-editor.js'),'utf8');
function inspection(){
  const classes=new Set(),handlers={};
  const toggle={checked:true,disabled:false,addEventListener:(type,handler)=>handlers[type]=handler};
  const help={textContent:''};
  const elements={'#editor-show-color':toggle,'#editor-color-visibility-help':help};
  const context=vm.createContext({traceColorVisible:true,mode:'traces',view:'result',activeView:()=>context.view,
    state:{urls:{color:'blob:color'},enabled:{original:false,strokes:true,color:true,shadows:true},result:{files:{'color.png':{data:'original-pixels'},'trazos.svg':{data:'original-paths'}}}},
    artboard:{classList:{toggle:(name,value)=>value?classes.add(name):classes.delete(name)}},
    $:selector=>{assert.ok(elements[selector],`Unexpected element ${selector}`);return elements[selector];}});
  const start=source.indexOf('  function setTraceColorVisible(');
  if(start>=0)vm.runInContext(source.slice(start,source.indexOf('  function syncVisibility(',start)),context);
  function setVisible(value){assert.equal(typeof context.setTraceColorVisible,'function','Trazos debe tener una preferencia temporal de color');context.setTraceColorVisible(value);}
  return {context,toggle,help,classes,handlers,setVisible};
}

test('ocultar y mostrar el color de inspeccion no cambia capas ni recursos del proyecto',()=>{
  const ui=inspection(),before=JSON.stringify(ui.context.state);
  ui.setVisible(false);
  assert.equal(ui.classes.has('editor-hide-trace-color'),true);
  assert.equal(ui.toggle.checked,false);assert.equal(ui.toggle.disabled,false);
  assert.equal(JSON.stringify(ui.context.state),before);
  ui.setVisible(true);assert.equal(ui.classes.has('editor-hide-trace-color'),false);assert.equal(ui.toggle.checked,true);
  assert.equal(JSON.stringify(ui.context.state),before);
});

test('Color, original y animacion conservan su vista normal y Trazos recuerda la inspeccion',()=>{
  const ui=inspection();ui.setVisible(false);
  for(const [mode,view] of [['color','result'],['traces','original'],['traces','animation']]){
    ui.context.mode=mode;ui.context.view=view;ui.context.syncTraceColorVisibility();
    assert.equal(ui.classes.has('editor-hide-trace-color'),false);assert.equal(ui.toggle.disabled,true);
  }
  ui.context.mode='traces';ui.context.view='result';ui.context.syncTraceColorVisibility();
  assert.equal(ui.classes.has('editor-hide-trace-color'),true);assert.equal(ui.toggle.checked,false);
  assert.equal(ui.context.state.enabled.color,true);
});

test('el control explica una capa ausente u oculta globalmente y conserva la preferencia',()=>{
  const ui=inspection();ui.setVisible(false);ui.context.state.urls.color=null;ui.context.syncTraceColorVisibility();
  assert.equal(ui.toggle.disabled,true);assert.equal(ui.toggle.checked,false);assert.match(ui.help.textContent,/No hay capa de color/);
  ui.context.state.urls.color='blob:color';ui.context.state.enabled.color=false;ui.context.syncTraceColorVisibility();
  assert.equal(ui.toggle.disabled,true);assert.match(ui.help.textContent,/Capas/);
  ui.context.state.enabled.color=true;ui.context.syncTraceColorVisibility();
  assert.equal(ui.toggle.disabled,false);assert.equal(ui.toggle.checked,false);
});

test('el checkbox del panel aplica y revierte la preferencia temporal',()=>{
  const ui=inspection(),workspaceSource=fs.readFileSync(path.join(__dirname,'../studio/static/stroke-workspace.js'),'utf8');
  const handler=workspaceSource.split('\n').find(line=>line.includes("$('#editor-show-color').addEventListener('change'"));
  if(handler)vm.runInContext(handler,vm.createContext({$:ui.context.$,o:{setColorVisible:value=>ui.setVisible(value)}}));
  assert.equal(typeof ui.handlers.change,'function','El control del panel debe responder a su cambio');
  ui.handlers.change({target:{checked:false}});assert.equal(ui.classes.has('editor-hide-trace-color'),true);
  ui.handlers.change({target:{checked:true}});assert.equal(ui.classes.has('editor-hide-trace-color'),false);
});
