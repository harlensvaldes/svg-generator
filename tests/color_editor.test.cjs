const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../studio/static/app.js'), 'utf8');

class FakeElement {
  constructor() {this.children=[];this.handlers={};this.attributes={};this.classList={toggle(){}};this.style={};}
  setAttribute(name,value){this.attributes[name]=value;}
  addEventListener(name,callback){this.handlers[name]=callback;}
  append(...nodes){this.children.push(...nodes);}
  replaceChildren(){this.children=[];}
}
class FakePath {
  constructor(path){this.attrs={...path};}
  getAttribute(name){return this.attrs[name];}
  setAttribute(name,value){this.attrs[name]=value;}
}
class FakeParser {
  parseFromString(text){return {documentElement:{children:JSON.parse(text).map(p=>new FakePath(p))}};}
}
class FakeSerializer {
  serializeToString(doc){return JSON.stringify(doc.documentElement.children.map(p=>p.attrs));}
}
function encoded(paths){return Buffer.from(JSON.stringify(paths)).toString('base64');}

test('edita y restaura cada grupo sin modificar la geometría original',()=>{
  const elements={};
  for(const name of ['#download-edited-svg','#download-edited-png','#color-groups-inset','#color-groups-list','#color-groups-stats','#color-groups-results','#view-color-groups']) elements[name]=new FakeElement();
  elements['#color-groups-inset'].value='2';
  const original=[{fill:'#ff8800',d:'M 1 2 L 10 2 Z'},{fill:'#2277cc',d:'M 15 2 L 20 2 Z'}];
  const colorGroups={svg:encoded(original),inset:2,colors:{}};
  let dirty=0;
  let preview;
  const context=vm.createContext({colorGroups,colorGroupsBusy:false,colorGroupsPreview:null,selectedColorGroup:null,
    $:s=>s==='.tab.active'?{dataset:{view:'color-groups'}}:elements[s],
    document:{createElement:()=>new FakeElement()},DOMParser:FakeParser,XMLSerializer:FakeSerializer,
    atob:data=>Buffer.from(data,'base64').toString(),Blob,URL:{createObjectURL:blob=>{preview=blob;return `blob:test`;},revokeObjectURL(){}},
    syncColorPreview(){},markDirty:()=>dirty++});
  const code=source.slice(source.indexOf('function colorGroupsReady('),source.indexOf('async function analyzeColorGroups('));
  vm.runInContext(code,context);context.renderColorGroups();
  const rows=elements['#color-groups-list'].children;
  assert.equal(rows.length,2);
  const picker=rows[0].children[0];picker.value='#22aa55';picker.handlers.input();
  assert.equal(colorGroups.colors['#ff8800'],'#22aa55');
  let output=JSON.parse(context.editedColorSvg());
  assert.equal(output[0].fill,'#22aa55');assert.equal(output[0].d,original[0].d);
  assert.equal(output[1].fill,'#2277cc');
  // A different geometry from a margin recalculation keeps the chosen color.
  colorGroups.svg=encoded([{fill:'#ff8800',d:'M 3 4 L 8 4 Z'},{fill:'#2277cc',d:original[1].d}]);
  context.renderColorGroups();output=JSON.parse(context.editedColorSvg());
  assert.equal(output[0].fill,'#22aa55');assert.equal(output[0].d,'M 3 4 L 8 4 Z');
  elements['#color-groups-list'].children[0].children[2].handlers.click();
  assert.equal(colorGroups.colors['#ff8800'],undefined);
  assert.equal(JSON.parse(context.editedColorSvg())[0].fill,'#ff8800');
  assert.equal(dirty,2);
});

