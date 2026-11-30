const {test} = require('node:test');
const assert = require('node:assert/strict');
const Editor = require('../studio/static/editor-document.js');

function drawing() {
  const doc=Editor.create(100,80);
  doc.strokes=['a','b','c','d'].map((id,i)=>({id,d:`M ${i*10} 10 L ${i*10+5} 20`,width:2,color:'#000000',group:null,outer:false}));
  return doc;
}

test('a gesture is undone as one action and a new edit discards redo',()=>{
  const history=Editor.history(drawing());
  const edited=Editor.clone(history.present);
  edited.maskEdits.push({mode:'add',size:6,points:[[10,10],[15,10],[20,10]]});
  Editor.commit(history,'Añadir tinta',edited);
  assert.equal(history.present.maskEdits.length,1);
  Editor.undo(history);
  assert.equal(history.present.maskEdits.length,0);
  Editor.redo(history);
  assert.deepEqual(history.present.maskEdits[0].points,[[10,10],[15,10],[20,10]]);
  Editor.undo(history);
  Editor.commit(history,'Mover trazo',Editor.move(history.present,['d'],'a'));
  assert.equal(history.future.length,0);
  assert.deepEqual(history.present.strokes.map(s=>s.id),['d','a','b','c']);
});

test('moving a selection preserves its internal drawing order',()=>{
  const edited=Editor.move(drawing(),['d','b'],'a');
  assert.deepEqual(edited.strokes.map(s=>s.id),['b','d','a','c']);
  assert.deepEqual(drawing().strokes.map(s=>s.id),['a','b','c','d']);
});

test('grouping gathers selected strokes and moves the whole group together',()=>{
  const grouped=Editor.group(drawing(),['a','c'],'Cara');
  assert.deepEqual(grouped.strokes.map(s=>s.id),['a','c','b','d']);
  assert.equal(grouped.groups[0].name,'Cara');
  assert.equal(grouped.strokes[0].group,grouped.strokes[1].group);
  const moved=Editor.move(grouped,['a','c'],null);
  assert.deepEqual(moved.strokes.map(s=>s.id),['b','d','a','c']);
});

test('reversing a cubic preserves its curve and swaps the control points',()=>{
  assert.equal(Editor.reversePath('M 10 20 C 20 30 40 50 60 70 L 80 70'),'M 80 70 L 60 70 C 40 50 20 30 10 20');
});

test('reversing circular pupil arcs flips sweep without flattening geometry',()=>{
  assert.equal(Editor.reversePath('M 15 10 A 5 5 0 1 0 5 10 A 5 5 0 1 0 15 10 Z'),
    'M 15 10 A 5 5 0 1 1 5 10 A 5 5 0 1 1 15 10 Z');
});

test('imported documents reject duplicate IDs, dangling groups and invalid mask coordinates',()=>{
  const duplicate=drawing();duplicate.strokes[1].id='a';
  assert.throws(()=>Editor.validate(duplicate));
  const group=drawing();group.strokes[0].group='missing';assert.throws(()=>Editor.validate(group));
  for(const point of [[NaN,10],[-1,10],[101,10]]) {
    const doc=drawing();doc.maskEdits=[{mode:'remove',size:5,points:[point]}];
    assert.throws(()=>Editor.validate(doc));
  }
});

test('imported paths reject executable attributes, malformed geometry and unsafe widths',()=>{
  for(const d of ['M 0 0 L NaN 10','M 0 0 X 2 3','M 0 0 C 1 2']) {
    const doc=drawing();doc.strokes[0].d=d;assert.throws(()=>Editor.validate(doc));
  }
  const doc=drawing();doc.strokes[0].width=Infinity;assert.throws(()=>Editor.validate(doc));
});

test('serialized editor data preserves edited order, groups and mask operations',()=>{
  const doc=Editor.group(drawing(),['b','c'],'Ojos');
  doc.maskEdits.push({mode:'remove',size:4,points:[[0,0],[5,5]]});
  const restored=Editor.validate(JSON.parse(JSON.stringify(doc)));
  assert.deepEqual(restored,doc);
});

test('regrouping part of an existing group leaves an unambiguous flat sequence',()=>{
  const face=Editor.group(drawing(),['a','b','c'],'Cara');
  const eyes=Editor.group(face,['b','d'],'Ojos');
  assert.deepEqual(eyes.strokes.map(s=>s.id),['a','b','d','c']);
  assert.equal(eyes.strokes.find(s=>s.id==='a').group,null);
  assert.equal(eyes.strokes.find(s=>s.id==='c').group,null);
  assert.deepEqual(eyes.groups.map(g=>g.name),['Ojos']);
});

test('imported sequence IDs must be strings rather than coercible values',()=>{
  const doc=drawing();delete doc.strokes[0].id;assert.throws(()=>Editor.validate(doc));
});

test('legacy relative stroke geometry normalizes without changing its direction',()=>{
  assert.equal(Editor.normalizePath('m 10 20 c 2 3 4 5 6 7 l 8 9'),'M 10 20 C 12 23 14 25 16 27 L 24 36');
  assert.equal(Editor.reversePath('m 10 20 l 10 0'),'M 20 20 L 10 20');
});
