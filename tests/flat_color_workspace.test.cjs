const {test}=require('node:test');const assert=require('node:assert/strict');const S=require('../studio/static/flat-color-state.js');const W=require('../studio/static/flat-color-workspace.js');
const sketch='a'.repeat(64),reference='b'.repeat(64),hash='c'.repeat(64);const proposal={source_sha256:sketch,reference_sha256:reference,proposal_hash:hash,regions:[{id:'r000001'}],assignments:[{region_id:'r000001',status:'proposed',color:'#ffffff'}]};
function form(){return {values:{},append(key,value){this.values[key]=value}};}
test('la propuesta aplica directamente sus colores candidatos',async()=>{let request;const session=W.createSession({stateApi:S,fetcher:async(url,options)=>{request={url,options};return {ok:true,json:async()=>proposal}},makeForm:form});session.inputs({sketch:'source',reference:'ref'},{sketch,reference});assert.equal(await session.analyze(),true);assert.equal(request.options.body.values.sketch,'source');assert.equal(request.options.body.values.reference,'ref');assert.equal(session.snapshot().proposal.proposal_hash,hash);assert.equal(session.snapshot().decisions.r000001.status,'confirmed');assert.equal(S.canApply(session.snapshot()),true);});
test('respuestas atrasadas despues de cambiar referencia son descartadas',async()=>{let finish;const session=W.createSession({stateApi:S,fetcher:()=>new Promise(resolve=>{finish=resolve}),makeForm:form});session.inputs({sketch:'source',reference:'ref'},{sketch,reference});const running=session.analyze();session.inputs({sketch:'source',reference:'new'},{sketch,reference:'d'.repeat(64)});finish({ok:true,json:async()=>proposal});assert.equal(await running,false);assert.equal(session.snapshot().proposal,null);assert.equal(session.snapshot().pending,false);});
test('un error de red retira el indicador pendiente',async()=>{const session=W.createSession({stateApi:S,fetcher:async()=>{throw new Error('sin conexion')},makeForm:form});session.inputs({sketch:'source',reference:'ref'},{sketch,reference});await assert.rejects(session.analyze(),/sin conexion/);assert.equal(session.snapshot().pending,false);});

const {File}=require('node:buffer');const {createHash}=require('node:crypto');
const sha=async file=>createHash('sha256').update(Buffer.from(await file.arrayBuffer())).digest('hex');
const fromData=(data,name,type)=>new File([Buffer.from(data,'base64')],name,{type});
const encode=async file=>Buffer.from(await file.arrayBuffer()).toString('base64');
const image=(bytes,name='imagen.png')=>new File([bytes],name,{type:'image/png'});
const clone=value=>JSON.parse(JSON.stringify(value));
function deferred(){let resolve,reject;const promise=new Promise((yes,no)=>{resolve=yes;reject=no;});return {promise,resolve,reject};}
function fixture(overrides={}){
  const source=image('sketch','boceto.png'),ref=image('reference','referencia.png'),changes=[],events=[],requests=[];
  const model=W.createWorkspaceModel({stateApi:S,digest:sha,encodeFile:encode,fileFromData:fromData,decodeImage:async()=>({width:64,height:64,close(){}}),dimensions:()=>({width:64,height:64}),makeForm:form,
    fetcher:async(url,options)=>{requests.push({url,options});if(url.endsWith('/analyze'))return {ok:true,json:async()=>await makeProposal()};if(url.endsWith('/export'))return {ok:true,blob:async()=>new Blob(['zip'])};return {ok:true,json:async()=>({result_hash:'e'.repeat(64),composite_png:Buffer.from('applied').toString('base64'),report:{protected_pixels_changed:0,outside_allowed_pixels_changed:0}})};},
    onChange:(label,snapshot)=>{changes.push({label,snapshot});events.push('changed');},onApplied:()=>events.push('applied'),...overrides});
  async function makeProposal(){return {version:1,source_sha256:await sha(source),reference_sha256:await sha(ref),proposal_hash:'c'.repeat(64),region_map_png:'bWFw',regions:[{id:'r000001',area:100,editable_area:100},{id:'r000002',area:1,editable_area:1,tiny:true}],assignments:[{region_id:'r000001',status:'proposed',color:'#ffffff',candidates:[['#ffffff',1]],reasons:[]},{region_id:'r000002',status:'review',color:'#000000',candidates:[['#000000',1]],reasons:['insufficient_samples']}],transform:[[1,0,0],[0,1,0]]};}
  async function proposed(){await model.reset(source);await model.setReference(ref);await model.analyze();}
  function confirm(){model.decision({region_id:'r000002',color:'#000000',status:'confirmed'});}
  return {model,source,ref,changes,events,requests,makeProposal,proposed,confirm};
}