test('resalta el grupo seleccionado solo en la vista y permite deseleccionarlo',async()=>{
  const elements={};
  for(const name of ['#download-edited-svg','#download-edited-png','#color-groups-inset','#color-groups-list','#color-groups-stats','#color-groups-results','#view-color-groups']) elements[name]=new FakeElement();
  elements['#color-groups-inset'].value='2';
  const original=[{fill:'#ff8800',d:'M 1 2 L 10 2 Z'},{fill:'#2277cc',d:'M 15 2 L 20 2 Z'}];
  let preview;
  const context=vm.createContext({colorGroups:{svg:encoded(original),inset:2,colors:{'#ff8800':'#22aa55'}},colorGroupsBusy:false,colorGroupsPreview:null,selectedColorGroup:null,
    $:s=>s==='.tab.active'?{dataset:{view:'color-groups'}}:elements[s],document:{createElement:()=>new FakeElement()},
    DOMParser:FakeParser,XMLSerializer:FakeSerializer,atob:data=>Buffer.from(data,'base64').toString(),Blob,
    URL:{createObjectURL:blob=>{preview=blob;return 'blob:test';},revokeObjectURL(){}},syncColorPreview(){},markDirty(){}});
  vm.runInContext(source.slice(source.indexOf('function colorGroupsReady('),source.indexOf('async function analyzeColorGroups(')),context);
  context.renderColorGroups();
  const [first,second]=elements['#color-groups-list'].children;
  first.handlers.click({target:first.children[1]});
  let image=JSON.parse(await preview.text());
  assert.equal(image[0].fill,'#22aa55');assert.equal(image[0].stroke,'#b149ed');assert.equal(image[1].opacity,'0.2');
  assert.equal(first.children[1].attributes['aria-pressed'],'true');
  assert.equal(JSON.parse(context.editedColorSvg())[0].stroke,undefined);
  second.handlers.click({target:second.children[1]});
  image=JSON.parse(await preview.text());assert.equal(image[0].opacity,'0.2');assert.equal(image[1].stroke,'#b149ed');
  assert.equal(first.children[1].attributes['aria-pressed'],'false');
  second.handlers.click({target:second.children[1]});
  image=JSON.parse(await preview.text());assert.equal(image[0].opacity,undefined);assert.equal(image[1].stroke,undefined);
});

test('Resultado muestra el color simplificado respetando la visibilidad de la capa',()=>{
  const hidden={};
  const elements={
    '#view-color-groups':{classList:{toggle:(_,v)=>{hidden.groups=v;}}},
    '#view-color':{classList:{toggle:(_,v)=>{hidden.original=v;},add:()=>{hidden.original=true;}}}
  };
  const active={dataset:{view:'result'}};
  const context=vm.createContext({state:{enabled:{color:true}},colorGroups:{},$:s=>s==='.tab.active'?active:elements[s]});
  vm.runInContext(source.slice(source.indexOf('function syncColorPreview()'),source.indexOf('function syncResultBackground()')),context);
  context.syncColorPreview();assert.equal(hidden.groups,false);assert.equal(hidden.original,true);
  context.state.enabled.color=false;context.syncColorPreview();assert.equal(hidden.groups,true);assert.equal(hidden.original,true);
  context.state.enabled.color=true;context.colorGroups=null;context.syncColorPreview();assert.equal(hidden.groups,true);assert.equal(hidden.original,false);
  active.dataset.view='animation';context.syncColorPreview();assert.equal(hidden.groups,true);assert.equal(hidden.original,true);
});

test('la vista antigua de grupos abre Resultado con el editor visible',()=>{
  const elements={};const element=name=>elements[name]??=(new FakeElement());
  const tabs=['original','result','mask','animation'].map(view=>({dataset:{view},classList:{toggle(){}},setAttribute(){}}));
  const context=vm.createContext({state:{enabled:{},urls:{color:'c',strokes:'s'},restoring:true},colorEditorOpen:false,colorGroups:{},colorGroupsBusy:false,
    $:element,$$:()=>tabs,maskZoomOffset:{x:0,y:0},manualZoom:false,setZoom(){},stopAnimation(){},syncResultBackground(){},syncLayers(){},updateAnimationHandSize(){},fitCanvas(){},analyzeColorGroups(){}});
  vm.runInContext(source.slice(source.indexOf('function setView('),source.indexOf('function loadFile(')),context);
  context.setView('color-groups');
  assert.equal(context.colorEditorOpen,true);assert.equal(element('#color-groups-panel').hidden,false);
  assert.equal(element('#toggle-color-editor').attributes['aria-expanded'],'true');
  assert.equal(context.state.enabled.color,true);
});

