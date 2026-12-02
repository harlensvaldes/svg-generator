/* Test-only reproduction of organization already recorded by the specialist.
   No creative decisions or geometry inferred by this helper. */
'use strict';
function fromReference(before,reference,E){
  const operations=[],zoneRef=new Map();
  // Preserve the historical generated IDs, then apply the reference zone order.
  for(const z of [...reference.zones].sort((a,b)=>Number(a.id.split('-').at(-1))-Number(b.id.split('-').at(-1)))){
    const alias=`z${zoneRef.size}`;zoneRef.set(z.id,{ref:alias});
    operations.push({type:'createZone',as:alias,name:z.name,ids:reference.strokes.filter(s=>s.zone===z.id).map(s=>s.id)});
  }
  for(let i=reference.zones.length-1;i>=0;i--)operations.push({type:'moveZone',zone:zoneRef.get(reference.zones[i].id),before:i===reference.zones.length-1?null:zoneRef.get(reference.zones[i+1].id)});
  for(const [i,g] of reference.groups.entries())operations.push({type:'createGroup',as:`g${i}`,name:g.name,ids:g.members},{type:'setGroupMembers',group:{ref:`g${i}`},ids:g.members});
  for(const pass of ['main','detail','micro']){
    const strokes=reference.strokes.filter(s=>s.pass===pass);if(strokes.length)operations.push({type:'setPass',ids:strokes.map(s=>s.id),pass});
  }
  for(const zonePinned of [false,true])for(const passPinned of [false,true]){
    const strokes=reference.strokes.filter(s=>s.zonePinned===zonePinned&&s.passPinned===passPinned);
    if(strokes.length)operations.push({type:'setPins',ids:strokes.map(s=>s.id),zonePinned,passPinned});
  }
  const old=new Map(before.strokes.map(s=>[s.id,s])),reversed=reference.strokes.filter(s=>old.get(s.id).d!==s.d);
  if(reversed.some(s=>E.reversePath(old.get(s.id).d)!==s.d))throw new Error('Reference has geometry changes beyond explicit reversals');
  if(reversed.length)operations.push({type:'reverseStrokes',ids:reversed.map(s=>s.id)});
  operations.push({type:'permute',ids:reference.strokes.map(s=>s.id)});
  return operations;
}
module.exports={fromReference};
