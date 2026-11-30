const {test}=require('node:test');
const assert=require('node:assert/strict');
const E=require('../studio/static/editor-document.js');
function drawing(){const doc=E.create(100,80);doc.strokes=['a','b','c','d'].map((id,i)=>({id,d:`M ${i*20+5} 10 L ${i*20+15} 10`,width:2,color:'#000000',outer:false,group:null}));return doc;}
function classified(){const doc=drawing();doc.zones=[{id:'z1',name:'Zona 1',manual:false},{id:'z2',name:'Zona 2',manual:false}];doc.strokes.forEach((s,i)=>{s.zone=i%2?'z2':'z1';s.zonePinned=false;s.pass=i<2?'main':'detail';s.exterior=i===0;});return doc;}

test('grouping nonadjacent strokes preserves sequence and existing overlapping groups',()=>{
  const first=E.group(drawing(),['a','c'],'Cara');
  const second=E.group(first,['b','c'],'Detalles');
  assert.deepEqual(second.strokes.map(s=>s.id),['a','b','c','d']);
  assert.deepEqual(second.groups.map(g=>g.members),[['a','c'],['b','c']]);
  assert.deepEqual(first.groups[0].members,['a','c']);
});
test('moving an individual member across another group is permitted',()=>{
  const grouped=E.group(drawing(),['a','c'],'Cara');
  const moved=E.move(grouped,['c'],null);
  assert.deepEqual(moved.strokes.map(s=>s.id),['a','b','d','c']);
  assert.deepEqual(moved.groups[0].members,['a','c']);
});
test('legacy groups migrate with exact existing drawing order and mask',()=>{
  const old={version:1,width:100,height:80,groups:[{id:'face',name:'Cara'}],maskEdits:[{mode:'remove',size:2,points:[[5,5]]}],strokes:drawing().strokes};
  old.strokes[0].group='face';old.strokes[2].group='face';
  const next=E.upgrade(old);
  assert.equal(next.version,2);assert.deepEqual(next.groups[0].members,['a','c']);
  assert.deepEqual(next.strokes.map(s=>s.id),['a','b','c','d']);assert.deepEqual(next.maskEdits,old.maskEdits);
  assert.equal(old.version,1);assert.equal(old.strokes[0].group,'face');
});
test('policy switching preserves every path and restores the last manual sequence',()=>{
  const doc=classified(),original=doc.strokes.map(s=>s.d);
  const objects=E.setOrderPolicy(doc,'objects');
  assert.deepEqual(objects.strokes.map(s=>s.id),['a','c','b','d']);
  const passes=E.setOrderPolicy(objects,'passes');
  assert.deepEqual(passes.strokes.map(s=>s.id),['a','b','c','d']);
  const manual=E.setOrderPolicy(passes,'manual');assert.deepEqual(manual.strokes.map(s=>s.d),original);
  const moved=E.move(objects,['d'],'a');assert.equal(moved.orderPolicy,'manual');
  assert.deepEqual(E.setOrderPolicy(E.setOrderPolicy(moved,'passes'),'manual').strokes.map(s=>s.id),['d','a','c','b']);
});
test('zone reassignment and new zones preserve order, mark stale policy and keep manual groups',()=>{
  const doc=E.group(E.setOrderPolicy(classified(),'objects'),['a','d'],'Elegidos');
  const assigned=E.assignZone(doc,['c'],'z2');
  assert.deepEqual(assigned.strokes.map(s=>s.id),doc.strokes.map(s=>s.id));assert.equal(assigned.orderStale,true);
  const next=E.createZone(assigned,['b','c'],'Accesorio');
  assert.equal(next.zones.at(-1).manual,true);assert.equal(next.strokes.find(s=>s.id==='c').zonePinned,true);
  assert.deepEqual(next.groups,doc.groups);
});
test('analysis preserves pinned assignments, manual groups and sequence',()=>{
  let doc=E.assignZone(E.group(classified(),['a','c'],'Grupo'),['a'],'z2');
  const assignments=Object.fromEntries(doc.strokes.map(s=>[s.id,{zone:'z1',pass:'micro',exterior:false}]));
  const next=E.applyAnalysis(doc,{version:1,grid:{width:100,height:80},zones:doc.zones.map(z=>({...z,path:'',bounds:[0,0,100,80]})),assignments});
  assert.equal(next.strokes[0].zone,'z2');assert.equal(next.strokes[1].zone,'z1');
  assert.deepEqual(next.groups,doc.groups);assert.deepEqual(next.strokes.map(s=>s.id),doc.strokes.map(s=>s.id));
});
test('invalid memberships, duplicate manual sequence and dangling zones are rejected',()=>{
  const doc=E.upgrade(drawing());
  const badGroup=E.clone(doc);badGroup.groups=[{id:'g',name:'Grupo',members:['missing']}];assert.throws(()=>E.validate(badGroup));
  const badOrder=E.clone(doc);badOrder.manualOrder=['a','a','c','d'];assert.throws(()=>E.validate(badOrder));
  const badZone=E.clone(doc);badZone.strokes[0].zone='missing';assert.throws(()=>E.validate(badZone));
});
test('policy ties use stable identifier order rather than input order or locale',()=>{
  const doc=E.create(100,80);doc.strokes=['a','A'].map(id=>({id,d:'M 10 10 L 20 10',width:2,color:'#000000',outer:false,pass:'main'}));
  assert.deepEqual(E.setOrderPolicy(doc,'passes').strokes.map(s=>s.id),['A','a']);
});
test('manual pass correction survives reanalysis and does not move strokes',()=>{
  const doc=E.setPass(classified(),['c'],'main');
  const result={version:1,grid:{width:100,height:80},zones:doc.zones,assignments:Object.fromEntries(doc.strokes.map(s=>[s.id,{zone:'z1',pass:'micro',exterior:false}]))};
  const next=E.applyAnalysis(doc,result);assert.equal(next.strokes[2].pass,'main');assert.equal(next.strokes[0].pass,'micro');
  assert.deepEqual(next.strokes.map(s=>s.id),['a','b','c','d']);
});

