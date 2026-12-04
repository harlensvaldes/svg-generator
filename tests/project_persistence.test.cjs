const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const {File}=require('node:buffer');
const source=fs.readFileSync(path.join(__dirname,'../studio/static/app.js'),'utf8');
const editorSource=fs.readFileSync(path.join(__dirname,'../studio/static/studio-editor.js'),'utf8');
// Small, self-contained v1 fixture: compatibility options intentionally absent.
const historical={format:'trazo-studio',version:1,source:{name:'pixel.png',type:'image/png',data:'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVQIHWP4z8DwHwAFgAI/ScLbtAAAAABJRU5ErkJggg=='},
  options:{threshold:'90','auto-threshold':false,'ink-mode':'magenta',preprocessing:'none','suppress-dark-texture':false,'stroke-width':'','outer-width':'',simplify:'3','min-path-length':'0','stroke-order':'proximity',pupils:'trace','color-format':'png','color-fill-under-ink':false,'color-smooth':false,shadows:false,strength:'65',spacing:'6','show-hand':true,'hand-size':'100'},
  result:null,colorEditor:null,ui:{view:'original',settingsTab:'strokes',zoom:1,checker:false,highlight:false,layers:{original:true,strokes:false,color:false,shadows:false}}};
const plain=value=>JSON.parse(JSON.stringify(value));

