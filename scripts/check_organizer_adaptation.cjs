/* Contract check of the shipped documentation fixture, never an editor bridge.
   Uses only the existing API/kit and an in-memory three-stroke synthetic document.
   Usage: node scripts/check_organizer_adaptation.cjs SKILL_ROOT EVIDENCE_DIR */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
const E=require(path.join(root,'studio/static/editor-document.js'));
const O=require(path.join(root,'studio/static/structured-organization.js'));
const kit=require(path.join(root,'studio/herramientas/trazos-deterministas/src/node.js')).toolkit();
const skill=path.resolve(process.argv[2]),out=path.resolve(process.argv[3]);
fs.mkdirSync(out,{recursive:true});
function save(name,value){fs.writeFileSync(path.join(out,name),JSON.stringify(value,null,2)+'\n');}
const operations=JSON.parse(fs.readFileSync(path.join(skill,'references/lote-ejemplo.json'),'utf8'));
function harness(hooks={}){
  const d=E.create(100,80);d.strokes=['a','b','c'].map((id,i)=>({id,d:`M ${i} 0 L ${i+10} 20`,width:i+1,color:'#123456',outer:false}));
  const history=E.history(E.validate(d));let revision=0,selection=[];
  const adapter={read:()=>history.present,scope:()=>history,revision:()=>revision,available:()=>true,
    commit:(next,label)=>E.commit(history,label,next),afterCommit:()=>{revision++;},select:ids=>{selection=[...ids];},selection:()=>[...selection],historyInfo:()=>({past:history.past.length,future:history.future.length,limit:history.limit}),...hooks};
  const api=O.create(E,kit,adapter,'documentation-fixture');
  return {api,history,adapter,request:(ops,id)=>({requestId:id,expected:api.getDocument().expected,operations:ops}),undo:()=>{E.undo(history);revision++;},redo:()=>{E.redo(history);revision++;}};
}
const checks=[];function check(name,fn){fn();checks.push({name,status:'PASS'});}
const caps=O.capabilities();save('runtime-capabilities.json',caps);
check('documented fixture covers every actual operation schema',()=>assert.deepEqual([...new Set(operations.map(o=>o.type))].sort(),Object.keys(caps.operations).sort()));
const h=harness(),initial=structuredClone(h.history),request=h.request(operations,'documentation-full');
let simulation,receipt;
check('read-only discovery, query, inspect and selection',()=>{
  assert.equal(h.api.getDocument().status,'ok');assert.equal(h.api.inspect().status,'ok');
  const q=h.api.query({ids:['a','b'],passes:['detail'],closed:false,pinned:false,unzoned:true,lengthMin:0,lengthMax:100,widthMin:1,widthMax:2,boundsWidthMin:10,boundsWidthMax:10,boundsHeightMin:20,boundsHeightMax:20});
  assert.equal(q.status,'ok');assert.deepEqual(q.ids,['a','b']);
  assert.equal(h.api.select({expected:request.expected,ids:q.ids}).status,'selected');assert.deepEqual(h.api.getDocument().selection,['a','b']);assert.deepEqual(h.history,initial);
});
check('simulation leaves history, document and tokens unchanged',()=>{
  const before=h.api.getDocument();simulation=h.api.simulateOrganization(request);assert.equal(simulation.status,'simulated',JSON.stringify(simulation.errors));
  assert.deepEqual(h.api.getDocument(),before);assert.deepEqual(simulation.proposal,request);
});
check('same simulated proposal applies once with valid references and inversion log',()=>{
  receipt=h.api.applyOrganization(simulation.proposal);assert.equal(receipt.status,'applied',JSON.stringify(receipt.errors));assert.equal(receipt.historyEntries,1);assert.equal(h.history.past.length,1);
  assert.equal(receipt.operationsApplied.length,operations.length);assert.equal(receipt.integrity.documentVerdict,'PASS');assert.equal(receipt.integrity.verdict,'INDETERMINADO');assert.equal(receipt.inversions.events.length,1);
  assert.equal(h.api.getDocument().expected.fingerprint,receipt.afterFingerprint);
  assert.deepEqual(h.history.present.strokes.map(s=>s.id),['c','a','b']);assert.equal(h.history.present.orderStale,false);
  assert.deepEqual(h.api.query({zones:[h.history.present.zones[1].id],groups:[h.history.present.groups[0].id]}).ids,['a']);
});
check('replay preserves one commit; changed payload conflicts',()=>{
  const replay=h.api.applyOrganization(request);assert.equal(replay.replayed,true);assert.equal(replay.currentMatchesReceipt,true);assert.equal(h.history.past.length,1);
  const changed=structuredClone(request);changed.operations[0].name='Different';assert.equal(h.api.applyOrganization(changed).errors[0].code,'REQUEST_CONFLICT');
});
check('undo/redo observed; replay does not restore undone result',()=>{
  const final=structuredClone(h.history.present);h.undo();assert.deepEqual(h.history.present,initial.present);assert.equal(h.api.applyOrganization(request).currentMatchesReceipt,false);h.redo();assert.deepEqual(h.history.present,final);
});
check('stale proposal rejected without overwriting human action or redo',()=>{
  const stale=h.request([{type:'renameGroup',group:h.history.present.groups[0].id,name:'Unwanted'}],'stale');h.undo();const before=structuredClone(h.history);
  assert.equal(h.api.applyOrganization(stale).errors[0].code,'STALE_DOCUMENT');assert.deepEqual(h.history,before);h.redo();
});
check('retired aliases and literals reject atomically after delete and prune',()=>{
  for(const kind of ['Group','Zone'])for(const prune of [false,true])for(const literal of [false,true]){
    const t=harness(),field=kind.toLowerCase(),ref=literal?(kind==='Group'?'group-1':'zone-user-1'):{ref:'old'};
    const ops=[{type:'create'+kind,as:'old',name:'Old',ids:[]},prune?{type:'pruneEmpty'}:{type:'delete'+kind,[field]:{ref:'old'},...(kind==='Zone'?{reassignTo:null}:{})},{type:'create'+kind,as:'new',name:'New',ids:['a']},{type:'rename'+kind,[field]:ref,name:'Wrong'}];
    const before=structuredClone(t.history),r=t.api.applyOrganization(t.request(ops,'retired'));assert.equal(r.status,'rejected');assert.deepEqual(t.history,before);
  }
});
check('post-commit visualization failure keeps history; repeated identity is replay',()=>{
  const t=harness({afterCommit:()=>{throw new Error('test visualization failure');}}),req=t.request([{type:'permute',ids:['c','b','a']}],'visual');const r=t.api.applyOrganization(req);
  assert.equal(r.status,'applied_visualization_failed');assert.equal(t.history.past.length,1);assert.equal(t.api.applyOrganization(req).replayed,true);assert.equal(t.history.past.length,1);
});
check('reload reconciliation is read-only and old documentId is stale',()=>{
  const fresh=O.create(E,kit,h.adapter,'new-fixture-session');assert.equal(fresh.getRequestStatus(request.requestId).status,'unknown');const before=structuredClone(h.history);
  assert.equal(fresh.reconcile({requestId:receipt.requestId,contentHash:receipt.contentHash,afterFingerprint:receipt.afterFingerprint}).status,'matches_receipt');assert.deepEqual(h.history,before);
  assert.equal(fresh.applyOrganization(request).errors[0].code,'STALE_DOCUMENT');h.undo();assert.equal(fresh.reconcile({requestId:receipt.requestId,contentHash:receipt.contentHash,afterFingerprint:receipt.afterFingerprint}).status,'indeterminate');h.redo();
});
check('no_change does not create history',()=>{
  const before=structuredClone(h.history),r=h.api.applyOrganization(h.request([{type:'permute',ids:['c','a','b']}],'noop'));assert.equal(r.status,'no_change');assert.equal(r.historyEntries,0);assert.deepEqual(r.operationsApplied,[]);assert.deepEqual(h.history,before);
});
check('multi-batch inversion journal uses real snapshots and actual undo/redo',()=>{
  const t=harness(),d0=structuredClone(t.history.present),log=kit.inversions.create(kit.canonical.fingerprint(d0));
  for(const [index,ids] of [['one',['a','b']],['two',['c']]]){
    const before=structuredClone(t.history.present),r=t.api.applyOrganization(t.request([{type:'reverseStrokes',ids}],index));assert.equal(r.status,'applied');
    kit.inversions.record(log,'invertir',ids,before,structuredClone(t.history.present));
  }
  let before=structuredClone(t.history.present);t.undo();kit.inversions.record(log,'deshacer',['c'],before,structuredClone(t.history.present));
  before=structuredClone(t.history.present);t.redo();kit.inversions.record(log,'rehacer',['c'],before,structuredClone(t.history.present));
  const replay=kit.inversions.replay(d0,log);assert.deepEqual(replay.problems,[]);
  for(const [id,d] of replay.expected)assert.equal(t.history.present.strokes.find(s=>s.id===id).d,d);
  save('multi-batch-inversions.json',log);
});
save('documentation-request.json',request);save('documentation-simulation.json',simulation);save('documentation-receipt.json',receipt);
save('contract-runtime-checks.json',{scope:'synthetic in-memory fixture only; no artistic assignment, UI, save or reopen',checks,operations:operations.length,operationTypes:Object.keys(caps.operations).length,dependencies:{tool:kit.tool,editorDocument:kit.editorDocument}});
console.log(JSON.stringify({status:'PASS',checks:checks.length,operationTypes:Object.keys(caps.operations).length,operations:operations.length}));