test('abrir y cerrar el editor conserva Resultado y elimina el resaltado temporal',()=>{
  const elements={};const element=name=>elements[name]??=(new FakeElement());
  let renders=0;
  const context=vm.createContext({colorEditorOpen:false,selectedColorGroup:'#ff8800',colorGroups:{},colorGroupsBusy:false,
    $:s=>s==='.tab.active'?{dataset:{view:'result'}}:element(s),renderColorGroups:()=>renders++,fitCanvas(){},analyzeColorGroups(){}});
  vm.runInContext(source.slice(source.indexOf('function setColorEditorOpen('),source.indexOf("$('#toggle-color-editor').addEventListener")),context);
  context.setColorEditorOpen(true);assert.equal(element('#color-groups-panel').hidden,false);
  assert.equal(element('#toggle-color-editor').attributes['aria-expanded'],'true');
  context.setColorEditorOpen(false);assert.equal(element('#color-groups-panel').hidden,true);
  assert.equal(context.selectedColorGroup,null);assert.equal(renders,1);
  assert.equal(element('#toggle-color-editor').attributes['aria-expanded'],'false');
});

test('el análisis inicial solo comienza al pulsar Analizar colores',()=>{
  const elements={};const element=name=>elements[name]??=(new FakeElement());
  let analyses=0;
  const context=vm.createContext({state:{file:{},result:{},restoring:false,enabled:{},urls:{}},
    colorEditorOpen:false,selectedColorGroup:null,colorGroups:null,colorGroupsBusy:false,maskZoomOffset:{x:0,y:0},manualZoom:false,setZoom(){},
    $:s=>s==='.tab.active'?{dataset:{view:'result'}}:element(s),$$:()=>[],
    analyzeColorGroups:()=>analyses++,renderColorGroups(){},markDirty(){},stopAnimation(){},
    syncResultBackground(){},syncLayers(){},updateAnimationHandSize(){},fitCanvas(){}});
  vm.runInContext(source.slice(source.indexOf('function setView('),source.indexOf('function loadFile(')),context);
  vm.runInContext(source.slice(source.indexOf('function setColorEditorOpen('),source.indexOf("$('#toggle-color-editor').addEventListener")),context);
  vm.runInContext(source.slice(source.indexOf("$('#analyze-color-groups').addEventListener"),source.indexOf("$('#reset-color-groups').addEventListener")),context);
  context.setView('result');context.setColorEditorOpen(true);
  element('#color-groups-inset').handlers.change();
  assert.equal(analyses,0);
  element('#analyze-color-groups').handlers.click();assert.equal(analyses,1);
});

test('el indicador permanece visible hasta terminar el análisis más reciente y se oculta ante errores',async()=>{
  const elements={};const element=name=>elements[name]??=(new FakeElement());
  element('#color-groups-inset').value='2';
  const pending=[];
  class FakeFormData {append(){}}
  const context=vm.createContext({state:{file:{},result:{color_group_options:{}},sequence:1,width:100,height:80},
    colorGroups:null,colorGroupsRequest:0,colorGroupsBusy:false,colorGroupsAbort:null,colorGroupsTimer:null,
    $:element,document:{activeElement:null},FormData:FakeFormData,AbortController,clearTimeout(){},colorGroupsReady(){},validateSvg(){},renderColorGroups(){},markDirty(){},
    fetch:()=>new Promise((resolve,reject)=>pending.push({resolve,reject}))});
  vm.runInContext(source.slice(source.indexOf('async function requestColorGroups('),source.indexOf("$('#analyze-color-groups').addEventListener")),context);
  const first=context.analyzeColorGroups();
  assert.equal(element('#color-analysis-overlay').hidden,false);
  const second=context.analyzeColorGroups();
  pending[0].resolve({ok:true,json:async()=>({width:100,height:80,simplified:'first'})});await first;
  assert.equal(element('#color-analysis-overlay').hidden,false);
  pending[1].resolve({ok:true,json:async()=>({width:100,height:80,simplified:'second'})});await second;
  assert.equal(element('#color-analysis-overlay').hidden,true);
  assert.equal(context.colorGroups.svg,'second');
  const failed=context.analyzeColorGroups();assert.equal(element('#color-analysis-overlay').hidden,false);
  pending[2].reject(new Error('Error de prueba'));await failed;
  assert.equal(element('#color-analysis-overlay').hidden,true);
  assert.equal(element('#analyze-color-groups').hidden,false);
});