test('moving zones preserves strokes and memberships until an order policy is applied',()=>{
  const original=E.group(E.setOrderPolicy(classified(),'objects'),['a','d'],'Grupo');
  const moved=E.moveZone(original,'z2','z1');
  assert.deepEqual(moved.zones.map(z=>z.id),['z2','z1']);assert.deepEqual(moved.strokes,original.strokes);
  assert.deepEqual(moved.groups,original.groups);assert.equal(moved.orderStale,true);
  assert.deepEqual(E.setOrderPolicy(moved,'objects').strokes.map(s=>s.id),['b','d','a','c']);
  assert.deepEqual(E.setOrderPolicy(E.setOrderPolicy(moved,'objects'),'manual').strokes.map(s=>s.id),['a','b','c','d']);
  assert.deepEqual(original.zones.map(z=>z.id),['z1','z2']);
});

test('zone order supports end insertion, no-op moves and undo redo',()=>{
  const original=E.upgrade(classified()),h=E.history(original);
  assert.deepEqual(E.moveZone(original,'z1','z1'),original);
  assert.deepEqual(E.moveZone(original,'z1','z2'),original);
  const next=E.moveZone(original,'z1',null);assert.equal(next.orderStale,false);
  E.commit(h,'Mover zona',next);E.undo(h);assert.deepEqual(h.present.zones,original.zones);
  E.redo(h);assert.deepEqual(h.present.zones.map(z=>z.id),['z2','z1']);
  assert.deepEqual(E.upgrade(JSON.parse(JSON.stringify(h.present))).zones,h.present.zones);
});

test('zone reanalysis retains manual ordering and appends newly discovered zones',()=>{
  let original=E.createZone(classified(),['d'],'Manual');
  const manualId=original.zones.at(-1).id;original=E.moveZone(original,manualId,'z1');original=E.moveZone(original,'z2','z1');
  const zones=[...classified().zones,{id:'z3',name:'Zona 3',manual:false}];
  const result={version:1,grid:{width:100,height:80},zones,assignments:Object.fromEntries(original.strokes.map(s=>[s.id,{zone:'z1',pass:'detail',exterior:false}]))};
  const next=E.applyAnalysis(original,result);
  assert.deepEqual(next.zones.map(z=>z.id),[manualId,'z2','z1','z3']);
  assert.equal(next.strokes.find(s=>s.id==='d').zone,manualId);
});

test('invalid zone drag identifiers are rejected without changing the document',()=>{
  const original=E.upgrade(classified()),saved=JSON.stringify(original);
  assert.throws(()=>E.moveZone(original,'missing','z1'),/datos de edición/);assert.throws(()=>E.moveZone(original,'z1','missing'),/datos de edición/);
  assert.equal(JSON.stringify(original),saved);
});

test('cleanup removes only selected strokes and preserves history, groups and manual order',()=>{
  const grouped=E.group(E.setOrderPolicy(classified(),'objects'),['a','b'],'Group');
  const history=E.history(grouped),cleaned=E.removeStrokes(grouped,['b']);
  assert.deepEqual(cleaned.strokes.map(s=>s.id),['a','c','d']);
  assert.deepEqual(cleaned.groups[0].members,['a']);
  assert.deepEqual(cleaned.manualOrder,['a','c','d']);
  assert.deepEqual(E.setOrderPolicy(cleaned,'manual').strokes.map(s=>s.id),['a','c','d']);
  assert.throws(()=>E.removeStrokes(cleaned,['missing']));
  assert.throws(()=>E.removeStrokes(cleaned,['a','c','d']));
  E.commit(history,'cleanup',cleaned);E.undo(history);assert.deepEqual(history.present,grouped);
  E.redo(history);assert.deepEqual(history.present,cleaned);
});
