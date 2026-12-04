'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict');
const {kit,E}=require('./helpers.cjs');
function inv(paths){const d=E.create(1000,1000);d.strokes=paths.map((p,i)=>({id:'s-'+i,d:typeof p==='string'?p:p.d,width:p.width||1,color:'#000000',outer:false}));return kit.inspector.inspect(kit.project.read(E.validate(d)));}
test('diagnostic core is available on the existing toolkit',()=>assert.equal(typeof kit.diagnostics?.run,'function'));
for(const [category,paths] of [
 ['A',['M 0 0 L 10 0','M 0 0 L 5 0 L 10 0']],
 ['B',['M 0 0 L 10 0','M 10 0 L 0 0']],
 ['C',['M 0 0 L 10 0','M 2 0 L 8 0']],
 ['D',['M 0 0 L 10 0','M 5 0 L 15 0']],
 ['E',['M 0 0 L 10 0','M 0 .1 L 10 .1']],
 ['F',['M 0 0 L 10 0 L 5 0']],
 ['G',['M 100 100 L 100.05 100']],
 ['H',['M 0 0 L 10 0','M 10 0 L 10.05 0']],
])test('known oracle '+category,()=>{const r=kit.diagnostics.run(inv(paths));assert.ok(r.findings.some(f=>f.category===category),JSON.stringify(r.findings));});
test('crossings and separated parallels are not redundant',()=>{for(const paths of [['M 0 0 L 100 0','M 50 -50 L 50 50'],['M 0 0 L 100 0','M 0 5 L 100 5']])assert.equal(kit.diagnostics.run(inv(paths)).findings.filter(f=>'ABCDE'.includes(f.category)).length,0);});
test('directional coverage, width differences, immutability and stable findings',()=>{const i=inv([{d:'M 0 0 L 10 0',width:4},{d:'M 0 0 L 10 0',width:1}]),before=JSON.stringify(i);const a=kit.diagnostics.run(i),b=kit.diagnostics.run(i),m=a.findings.find(f=>f.category==='A').measures;assert.equal(m.axis.AbyB,1);assert.equal(m.axis.BbyA,1);assert.ok(m.ink.AbyB<.6);assert.ok(m.ink.BbyA>.95);assert.equal(m.visualInterchangeable,false);assert.deepEqual(a.findings,b.findings);assert.equal(JSON.stringify(i),before);});
test('bounded and cancelled reports never claim completeness',async()=>{const i=inv(Array.from({length:20},()=> 'M 0 0 L 10 0'));assert.equal(kit.diagnostics.run(i,{maxPairs:1}).status,'partial');const c=new AbortController();c.abort();assert.equal((await kit.diagnostics.runAsync(i,{}, {signal:c.signal})).status,'partial');});
test('configuration and unknown participant errors are explicit',()=>{assert.throws(()=>kit.diagnostics.run(inv([]),{axisTolerance:-1}));assert.throws(()=>kit.diagnostics.compare(inv(['M 0 0 L 10 0']),'missing','s-0'));});
test('cubic subdivision, reversed arcs and appearance extras remain qualified',()=>{
 const curves=inv(['M 0 0 C 0 10 10 10 10 0','M 0 0 C 0 5 2.5 7.5 5 7.5 C 7.5 7.5 10 5 10 0']);const m=kit.diagnostics.compare(curves,'s-0','s-1');assert.ok(m.axis.AbyB>.95);assert.equal(m.exact,false);
 const d='M 10 0 A 10 10 0 0 1 -10 0',arcs=inv([d,E.reversePath(d)]);assert.ok(kit.diagnostics.run(arcs).findings.some(f=>f.category==='B'));
 const i=inv(['M 0 0 L 10 0','M 0 0 L 10 0']);i.strokes[0].extra={opacity:.2,timing:'later'};const r=kit.diagnostics.compare(i,'s-0','s-1');assert.equal(r.visualInterchangeable,false);assert.deepEqual(r.participants[0].extra,{opacity:.2,timing:'later'});
});
test('self overlap detects an enclosing retraced segment, not a close parallel',()=>{
 assert.ok(kit.diagnostics.run(inv(['M 0 0 L 10 0 L 15 5 L -5 0 L 15 0'])).findings.some(f=>f.category==='F'));
 assert.ok(!kit.diagnostics.run(inv(['M 0 0 L 10 0 L 10 .1 L 0 .1'])).findings.some(f=>f.category==='F'));
});
test('spatial broadphase includes the configured axis tolerance',()=>{
 const r=kit.diagnostics.run(inv(['M 0 0 L 100 0','M 0 5 L 100 5']),{axisTolerance:6,proximity:1});
 assert.equal(r.stats.candidatePairs,1);assert.ok(r.findings.some(f=>f.category==='E'));
});
test('already cancelled diagnostics do not prepare geometry',async()=>{
 const d=require('../src/diagnostics.js');let calls=0;
 const core=d.bind(E,{...kit.geometry,walker(){calls++;throw Error('must not prepare');}},kit.canonical),c=new AbortController();c.abort();
 const r=await core.runAsync(inv(['M 0 0 L 10 0']),{}, {signal:c.signal});
 assert.equal(r.reason,'cancelled');assert.equal(r.status,'partial');assert.equal(calls,0);assert.equal(r.stats.preparedStrokes,0);
});
test('oversized geometry is skipped explicitly before walking and makes the report partial',()=>{
 const i=inv(['M 0 0 L 10 0 L 20 0 L 30 0']);
 const r=kit.diagnostics.run(i,{maxSegments:2});
 assert.equal(r.status,'partial');assert.equal(r.stats.preparedStrokes,0);assert.deepEqual(r.skippedStrokes.map(s=>s.id),['s-0']);
 assert.throws(()=>kit.diagnostics.compare(i,'s-0','s-0',{maxSegments:2}),/Límite/);
});
test('spatial candidate enumeration is bounded and explicitly incomplete',()=>{
 const r=kit.diagnostics.run(inv(Array.from({length:20},()=> 'M 0 0 L 10 0')),{maxCandidateChecks:3});
 assert.equal(r.status,'partial');assert.equal(r.stats.candidateCountComplete,false);assert.equal(r.stats.candidateChecks,3);
});
test('incomplete proximity does not assert an isolated microtrace',()=>{
 const r=kit.diagnostics.run(inv(['M 0 0 L .05 0','M 0 0 L 10 0']),{maxStrokes:1});
 assert.equal(r.findings.some(f=>f.category==='G'),false);assert.equal(r.stats.unclassifiedMicro,1);
});
test('connected microtrace findings include their companion and directional pair evidence',()=>{
 const r=kit.diagnostics.run(inv(['M 0 0 L 10 0','M 10 0 L 10.05 0'])),f=r.findings.find(f=>f.category==='H');
 assert.equal(f.ids.length,2);assert.equal(f.ids[0],f.measures.microId);assert.deepEqual(f.measures.participants.map(p=>p.id),f.ids);
 assert.equal(typeof f.measures.axis.AbyB,'number');assert.ok('exclusiveA' in f.measures.ink);assert.equal(f.measures.companionId,f.ids[1]);
});
test('exact cubic axes keep exact distances and full intervals with coarse numerical samples',()=>{
 const p='M 0 0 C 0 900 900 900 900 0',i=inv([p,p]),m=kit.diagnostics.compare(i,'s-0','s-1',{maxSamples:4});
 assert.equal(m.exact,true);assert.equal(m.axis.maxDistanceA,0);assert.equal(m.axis.maxDistanceB,0);assert.deepEqual(m.axis.intervalsA,[[0,1]]);assert.deepEqual(m.axis.intervalsB,[[0,1]]);
});