test('el análisis usa la tinta de las capas generadas y conserva compatibilidad con proyectos antiguos',async()=>{
  const elements={};const element=name=>elements[name]??=(new FakeElement());
  element('#color-groups-inset').value='2';
  const submissions=[];
  class FakeFormData {constructor(){this.values={};}append(key,value){this.values[key]=value;}}
  const context=vm.createContext({state:{file:{},result:{color_group_options:{smooth:false,ink_mode:'magenta'}},sequence:1,width:100,height:80},
    colorGroups:null,colorGroupsRequest:0,colorGroupsBusy:false,colorGroupsAbort:null,colorGroupsTimer:null,
    $:element,document:{activeElement:null},FormData:FakeFormData,AbortController,clearTimeout(){},colorGroupsReady(){},validateSvg(){},renderColorGroups(){},markDirty(){},
    fetch:async(_url,options)=>{submissions.push(options.body.values);return {ok:true,json:async()=>({width:100,height:80,simplified:'svg'})};}});
  vm.runInContext(source.slice(source.indexOf('async function requestColorGroups('),source.indexOf("$('#analyze-color-groups').addEventListener")),context);
  await context.analyzeColorGroups();assert.equal(submissions[0].ink_mode,'magenta');
  context.state.result.color_group_options={smooth:false};
  await context.analyzeColorGroups();assert.equal(submissions[1].ink_mode,'all');
});

test('analizar usa el color aplicado con la tinta original y exige regenerar primero',async()=>{
  const elements={},element=name=>elements[name]??=(new FakeElement()),original={},applied={},submissions=[],messages=[];
  element('#color-groups-inset').value='2';
  class FakeFormData {constructor(){this.values={};}append(key,value){this.values[key]=value;}}
  const editor={processingSourceFile:()=>applied,flatColorPending:()=>false};
  const context=vm.createContext({state:{file:original,result:{color_group_options:{smooth:false,ink_mode:'magenta'}},sequence:1,width:100,height:80},
    StudioEditor:editor,colorGroups:null,colorGroupsRequest:0,colorGroupsBusy:false,colorGroupsAbort:null,colorGroupsTimer:null,
    $:element,document:{activeElement:null},FormData:FakeFormData,AbortController,clearTimeout(){},colorGroupsReady(){},validateSvg(){},renderColorGroups(){},markDirty(){},toast:message=>messages.push(message),
    fetch:async(_url,options)=>{submissions.push(options.body.values);return {ok:true,json:async()=>({width:100,height:80,simplified:'svg'})};}});
  vm.runInContext(source.slice(source.indexOf('async function requestColorGroups('),source.indexOf("$('#analyze-color-groups').addEventListener")),context);
  await context.analyzeColorGroups();assert.equal(submissions[0].file,applied);assert.equal(submissions[0].ink_source,original);
  editor.flatColorPending=()=>true;await context.analyzeColorGroups();assert.equal(submissions.length,1);assert.match(messages[0],/Actualiza las capas/);
});

test('el modo magenta desactiva temporalmente el umbral y restaura sus ajustes al salir',()=>{
  const elements={'#ink-mode':{value:'neutral'},'#auto-threshold':{checked:true},'#threshold':{value:'90'},
    '#threshold-value':{},'#neutral-sensitivity-control':{},'#neutral-sensitivity':{value:'50'},'#neutral-sensitivity-value':{},'#magenta-sensitivity-control':{},'#magenta-sensitivity':{value:'50'},'#magenta-sensitivity-value':{},'#threshold-magenta-help':{},'#suppress-dark-texture':{checked:true},'#texture-magenta-help':{}};
  const context=vm.createContext({state:{result:null},$:name=>elements[name],updateTextureSuggestion(){}});
  vm.runInContext(source.slice(source.indexOf('function updateThresholdLabel()'),source.indexOf("$('#auto-threshold').addEventListener")),context);
  context.updateThresholdLabel();assert.equal(elements['#threshold'].disabled,true);
  assert.equal(elements['#auto-threshold'].disabled,false);assert.equal(elements['#threshold-value'].textContent,'Automático');
  elements['#ink-mode'].value='magenta';context.updateThresholdLabel();
  assert.equal(elements['#threshold'].disabled,true);assert.equal(elements['#auto-threshold'].disabled,true);
  assert.equal(elements['#auto-threshold'].checked,true);assert.equal(elements['#threshold-magenta-help'].hidden,false);
  assert.equal(elements['#suppress-dark-texture'].disabled,true);assert.equal(elements['#suppress-dark-texture'].checked,true);
  assert.equal(elements['#texture-magenta-help'].hidden,false);
  elements['#ink-mode'].value='all';context.updateThresholdLabel();
  assert.equal(elements['#auto-threshold'].disabled,false);assert.equal(elements['#threshold'].disabled,true);
  assert.equal(elements['#suppress-dark-texture'].disabled,false);assert.equal(elements['#suppress-dark-texture'].checked,true);
  assert.equal(elements['#texture-magenta-help'].hidden,true);
  assert.equal(elements['#threshold-value'].textContent,'Automático');
  elements['#auto-threshold'].checked=false;context.updateThresholdLabel();
  assert.equal(elements['#threshold'].disabled,false);assert.equal(elements['#threshold-value'].textContent,'90');
});

