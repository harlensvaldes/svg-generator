'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict');
const E=require('../studio/static/editor-document.js'),O=require('../studio/static/structured-organization.js');
const kit=require('../studio/herramientas/trazos-deterministas/src/node.js').toolkit();
function fixture(initial){
  const document=initial||E.create(80,60);if(!initial)document.strokes=[{id:'a',d:'M 1 1 L 20 20',width:2,color:'#000000',outer:false}];
  const history=E.history(document);let revision=0,dirty=false,selection=['a'];
  // Leave a real redo branch: rejecting a transaction must preserve it too.
  E.commit(history,'Human',E.setPass(history.present,['a'],'main'));E.undo(history);
  const adapter={read:()=>history.present,scope:()=>history,revision:()=>revision,available:()=>true,
    commit:(next,label)=>E.commit(history,label,next),afterCommit:()=>{revision++;dirty=true;},selection:()=>selection,select:ids=>{selection=[...ids];}};
  const api=O.create(E,kit,adapter,'identity-tests');
  return {api,history,request:operations=>({requestId:'identity',expected:api.getDocument().expected,operations}),
    observation:()=>({history:E.clone(history),revision,dirty,selection:[...selection]})};
}
const config=kind=>kind==='groups'?{create:'createGroup',rename:'renameGroup',remove:'deleteGroup',key:'group',id:'group-1'}:
  {create:'createZone',rename:'renameZone',remove:'deleteZone',key:'zone',id:'zone-user-1'};
function deletion(c,reference){return {type:c.remove,[c.key]:reference,...(c.key==='zone'?{reassignTo:null}:{})};}
for(const kind of ['groups','zones'])for(const mode of ['delete','prune','membership-prune'])for(const reference of ['alias','literal']){
  test(`${kind}: ${mode} invalidates ${reference} across a later creation atomically, retaining redo`,()=>{
    const c=config(kind),f=fixture(),operations=[{type:c.create,as:'old',name:'Old',ids:mode==='prune'?[]:['a']}];
    if(mode==='delete')operations.push(deletion(c,{ref:'old'}));
    else{
      if(mode==='membership-prune')operations.push({type:kind==='groups'?'setGroupMembers':'setZoneMembers',[c.key]:{ref:'old'},ids:[]});
      operations.push({type:'pruneEmpty'});
    }
    operations.push({type:c.create,as:'new',name:'New',ids:['a']},{type:c.rename,[c.key]:reference==='alias'?{ref:'old'}:c.id,name:'Wrong target'});
    const before=f.observation(),request=f.request(operations),simulation=f.api.simulateOrganization(request);
    assert.equal(simulation.status,'rejected','simulation must not resolve the retired reference');assert.deepEqual(f.observation(),before);
    const result=f.api.applyOrganization(request);assert.equal(result.status,'rejected');assert.equal(result.historyEntries,0);assert.deepEqual(result.operationsApplied,[]);assert.deepEqual(f.observation(),before);
    assert.equal(E.redo(f.history),true);assert.equal(f.history.present.strokes[0].pass,'main');
    assert.equal(E.undo(f.history),true);assert.deepEqual(f.history,before.history);
  });
}
for(const kind of ['groups','zones'])for(const mode of ['delete','prune'])test(`${kind}: literal references to initial removed entities never target a replacement (${mode})`,()=>{
  const c=config(kind),document=E.create(80,60);document.strokes=[{id:'a',d:'M 1 1 L 20 20',width:2,color:'#000000',outer:false}];
  document[kind]=[{id:c.id,name:'Initial',...(kind==='groups'?{members:mode==='prune'?[]:['a']}:{manual:true})}];
  if(kind==='zones'&&mode==='delete')document.strokes[0].zone=c.id;
  const f=fixture(document),before=f.observation(),operations=[mode==='prune'?{type:'pruneEmpty'}:deletion(c,c.id),{type:c.create,as:'new',name:'New',ids:['a']},{type:c.rename,[c.key]:c.id,name:'Wrong target'}];
  assert.equal(f.api.applyOrganization(f.request(operations)).status,'rejected');assert.deepEqual(f.observation(),before);
});
for(const kind of ['groups','zones'])test(`${kind}: recreation with a fresh alias gets a non-reused ID and supports exact undo/redo`,()=>{
  const c=config(kind),f=fixture(),before=E.clone(f.history.present),operations=[{type:c.create,as:'old',name:'Old',ids:['a']},deletion(c,{ref:'old'}),{type:c.create,as:'new',name:'New',ids:['a']},{type:c.rename,[c.key]:{ref:'new'},name:'Correct target'}];
  const result=f.api.applyOrganization(f.request(operations));assert.equal(result.status,'applied');assert.equal(result.historyEntries,1);assert.equal(f.history.past.length,1);assert.equal(f.history.future.length,0);
  assert.notEqual(f.history.present[kind][0].id,c.id);assert.equal(f.history.present[kind][0].name,'Correct target');assert.equal(result.aliases.old,undefined);assert.equal(result.aliases.new.id,f.history.present[kind][0].id);
  if(kind==='zones')assert.equal(f.history.present.strokes[0].zone,f.history.present.zones[0].id);
  const after=E.clone(f.history.present);assert.equal(E.undo(f.history),true);assert.deepEqual(f.history.present,before);assert.equal(E.redo(f.history),true);assert.deepEqual(f.history.present,after);
});
test('prune invalidates aliases for both entity types, and a deleted alias cannot be redeclared',()=>{
  const f=fixture(),before=f.observation();
  const r=f.api.applyOrganization(f.request([{type:'createGroup',as:'old',name:'Old',ids:[]},{type:'pruneEmpty'},{type:'createGroup',as:'old',name:'Reuse alias',ids:['a']}]));
  assert.equal(r.status,'rejected');assert.equal(r.errors[0].code,'DUPLICATE_ALIAS');assert.deepEqual(f.observation(),before);
});
