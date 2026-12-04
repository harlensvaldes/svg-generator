'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict');
const E=require('../studio/static/editor-document.js'),O=require('../studio/static/structured-organization.js');
const {toolkit}=require('../studio/herramientas/trazos-deterministas/src/node.js');
function drawing(reverse=false){const d=E.create(100,80);d.strokes=[{id:'a',d:'M 0 10 L 10 10',width:2,color:'#000000',outer:false},{id:'b',d:reverse?'M 20 10 L 10 10':'M 10 10 L 20 10',width:2,color:'#000000',outer:false},{id:'c',d:'M 40 40 L 50 40',width:2,color:'#000000',outer:false}];d.manualOrder=['a','b','c'];return E.validate(d);}
function harness(initial=drawing(),hooks={}){const kit=toolkit();let history=E.history(initial),revision=0,dirty=false,selection=['a','b'];
 const adapter={read:()=>history.present,scope:()=>history,revision:()=>revision,available:()=>true,commit:(next,label)=>E.commit(history,label,next),afterCommit:()=>{revision++;dirty=true;},undo:()=>E.undo(history),redo:()=>E.redo(history),selection:()=>[...selection],select:ids=>{selection=[...ids];},historyInfo:()=>({past:history.past.length,future:history.future.length,limit:history.limit}),...hooks};
 const api=O.create(E,kit,adapter,'merge-session');return {api,kit,adapter,get history(){return history;},get revision(){return revision;},get dirty(){return dirty;},stamp:()=>api.getDocument().expected,request:(ids=['a','b'],id='merge')=>({requestId:id,expected:api.getDocument().expected,ids}),human:()=>{E.commit(history,'human',E.setPass(history.present,['c'],'main'));revision++;},replace:()=>{history=E.history(history.present);}};
}
test('merge discovery describes candidates and strict simulation/application schemas',()=>{const c=O.capabilities();for(const n of ['findMergeCandidates','simulateMergeStrokes','mergeStrokes'])assert.equal(c.methods[n].input.type,'object');assert.equal(c.methods.findMergeCandidates.effect,'read');assert.equal(c.methods.mergeStrokes.effect,'document');});
test('candidate query and merge simulation are detached and immutable',async()=>{const h=harness(),before=JSON.stringify(h.api.getDocument());const candidates=h.api.findMergeCandidates();assert.equal(candidates.status,'ok');const p=await h.api.simulateMergeStrokes({expected:h.stamp(),ids:['a','b']});assert.equal(p.status,'simulated',JSON.stringify(p.errors));assert.equal(JSON.stringify(h.api.getDocument()),before);assert.equal(p.hypothetical.strokes.length,2);assert.equal(p.hypothetical.strokes[0].id,'a');assert.ok(p.mapping);p.hypothetical.strokes[0].width=99;assert.equal(h.history.present.strokes[0].width,2);});
test('merge commits once with mapping and preserves untouched records; history restores exactly',async()=>{const h=harness(),before=E.clone(h.history.present),r=await h.api.mergeStrokes(h.request());assert.equal(r.status,'applied',JSON.stringify(r.errors));assert.equal(r.operationsApplied[0].type,'mergeStrokes');assert.equal(r.historyEntries,1);assert.equal(h.history.past.length,1);assert.deepEqual(h.history.present.strokes[1],before.strokes[2]);assert.equal(h.history.present.strokes[0].id,'a');assert.deepEqual(h.history.present.manualOrder,['a','c']);assert.ok(r.mapping);assert.equal(h.api.undo({expected:h.stamp()}).status,'applied');assert.deepEqual(h.history.present,before);assert.equal(h.api.redo({expected:h.stamp()}).status,'applied');assert.equal(h.history.present.strokes.length,2);});
test('explicit inversion is required and recorded by simulation and transaction',async()=>{const h=harness(drawing(true));assert.equal((await h.api.simulateMergeStrokes({expected:h.stamp(),ids:['a','b']})).status,'rejected');const request={...h.request(),reverseIds:['b']},{requestId,...simulation}=request,preview=await h.api.simulateMergeStrokes(simulation);assert.equal(preview.status,'simulated',JSON.stringify(preview.errors));const r=await h.api.mergeStrokes(request);assert.equal(r.status,'applied');assert.deepEqual(r.operationsApplied[0].reverseIds,['b']);assert.ok(r.orientations);});
test('merge request IDs share registry with deletion and replay without recommit after undo',async()=>{const h=harness(),request=h.request(),r=await h.api.mergeStrokes(request);assert.equal(r.status,'applied');assert.equal((await h.api.mergeStrokes(request)).replayed,true);h.api.undo({expected:h.stamp()});const before=JSON.stringify(h.history);assert.equal((await h.api.mergeStrokes(request)).replayed,true);assert.equal(JSON.stringify(h.history),before);assert.equal((await h.api.deleteStrokes({requestId:'merge',expected:h.stamp(),ids:['c']})).errors[0].code,'REQUEST_CONFLICT');});
test('merge rejects stale session or revision without partial changes',async()=>{for(const modify of [h=>h.human(),h=>h.replace()]){const h=harness(),request=h.request();modify(h);const before=JSON.stringify(h.history);assert.equal((await h.api.mergeStrokes(request)).status,'rejected');assert.equal(JSON.stringify(h.history),before);}});
test('concurrent merge reserves request ID and rechecks human edits after async simulation',async()=>{const h=harness(),simulate=h.kit.merge.simulate;let release;const gate=new Promise(r=>release=r);h.kit.merge.simulate=async(...args)=>{await gate;return simulate(...args);};const req=h.request(),pending=h.api.mergeStrokes(req);const duplicate=await h.api.mergeStrokes(req);assert.equal(duplicate.errors[0].code,'REQUEST_IN_PROGRESS');h.human();release();assert.equal((await pending).status,'rejected');assert.deepEqual(h.history.present.strokes.map(s=>s.id),['a','b','c']);});
test('merge cancellation and afterCommit failure preserve truthful transaction status',async()=>{const h=harness(),c=new AbortController();c.abort();assert.equal((await h.api.mergeStrokes(h.request(),{signal:c.signal})).status,'rejected');assert.equal(h.history.past.length,0);const failing=harness(drawing(),{afterCommit:()=>{throw Error('view failed');}}),r=await failing.api.mergeStrokes(failing.request());assert.equal(r.status,'applied_visualization_failed');assert.equal(failing.history.present.strokes.length,2);});
test('incompatible styles, nonconsecutive IDs and malformed reversal are rejected atomically',async()=>{for(const mutate of [d=>{d.strokes[1].width=3;},d=>{d.strokes[1].color='#ff0000';},d=>{d.strokes[1].opacity=.5;}]){const d=drawing();mutate(d);const h=harness(E.validate(d)),before=JSON.stringify(h.history);assert.equal((await h.api.mergeStrokes(h.request())).status,'rejected');assert.equal(JSON.stringify(h.history),before);}const h=harness();for(const req of [{...h.request(),ids:['a','c']},{...h.request(),reverseIds:['missing']},{...h.request(),reverseIds:['b','b']}])assert.equal((await h.api.mergeStrokes(req)).status,'rejected');});
test('merge rejects unsupported reference metadata and inconsistent hypothetical state',async()=>{
 const d=drawing();d.byStroke={b:{keep:'reference'}};const referenced=harness(d),baseline=JSON.stringify(referenced.history);assert.equal((await referenced.api.mergeStrokes(referenced.request())).status,'rejected');assert.equal(JSON.stringify(referenced.history),baseline);
 const h=harness(),simulate=h.kit.merge.simulate;h.kit.merge.simulate=async(...args)=>{const r=await simulate(...args);r.next.strokes.at(-1).width=99;return r;};const before=JSON.stringify(h.history);assert.equal((await h.api.mergeStrokes(h.request())).status,'rejected');assert.equal(JSON.stringify(h.history),before);
});
test('a corner merge requires the explicit round opaque junction policy and records its assessment',async()=>{
 const d=drawing();d.strokes[1].d='M 10 10 L 10 20';const h=harness(E.validate(d)),before=JSON.stringify(h.history);
 assert.equal((await h.api.simulateMergeStrokes({expected:h.stamp(),ids:['a','b']})).status,'rejected');assert.equal(JSON.stringify(h.history),before);
 const config={junctionPolicy:'round-opaque-explicit',inkCells:64},p=await h.api.simulateMergeStrokes({expected:h.stamp(),ids:['a','b'],config});assert.equal(p.status,'simulated',JSON.stringify(p.errors));assert.ok(p.capsJoinAssessment);assert.equal(JSON.stringify(h.history),before);
 const r=await h.api.mergeStrokes({...h.request(),config});assert.equal(r.status,'applied',JSON.stringify(r.errors));assert.deepEqual(r.capsJoinAssessment,p.capsJoinAssessment);assert.equal(r.impact.config.junctionPolicy,'round-opaque-explicit');
});