test('un margen pendiente impide descargar un resultado anterior',()=>{
  const elements={};for(const id of ['#download-edited-svg','#download-edited-png','#color-groups-inset']) elements[id]=new FakeElement();
  elements['#color-groups-inset'].value='3';
  const context=vm.createContext({colorGroups:{inset:2},colorGroupsBusy:false,$:s=>elements[s]});
  const code=source.slice(source.indexOf('function colorGroupsReady('),source.indexOf('function editedColorDocument('));
  vm.runInContext(code,context);context.colorGroupsReady(true);
  assert.equal(elements['#download-edited-svg'].disabled,true);
  assert.equal(elements['#download-edited-png'].disabled,true);
  elements['#color-groups-inset'].value='2';context.colorGroupsReady(true);
  assert.equal(elements['#download-edited-svg'].disabled,false);
});

test('el proyecto guarda el SVG base, los colores y el margen elegidos',async()=>{
  const elements={
    '#project-name':{textContent:'Mi paleta'},
    '#save-project':{disabled:false},'.tab.active':{dataset:{view:'color-groups'}},
    '.settings-tab[aria-selected="true"]':{id:'settings-tab-color'},
    '#artboard':{classList:{contains:()=>true}},'#highlight-outer':{checked:false},
    '#stroke-preset':{value:'cartoon'},'#stroke-advanced-toggle':{getAttribute:()=> 'false'},
    '#color-groups-inset':{value:'3'},'#color-groups-strokes':{checked:true},'#color-groups-above':{checked:true}
  };
  let saved,filename;
  const file={name:'sample.png',type:'image/png'};
  const state={file,sequence:4,revision:7,result:{package_name:'sample'},packageName:'sample',
               enabled:{original:false,strokes:true,color:false,shadows:false},zoom:1};
  const colorGroups={svg:'c3Zn',inset:3,colors:{'#ff8800':'#22aa55'},regions:[{original:'#ff8800',x:20,y:30,color:'#112233'}]};
  const context=vm.createContext({state,colorGroups,colorGroupsBusy:false,$:s=>elements[s],Blob,
    readBase64:async()=> 'aW1hZ2U=',projectOptions:()=>({}),projectLimit:128*1024*1024,
    URL:{createObjectURL:blob=>{saved=blob;return 'blob:project';},revokeObjectURL(){}},
    download(url,name){filename=name;},setTimeout(){},setDirty(){},toast:message=>{if(message!=='Proyecto guardado en Descargas.') throw Error(message);}});
  const code=source.slice(source.indexOf('function projectDownloadName('),source.indexOf('async function openProject('));
  vm.runInContext(code,context);await context.saveProject();
  const project=JSON.parse(await saved.text());
  assert.equal(project.ui.view,'color-groups');
  assert.equal(filename,'Mi paleta.trazo');assert.equal(project.source.name,'sample.png');
  assert.deepEqual(project.colorEditor,{svg:'c3Zn',inset:3,colors:{'#ff8800':'#22aa55'},regions:[{original:'#ff8800',x:20,y:30,color:'#112233'}],showStrokes:true,above:true});
});

