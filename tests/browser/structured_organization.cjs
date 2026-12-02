/* Real Studio integration: open copies through the project input, apply through
   the public facade, undo/redo via the UI, save/download/reopen on disk.
   Usage: node tests/browser/structured_organization.cjs --playwright <module>
     --browser <chromium-executable> --url http://127.0.0.1:8772 --evidence <dir>
   --evidence must contain A.trazo and C.trazo extracted from the published pilot.
   Uses existing Playwright for Node; no package installation or global changes. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const E=require('../../studio/static/editor-document.js');
const {toolkit}=require('../../studio/herramientas/trazos-deterministas/src/node.js');
const {fromReference}=require('../helpers/organization_reference.cjs');
const args=Object.fromEntries(Array.from({length:(process.argv.length-2)/2},(_,i)=>process.argv.slice(2+2*i,4+2*i)));
const {chromium}=require(args['--playwright']||'playwright'),kit=toolkit();
const evidence=path.resolve(args['--evidence']||'artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001');fs.mkdirSync(evidence,{recursive:true});
const write=(name,value)=>fs.writeFileSync(path.join(evidence,name),JSON.stringify(value,null,2)+'\n');
const project=name=>JSON.parse(fs.readFileSync(path.join(evidence,name),'utf8'));
const A=project('A.trazo'),C=project('C.trazo'),operations=fromReference(A.editor.document,C.editor.document,E);
write('reference-operations.json',operations);
async function main(){
  const browser=await chromium.launch({headless:true,...(args['--browser']?{executablePath:args['--browser']}:{})});
  const errors=[],results=[];let page;
  const open=async(file)=>{
    if(page)await page.close();page=await browser.newPage({viewport:{width:1440,height:1000},acceptDownloads:true});page.on('pageerror',e=>errors.push(e.message));
    await page.goto(args['--url']||'http://127.0.0.1:8772',{waitUntil:'networkidle'});
    assert.equal((await page.evaluate(()=>StudioEditor.organization.ready)).status,'ready');
    await page.locator('#project-input').setInputFiles(file);
    await page.getByText('Proyecto abierto', {exact:true}).waitFor({timeout:30000});
    await page.waitForFunction(()=>StudioEditor.organization.getDocument().status==='ok');
  };
  const doc=()=>page.evaluate(()=>({read:StudioEditor.organization.getDocument(),dirty:state.dirty,revision:state.revision}));
  const request=(ops,id)=>page.evaluate(({ops,id})=>({requestId:id,expected:StudioEditor.organization.getDocument().expected,operations:ops}),{ops,id});
  const apply=r=>page.evaluate(r=>StudioEditor.organization.applyOrganization(r),r);
  try{
    await open(path.join(evidence,'A.trazo'));
    write('capabilities.json',await page.evaluate(()=>StudioEditor.organization.getCapabilities()));
    const baseline=await doc(),permutation=await request([{type:'permute',ids:C.editor.document.strokes.map(s=>s.id)}],'goat-permutation');
    const planned=await page.evaluate(r=>StudioEditor.organization.simulateOrganization(r),permutation);assert.equal(planned.status,'simulated',JSON.stringify(planned.errors));assert.deepEqual(await doc(),baseline);
    const start=performance.now(),receipt=await apply(permutation),elapsed=performance.now()-start;
    assert.equal(receipt.status,'applied',JSON.stringify(receipt.errors));assert.equal(receipt.historyEntries,1);assert.deepEqual((await doc()).read.document.strokes.map(s=>s.id),C.editor.document.strokes.map(s=>s.id));
    assert.equal((await doc()).read.history.past,1);
    await page.locator('#editor-undo').click();assert.deepEqual((await doc()).read.document,baseline.read.document);
    await page.locator('#editor-redo').click();assert.deepEqual((await doc()).read.document.strokes.map(s=>s.id),C.editor.document.strokes.map(s=>s.id));
    const depth=(await doc()).read.history.past;assert.equal((await apply(permutation)).replayed,true);assert.equal((await doc()).read.history.past,depth);
    const noop=await apply(await request(permutation.operations,'goat-noop'));assert.equal(noop.status,'no_change');assert.equal(noop.historyEntries,0);
    write('permutation-receipt.json',receipt);results.push({case:'goat-permutation',strokes:166,status:receipt.status,executionMsObserved:elapsed,measurement:'one browser evaluate round trip including validation, commit and synchronous render',callsToApply:1,operations:1,historyEntries:1,previousMainOrderingUiMoves:98,simulationUnchanged:true,undo:true,redo:true,idempotency:true,noChange:true});
    const identityResults=[];
    for(const kind of ['Group','Zone'])for(const removal of ['delete','prune'])for(const reference of ['alias','literal']){
      const key=kind.toLowerCase(),oldId=kind==='Group'?'group-1':'zone-user-1',baseline=await doc(),chosen=baseline.read.document.strokes[0].id;
      const ops=[{type:`create${kind}`,as:'old',name:'Old',ids:removal==='prune'?[]:[chosen]},
        removal==='prune'?{type:'pruneEmpty'}:{type:`delete${kind}`,[key]:{ref:'old'},...(kind==='Zone'?{reassignTo:null}:{})},
        {type:`create${kind}`,as:'new',name:'New',ids:[chosen]},{type:`rename${kind}`,[key]:reference==='alias'?{ref:'old'}:oldId,name:'Wrong target'}];
      const rejected=await apply(await request(ops,`retired-${kind}-${removal}-${reference}`));assert.equal(rejected.status,'rejected');assert.equal(rejected.historyEntries,0);assert.deepEqual(await doc(),baseline);
      identityResults.push({kind,removal,reference,status:rejected.status,documentAndHistoryUnchanged:true});
    }
    write('identity-browser-regressions.json',identityResults);
    // Apply the specialist's already decided zones, passes, pins, reversals and order together.
    await open(path.join(evidence,'A.trazo'));const before=await doc(),full=await request(operations,'goat-full');
    const sim=await page.evaluate(r=>StudioEditor.organization.simulateOrganization(r),full);assert.equal(sim.status,'simulated',JSON.stringify(sim.errors));assert.deepEqual(await doc(),before);
    const invalid=structuredClone(full);invalid.requestId='goat-invalid';invalid.operations.push({type:'renameZone',zone:'unknown-zone',name:'Invalid'});
    assert.equal((await apply(invalid)).status,'rejected');assert.deepEqual(await doc(),before);
    const fullStart=performance.now(),out=await apply(full),fullElapsed=performance.now()-fullStart;assert.equal(out.status,'applied',JSON.stringify(out.errors));
    assert.deepEqual((await doc()).read.document,C.editor.document,'Full recorded document C must match, without changing protected fields');
    assert.equal((await doc()).read.history.past,1);assert.equal(out.inversions.events.length,1);assert.deepEqual(new Set(out.inversions.events[0].ids),new Set(['stroke-0052','stroke-0102']));
    const after=await doc();await page.locator('#editor-undo').click();assert.deepEqual((await doc()).read.document,before.read.document);await page.locator('#editor-redo').click();assert.deepEqual((await doc()).read.document,after.read.document);
    const stale=await request([{type:'renameZone',zone:'zone-user-1',name:'Obsolete'}],'goat-stale');
    await page.locator('#editor-undo').click();const staleBefore=await doc();assert.equal((await apply(stale)).errors[0].code,'STALE_DOCUMENT');assert.deepEqual(await doc(),staleBefore);await page.locator('#editor-redo').click();
    const selectBefore=await doc();const selection=await page.evaluate(()=>{const api=StudioEditor.organization,q=api.query({passes:['main'],widthMin:0,closed:false});return api.select({expected:api.getDocument().expected,ids:q.ids.slice(0,2)});});assert.equal(selection.status,'selected');
    const selectAfter=await doc();assert.deepEqual(selectAfter.read.document,selectBefore.read.document);assert.deepEqual(selectAfter.read.history,selectBefore.read.history);assert.equal(selectAfter.revision,selectBefore.revision);assert.equal(selectAfter.dirty,selectBefore.dirty);
    await page.screenshot({path:path.join(evidence,'studio-c-full.png'),fullPage:true});
    write('full-batch-receipt.json',out);write('full-batch-simulation.json',sim);write('C-active-document.json',after.read.document);
    // Save and reopen actual downloaded projects. Project-level result remains separate.
    const save=async(name)=>{await page.locator('.editor-file-menu summary').click();const [download]=await Promise.all([page.waitForEvent('download'),page.locator('#save-project').click()]);const file=path.join(evidence,name);await download.saveAs(file);return file;};
    const saved=await save('C-structured-saved.trazo');await open(saved);assert.deepEqual((await doc()).read.document,after.read.document);
    const reopened=await save('C-structured-reopened.trazo');const savedProject=JSON.parse(fs.readFileSync(saved)),reopenedProject=JSON.parse(fs.readFileSync(reopened));
    const persistence=kit.integrity.compare(kit.project.read(savedProject),kit.project.read(reopenedProject));write('project-reopen-integrity.json',persistence);
    const projectIntegrity=kit.integrity.compare(kit.project.read(A),kit.project.read(savedProject),{inversions:out.inversions});write('project-A-final-integrity.json',projectIntegrity);
    assert.equal(persistence.documentVerdict,'PASS');assert.equal(projectIntegrity.documentVerdict,'PASS');
    assert.equal(persistence.verdict,'PASS');assert.equal(projectIntegrity.verdict,'PASS');
    assert.deepEqual(savedProject.flatColor,A.flatColor);assert.deepEqual(reopenedProject.flatColor,A.flatColor);
    results.push({case:'goat-full',strokes:166,status:out.status,callsToApply:1,operations:operations.length,historyEntries:1,executionMsObserved:fullElapsed,equalsRecordedC:true,inversions:out.inversions.events[0].ids,undo:true,redo:true,invalidBatchAtomic:true,staleRejected:true,selectionReadOnly:true,documentReopen:'PASS',projectReopen:persistence.verdict,projectAtoFinal:projectIntegrity.verdict});
    // Semantic parity and deletion, plus an actual post-commit rendering fault, on the maniquí.
    await open(path.resolve('docs/assets/tutorial-trazos/maniqui-ejemplo.trazo'));const manBefore=await doc(),realIds=manBefore.read.document.strokes.map(s=>s.id);
    const semantic=[{type:'createZone',as:'z',name:'Zona del usuario',ids:realIds.slice(0,3)},{type:'renameZone',zone:{ref:'z'},name:'Zona renombrada'},
      {type:'createGroup',as:'g',name:'Grupo del agente',ids:realIds.slice(0,2)},{type:'renameGroup',group:{ref:'g'},name:'Grupo renombrado'},
      {type:'addGroupMembers',group:{ref:'g'},ids:[realIds[2]]},{type:'removeGroupMembers',group:{ref:'g'},ids:[realIds[0]]},
      {type:'setGroupMembers',group:{ref:'g'},ids:[realIds[1]]},{type:'setZoneMembers',zone:{ref:'z'},ids:realIds.slice(1,3)},
      {type:'removeZoneMembers',zone:{ref:'z'},ids:[realIds[2]]},{type:'addZoneMembers',zone:{ref:'z'},ids:[realIds[2]]},
      {type:'deleteGroup',group:{ref:'g'}},{type:'deleteZone',zone:{ref:'z'},reassignTo:null},{type:'pruneEmpty'},{type:'permute',ids:[...realIds].reverse()}];
    const mr=await apply(await request(semantic,'maniqui-semantic'));assert.equal(mr.status,'applied',JSON.stringify(mr.errors));assert.equal(mr.integrity.documentVerdict,'PASS');assert.equal((await doc()).read.history.past,1);
    await page.locator('#editor-undo').click();assert.deepEqual((await doc()).read.document,manBefore.read.document);await page.locator('#editor-redo').click();
    const faultRequest=await request([{type:'permute',ids:realIds}],'render-failure');
    const fault=await page.evaluate(r=>{const el=document.querySelector('#editor-stroke-canvas'),original=el.replaceChildren;el.replaceChildren=()=>{throw new Error('Injected render failure after commit');};try{return StudioEditor.organization.applyOrganization(r);}finally{el.replaceChildren=original;}},faultRequest);
    assert.equal(fault.status,'applied_visualization_failed',JSON.stringify(fault));assert.equal((await doc()).read.history.past,2);assert.equal((await apply(faultRequest)).replayed,true);assert.equal((await doc()).read.history.past,2);
    await page.locator('#editor-undo').click();assert.deepEqual((await doc()).read.document.strokes.map(s=>s.id),[...realIds].reverse());await page.locator('#editor-redo').click();assert.deepEqual((await doc()).read.document.strokes.map(s=>s.id),realIds);
    write('maniqui-receipt.json',mr);write('post-commit-render-failure.json',fault);await page.screenshot({path:path.join(evidence,'studio-maniqui.png'),fullPage:true});
    results.push({case:'maniqui-semantic',strokes:138,status:mr.status,operations:semantic.length,historyEntries:1,integrity:mr.integrity.documentVerdict,undo:true,redo:true,postCommitFailure: fault.status});
    assert.deepEqual(errors,[]);write('browser-results.json',{status:'PASS',results,identityRegressions:identityResults,pageErrors:errors,unavailableCase:'Serpiente 349: no project fixture available in this checkout'});console.log(JSON.stringify({status:'PASS',results},null,2));
  }finally{await browser.close();}
}
main().catch(e=>{write('browser-failure.json',{message:e.message,stack:e.stack});console.error(e);process.exitCode=1;});