test('el pintado aplica automáticamente y bloquea la exportación de otra referencia',async()=>{
  const f=fixture();await f.model.reset(f.source);
  assert.equal(f.model.paintExportBlocker(),'');
  await f.model.setReference(f.ref);
  assert.match(f.model.paintExportBlocker(),/Proponer y aplicar colores/);
  await f.model.analyze();
  assert.match(f.model.paintExportBlocker(),/Actualiza las capas/);
  assert.equal(f.model.isApplied(),true);
  const reviewed=f.model.getSnapshot();
  await f.model.apply();
  assert.match(f.model.paintExportBlocker(),/Actualiza las capas/);
  f.model.generated();
  const generated=f.model.getSnapshot();
  assert.equal(f.model.paintExportBlocker(),'');
  await f.model.setReference(image('otra referencia'));
  assert.match(f.model.paintExportBlocker(),/Proponer y aplicar colores/);
  f.model.restoreSnapshot(reviewed);
  assert.match(f.model.paintExportBlocker(),/Actualiza las capas/);
  f.model.restoreSnapshot(generated);
  assert.equal(f.model.paintExportBlocker(),'');
  const reopened=fixture();await reopened.model.restore(await f.model.serialize(),f.source);
  assert.equal(reopened.model.paintExportBlocker(),'');
});
test('el mapa RGB de 24 bits conserva la identidad, incluido cero protegido',()=>{assert.equal(W.decodeRegionId([0,0,0]),0);assert.equal(W.decodeRegionId([0,1,0]),256);assert.equal(W.decodeRegionId([0,255,255]),65535);});
test('reset publica una revisión limpia inmediatamente y cargar referencia espera su hash',async()=>{
  const hashed=deferred(),f=fixture({digest:async file=>file.name==='boceto.png'?hashed.promise:sha(file)});const resetting=f.model.reset(f.source),empty=f.model.getSnapshot();assert.deepEqual(Object.keys(empty),['id']);
  const loading=f.model.setReference(f.ref);assert.equal(f.model.busy(),true);hashed.resolve(await sha(f.source));await resetting;assert.equal(await loading,true);assert.equal(f.model.state().sketchHash,await sha(f.source));assert.equal(f.model.busy(),false);assert.equal(f.changes.length,1);
});
test('el análisis renderiza candidatos automáticamente y permite corrección manual',async()=>{
  const f=fixture();await f.proposed();const state=f.model.state();assert.equal(state.decisions.r000001.color,'#ffffff');assert.equal(state.decisions.r000002.color,'#000000');assert.equal(f.model.isApplied(),true);f.confirm();
  assert.equal(await f.model.apply(),true);assert.notEqual(f.model.processingFile(),f.source);assert.equal(f.model.isPending(),true);assert.deepEqual(f.events.slice(-2),['changed','applied']);const req=f.requests.at(-1);assert.equal(req.url,'/api/flat-color/render');assert.equal(req.options.body.values.sketch,f.source);assert.equal(req.options.body.values.reference,f.ref);assert.equal(req.options.body.values.expected_proposal_hash,'c'.repeat(64));assert.equal(JSON.parse(req.options.body.values.decisions).length,2);
  f.model.generated();assert.equal(f.model.isPending(),false);assert.equal(await f.model.export(),true);assert.equal(f.requests.at(-1).url,'/api/flat-color/export');
});
test('cambiar referencia y cancelar conserva el último aplicado y el original intacto',async()=>{
  const f=fixture();await f.proposed();f.confirm();await f.model.apply();const file=f.model.processingFile(),applied=f.model.getSnapshot(),key=f.model.sourceRevision();await f.model.setReference(image('new reference'));assert.equal(f.model.state().proposal,null);assert.equal(f.model.processingFile(),file);assert.equal(f.model.sourceRevision(),key);f.model.cancel();assert.equal(f.model.processingFile(),file);assert.equal(await f.source.text(),'sketch');f.model.restoreSnapshot(applied);assert.equal(f.model.state().proposal.proposal_hash,'c'.repeat(64));assert.equal(f.model.processingFile(),file);
});
test('deshacer una aplicación restaura el origen sin eliminar activos del historial',async()=>{
  const f=fixture();await f.proposed();const previous=f.model.processingFile();f.confirm();const before=f.model.getSnapshot();await f.model.apply();const after=f.model.getSnapshot(),applied=f.model.processingFile();f.model.restoreSnapshot(before);assert.equal(f.model.processingFile(),previous);f.model.restoreSnapshot(after);assert.equal(f.model.processingFile(),applied);f.model.restoreSnapshot(null);assert.equal(f.model.processingFile(),f.source);assert.equal(f.model.hasSnapshot(after),true);assert.throws(()=>f.model.restoreSnapshot({id:'missing'}),/revisión/);
});
test('cancelar descarta una respuesta de render tardía sin perder la aplicación anterior',async()=>{
  const pending=deferred();let count=0;const f=fixture({fetcher:async(url)=>url.endsWith('analyze')?{ok:true,json:async()=>f.makeProposal()}:++count===1?{ok:true,json:async()=>({result_hash:'e'.repeat(64),composite_png:'YXBwbGllZA==',report:{protected_pixels_changed:0,outside_allowed_pixels_changed:0}})}:pending.promise});
  await f.proposed();const last=f.model.processingFile(),snapshot=f.model.getSnapshot();const request=f.model.apply();await new Promise(setImmediate);assert.equal(f.model.busy(),true);f.model.cancel();pending.resolve({ok:true,json:async()=>({result_hash:'f'.repeat(64),composite_png:'bmV3',report:{protected_pixels_changed:0,outside_allowed_pixels_changed:0}})});assert.equal(await request,false);assert.equal(f.model.processingFile(),last);assert.deepEqual(f.model.getSnapshot(),snapshot);assert.equal(f.model.busy(),false);
});
test('cambiar boceto durante análisis descarta toda respuesta de la entrada anterior',async()=>{
  const pending=deferred(),f=fixture({fetcher:()=>pending.promise});await f.model.reset(f.source);await f.model.setReference(f.ref);const request=f.model.analyze();await new Promise(setImmediate);const next=image('another sketch');await f.model.reset(next);pending.resolve({ok:true,json:async()=>f.makeProposal()});assert.equal(await request,false);assert.equal(f.model.processingFile(),next);assert.equal(f.model.state().proposal,null);
});
test('barreras y registro invalidan la propuesta con una acción reversible y límites',async()=>{
  const f=fixture();await f.proposed();const snapshot=f.model.getSnapshot();f.model.barriers([[[1,1],[63,63]]]);assert.equal(f.model.state().proposal,null);assert.deepEqual(f.model.state().barriers,[[[1,1],[63,63]]]);f.model.restoreSnapshot(snapshot);assert.ok(f.model.state().proposal);assert.throws(()=>f.model.barriers([[[1,1],[64,63]]]),/fuera/);f.model.changeOptions({palette_size:6,reference_to_sketch:[[.5,0,-12],[0,.5,20]]});assert.equal(f.model.state().proposal,null);assert.throws(()=>f.model.changeOptions({palette_size:12,reference_to_sketch:[[1,1,0],[0,1,0]]}),/referencia/);
});
test('serializar almacena los binarios y mapa una sola vez; reapertura conserva todas las revisiones',async()=>{
  const f=fixture();await f.proposed();const proposed=f.model.getSnapshot();f.confirm();await f.model.apply();const applied=f.model.getSnapshot();await f.model.setReference(f.ref);const saved=await f.model.serialize();assert.equal(Object.keys(saved.assets).length,2);assert.equal(Object.keys(saved.proposals).length,1);assert.equal(JSON.stringify(saved).split('region_map_png').length-1,1);assert.ok(Object.values(saved.records).every(r=>!('proposal'in r.state)));
  const reopened=fixture();assert.equal(await reopened.model.validate(saved,f.source,{width:64,height:64}),true);assert.equal(await reopened.model.restore(saved,f.source),true);assert.equal(reopened.model.hasSnapshot(proposed),true);assert.equal(reopened.model.hasSnapshot(applied),true);reopened.model.restoreSnapshot(applied);assert.equal(await reopened.model.processingFile().text(),'applied');reopened.model.restoreSnapshot(proposed);assert.equal(reopened.model.state().decisions.r000001.status,'confirmed');
});
test('una restauración corrupta se rechaza transaccionalmente sin sustituir el trabajo',async()=>{
  const f=fixture();await f.proposed();f.confirm();await f.model.apply();const snapshot=f.model.getSnapshot(),file=f.model.processingFile(),saved=await f.model.serialize(),bad=clone(saved);Object.values(bad.assets)[0].base64='Y29ycnVwdA==';await assert.rejects(f.model.restore(bad,f.source),/dañada/);assert.deepEqual(f.model.getSnapshot(),snapshot);assert.equal(f.model.processingFile(),file);const missing=clone(saved);missing.records[missing.current].state.proposalId='d'.repeat(64);await assert.rejects(f.model.validate(missing,f.source,{width:64,height:64}),/Falta una propuesta/);await assert.rejects(f.model.validate(saved,image('different'),{width:64,height:64}),/original/);
});
test('una referencia inválida conserva sesión y retira el indicador ocupado',async()=>{
  const f=fixture();await f.proposed();const snapshot=f.model.getSnapshot();await assert.rejects(f.model.setReference(new File(['svg'],'x.svg',{type:'image/svg+xml'})),/PNG o JPEG/);assert.deepEqual(f.model.getSnapshot(),snapshot);assert.equal(f.model.busy(),false);
});
test('las regiones sin píxeles editables quedan bloqueadas automáticamente',async()=>{
  const f=fixture({fetcher:async(url)=>url.endsWith('/analyze')?({ok:true,json:async()=>{const p=await f.makeProposal();p.regions[1].editable_area=0;p.assignments[1].color=null;p.assignments[1].reasons=['no_editable_pixels'];return p;}}):({ok:true,json:async()=>({result_hash:'e'.repeat(64),composite_png:Buffer.from('applied').toString('base64'),report:{protected_pixels_changed:0,outside_allowed_pixels_changed:0}})})});await f.proposed();assert.deepEqual(f.model.state().decisions.r000002,{region_id:'r000002',status:'locked',color:null});assert.equal(S.canApply(f.model.state()),true);
});
test('el modelo calcula SHA-256 real y restaura proyectos anteriores sin color',async()=>{
  const f=fixture({digest:undefined});await f.model.reset(f.source);await f.model.setReference(f.ref);const saved=await f.model.serialize();assert.equal(saved.sketchHash,await sha(f.source));assert.equal(Object.values(saved.assets)[0].sha256,await sha(f.ref));await f.model.restore(null,f.source);assert.equal(f.model.processingFile(),f.source);assert.equal(f.model.state().referenceHash,null);assert.equal(f.model.isPending(),false);
});
test('los identificadores de activos guardados y decisiones desconocidas se rechazan',async()=>{
  const f=fixture();await f.proposed();const saved=await f.model.serialize(),bad=clone(saved);bad.assets.__proto__={kind:'reference'};Object.defineProperty(bad.assets,'__proto__',{value:{kind:'reference'},enumerable:true});await assert.rejects(f.model.validate(bad,f.source,{width:64,height:64}),/imagen/);const unknown=clone(saved);unknown.records[unknown.current].state.decisions.r000003={region_id:'r000003',color:'#ffffff',status:'confirmed'};await assert.rejects(f.model.validate(unknown,f.source,{width:64,height:64}),/decision/);
});
test('la validación de muchas decisiones no clona el binario de la propuesta',()=>{
  const p={source_sha256:sketch,reference_sha256:reference,proposal_hash:hash,regions:[],assignments:[],get region_map_png(){throw new Error('No debe leer ni clonar el mapa');}};const state={...S.create(),sketchHash:sketch,referenceHash:reference,proposal:p};for(let n=1;n<=4000;n++){const id=`r${String(n).padStart(6,'0')}`;p.regions.push({id});p.assignments.push({region_id:id,color:'#ffffff',status:'proposed'});state.decisions[id]={region_id:id,color:'#ffffff',status:'confirmed'};}assert.equal(S.validate(state),true);
});
