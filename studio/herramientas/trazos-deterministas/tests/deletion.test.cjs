'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict');
const {kit,E}=require('./helpers.cjs');
function doc(strokes){const d=E.create(100,100);d.strokes=strokes.map((s,i)=>({id:s.id||'s-'+i,d:s.d,width:s.width||2,color:s.color||'#000000',outer:false,...s}));return E.validate(d);}
test('deletion service is bound to the existing toolkit',()=>assert.equal(typeof kit.deletion?.prepare,'function'));
test('shared comparison measures changed geometry in both directions without editing documents',async()=>{
 const before=doc([{d:'M 10 20 L 30 20',width:2},{d:'M 60 60 L 70 60'}]),after=E.clone(before);after.strokes[0].width=8;const bytes=JSON.stringify([before,after]);
 assert.equal(typeof kit.deletion.compareDocuments,'function');const r=await kit.deletion.compareDocuments(before,after,['s-0']);assert.ok(r.impact.coverage.addedInkArea>0);assert.equal(r.impact.coverage.lostInkArea,0);assert.equal(JSON.stringify([before,after]),bytes);
 const svg=r.impact.renders.difference.svg;assert.ok(svg.lastIndexOf('fill="#0077bb"')>svg.lastIndexOf('<path data-id='),'Addition heatmap must be drawn above after-state paths');
 assert.equal(r.impact.coverage.removedInkArea,null);assert.ok(r.impact.coverage.selectedInkArea>0);assert.ok(!r.impact.warnings.some(w=>w.startsWith('La retirada cambia')));assert.match(r.impact.coverage.meaning,/all BEFORE/i);
});
test('prepare prunes known references but preserves empty groups/zones and survivor records',()=>{
 let d=doc([{d:'M 10 10 L 20 10'},{d:'M 30 30 L 40 30',opacity:.25,custom:{keep:'x'}}]);d=E.createZone(d,['s-0'],'empty after');d=E.group(d,['s-0'],'keep group');d=E.permute(d,['s-0','s-1']);
 const before=JSON.stringify(d),r=kit.deletion.prepare(d,['s-0']);assert.equal(r.integrity.ok,true);assert.equal(JSON.stringify(d),before);assert.deepEqual(r.next.strokes,[d.strokes[1]]);assert.deepEqual(r.next.groups[0].members,[]);assert.deepEqual(r.next.zones,d.zones);assert.deepEqual(r.next.manualOrder,['s-1']);assert.equal(r.removedLength,10);
});
test('invalid IDs, repeated IDs, all IDs and foreign references reject without mutation',()=>{
 const d=doc([{d:'M 1 1 L 10 1'},{d:'M 1 2 L 10 2'}]);for(const ids of [[],['missing'],['s-0','s-0'],['s-0','s-1']])assert.throws(()=>kit.deletion.prepare(d,ids));d.custom={link:'s-0'};const before=JSON.stringify(d);assert.throws(()=>kit.deletion.prepare(d,['s-0']),/referenc/i);assert.equal(JSON.stringify(d),before);
});
test('accumulated surviving ink covers a removed line although neither survivor covers it alone',async()=>{
 const d=doc([{d:'M 10 20 L 30 20'},{d:'M 10 20 L 20 20'},{d:'M 20 20 L 30 20'}]),before=JSON.stringify(d);const r=await kit.deletion.simulate(d,['s-0'],{inkCells:4096});assert.equal(r.integrity.ok,true);assert.equal(r.impact.coverage.status,'complete');assert.equal(r.impact.coverage.lostInkArea,0);assert.equal(r.impact.coverage.lostFraction,0);assert.equal(JSON.stringify(d),before);for(const n of ['before','after','difference'])assert.match(r.impact.renders[n].svg,/<svg/);
});
test('exclusive compact mark and greater width carry nonzero removed ink',async()=>{
 const compact=doc([{d:'M 10 10 L 10.05 10',width:4},{d:'M 40 40 L 60 40'}]);const r=await kit.deletion.simulate(compact,['s-0']);assert.ok(r.impact.coverage.lostInkArea>10);assert.ok(r.impact.coverage.lostFraction>.99);
 const wide=doc([{d:'M 10 20 L 30 20',width:8},{d:'M 30 20 L 10 20',width:2}]);const w=await kit.deletion.simulate(wide,['s-0']);assert.ok(w.impact.coverage.lostInkArea>0);assert.ok(w.impact.coverage.lostFraction>.5);assert.ok(w.impact.warnings.some(s=>/color|opaci|compos/i.test(s)));
});
test('visual attributes survive exactly and do not become proof of interchangeability',async()=>{
 const d=doc([{d:'M 10 20 L 30 20',color:'#ff0000',opacity:.1},{d:'M 10 20 L 30 20',color:'#0000ff',opacity:.9}]);const r=await kit.deletion.simulate(d,['s-0']);assert.deepEqual(r.next.strokes[0],d.strokes[1]);assert.equal(r.impact.coverage.visualInterchangeable,false);assert.ok(r.impact.warnings.some(s=>/opaci|opacity/i.test(s)));
});
test('budget exhaustion and cancellation are explicit partial coverage with no zero-loss claim',async()=>{
 const d=doc([{d:'M 10 20 L 30 20'},{d:'M 10 20 L 30 20'}]);const r=await kit.deletion.simulate(d,['s-0'],{maxDistanceChecks:1});assert.equal(r.impact.coverage.status,'partial');assert.equal(r.impact.coverage.lostInkArea,null);
 const controller=new AbortController();controller.abort();const c=await kit.deletion.simulate(d,['s-0'],{}, {signal:controller.signal});assert.equal(c.impact.coverage.status,'partial');assert.equal(c.impact.coverage.reason,'cancelled');
});
test('configuration is strict and invalid input never modifies source',()=>{
 assert.throws(()=>kit.deletion.config([]));assert.throws(()=>kit.deletion.config({unknown:1}));assert.throws(()=>kit.deletion.config({inkCells:1e9}));
});
test('unknown metadata keyed by a removed ID rejects without mutation',()=>{
 const d=doc([{id:'a',d:'M 1 1 L 10 1'},{id:'b',d:'M 1 2 L 10 2'}]);d.byStroke={a:{note:'owned by the removed stroke'}};const before=JSON.stringify(d);assert.throws(()=>kit.deletion.prepare(d,['a']),/referenc/i);assert.equal(JSON.stringify(d),before);
});
test('unresolved widely separated selected marks never claim zero removed ink',async()=>{
 const d=doc([{id:'a',d:'M 0 0 L .05 0',width:1},{id:'b',d:'M 999999 0 L 999999.05 0',width:1},{id:'keep',d:'M 50 50 L 60 50'}]);const r=await kit.deletion.simulate(d,['a','b'],{inkCells:4096});assert.equal(r.impact.coverage.status,'partial');assert.equal(r.impact.coverage.reason,'unresolved-selected-ink');assert.equal(r.impact.coverage.removedInkArea,null);assert.equal(r.impact.coverage.lostInkArea,null);assert.deepEqual(r.impact.coverage.unresolvedIds,['a','b']);
});
test('every selected participant must be resolved even when other selected ink is sampled',async()=>{
 const d=doc([{id:'large',d:'M 0 0 L 500 0',width:20},{id:'tiny',d:'M 999999 0 L 999999.05 0',width:1},{id:'keep',d:'M 50 50 L 60 50'}]);const r=await kit.deletion.simulate(d,['large','tiny'],{inkCells:4096});assert.equal(r.impact.coverage.status,'partial');assert.ok(r.impact.coverage.selectedSamples>0);assert.ok(r.impact.coverage.resolvedIds.includes('large'));assert.ok(r.impact.coverage.unresolvedIds.includes('tiny'));assert.equal(r.impact.coverage.lostFraction,null);
});
