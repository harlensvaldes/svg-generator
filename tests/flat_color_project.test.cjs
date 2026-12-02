const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../studio/static/studio-editor.js'),'utf8');
const projectCode=source.slice(source.indexOf('  function processingSourceFile('),source.indexOf('  function svg('));

function fixture(){
  const file={name:'boceto.png'},derived={name:'aplicado.png'},calls=[];
  const context=vm.createContext({state:{file},flatReady:Promise.resolve(),
    flatWorkspace:{processingFile:()=>derived,isPending:()=>true,restore:async(...args)=>{calls.push(args);return true;}},
    FlatColorWorkspace:{validate:async()=>true},calls});
  vm.runInContext(projectCode,context);
  return {context,file,derived,calls};
}

test('la fuente derivada conserva el archivo original y permite volver a él',()=>{
  const {context,file,derived}=fixture();assert.equal(context.processingSourceFile(),derived);assert.equal(context.state.file,file);
  context.flatWorkspace.processingFile=()=>null;assert.equal(context.processingSourceFile(),file);
});

test('aplicar color invalida previsualizaciones sin cambiar la selección de tinta',()=>{
  const inkMode={value:'all'},calls=[],context=vm.createContext({$:()=>inkMode,
    state:{file:{}},processingSourceFile:()=>({}),maskImageRequest:0,localMask:{},maskLoaded:true,maskBaseFile:{},colorGroupsRequest:0,colorGroupsBusy:true,
    colorGroupsAbort:{abort(){calls.push('abort');}},cancelLiveMask(){calls.push('mask');},setOuterExportReady(){},colorGroupsReady(){},syncStatus(){},syncVisibility(){},activeView:()=>'result'});
  vm.runInContext(source.slice(source.indexOf('  function flatSourceChanged('),source.indexOf('  flatWorkspace=FlatColorWorkspace.mount(')),context);
  context.flatSourceChanged();assert.equal(inkMode.value,'all');assert.equal(context.maskLoaded,false);assert.equal(context.colorGroupsBusy,false);assert.deepEqual(calls,['mask','abort']);
});

test('los proyectos anteriores abren sin transferencia y se rechazan revisiones huérfanas',async()=>{
  const {context,file}=fixture();await context.validateFlatColorProject({},file,{width:64,height:64});
  for(const editor of [{document:{flatColorSnapshot:{id:'missing'}},versions:[]},{document:{},versions:[{document:{flatColorSnapshot:{id:'missing'}}}]}]){
    await assert.rejects(context.validateFlatColorProject({editor},file,{width:64,height:64}),/Faltan los datos/);
  }
});

test('la apertura valida también las referencias de las versiones guardadas',async()=>{
  const {context,file}=fixture(),project={flatColor:{records:{current:{},previous:{}}},editor:{document:{flatColorSnapshot:{id:'current'}},versions:[{document:{flatColorSnapshot:{id:'previous'}}}]}};
  await context.validateFlatColorProject(project,file,{width:64,height:64});
  delete project.flatColor.records.previous;
  await assert.rejects(context.validateFlatColorProject(project,file,{width:64,height:64}),/Falta una versi/);
  context.FlatColorWorkspace.validate=async()=>{throw new Error('Imagen dañada');};
  await assert.rejects(context.validateFlatColorProject(project,file,{width:64,height:64}),/Imagen dañada/);
});

test('una restauración tardía no modifica la nueva imagen',async()=>{
  const {context,file,calls}=fixture();let finish;
  context.flatReady=new Promise(resolve=>{finish=resolve;});
  const restoring=context.restoreFlatColor({version:1},file);context.state.file={name:'nuevo.png'};finish();
  assert.equal(await restoring,false);assert.equal(calls.length,0);
});

test('el resultado de restauración se propaga al coordinador de apertura',async()=>{
  const {context,file,calls}=fixture();context.flatWorkspace.restore=async()=>false;
  assert.equal(await context.restoreFlatColor({},file),false);assert.equal(calls.length,0);
});

test('se impide exportar capas anteriores después de aplicar otro color',()=>{
  const messages=[],context=vm.createContext({flatColorPending:()=>true,toast:message=>messages.push(message),state:{result:{}},doc:()=>({strokes:[{}]}),maskPending:()=>false});
  vm.runInContext(source.slice(source.indexOf('  function canExport('),source.indexOf('  function exportSvg(')),context);
  assert.equal(context.canExport(),false);assert.match(messages[0],/Actualiza las capas/);
  context.flatColorPending=()=>false;assert.equal(context.canExport(),true);
});

test('restaurar una versión interna no entra en el flujo de generación',()=>{
  const context=vm.createContext({restoring:true,state:{restoring:false},animationPreview:{close(){throw new Error('La restauración no debe entrar en generación');}}});
  vm.runInContext(source.slice(source.indexOf('  function generated('),source.indexOf('  function restore(data,')),context);
  assert.doesNotThrow(()=>context.generated({}));
});

test('una generación real conserva su nueva revisión y el documento apunta a ella',()=>{
  const E=require('../studio/static/editor-document.js'),events=[];
  const context=vm.createContext({E,restoring:false,state:{restoring:false},animationPreview:{close(){}},workspace:{reset(){}},strokeInspector:{reset(){}},
    doc:()=>E.create(64,64),recordFromSvg:()=>[{id:'a',d:'M 1 1 L 20 20',width:2,color:'#000000',outer:false}],
    flatWorkspace:{generated(){events.push('generated');},getSnapshot:()=>({id:'snapshot-real-generation'})},pendingVersion:null,history:null,selected:new Set(),
    sourceStrokes:null,appliedMask:null,appliedOptions:null,lastSvg:null,maskLoaded:false,optionsKey:()=>'{generation}',setMode(){},render(){events.push('render');}});
  vm.runInContext(source.slice(source.indexOf('  function generated('),source.indexOf('  function restore(data,')),context);
  context.generated({width:64,height:64,files:{'trazos.svg':{data:'source'}}});
  assert.deepEqual(events,['generated','render']);assert.equal(context.history.present.flatColorSnapshot.id,'snapshot-real-generation');assert.equal(context.history.present.strokes.length,1);
  // Loading stored layers still hydrates strokes for legacy projects, without
  // creating a color record or disturbing existing snapshot references.
  events.length=0;context.state.restoring=true;context.flatWorkspace.getSnapshot=()=>({id:'snapshot-saved'});
  context.generated({width:64,height:64,files:{'trazos.svg':{data:'source'}}});
  assert.deepEqual(events,['render']);assert.equal(context.history.present.flatColorSnapshot.id,'snapshot-saved');assert.equal(context.history.present.strokes.length,1);
});