function fixture(storage=null){
  const elements=new Map(),events=new Map(),blobs=[];
  const checks=new Set(['auto-threshold','magenta-luminance-enabled','suppress-dark-texture','color-fill-under-ink','color-smooth','shadows','show-hand']);
  const get=id=>{if(!elements.has(id))elements.set(id,{id,type:checks.has(id)?'checkbox':'text',tagName:'INPUT',value:'',checked:false,disabled:false,
    dataset:{view:'original'},textContent:'Test',classList:{contains:()=>false,toggle(){}},getAttribute:()=>null,dispatchEvent(){}});return elements.get(id);};
  for(const [id,value] of Object.entries(historical.options)){const el=get(id);if(el.type==='checkbox')el.checked=value;else el.value=value;}
  get('settings').id='settings-tab-strokes';get('stroke-preset').value='custom';
  const document={getElementById:get,addEventListener:(name,fn)=>events.set(name,fn)};
  const state={file:new File(['x'],'test.png',{type:'image/png'}),sequence:0,revision:0,restoring:false,result:null,enabled:{original:true,strokes:false,color:false,shadows:false},zoom:1};
  const context=vm.createContext({document,state,window:{localStorage:storage},File,structuredClone,Uint8Array,atob,Blob,Event,console,
    $:selector=>get(selector==='.settings-tab[aria-selected="true"]'?'settings':selector.replace(/^#/,'')),
    StrokePresets:{normalizePresetUi:()=>({strokePreset:'custom',advancedOpen:false})},
    URL:{createObjectURL:blob=>{blobs.push(blob);return 'blob:test';},revokeObjectURL(){}},
    download(){},setTimeout(){},setDirty(){},markDirty(){state.revision++;},toast(){},colorGroups:null,colorGroupsBusy:false});
  vm.runInContext(source.slice(source.indexOf('const projectFields='),source.indexOf('function validateSvg(')),context);
  vm.runInContext(source.slice(source.indexOf('function validateProject('),source.indexOf('async function openProject(')),context);
  vm.runInContext("readBase64=async()=> 'eA==';",context);
  const project=plain(historical);project.result=null;delete project.editor;project.colorEditor=null;
  project.ui.view='original';
  return {context,get,state,project,blobs,events};
}

test('historical project validation leaves absent defaults and version data untouched',()=>{
  const {context,project}=fixture(),before=plain(project);
  context.validateProject(project);
  assert.deepEqual(project,before);
});

test('playback default absence survives; explicit default and reveal persist without DOM dependency',()=>{
 const {context,project,state}=fixture();context.restoreProjectOptions(project.options);context.rememberProject(project);
 assert.deepEqual(plain(context.getPlaybackSettings()),{microstrokes:'draw'});
 assert.equal(Object.hasOwn(context.projectOptions(),'animation-microstrokes'),false);
 context.setPlaybackSettings({microstrokes:'draw'});assert.equal(context.projectOptions()['animation-microstrokes'],'draw');assert.equal(state.revision,1);
 context.setPlaybackSettings({microstrokes:'reveal'});assert.equal(context.projectOptions()['animation-microstrokes'],'reveal');
 context.restoreProjectOptions(project.options);context.rememberProject(project);assert.equal(context.getPlaybackSettings().microstrokes,'draw');assert.equal(Object.hasOwn(context.projectOptions(),'animation-microstrokes'),false);
 for(const value of [null,'bad',false]){project.options['animation-microstrokes']=value;assert.throws(()=>context.validateProject(project),/ajustes/);}
 assert.throws(()=>context.setPlaybackSettings({microstrokes:'reveal',extra:true}));
});
test('new project preference defaults to reveal, persists locally, and never changes current projects',()=>{
 const records=new Map(),storage={getItem:k=>records.get(k)??null,setItem:(k,v)=>records.set(k,v)},f=fixture(storage),c=f.context;
 assert.deepEqual(plain(c.getNewPlaybackDefaults()),{microstrokes:'reveal'});c.resetProjectPersistence();assert.equal(c.getPlaybackSettings().microstrokes,'reveal');
 c.setPlaybackSettings({microstrokes:'draw'});const revision=f.state.revision;
 c.setNewPlaybackDefaults({microstrokes:'reveal'});assert.equal(c.getPlaybackSettings().microstrokes,'draw');assert.equal(f.state.revision,revision);
 c.setNewPlaybackDefaults({microstrokes:'draw'});assert.equal(c.getPlaybackSettings().microstrokes,'draw');assert.equal(f.state.revision,revision);
 const second=fixture(storage);assert.equal(second.context.getNewPlaybackDefaults().microstrokes,'draw');second.context.resetProjectPersistence();assert.equal(second.context.getPlaybackSettings().microstrokes,'draw');
 second.context.restoreProjectOptions(f.project.options);second.context.rememberProject(f.project);assert.equal(second.context.getPlaybackSettings().microstrokes,'draw');assert.equal(Object.hasOwn(second.context.projectOptions(),'animation-microstrokes'),false);
 second.context.setNewPlaybackDefaults({microstrokes:'reveal'});assert.equal(second.context.getPlaybackSettings().microstrokes,'draw');
 const explicit={...f.project.options,'animation-microstrokes':'reveal'};second.context.restoreProjectOptions(explicit);second.context.rememberProjectOptions(explicit);second.context.setNewPlaybackDefaults({microstrokes:'draw'});assert.equal(second.context.getPlaybackSettings().microstrokes,'reveal');assert.equal(second.context.projectOptions()['animation-microstrokes'],'reveal');
 for(const bad of [{},null,{microstrokes:'bad'},{microstrokes:'draw',other:1}])assert.throws(()=>c.setNewPlaybackDefaults(bad));
 const denied=fixture({getItem(){throw Error('denied');},setItem(){throw Error('denied');}});assert.equal(denied.context.getNewPlaybackDefaults().microstrokes,'reveal');denied.context.setNewPlaybackDefaults({microstrokes:'draw'});denied.context.resetProjectPersistence();assert.equal(denied.context.getPlaybackSettings().microstrokes,'draw');
});

test('an absent default stays absent through hydration and serialization',()=>{
  const {context,project,get}=fixture();
  // A previous session may have a different value. It is not a fallback.
  get('magenta-amplitude').value='59';
  context.restoreProjectOptions(project.options);
  context.rememberProject(project);
  assert.equal(get('magenta-amplitude').value,'15');
  assert.equal(get('magenta-luminance-enabled').checked,false);
  assert.deepEqual(plain(context.projectOptions()),project.options);
});

test('explicit default selection persists, restoration events do not',()=>{
  const {context,project,get,state}=fixture();
  context.restoreProjectOptions(project.options);context.rememberProject(project);
  state.restoring=true;context.trackProjectOption({target:get('magenta-minimum')});state.restoring=false;
  assert.equal(Object.hasOwn(context.projectOptions(),'magenta-minimum'),false);
  context.trackProjectOption({target:get('magenta-minimum')});
  assert.equal(context.projectOptions()['magenta-minimum'],'20');
});

test('programmatic preset edits persist and unchanged original spellings survive DOM normalization',()=>{
  const {context,project,get}=fixture();
  project.options.threshold='090';
  context.restoreProjectOptions(project.options);get('threshold').value='90';context.rememberProject(project);
  get('magenta-amplitude').value='22';
  assert.equal(context.projectOptions().threshold,'090');
  assert.equal(context.projectOptions()['magenta-amplitude'],'22');
});

test('present null and other invalid defaults remain invalid rather than becoming absent',()=>{
  const {context,project}=fixture();project.options['magenta-amplitude']=null;
  assert.throws(()=>context.validateProject(project),/ajustes/);
});

test('current projects and fresh images persist the complete current option set',()=>{
  const {context,project,get}=fixture();
  context.restoreProjectOptions(project.options);context.rememberProject(project);context.resetProjectPersistence();
  const options=context.projectOptions();
  assert.equal(options['magenta-amplitude'],'15');assert.equal(Object.keys(options).length,27);
  get('magenta-amplitude').value='16';assert.equal(context.projectOptions()['magenta-amplitude'],'16');
});

test('unknown JSON properties survive actual save assembly without replacing updated known fields',async()=>{
  const {context,project,blobs}=fixture();
  project.extension={custom:[1,{yes:true}]};project.source.extension={version:3};project.options['future-option']={nested:true};
  project.ui.extension='ui';project.ui.layers.future=false;
  project.editor={extension:{future:true},document:{old:true}};
  project.colorEditor={extension:'color',svg:'old'};
  context.colorGroups={svg:'new',inset:2,colors:{},regions:[]};
  context.document.getElementById('color-groups-inset').value='2';
  context.StudioEditor={serialize:()=>({version:1,document:{new:true},title:'Saved'}),serializeFlatColor:async()=>({current:true})};
  context.restoreProjectOptions(project.options);context.rememberProject(project);
  await context.saveProject();const saved=JSON.parse(await blobs[0].text());
  assert.deepEqual(saved.extension,project.extension);assert.deepEqual(saved.source.extension,project.source.extension);
  assert.deepEqual(saved.options,project.options);assert.equal(saved.ui.extension,'ui');assert.equal(saved.ui.layers.future,false);
  assert.deepEqual(saved.editor.extension,{future:true});assert.deepEqual(saved.editor.document,{new:true});
  assert.equal(saved.colorEditor.extension,'color');assert.equal(saved.colorEditor.svg,'new');
});

test('restoring historical version options replaces the persistence source without materializing defaults',()=>{
  const {context,project,get}=fixture();
  context.restoreProjectOptions(project.options);context.rememberProject(project);
  const versionOptions={...project.options,'future-version-option':{v:2}};delete versionOptions['stroke-order'];
  context.restoreProjectOptions(versionOptions);context.rememberProjectOptions(versionOptions);
  assert.equal(get('stroke-order').value,'proximity');
  assert.deepEqual(plain(context.projectOptions()),versionOptions);
});

test('runtime option signature stays stable when absent saved signatures fall back before remembering project or version options',()=>{
  const {context,project}=fixture();
  vm.runInContext(editorSource.slice(editorSource.indexOf('  function optionsKey('),editorSource.indexOf('  function maskPending(')),context);
  context.restoreProjectOptions(project.options);
  // restore()/restoreVersion() compute this fallback before installing provenance.
  const missingAppliedOptionsFallback=context.optionsKey();
  context.rememberProject(project);
  assert.equal(context.optionsKey(),missingAppliedOptionsFallback);
  const versionOptions={...project.options};delete versionOptions['stroke-order'];
  context.restoreProjectOptions(versionOptions);
  const versionFallback=context.optionsKey();
  context.rememberProjectOptions(versionOptions);
  assert.equal(context.optionsKey(),versionFallback);
  assert.equal(JSON.parse(context.optionsKey())['magenta-amplitude'],'15');
  assert.equal(Object.hasOwn(context.projectOptions(),'magenta-amplitude'),false);
  context.setPlaybackSettings({microstrokes:'reveal'});
  assert.equal(context.optionsKey(),versionFallback);
  assert.equal(context.projectOptions()['animation-microstrokes'],'reveal');
});

test('failed opening does not replace the persistence baseline',async()=>{
  const {context,project,get}=fixture();
  context.restoreProjectOptions(project.options);context.rememberProject(project);
  get('threshold').value='110';
  vm.runInContext(source.slice(source.indexOf('async function openProject('),source.indexOf("$('#save-project').addEventListener")),context);
  await context.openProject({size:1,text:async()=>'{broken'});
  assert.equal(context.projectOptions().threshold,'110');
});

test('loading a new image resets saved extensions only after successful replacement',()=>{
  const {context,project,get,state}=fixture();
  project.options['future-option']='previous';context.restoreProjectOptions(project.options);context.rememberProject(project);
  const probes=[];context.Image=class {constructor(){this.naturalWidth=10;this.naturalHeight=10;probes.push(this);}set src(value){this._src=value;}};
  Object.assign(context,{cancelJob(){},closeProcessing(){},revokeResults(){},fitCanvas(){},setView(){},markDirty(){}});
  vm.runInContext(source.slice(source.indexOf('function loadFile('),source.indexOf('function blobUrl(')),context);
  context.loadFile(new File(['x'],'new.png',{type:'image/png'}));
  assert.equal(context.projectOptions()['future-option'],'previous');
  probes[0].onload();
  assert.equal(Object.hasOwn(context.projectOptions(),'future-option'),false);
  assert.equal(state.file.name,'new.png');
});

test('version restore delegates option hydration and remembers its literal source',()=>{
  const calls=[],context=vm.createContext({workspace:{reset(){}},strokeInspector:null,restoring:false,state:{restoring:false},
    restoreProjectOptions:options=>calls.push(['restore',options]),rememberProjectOptions:options=>calls.push(['remember',options]),
    showResults(){},E:{clone:value=>value,history:()=>({})},selected:{clear(){}},title:{},restoreColor(){},optionsKey:()=>'',setMode(){},render(){},markDirty(){}});
  vm.runInContext(editorSource.slice(editorSource.indexOf('  function restoreVersion('),editorSource.indexOf('  function validateEditor(')),context);
  const options={threshold:'90'};context.restoreVersion({options,result:{},document:{},maskApplied:[],title:'Version',colorEditor:null});
  assert.deepEqual(calls,[['restore',options],['remember',options]]);
});
