'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const E=require('../studio/static/editor-document.js');
const O=require('../studio/static/structured-organization.js');
const {toolkit}=require('../studio/herramientas/trazos-deterministas/src/node.js');
const kit=toolkit();
function drawing(){const d=E.create(100,80);d.strokes=['a','b','c'].map((id,i)=>({id,d:`M ${i} 0 L ${i+10} 20`,width:i+1,color:'#123456',outer:false,custom:{keep:id}}));d.protected={mask:'keep'};return E.validate(d);}
function harness(initial=drawing(),hooks={}){
  let history=E.history(initial),revision=0,selection=[],dirty=false,rendered=0;
  const adapter={read:()=>history.present,scope:()=>history,revision:()=>revision,available:()=>true,
    commit:(next,label)=>E.commit(history,label,next),afterCommit:()=>{revision++;dirty=true;rendered++;},select:ids=>{selection=[...ids];},selection:()=>[...selection],historyInfo:()=>({past:history.past.length,future:history.future.length,limit:history.limit}),...hooks};
  const api=O.create(E,kit,adapter,'test-session');
  return {api,adapter,get history(){return history;},get revision(){return revision;},get dirty(){return dirty;},get rendered(){return rendered;},
    request:(operations,id='req')=>({requestId:id,expected:api.getDocument().expected,operations}),
    undo:()=>{if(E.undo(history))revision++;},redo:()=>{if(E.redo(history))revision++;},replace:()=>{history=E.history(history.present);},
    human:()=>{E.commit(history,'Human',E.setPass(history.present,['a'],'main'));revision++;}};
}
test('diagnostic queries preserve document/history and reject obsolete evidence',async()=>{
 const h=harness(),before=JSON.stringify(h.history),r=await h.api.diagnose({maxPairs:5});assert.equal(r.status,'ok');assert.equal(JSON.stringify(h.history),before);assert.equal(h.revision,0);assert.equal(h.dirty,false);
 const results=h.api.diagnosticResults();assert.equal(results.status,'ok');assert.deepEqual(results.report,r.report);
 assert.equal((await h.api.diagnose([])).status,'rejected');r.expected.revision=999;assert.equal(h.api.diagnosticResults().status,'ok');
 r.report.status='forged';r.report.findings.length=0;assert.deepEqual(h.api.diagnosticResults().report,results.report);assert.equal(h.api.diagnosticResults({unknown:true}).status,'rejected');
 assert.equal(h.api.compareGeometry({a:'a',b:'b'}).status,'ok');
 h.human();assert.equal(h.api.diagnosticResults().status,'rejected');
});
test('discovery advertises actual strict schemas and separates effects',()=>{
  const c=O.capabilities();assert.equal(c.contract,1);assert.equal(c.methods.query.effect,'read');assert.equal(c.methods.select.effect,'selection');assert.equal(c.methods.applyOrganization.effect,'document');
  for(const type of ['renameGroup','renameZone','deleteZone','addGroupMembers','removeGroupMembers','setZoneMembers','pruneEmpty','permute'])assert.ok(c.operations[type]);
  c.operations.permute=null;assert.ok(O.capabilities().operations.permute);assert.equal(c.requestRegistry.persistent,false);
});
test('playback settings use strict configuration contract with no document transaction',()=>{
 let mode='draw',writes=0;const h=harness(drawing(),{getPlaybackSettings:()=>({microstrokes:mode}),setPlaybackSettings:s=>{mode=s.microstrokes;writes++;return {microstrokes:mode};}}),before=JSON.stringify(h.history);
 assert.equal(O.capabilities().methods.setPlaybackSettings.effect,'configuration');
 assert.deepEqual(h.api.getPlaybackSettings(),{status:'ok',settings:{microstrokes:'draw'}});
 assert.deepEqual(h.api.setPlaybackSettings({microstrokes:'reveal'}),{status:'ok',settings:{microstrokes:'reveal'}});
 for(const input of [null,{},[],{microstrokes:'bad'},{microstrokes:'draw',extra:1}])assert.equal(h.api.setPlaybackSettings(input).status,'rejected');
 assert.equal(writes,1);assert.equal(JSON.stringify(h.history),before);assert.equal(h.dirty,false);
});
test('full permutation exact, one real history entry, undo/redo restore full document',()=>{
  const h=harness(),before=E.clone(h.history.present),r=h.api.applyOrganization(h.request([{type:'permute',ids:['c','a','b']}]));
  assert.equal(r.status,'applied',JSON.stringify(r.errors));assert.equal(r.integrity.documentVerdict,'PASS');assert.equal(r.integrity.verdict,'INDETERMINADO');assert.equal(r.historyEntries,1);assert.equal(h.history.past.length,1);
  assert.deepEqual(h.history.present.strokes.map(s=>s.id),['c','a','b']);assert.deepEqual(h.history.present.manualOrder,['c','a','b']);assert.equal(h.history.present.orderPolicy,'manual');assert.equal(h.history.present.orderStale,false);
  const after=E.clone(h.history.present);h.undo();assert.deepEqual(h.history.present,before);h.redo();assert.deepEqual(h.history.present,after);
});
for(const [label,ids] of [['duplicate',['a','a','c']],['unknown',['a','b','x']],['missing',['a','b']],['too many',['a','b','c','x']],['empty',[]]])test(`permutation rejects ${label} without mutation`,()=>{
  const h=harness(),before=E.clone(h.history);assert.equal(h.api.applyOrganization(h.request([{type:'permute',ids}])).status,'rejected');assert.deepEqual(h.history,before);assert.equal(h.revision,0);assert.equal(h.dirty,false);
});
test('obsolete revision, fingerprint and replaced document scope are rejected, including ABA',()=>{
  for(const mutate of [h=>h.human(),h=>{h.history.present.strokes[0].width=7;},h=>h.replace(),h=>{h.human();h.undo();}]){
    const h=harness(),r=h.request([{type:'permute',ids:['c','b','a']}]);mutate(h);const before=E.clone(h.history);const out=h.api.applyOrganization(r);
    assert.equal(out.status,'rejected');assert.equal(out.errors[0].code,'STALE_DOCUMENT');assert.deepEqual(h.history,before);
  }
});
function batch(){return [
  {type:'createZone',as:'head',name:'Cabeza',ids:['a','b']},{type:'renameZone',zone:{ref:'head'},name:'Rostro'},
  {type:'createZone',as:'body',name:'Cuerpo',ids:['c']},{type:'moveZone',zone:{ref:'body'},before:{ref:'head'}},
  {type:'createGroup',as:'face',name:'Expresión',ids:['a']},{type:'renameGroup',group:{ref:'face'},name:'Ojos y boca'},
  {type:'addGroupMembers',group:{ref:'face'},ids:['b','c']},{type:'removeGroupMembers',group:{ref:'face'},ids:['c']},
  {type:'setPass',ids:['a','b'],pass:'main'},{type:'setPins',ids:['c'],passPinned:false},
  {type:'reverseStrokes',ids:['b']},{type:'createGroup',as:'empty',name:'Vacío',ids:[]},{type:'pruneEmpty'},
  {type:'permute',ids:['c','b','a']},
];}
test('semantic batch uses stable IDs, typed aliases, memberships, explicit inversion and one commit',()=>{
  const h=harness(),r=h.api.applyOrganization(h.request(batch()));assert.equal(r.status,'applied',JSON.stringify(r.errors));assert.equal(r.historyEntries,1);
  const d=h.history.present;assert.deepEqual(d.zones.map(z=>z.name),['Cuerpo','Rostro']);assert.deepEqual(d.zones.map(z=>z.id),['zone-user-2','zone-user-1']);
  assert.equal(d.groups[0].name,'Ojos y boca');assert.equal(d.groups[0].id,'group-1');assert.deepEqual(d.groups[0].members,['a','b']);assert.deepEqual(r.deleted.groups,['group-2']);
  assert.equal(d.strokes.find(s=>s.id==='b').d,E.reversePath(drawing().strokes[1].d));assert.equal(r.inversions.events.length,1);assert.equal(r.integrity.documentVerdict,'PASS');
  for(const s of d.strokes){const old=drawing().strokes.find(t=>t.id===s.id);for(const field of ['width','color','outer','custom'])assert.deepEqual(s[field],old[field]);}assert.deepEqual(d.protected,drawing().protected);
});
test('invalid later operation rejects the whole batch; unknown params, JS and forbidden operations rejected',()=>{
  for(const invalid of [{type:'assignZone',ids:['a'],zone:'absent'},{type:'renameGroup',group:{ref:'head'},name:'Wrong type'},{type:'createZone',as:'head',name:'Duplicate',ids:[]},{type:'deleteStrokes',ids:['a']},{type:'setPass',ids:['a'],pass:'main',color:'#ffffff'},()=>{}]){
    const h=harness(),before=E.clone(h.history),r=h.api.applyOrganization(h.request([...batch(),invalid]));assert.equal(r.status,'rejected');assert.deepEqual(h.history,before);assert.equal(h.revision,0);assert.equal(h.dirty,false);
  }
});
test('simulation mutates neither document, history, selection, dirty nor revision, and proposal must be fresh',()=>{
  const h=harness();h.adapter.select(['b']);const before=E.clone(h.history),r=h.api.simulateOrganization(h.request(batch()));assert.equal(r.status,'simulated',JSON.stringify(r.errors));assert.equal(r.validation.ok,true);assert.equal(r.permutation.length,3);assert.equal(r.passChanges.length,2);
  assert.deepEqual(h.history,before);assert.equal(h.revision,0);assert.equal(h.dirty,false);assert.equal(h.rendered,0);assert.deepEqual(h.adapter.selection(),['b']);
  h.human();assert.equal(h.api.applyOrganization(r.proposal).errors[0].code,'STALE_DOCUMENT');
});
test('same effective sequence is no-op only after manual state is coherent; preserves redo',()=>{
  const h=harness(),ops=[{type:'permute',ids:['a','b','c']}];assert.equal(h.api.applyOrganization(h.request(ops,'initialize')).status,'applied');
  const r=h.api.applyOrganization(h.request(ops,'noop'));assert.equal(r.status,'no_change');assert.equal(r.historyEntries,0);assert.equal(h.history.past.length,1);
  h.human();h.undo();const before=E.clone(h.history),revision=h.revision;assert.equal(h.api.applyOrganization(h.request(ops,'noop2')).status,'no_change');assert.deepEqual(h.history,before);assert.equal(h.revision,revision);
});
test('idempotent receipts do not repeat, conflict rejects, and undo is observed on replay',()=>{
  const h=harness(),r=h.request(batch()),first=h.api.applyOrganization(r);assert.equal(first.status,'applied');const revision=h.revision;
  let again=h.api.applyOrganization(r);assert.equal(again.replayed,true);assert.equal(again.currentMatchesReceipt,true);assert.equal(h.revision,revision);assert.equal(h.history.past.length,1);
  const conflict=E.clone(r);conflict.operations[0].name='Changed';assert.equal(h.api.applyOrganization(conflict).errors[0].code,'REQUEST_CONFLICT');
  h.undo();again=h.api.applyOrganization(r);assert.equal(again.currentMatchesReceipt,false);assert.equal(h.history.past.length,0);assert.equal(h.api.getRequestStatus('absent').status,'unknown');
});
test('reload loses registry, rejects old session token, permits read-only receipt reconciliation',()=>{
  const h=harness(),request=h.request(batch()),r=h.api.applyOrganization(request),fresh=O.create(E,kit,h.adapter,'new-session');
  assert.equal(fresh.getRequestStatus('req').status,'unknown');assert.equal(fresh.applyOrganization(request).errors[0].code,'STALE_DOCUMENT');
  const receipt={requestId:r.requestId,contentHash:r.contentHash,afterFingerprint:r.afterFingerprint};assert.equal(fresh.reconcile(receipt).status,'matches_receipt');h.undo();assert.equal(fresh.reconcile(receipt).status,'indeterminate');
});
test('post-commit renderer failure reports applied failure, keeps history, replay cannot duplicate',()=>{
  const h=harness(undefined,{afterCommit:()=>{throw new Error('render failed');}}),request=h.request(batch()),r=h.api.applyOrganization(request);
  assert.equal(r.status,'applied_visualization_failed');assert.equal(r.historyEntries,1);assert.equal(h.history.past.length,1);assert.equal(r.afterFingerprint,kit.canonical.fingerprint(h.history.present).value);
  assert.equal(h.api.applyOrganization(request).replayed,true);assert.equal(h.history.past.length,1);h.undo();assert.deepEqual(h.history.present,drawing());
});
test('commit exceptions distinguish before/after commit and unknown observed state',()=>{
  for(const mode of ['before','after','partial']){
    const h=harness();h.adapter.commit=(next,label)=>{if(mode==='after')E.commit(h.history,label,next);if(mode==='partial')h.history.present.strokes[0].width=17;throw new Error('commit fault');};
    const r=h.api.applyOrganization(h.request(batch()));assert.equal(r.status,mode==='before'?'rejected':mode==='after'?'applied_visualization_failed':'indeterminate');
  }
});
test('query ranges use inspector measurements, AND criteria / OR lists; select is view-only',()=>{
  const h=harness();h.api.applyOrganization(h.request(batch()));const before=E.clone(h.history),revision=h.revision,inventory=h.api.inspect().inventory;
  for(const query of [{lengthMin:inventory.strokes[0].geometry.length,lengthMax:inventory.strokes[0].geometry.length},{zones:['zone-user-1'],passes:['main'],widthMin:1,widthMax:2,closed:false},{groups:['group-1'],boundsWidthMin:10,boundsWidthMax:10,boundsHeightMin:20,boundsHeightMax:20}])assert.equal(h.api.query(query).status,'ok');
  assert.deepEqual(h.api.query({ids:['a','c'],passes:['main']}).ids,['a']);assert.deepEqual(h.api.query({ids:[]}).ids,[]);
  for(const query of [{lengthMin:3,lengthMax:2},{ids:['unknown']},{zones:['Rostro']},{unsupported:true},{closed:'yes'}])assert.equal(h.api.query(query).status,'rejected');
  assert.equal(h.api.select({expected:h.api.getDocument().expected,ids:['a','c']}).status,'selected');assert.deepEqual(h.adapter.selection(),['a','c']);assert.deepEqual(h.history,before);assert.equal(h.revision,revision);
});
test('membership replacement, removals and entity deletion preserve strokes and references',()=>{
  const h=harness(),ops=[...batch(),{type:'setZoneMembers',zone:{ref:'head'},ids:['a','c']},{type:'removeZoneMembers',zone:{ref:'head'},ids:['c']},
    {type:'addZoneMembers',zone:{ref:'body'},ids:['c']},{type:'setGroupMembers',group:{ref:'face'},ids:['c','a']},
    {type:'deleteZone',zone:{ref:'body'},reassignTo:{ref:'head'}},{type:'deleteGroup',group:{ref:'face'}},{type:'pruneEmpty'}];
  const r=h.api.applyOrganization(h.request(ops));assert.equal(r.status,'applied',JSON.stringify(r.errors));assert.equal(h.history.present.groups.length,0);assert.equal(h.history.present.zones.length,1);assert.equal(h.history.present.strokes.length,3);
  assert.equal(h.history.present.strokes.find(s=>s.id==='c').zone,'zone-user-1');assert.equal(h.history.present.strokes.find(s=>s.id==='b').zone,null);
});
test('non-manual stale order needs explicit resolution, explicit permutation cannot be optimized later',()=>{
  const d=E.createZone(drawing(),['a','b','c'],'All'),h=harness(E.setOrderPolicy(d,'objects'));
  assert.equal(h.api.applyOrganization(h.request([{type:'setPass',ids:['a'],pass:'main'}])).status,'rejected');
  assert.equal(h.api.applyOrganization(h.request([{type:'setPass',ids:['a'],pass:'main'},{type:'setOrderPolicy',policy:'passes'}],'resolved')).status,'applied');
  assert.equal(h.api.applyOrganization(h.request([{type:'permute',ids:['a','b','c']},{type:'setOrderPolicy',policy:'objects'}],'conflict')).status,'rejected');
});
test('dependency mismatch fails closed and all outward documents/receipts are detached',()=>{
  assert.throws(()=>O.create(E,{...kit,editorDocument:{matches:false}},harness().adapter,'session'));
  const h=harness(),document=h.api.getDocument();document.document.strokes[0].width=50;assert.equal(h.history.present.strokes[0].width,1);
  const req=h.request(batch()),r=h.api.applyOrganization(req);r.operations[0].name='tampered';assert.equal(h.api.getRequestStatus('req').operations[0].name,'Cabeza');
});
test('a rejected valid request keeps its identity; simulation does not reserve request IDs',()=>{
  const h=harness(),request=h.request([{type:'renameZone',zone:'unknown',name:'Rejected'}]);
  const rejected=h.api.applyOrganization(request);assert.equal(rejected.status,'rejected');assert.deepEqual(rejected.operationsApplied,[]);
  assert.equal(h.api.applyOrganization(request).replayed,true);
  const changed=E.clone(request);changed.operations=[{type:'permute',ids:['c','a','b']}];assert.equal(h.api.applyOrganization(changed).errors[0].code,'REQUEST_CONFLICT');
  const fresh=h.request([{type:'permute',ids:['c','a','b']}],'planned');assert.equal(h.api.simulateOrganization(fresh).status,'simulated');assert.equal(h.api.getRequestStatus('planned').status,'unknown');
  assert.equal(h.api.applyOrganization(fresh).operationsApplied.length,1);
});
test('permutation preserves cubic, arc and closed path text and all non-organizational attributes',()=>{
  const d=drawing();d.strokes[0].d='M 0 0 C 5 1 7 3 10 5';d.strokes[1].d='M 20 20 A 10 5 30 0 1 30 30 Z';d.strokes[2].d='m 10 10 l 4 5';
  d.strokes[0].outer=true;d.strokes[1].color='#AAbbCC';d.maskEdits=[{mode:'add',size:2,points:[[3,4]]}];d.flatColorSnapshot={id:'keep-snapshot'};
  const h=harness(d),before=E.clone(h.history.present),out=h.api.applyOrganization(h.request([{type:'permute',ids:['c','b','a']}]));assert.equal(out.status,'applied');
  for(const s of h.history.present.strokes)assert.deepEqual(s,before.strokes.find(t=>t.id===s.id));assert.deepEqual(h.history.present.maskEdits,before.maskEdits);assert.deepEqual(h.history.present.flatColorSnapshot,before.flatColorSnapshot);
});
test('executable example plans and applies through the public contract',async()=>{
  const example=require('../examples/organization/plan-selection.js'),h=harness();
  const sim=await example.plan(h.api,{requestId:'example',query:{ids:['a','b']},zoneName:'Contorno elegido',groupName:'Soporte',pass:'main',reverseIds:['b'],fullOrder:['b','a','c']});
  assert.equal(sim.status,'simulated');assert.equal(h.history.past.length,0);assert.equal(example.apply(h.api,sim).status,'applied');assert.equal(h.history.past.length,1);
});
