const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '../studio/static/app.js'), 'utf8');

function setup(groups, rasterize) {
  const elements = {};
  function element(selector) {
    return elements[selector] ||= {value: selector === '#color-groups-inset' ? '2' : '48',
      disabled:false, textContent:'', addEventListener(_, fn) {this.click = fn;}};
  }
  const submissions = [], downloads = [];
  class Form {
    constructor() {this.data={};}
    append(name,value) {this.data[name]=value;}
  }
  const state = {file:{}, result:{mask_preview_png:'bWFzaw==',files:{'trazos.svg':{data:'c3Zn'}}},
    sequence:1,revision:1,packageName:'dibujo',width:90,height:70};
  const context = vm.createContext({state,colorGroups:groups,paintPackageBusy:false,paintExportBlocked:false,outerRevision:0,
    $:element,FormData:Form,Blob,atob,URL:{createObjectURL:()=> 'blob:zip',revokeObjectURL(){}},
    setTimeout(){},toast(){},editedColorSvg:()=>'<svg/>',rasterizeEditedColor:rasterize,
    animationColorIsReady:()=>!context.busy,animationColorUnavailableMessage:()=> 'Actualizando colores',
    download:(_,name)=>downloads.push(name),
    fetch:async (_, options)=>{submissions.push(options.body.data);return {ok:true,blob:async()=>new Blob(['zip'])};}});
  vm.runInContext(source.slice(source.indexOf("$('#download-paint-package')?.addEventListener"),
    source.indexOf('function setOuterExportReady(')),context);
  return {state,context,element,submissions,downloads};
}

test('el pintado solo envía la imagen simplificada si se ha editado la paleta',async()=>{
  const png=new Blob(['png'],{type:'image/png'});
  const unchanged=setup({inset:2,colors:{}},async()=>{throw Error('No debe rasterizar');});
  await unchanged.element('#download-paint-package').click();
  assert.equal(unchanged.submissions.length,1);
  assert.equal(unchanged.submissions[0].edited_color,undefined);
  const edited=setup({inset:2,colors:{'#ff8800':'#11aa55'}},async()=>png);
  await edited.element('#download-paint-package').click();
  assert.equal(edited.submissions[0].edited_color,png);
  assert.deepEqual(edited.downloads,['dibujo-pintado-por-capas.zip']);
});

test('el pintado no exporta el original mientras la primera transferencia espera revisión',async()=>{
  const app=setup(null,async()=>{});
  app.context.StudioEditor={paintExportBlocker:()=> 'Transferencia sin aplicar: 13 regiones por revisar.'};
  await app.element('#download-paint-package').click();
  assert.equal(app.submissions.length,0);
  assert.equal(app.element('#download-paint-package').disabled,true);
  assert.match(app.element('#paint-export-status').textContent,/13 regiones/);
  app.context.StudioEditor.paintExportBlocker=()=> '';
  app.context.syncPaintExport();
  assert.equal(app.element('#download-paint-package').disabled,false);
  await app.element('#download-paint-package').click();
  assert.equal(app.submissions.length,1);
});

test('el pintado envía el color aplicado y conserva el original como fuente de tinta',async()=>{
  const app=setup(null,async()=>{}),applied={};
  app.context.StudioEditor={paintExportBlocker:()=> '',processingSourceFile:()=>applied};
  await app.element('#download-paint-package').click();
  assert.equal(app.submissions[0].file,applied);
  assert.equal(app.submissions[0].ink_source,app.state.file);
});

test('no envía ni descarga una exportación si la paleta o el margen cambian durante la preparación',async()=>{
  let finish;
  const app=setup({inset:2,colors:{'#ff8800':'#11aa55'}},()=>new Promise(resolve=>finish=resolve));
  const request=app.element('#download-paint-package').click();
  app.element('#color-groups-inset').value='3';
  finish(new Blob(['png']));
  await request;
  assert.equal(app.submissions.length,0);
  assert.equal(app.downloads.length,0);
  assert.match(app.element('#paint-export-status').textContent,/cambió/);
});

test('el pintado conserva el color reparado aunque no se haya editado la paleta',async()=>{
  const app=setup(null,async()=>{throw Error('PNG already generated');});
  app.state.result.color_group_options={mask_edits:[{mode:'remove',size:12,points:[[10,10]]}]};
  app.state.result.files['color.png']={data:btoa('repaired color')};
  await app.element('#download-paint-package').click();
  assert.equal(await app.submissions[0].edited_color.text(),'repaired color');
});

test('el pintado rasteriza el color reparado en proyectos que generan solo SVG',async()=>{
  const png=new Blob(['repaired svg'],{type:'image/png'});
  const app=setup(null,async svg=>{assert.equal(svg,'<svg/>');return png;});
  app.state.result.color_group_options={mask_edits:[{mode:'remove',size:12,points:[[10,10]]}]};
  app.state.result.files['color.svg']={data:btoa('<svg/>')};
  await app.element('#download-paint-package').click();
  assert.equal(app.submissions[0].edited_color,png);
});
