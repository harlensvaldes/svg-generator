/* Image-coordinate editor state, independent of DOM and rendering. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.EditorDocument=api;})(globalThis,()=>{
  'use strict';
  const clone=value=>JSON.parse(JSON.stringify(value));
  const fail=()=>{throw new Error('Los datos de edición no son válidos.');};
  const idPattern=/^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$/;
  const finite=value=>typeof value==='number'&&Number.isFinite(value);
  function create(width,height){return {version:1,width,height,strokes:[],groups:[],maskEdits:[]};}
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
    if(!doc||doc.version!==1||![doc.width,doc.height].every(n=>Number.isInteger(n)&&n>0&&n<=30000)||doc.width*doc.height>64000000||
      !Array.isArray(doc.strokes)||doc.strokes.length>50000||!Array.isArray(doc.groups)||doc.groups.length>1000||!Array.isArray(doc.maskEdits)||doc.maskEdits.length>2000)fail();
    const groups=new Set();
    for(const group of doc.groups){if(!group||typeof group.id!=='string'||!idPattern.test(group.id)||groups.has(group.id)||typeof group.name!=='string'||!group.name.trim()||group.name.length>100)fail();groups.add(group.id);}
    const ids=new Set();let geometry=0,points=0;
    for(const stroke of doc.strokes){
      if(!stroke||typeof stroke.id!=='string'||!idPattern.test(stroke.id)||ids.has(stroke.id)||!finite(stroke.width)||stroke.width<=0||stroke.width>1000||
        !/^#[0-9a-fA-F]{6}$/.test(stroke.color)||!(stroke.group===null||groups.has(stroke.group))||typeof stroke.outer!=='boolean')fail();
      pathSegments(stroke.d);geometry+=stroke.d.length;if(geometry>16000000)fail();ids.add(stroke.id);
    }
    for(const edit of doc.maskEdits){
      if(!edit||!['add','remove'].includes(edit.mode)||!finite(edit.size)||edit.size<1||edit.size>256||!Array.isArray(edit.points)||!edit.points.length)fail();
      points+=edit.points.length;if(points>200000)fail();
      for(const point of edit.points)if(!Array.isArray(point)||point.length!==2||!finite(point[0])||!finite(point[1])||point[0]<0||point[0]>doc.width||point[1]<0||point[1]>doc.height)fail();
    }
    return doc;
  }
  function history(doc,limit=60){return {present:clone(validate(doc)),past:[],future:[],limit};}
  function commit(history,label,next){
    validate(next);if(JSON.stringify(history.present)===JSON.stringify(next))return false;
    history.past.push({label,document:history.present});if(history.past.length>history.limit)history.past.shift();
    history.present=clone(next);history.future=[];return true;
  }
  function undo(history){const entry=history.past.pop();if(!entry)return false;history.future.push({label:entry.label,document:history.present});history.present=entry.document;return true;}
  function redo(history){const entry=history.future.pop();if(!entry)return false;history.past.push({label:entry.label,document:history.present});history.present=entry.document;return true;}
  function move(doc,ids,beforeId){
    const next=clone(doc),selection=new Set(ids);
    if(selection.has(beforeId))return next;
    const moving=next.strokes.filter(s=>selection.has(s.id)),remaining=next.strokes.filter(s=>!selection.has(s.id));
    const index=beforeId==null?remaining.length:remaining.findIndex(s=>s.id===beforeId);
    if(index<0)fail();remaining.splice(index,0,...moving);next.strokes=remaining;return validate(next);
  }
  function group(doc,ids,name){
    if(typeof name!=='string'||!name.trim()||name.length>100)fail();
    const selection=new Set(ids),first=doc.strokes.findIndex(s=>selection.has(s.id));if(first<0)fail();
    let next=move(doc,ids,doc.strokes[first].id); // gather below while retaining the first selected position
    const replaced=new Set(next.strokes.filter(s=>selection.has(s.id)&&s.group).map(s=>s.group));
    for(const stroke of next.strokes)if(replaced.has(stroke.group))stroke.group=null;
    next.groups=next.groups.filter(g=>!replaced.has(g.id));
    const chosen=next.strokes.filter(s=>selection.has(s.id)),rest=next.strokes.filter(s=>!selection.has(s.id));rest.splice(first,0,...chosen);next.strokes=rest;
    let n=1;while(next.groups.some(g=>g.id===`group-${n}`))n++;
    const id=`group-${n}`;next.groups.push({id,name:name.trim()});for(const s of next.strokes)if(selection.has(s.id))s.group=id;
    next.groups=next.groups.filter(g=>next.strokes.some(s=>s.group===g.id));return validate(next);
  }
  return {clone,create,validate,pathSegments,normalizePath,reversePath,history,commit,undo,redo,move,group};
});