function proximityDrawing(){const d=drawing();d.strokes[1].d='M 10.5 10 L 20 10';return E.validate(d);}
const proximityConfig={mode:'proximity',maxGap:1,maxTangentAngle:30,maxConnectorAngle:30,maxIntersectionChecks:20000,inkCells:64};
test('proximity discovery uses the shared strict config schema and returns actionable candidates',()=>{
 const h=harness(proximityDrawing()),c=h.api.getCapabilities(),r=h.api.findMergeCandidates(proximityConfig);
 assert.equal(r.status,'ok',JSON.stringify(r.errors));assert.ok(r.candidates.some(x=>x.eligible&&x.mode==='proximity'));
 for(const method of ['simulateMergeStrokes','mergeStrokes'])assert.deepEqual(c.methods[method].input.properties.config,c.methods.findMergeCandidates.input);
 for(const config of [{...proximityConfig,mode:'automatic'},{...proximityConfig,maxGap:0},{...proximityConfig,maxConnectorAngle:181},{...proximityConfig,connectAutomatically:true}])assert.equal(h.api.findMergeCandidates(config).status,'rejected');
});
test('proximity simulation is immutable and exposes exact connector evidence and normalized authorized parameters',async()=>{
 const h=harness(proximityDrawing()),before=JSON.stringify(h.history),p=await h.api.simulateMergeStrokes({expected:h.stamp(),ids:['a','b'],config:proximityConfig});
 assert.equal(p.status,'simulated',JSON.stringify(p.errors));assert.equal(JSON.stringify(h.history),before);assert.equal(p.mode,'proximity');
 assert.deepEqual(p.connector.start,[10,10]);assert.deepEqual(p.connector.end,[10.5,10]);assert.equal(p.connector.length,.5);assert.equal(p.addedSegments,1);assert.equal(p.addedLength,.5);
 assert.equal(p.intersectionAssessment.status,'clear');assert.equal(p.config.mode,'proximity');assert.equal(p.config.junctionPolicy,'tangent-continuous');assert.equal(p.config.maxGap,1);
 assert.equal(p.hypothetical.strokes[0].d,'M 0 10 L 10 10 L 10.5 10 L 20 10');assert.ok(p.mapping);assert.ok(p.orientations);assert.ok(p.capsJoinAssessment);
 p.connector.start[0]=999;p.config.maxGap=999;assert.equal(JSON.stringify(h.history),before);
});
test('proximity application commits one atomic change, records authorized geometry, and restores exact before/after by history',async()=>{
 let observed;const h=harness(proximityDrawing(),{commit:(next,label)=>{observed=E.clone(next);return E.commit(h.history,label,next);}}),before=E.clone(h.history.present),request={...h.request(),config:proximityConfig},r=await h.api.mergeStrokes(request);
 assert.equal(r.status,'applied',JSON.stringify(r.errors));const after=E.clone(h.history.present);assert.deepEqual(observed,after);assert.equal(h.history.past.length,1);assert.equal(r.historyEntries,1);
 assert.deepEqual(after.strokes[1],before.strokes[2]);assert.equal(r.mode,'proximity');assert.equal(r.addedLength,.5);assert.deepEqual(r.operationsApplied[0].connector.start,[10,10]);assert.deepEqual(r.operationsApplied[0].connector.end,[10.5,10]);assert.equal(r.operationsApplied[0].config.maxGap,1);assert.equal(r.operationsApplied[0].config.mode,'proximity');assert.equal(r.operationsApplied[0].intersectionAssessment.status,'clear');assert.deepEqual(r.operationsApplied[0].mapping,r.mapping);
 assert.equal(h.api.undo({expected:h.stamp()}).status,'applied');assert.deepEqual(h.history.present,before);assert.equal(h.api.redo({expected:h.stamp()}).status,'applied');assert.deepEqual(h.history.present,after);
});
test('zero-gap proximity requests remain exact in simulation and committed receipt',async()=>{
 const h=harness(),request={...h.request(),config:proximityConfig},p=await h.api.simulateMergeStrokes({expected:request.expected,ids:request.ids,config:request.config}),r=await h.api.mergeStrokes(request);
 for(const value of [p,r,r.operationsApplied?.[0]]){assert.equal(value?.mode,'exact',JSON.stringify(value?.errors));assert.equal(value.connector,null);assert.equal(value.addedSegments,0);assert.equal(value.addedLength,0);assert.equal(value.config.mode,'proximity');}
 assert.equal(h.history.present.strokes[0].d,'M 0 10 L 10 10 L 20 10');
});
test('proximity request parameters are snapshotted across async work, conflict on reuse, and replay after undo without recommit',async()=>{
 const h=harness(proximityDrawing()),simulate=h.kit.merge.simulate;let release;const gate=new Promise(r=>release=r);
 h.kit.merge.simulate=async(...args)=>{await gate;return simulate(...args);};const request={...h.request(),config:{...proximityConfig}},original=E.clone(request),pending=h.api.mergeStrokes(request);request.config.maxGap=.1;release();const r=await pending;
 assert.equal(r.status,'applied',JSON.stringify(r.errors));assert.equal(r.config.maxGap,1);assert.equal((await h.api.mergeStrokes(request)).errors[0].code,'REQUEST_CONFLICT');
 h.api.undo({expected:h.stamp()});const before=JSON.stringify(h.history),replay=await h.api.mergeStrokes(original);assert.equal(replay.replayed,true);assert.equal(replay.addedLength,.5);assert.equal(JSON.stringify(h.history),before);
});
test('proximity stale stamps, crossings and unresolved intersection budgets reject without a history entry',async()=>{
 for(const setup of [d=>{d.strokes[2].d='M 10.25 0 L 10.25 20';},d=>{d.strokes[2].d='M 10.1 9 C 10.1 13 10.4 7 10.4 11';}]){
  const d=proximityDrawing();setup(d);const h=harness(E.validate(d)),before=JSON.stringify(h.history),config={...proximityConfig,maxIntersectionChecks:1},r=await h.api.mergeStrokes({...h.request(),config});
  assert.equal(r.status,'rejected',JSON.stringify(r));assert.equal(r.errors[0].code,'MERGE_INCOMPATIBLE');assert.equal(h.history.past.length,0);assert.equal(JSON.stringify(h.history),before);
 }
 const h=harness(proximityDrawing()),request={...h.request(),config:proximityConfig};h.human();const before=JSON.stringify(h.history);assert.equal((await h.api.mergeStrokes(request)).status,'rejected');assert.equal(JSON.stringify(h.history),before);
});
test('partial proximity coverage remains inspectable but never commits as a complete authorized comparison',async()=>{
 const h=harness(proximityDrawing()),config={...proximityConfig,maxDistanceChecks:1},request={...h.request(),config},p=await h.api.simulateMergeStrokes({expected:request.expected,ids:request.ids,config});
 assert.equal(p.status,'simulated',JSON.stringify(p.errors));assert.equal(p.impact.status,'partial');const before=JSON.stringify(h.history),r=await h.api.mergeStrokes(request);assert.equal(r.status,'rejected');assert.equal(r.errors[0].code,'MERGE_COMPARISON_INCOMPLETE');assert.equal(JSON.stringify(h.history),before);
});
test('exact merge still permits explicit application with partial sampled coverage without claiming completeness',async()=>{
 const h=harness(),request={...h.request(),config:{maxDistanceChecks:1}},p=await h.api.simulateMergeStrokes({expected:request.expected,ids:request.ids,config:request.config}),r=await h.api.mergeStrokes(request);
 assert.equal(p.status,'simulated',JSON.stringify(p.errors));assert.equal(p.impact.status,'partial');assert.equal(r.status,'applied',JSON.stringify(r.errors));assert.equal(r.impact.status,'partial');assert.equal(r.mode,'exact');assert.equal(r.addedLength,0);assert.equal(r.historyEntries,1);
});
