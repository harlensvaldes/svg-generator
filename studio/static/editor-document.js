/* Image-coordinate editor state, independent of DOM and rendering. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.EditorDocument=api;})(globalThis,()=>{
  'use strict';
  const clone=value=>JSON.parse(JSON.stringify(value));
  const fail=()=>{throw new Error('Los datos de edición no son válidos.');};
  const idPattern=/^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$/;
  const finite=value=>typeof value==='number'&&Number.isFinite(value);
  function create(width,height){return {version:2,width,height,strokes:[],groups:[],zones:[],maskEdits:[],manualOrder:null,orderPolicy:'manual',orderStale:false,zoneGrid:null};}
  function pathSegments(data){
    if(typeof data!=='string'||!data.length||data.length>2000000||/[^MLCAZmlcaz0-9.,eE+\-\s]/.test(data))fail();
    const tokens=data.match(/[MLCAZmlcaz]|[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?/g)||[];
    const arity={M:2,L:2,C:6,A:7,Z:0},segments=[];let i=0,start=null,current=null;
    while(i<tokens.length){
      const original=tokens[i++],command=original.toUpperCase();if(!(command in arity))fail();
      const values=tokens.slice(i,i+arity[command]).map(Number);i+=arity[command];
      if(values.length!==arity[command]||values.some(v=>!finite(v)||Math.abs(v)>1000000))fail();
      if(original!==command&&command!=='Z'){
        const origin=current||[0,0];
        if(command==='A'){values[5]+=origin[0];values[6]+=origin[1];}
        else for(let j=0;j<values.length;j++)values[j]+=origin[j%2];
      }
      if(command==='M'){if(start)fail();start=values;current=values;}
      else {
        if(!start)fail();
        if(command==='A'&&(values[0]<0||values[1]<0||![0,1].includes(values[3])||![0,1].includes(values[4])))fail();
        const end=command==='Z'?start:values.slice(-2);
        segments.push({command,values,start:current,end});current=end;
        if(command==='Z'&&i!==tokens.length)fail();
      }
    }
    if(!start||!segments.length)fail();return {start,segments};
  }
  function normalizePath(data){const {start,segments}=pathSegments(data);return [`M ${start.join(' ')}`,...segments.map(s=>s.command+(s.values.length?' '+s.values.join(' '):''))].join(' ');}
  function reversePath(data){
    const {start,segments}=pathSegments(data),closed=segments.at(-1).command==='Z';
    const edges=closed?segments.slice(0,-1):segments;
    let end=closed?start:edges.at(-1).end;
    const output=[`M ${end.join(' ')}`];
    if(closed&&edges.at(-1).end.some((v,i)=>v!==start[i]))output.push(`L ${edges.at(-1).end.join(' ')}`);
    for(const edge of [...edges].reverse()){
      if(edge.command==='C')output.push(`C ${[...edge.values.slice(2,4),...edge.values.slice(0,2),...edge.start].join(' ')}`);
      else if(edge.command==='A')output.push(`A ${[...edge.values.slice(0,4),1-edge.values[4],...edge.start].join(' ')}`);
      else output.push(`L ${edge.start.join(' ')}`);
    }
    if(closed)output.push('Z');return output.join(' ');
  }
  function validate(doc){
    if(!doc||![1,2].includes(doc.version)||![doc.width,doc.height].every(n=>Number.isInteger(n)&&n>0&&n<=30000)||doc.width*doc.height>64000000||
      !Array.isArray(doc.strokes)||doc.strokes.length>50000||!Array.isArray(doc.groups)||doc.groups.length>1000||!Array.isArray(doc.maskEdits)||doc.maskEdits.length>2000)fail();
    const legacy=doc.version===1;doc=clone(doc);
    if(legacy){
      const known=new Set(doc.groups.map(g=>g?.id));
      for(const s of doc.strokes)if(!(s.group===null||known.has(s.group)))fail();
      doc.groups=doc.groups.map(g=>({...g,members:doc.strokes.filter(s=>s.group===g.id).map(s=>s.id)}));
      doc.version=2;doc.zones=[];doc.manualOrder=doc.strokes.map(s=>s.id);doc.orderPolicy='manual';doc.orderStale=false;doc.zoneGrid=null;
    }
    if(doc.zones===undefined)doc.zones=[];
    if(!Array.isArray(doc.zones)||doc.zones.length>1000)fail();
    if(doc.manualOrder===undefined)doc.manualOrder=null;
    if(doc.orderPolicy===undefined)doc.orderPolicy='manual';if(doc.orderStale===undefined)doc.orderStale=false;
    if(!['manual','objects','passes'].includes(doc.orderPolicy)||typeof doc.orderStale!=='boolean')fail();
    if(doc.zoneGrid!=null&&(!Number.isInteger(doc.zoneGrid.width)||!Number.isInteger(doc.zoneGrid.height)||Math.min(doc.zoneGrid.width,doc.zoneGrid.height)<1||Math.max(doc.zoneGrid.width,doc.zoneGrid.height)>320))fail();
    const zones=new Set();
    for(const zone of doc.zones){
      if(!zone||typeof zone.id!=='string'||!idPattern.test(zone.id)||zones.has(zone.id)||typeof zone.name!=='string'||!zone.name.trim()||zone.name.length>100||typeof zone.manual!=='boolean')fail();
      if(zone.path!=null&&(typeof zone.path!=='string'||zone.path.length>1000000||/[^MLZmlz0-9eE+.,\-\s]/.test(zone.path)))fail();
      if(zone.bounds!=null&&(!Array.isArray(zone.bounds)||zone.bounds.length!==4||!zone.bounds.every(finite)))fail();
      zones.add(zone.id);
    }
    const groups=new Set();
    for(const group of doc.groups){if(!group||typeof group.id!=='string'||!idPattern.test(group.id)||groups.has(group.id)||typeof group.name!=='string'||!group.name.trim()||group.name.length>100||!Array.isArray(group.members)||new Set(group.members).size!==group.members.length)fail();groups.add(group.id);}
    const ids=new Set();let geometry=0,points=0;
    for(const stroke of doc.strokes){
      if(!stroke||typeof stroke.id!=='string'||!idPattern.test(stroke.id)||ids.has(stroke.id)||!finite(stroke.width)||stroke.width<=0||stroke.width>1000||
        !/^#[0-9a-fA-F]{6}$/.test(stroke.color)||typeof stroke.outer!=='boolean')fail();
      if(stroke.group!=null&&!legacy)fail();delete stroke.group;
      if(stroke.zone===undefined)stroke.zone=null;if(stroke.zonePinned===undefined)stroke.zonePinned=false;
      if(stroke.pass===undefined)stroke.pass='detail';if(stroke.exterior===undefined)stroke.exterior=false;
      if(stroke.passPinned===undefined)stroke.passPinned=false;
      if(!(stroke.zone===null||zones.has(stroke.zone))||typeof stroke.zonePinned!=='boolean'||typeof stroke.passPinned!=='boolean'||!['main','detail','micro'].includes(stroke.pass)||typeof stroke.exterior!=='boolean')fail();
      pathSegments(stroke.d);geometry+=stroke.d.length;if(geometry>16000000)fail();ids.add(stroke.id);
    }
    for(const group of doc.groups)for(const id of group.members)if(typeof id!=='string'||!ids.has(id))fail();
    if(doc.manualOrder!==null&&(!Array.isArray(doc.manualOrder)||doc.manualOrder.length!==ids.size||new Set(doc.manualOrder).size!==ids.size||doc.manualOrder.some(id=>typeof id!=='string'||!ids.has(id))))fail();
    for(const edit of doc.maskEdits){
      if(!edit||!['add','remove'].includes(edit.mode)||!finite(edit.size)||edit.size<1||edit.size>256||!Array.isArray(edit.points)||!edit.points.length)fail();
      points+=edit.points.length;if(points>200000)fail();
      for(const point of edit.points)if(!Array.isArray(point)||point.length!==2||!finite(point[0])||!finite(point[1])||point[0]<0||point[0]>doc.width||point[1]<0||point[1]>doc.height)fail();
    }
    return doc;
  }
  function history(doc,limit=60){return {present:clone(validate(doc)),past:[],future:[],limit};}
  function commit(history,label,next){
    next=validate(next);if(JSON.stringify(history.present)===JSON.stringify(next))return false;
    history.past.push({label,document:history.present});if(history.past.length>history.limit)history.past.shift();
    history.present=clone(next);history.future=[];return true;
  }
  function undo(history){const entry=history.past.pop();if(!entry)return false;history.future.push({label:entry.label,document:history.present});history.present=entry.document;return true;}
  function redo(history){const entry=history.future.pop();if(!entry)return false;history.past.push({label:entry.label,document:history.present});history.present=entry.document;return true;}
  function move(doc,ids,beforeId){
    const next=validate(doc),selection=new Set(ids);if([...selection].some(id=>!next.strokes.some(s=>s.id===id)))fail();
    if(selection.has(beforeId))return next;
    const moving=next.strokes.filter(s=>selection.has(s.id)),remaining=next.strokes.filter(s=>!selection.has(s.id));
    const index=beforeId==null?remaining.length:remaining.findIndex(s=>s.id===beforeId);
    if(index<0)fail();remaining.splice(index,0,...moving);next.strokes=remaining;next.manualOrder=remaining.map(s=>s.id);next.orderPolicy='manual';next.orderStale=false;return validate(next);
  }
  function removeStrokes(doc,ids){
    const next=validate(doc),chosen=new Set(ids),known=new Set(next.strokes.map(s=>s.id));
    if(!chosen.size||[...chosen].some(id=>!known.has(id))||chosen.size===known.size)fail();
    next.strokes=next.strokes.filter(s=>!chosen.has(s.id));
    for(const group of next.groups)group.members=group.members.filter(id=>!chosen.has(id));
    if(next.manualOrder!==null)next.manualOrder=next.manualOrder.filter(id=>!chosen.has(id));
    return validate(next);
  }
  function permute(doc,ids){
    const next=validate(doc),known=new Map(next.strokes.map(s=>[s.id,s]));
    if(!Array.isArray(ids)||ids.length!==known.size||new Set(ids).size!==known.size||ids.some(id=>typeof id!=='string'||!known.has(id)))fail();
    next.strokes=ids.map(id=>known.get(id));next.manualOrder=[...ids];next.orderPolicy='manual';next.orderStale=false;
    return validate(next);
  }
  function pruneEmpty(doc){
    // Validate before filtering: invalid references must never be repaired by pruning.
    validate(doc);
    if(doc.version!==2)throw new Error('La limpieza requiere un documento versión 2; actualícelo antes de limpiar.');
    // Keep the stored values, including absent optional fields; validate adds defaults.
    const next=clone(doc),usedZones=new Set(next.strokes.map(stroke=>stroke.zone));
    if(next.zones!==undefined)next.zones=next.zones.filter(zone=>usedZones.has(zone.id));
    next.groups=next.groups.filter(group=>group.members.length>0);
    return next;
  }
  function group(doc,ids,name){
    if(typeof name!=='string'||!name.trim()||name.length>100)fail();
    const next=validate(doc),selection=new Set(ids);if(!selection.size||[...selection].some(id=>!next.strokes.some(s=>s.id===id)))fail();
    let n=1;while(next.groups.some(g=>g.id===`group-${n}`))n++;
    const id=`group-${n}`;next.groups.push({id,name:name.trim(),members:next.strokes.filter(s=>selection.has(s.id)).map(s=>s.id)});return validate(next);
  }
  function ungroup(doc,ids){const next=validate(doc),chosen=new Set(ids);for(const g of next.groups)g.members=g.members.filter(id=>!chosen.has(id));next.groups=next.groups.filter(g=>g.members.length);return validate(next);}
  function assignZone(doc,ids,zoneId){
    const next=validate(doc),chosen=new Set(ids);if(zoneId!==null&&!next.zones.some(z=>z.id===zoneId))fail();
    for(const s of next.strokes)if(chosen.has(s.id)){s.zone=zoneId;s.zonePinned=zoneId!==null;}
    next.orderStale=next.orderPolicy!=='manual';return validate(next);
  }
  function createZone(doc,ids,name){
    const next=validate(doc);if(!ids.length)fail();let n=1;while(next.zones.some(z=>z.id===`zone-user-${n}`))n++;
    const id=`zone-user-${n}`;next.zones.push({id,name,manual:true});return assignZone(next,ids,id);
  }
  function setPass(doc,ids,role){const next=validate(doc),chosen=new Set(ids);if(!['main','detail','micro'].includes(role))fail();for(const s of next.strokes)if(chosen.has(s.id)){s.pass=role;s.passPinned=true;}next.orderStale=next.orderPolicy!=='manual';return validate(next);}
  function moveZone(doc,id,beforeId){
    const next=validate(doc),index=next.zones.findIndex(z=>z.id===id);
    if(index<0||(beforeId!==null&&!next.zones.some(z=>z.id===beforeId)))fail();
    if(id===beforeId)return next;
    const [moving]=next.zones.splice(index,1),target=beforeId===null?next.zones.length:next.zones.findIndex(z=>z.id===beforeId);
    next.zones.splice(target,0,moving);
    if(target!==index)next.orderStale=next.orderPolicy!=='manual';
    return validate(next);
  }
  function applyAnalysis(doc,result){
    const next=validate(doc);
    if(!result||result.version!==1||!Array.isArray(result.zones)||!result.assignments||Object.keys(result.assignments).length!==next.strokes.length)fail();
    const names=new Map(next.zones.map(z=>[z.id,z.name]));
    const priorOrder=new Map(next.zones.map((z,i)=>[z.id,i]));
    next.zones=[...result.zones.map(z=>({...z,name:names.get(z.id)||z.name,manual:false})),...next.zones.filter(z=>z.manual)]
      .sort((a,b)=>(priorOrder.get(a.id)??Infinity)-(priorOrder.get(b.id)??Infinity));next.zoneGrid=result.grid;
    for(const s of next.strokes){
      const a=result.assignments[s.id];if(!Object.hasOwn(result.assignments,s.id)||!a||!next.zones.some(z=>z.id===a.zone)||!['main','detail','micro'].includes(a.pass)||typeof a.exterior!=='boolean')fail();
      if(!s.zonePinned||!next.zones.some(z=>z.id===s.zone)){s.zone=a.zone;s.zonePinned=false;}
      if(!s.passPinned)s.pass=a.pass;s.exterior=a.exterior;
    }
    next.orderStale=next.orderPolicy!=='manual';return validate(next);
  }
  function setOrderPolicy(doc,policy,geometry={}){
    const next=validate(doc);if(!['manual','objects','passes'].includes(policy))fail();
    if(next.manualOrder===null||next.orderPolicy==='manual')next.manualOrder=next.strokes.map(s=>s.id);
    if(policy==='manual'){
      const lookup=new Map(next.strokes.map(s=>[s.id,s]));next.strokes=next.manualOrder.map(id=>lookup.get(id));
    }else{
      const zones=new Map(next.zones.map((z,i)=>[z.id,i])),ranks={main:0,detail:1,micro:2},buckets=new Map();
      const endpoint=s=>{const p=pathSegments(s.d);return geometry[s.id]||{start:p.start,end:p.segments.at(-1).end};};
      const ends=new Map(next.strokes.map(s=>[s.id,endpoint(s)]));
      for(const s of next.strokes){const z=zones.get(s.zone)??next.zones.length,p=ranks[s.pass],key=policy==='objects'?[z,p]:[p,z],label=key.join(':');if(!buckets.has(label))buckets.set(label,{key,strokes:[]});buckets.get(label).strokes.push(s);}
      const ordered=[];let pen=null;
      for(const bucket of [...buckets.values()].sort((a,b)=>a.key[0]-b.key[0]||a.key[1]-b.key[1])){
        const remaining=bucket.strokes.sort((a,b)=>{const x=ends.get(a.id).start,y=ends.get(b.id).start;return x[1]-y[1]||x[0]-y[0]||(a.id<b.id?-1:a.id>b.id?1:0);});
        if(remaining.length>1500){ordered.push(...remaining);pen=ends.get(remaining.at(-1).id).end;continue;}
        while(remaining.length){let best=0,distance=Infinity;if(pen)for(let i=0;i<remaining.length;i++){const s=remaining[i],p=ends.get(s.id).start,d=(p[0]-pen[0])**2+(p[1]-pen[1])**2;if(d<distance||(d===distance&&s.id<remaining[best].id)){best=i;distance=d;}}const [s]=remaining.splice(best,1);ordered.push(s);pen=ends.get(s.id).end;}
      }
      next.strokes=ordered;
    }
    next.orderPolicy=policy;next.orderStale=false;return validate(next);
  }
  return {clone,create,validate,upgrade:validate,pathSegments,normalizePath,reversePath,history,commit,undo,redo,move,permute,removeStrokes,pruneEmpty,group,ungroup,assignZone,createZone,applyAnalysis,setOrderPolicy,setPass,moveZone};
});