test('abrir proyecto restaura el margen y la paleta sin regenerar geometría',async()=>{
  const editor={svg:'c3Zn',inset:3,colors:{'#ff8800':'#22aa55'},showStrokes:true,above:true};
  const project={result:{width:100,height:80},options:{},colorEditor:editor,
    ui:{view:'color-groups',settingsTab:'color',layers:{original:false,strokes:true,color:false,shadows:false},
        highlight:false,checker:true,zoom:1}};
  const elements={};
  const element=id=>elements[id]||(elements[id]={value:'',checked:false,disabled:false,dispatchEvent(){},
    classList:{toggle(){},contains(){return false;}}});
  const state={sequence:1,revision:1,enabled:{original:false,strokes:false,color:false,shadows:false},urls:{strokes:'blob:s'}};
  let rendered=0,openedView='';
  class FakeImage {constructor(){this.naturalWidth=100;this.naturalHeight=80;}set src(v){queueMicrotask(()=>this.onload());}}
  class FakeEvent {constructor(type){this.type=type;}}
  const context=vm.createContext({state,colorGroups:null,projectLimit:128*1024*1024,projectFields:[],structuredClone,
    validateProject:()=>({name:'sample.png'}),Image:FakeImage,Event:FakeEvent,queueMicrotask,
    URL:{createObjectURL:()=> 'blob:image',revokeObjectURL(){}},
    document:{getElementById:id=>element('#'+id)},$:s=>element(s),
    loadFile:(image,demo,callback)=>{state.file=image;return callback();},showResults(){},renderColorGroups(){rendered++;},
    StrokePresets:{normalizePresetUi:()=>({strokePreset:'cartoon',advancedOpen:false})},
    selectStrokePreset(){},setStrokeAdvanced(){},selectSettingsTab(){},setView:view=>{openedView=view;},
    renderOuterPreview(){},syncLayers(){},syncResultBackground(){},setZoom(){},setDirty(){},
    toast:message=>{if(message!=='Proyecto abierto.') throw Error(message);}});
  const code=source.slice(source.indexOf('async function openProject('),source.indexOf("$('#save-project').addEventListener"));
  vm.runInContext(source.slice(source.indexOf('const projectOptionDefaults='),source.indexOf('const projectLimit=')),context);
  vm.runInContext(source.slice(source.indexOf('function effectiveProjectOptions('),source.indexOf('function trackProjectOption(')),context);
  vm.runInContext(code,context);await context.openProject({size:1,text:async()=>JSON.stringify(project)});
  assert.equal(openedView,'color-groups');assert.equal(rendered,1);
  assert.equal(context.colorGroups.inset,3);
  assert.equal(context.colorGroups.colors['#ff8800'],'#22aa55');
  assert.equal(elements['#color-groups-inset'].value,'3');
});

test('acepta proyectos anteriores y valida la paleta guardada',()=>{
  const project={format:'trazo-studio',version:1,source:{name:'sample.png',type:'image/png',data:'YWJj'},options:{},
    ui:{view:'result',settingsTab:'color',zoom:1,checker:true,highlight:false,
        layers:{original:false,strokes:true,color:true,shadows:false}},
    result:{width:100,height:80,paths:1,outer_width_max:0,package_name:'sample',warnings:[],
            files:{'trazos.svg':{mime:'image/svg+xml',data:'c3Zn'}},zip:'UEsDBA=='}};
  class FakeFile {constructor(data,name,opts){this.name=name;this.type=opts.type;}}
  let validations=0;
  const context=vm.createContext({projectFields:[],document:{getElementById(){throw Error('inesperado');}},
    atob:data=>Buffer.from(data,'base64').toString('latin1'),File:FakeFile,
    StrokePresets:{normalizePresetUi(){}},validateSvg(){validations++;}});
  const code=source.slice(source.indexOf('function validateProject('),source.indexOf('async function saveProject()'));
  vm.runInContext(source.slice(source.indexOf('const projectOptionDefaults='),source.indexOf('const projectLimit=')),context);
  vm.runInContext(source.slice(source.indexOf('function effectiveProjectOptions('),source.indexOf('function readProjectControls(')),context);
  vm.runInContext(code,context);assert.equal(context.validateProject(project).name,'sample.png');
  project.ui.view='color-groups';
  project.colorEditor={svg:'c3Zn',inset:2,colors:{'#ff8800':'#22aa55'},showStrokes:true,above:false};
  assert.equal(context.validateProject(project).name,'sample.png');assert.equal(validations,3);
  project.colorEditor.colors['#ff8800']='url(evil)';
  assert.throws(()=>context.validateProject(project),/colores del proyecto/);
});

test('las descargas SVG y PNG usan el mismo SVG editado y el lienzo completo',async()=>{
  const elements={};
  for(const name of ['#download-edited-svg','#download-edited-png','#download-original-png','#download-edited-zip']) elements[name]=new FakeElement();
  const blobs=new Map(),downloads=[];let next=0,drawn;
  const svg='<svg viewBox="0 0 100 80"><path fill="#22aa55"/></svg>';
  const state={width:100,height:80,packageName:'sample',sequence:1,revision:2,urls:{}};
  class FakeImage {set src(value){this.url=value;queueMicrotask(()=>this.onload());}}
  const context=vm.createContext({state,colorGroups:{},colorGroupsBusy:false,editedColorSvg:()=>svg,
    $:name=>elements[name],Blob,Image:FakeImage,queueMicrotask,
    URL:{createObjectURL:blob=>{const key='blob:'+(++next);blobs.set(key,blob);return key;},revokeObjectURL(){}},
    document:{createElement:()=>({width:0,height:0,getContext(){return {drawImage:(img,x,y,w,h)=>{drawn={img,x,y,w,h};}};},
      toBlob:callback=>callback(new Blob(['png'],{type:'image/png'}))})},
    download:(url,name)=>downloads.push({url,name}),setTimeout(){},toast:message=>{throw Error(message);}});
  const code=source.slice(source.indexOf("$('#download-edited-svg').addEventListener"),source.indexOf('function setOuterExportReady('));
  vm.runInContext(code,context);elements['#download-edited-svg'].handlers.click();
  await elements['#download-edited-png'].handlers.click();
  assert.equal(downloads[0].name,'sample-color-simplificado.svg');
  assert.equal(downloads[1].name,'sample-color-simplificado.png');
  assert.equal(await blobs.get(downloads[0].url).text(),svg);
  assert.equal(await blobs.get(drawn.img.url).text(),svg);
  assert.deepEqual([drawn.x,drawn.y,drawn.w,drawn.h],[0,0,100,80]);
  assert.equal(blobs.get(downloads[1].url).type,'image/png');
});

test('el ZIP editado usa la paleta actual y descarta exportaciones obsoletas',async()=>{
  const elements={};
  for(const name of ['#download-edited-svg','#download-edited-png','#download-edited-zip','#color-groups-inset','#color-download-status','#download-all']) elements[name]=new FakeElement();
  elements['#color-groups-inset'].value='2';elements['#download-all'].disabled=false;
  const state={sequence:1,revision:1,result:{zip:Buffer.from('original zip').toString('base64')},width:100,height:80,packageName:'muestra'};
  const downloads=[],requests=[],messages=[];
  let resolvePng;
  const context=vm.createContext({state,colorGroups:{inset:2},colorGroupsBusy:false,colorPackageBusy:false,outerRevision:0,
    $:name=>elements[name],Blob,FormData,Uint8Array,atob:data=>Buffer.from(data,'base64').toString(),
    editedColorSvg:()=>'<svg>paleta editada</svg>',
    URL:{createObjectURL:blob=>{downloads.push({blob});return 'blob:zip';},revokeObjectURL(){}},
    download:(url,name)=>{downloads.at(-1).name=name;},setTimeout(){},toast:message=>messages.push(message),
    fetch:async(url,options)=>{requests.push({url,options});return {ok:true,blob:async()=>new Blob(['zip'])};}});
  vm.runInContext(source.slice(source.indexOf('function colorGroupsReady('),source.indexOf('function editedColorDocument(')),context);
  vm.runInContext(source.slice(source.indexOf('function editedExportSnapshot('),source.indexOf("$('#download-edited-zip').addEventListener")),context);
  context.rasterizeEditedColor=()=>new Promise(resolve=>{resolvePng=resolve;});
  const pending=context.exportEditedPackage();
  assert.equal(elements['#download-edited-zip'].disabled,true);
  state.revision++;
  resolvePng(new Blob(['png'],{type:'image/png'}));await pending;
  assert.equal(downloads.length,0);assert.equal(requests.length,0);assert.match(messages[0],/cambió/);
  context.rasterizeEditedColor=async()=>new Blob(['png'],{type:'image/png'});
  await context.exportEditedPackage();
  assert.equal(requests[0].url,'/api/export-edited');
  assert.equal(await requests[0].options.body.get('color_svg').text(),'<svg>paleta editada</svg>');
  assert.equal(await requests[0].options.body.get('color_png').text(),'png');
  assert.equal(downloads[0].name,'muestra-resultado-editado.zip');
  assert.equal(elements['#download-edited-zip'].disabled,false);
});
