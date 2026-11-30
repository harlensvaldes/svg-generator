/* Geometry-only lasso selection and bounded sampling of native SVG curves. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.StrokeSelection=api;})(globalThis,()=>{
  'use strict';
  const EPS=1e-8,cross=(a,b)=>a[0]*b[1]-a[1]*b[0],sub=(a,b)=>[a[0]-b[0],a[1]-b[1]];
  function validPolygon(polygon){
    if(!Array.isArray(polygon)||polygon.length<3||polygon.some(p=>!Array.isArray(p)||p.length!==2||!p.every(Number.isFinite)))return false;
    const a=polygon[0],b=polygon.find(p=>Math.hypot(p[0]-a[0],p[1]-a[1])>EPS);
    return Boolean(b&&polygon.some(p=>Math.abs(cross(sub(b,a),sub(p,a)))>EPS));
  }
  function onSegment(p,a,b){const r=sub(b,a),q=sub(p,a);if(Math.hypot(...r)<=EPS)return Math.hypot(...q)<=EPS;return Math.abs(cross(r,q))<=EPS*Math.max(1,Math.hypot(...r))&&q[0]*r[0]+q[1]*r[1]>=-EPS&&q[0]*r[0]+q[1]*r[1]<=r[0]*r[0]+r[1]*r[1]+EPS;}
  function inside(p,polygon){
    let result=false;
    for(let i=0,j=polygon.length-1;i<polygon.length;j=i++){
      const a=polygon[j],b=polygon[i];if(onSegment(p,a,b))return true;
      if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])result=!result;
    }
    return result;
  }
  function measure(points,polygon){
    let insideLength=0,totalLength=0,touches=false;
    if(!validPolygon(polygon))return {insideLength,totalLength,touches};
    for(let i=1;i<points.length;i++){
      const a=points[i-1],b=points[i],r=sub(b,a),length=Math.hypot(...r);totalLength+=length;
      if(length<=EPS){touches=touches||inside(a,polygon);continue;}
      const cuts=[0,1];touches=touches||inside(a,polygon)||inside(b,polygon);
      for(let j=0;j<polygon.length;j++){
        const c=polygon[j],d=polygon[(j+1)%polygon.length],s=sub(d,c),q=sub(c,a),denominator=cross(r,s);
        if(Math.abs(denominator)>EPS){
          const t=cross(q,s)/denominator,u=cross(q,r)/denominator;
          if(t>=-EPS&&t<=1+EPS&&u>=-EPS&&u<=1+EPS){cuts.push(Math.max(0,Math.min(1,t)));touches=true;}
        }else if(Math.abs(cross(q,r))<=EPS){
          for(const p of [c,d]){const v=sub(p,a),t=(v[0]*r[0]+v[1]*r[1])/(length*length);if(t>=-EPS&&t<=1+EPS){cuts.push(Math.max(0,Math.min(1,t)));touches=true;}}
        }
      }
      cuts.sort((x,y)=>x-y);
      for(let j=1;j<cuts.length;j++){const low=cuts[j-1],high=cuts[j];if(high-low<=EPS)continue;const t=(low+high)/2;if(inside([a[0]+t*r[0],a[1]+t*r[1]],polygon))insideLength+=(high-low)*length;}
    }
    if(points.length===1)touches=inside(points[0],polygon);
    return {insideLength,totalLength,touches:touches||insideLength>0};
  }
  function select(geometry,polygon,criterion='majority'){
    if(!['majority','touch'].includes(criterion))throw new Error('El criterio del lazo no es válido.');
    if(!validPolygon(polygon))return [];
    const bounds=[Math.min(...polygon.map(p=>p[0])),Math.min(...polygon.map(p=>p[1])),Math.max(...polygon.map(p=>p[0])),Math.max(...polygon.map(p=>p[1]))],ids=[];
    for(const stroke of geometry){
      const xs=stroke.points.map(p=>p[0]),ys=stroke.points.map(p=>p[1]);
      if(Math.max(...xs)<bounds[0]||Math.min(...xs)>bounds[2]||Math.max(...ys)<bounds[1]||Math.min(...ys)>bounds[3])continue;
      const m=measure(stroke.points,polygon);
      if(criterion==='touch'?m.touches:m.totalLength>EPS&&m.insideLength>m.totalLength*.5+EPS)ids.push(stroke.id);
    }
    return [...new Set(ids)];
  }
  function combine(before,hits,mode='replace'){
    if(mode==='replace')return [...new Set(hits)];
    if(mode==='add')return [...new Set([...before,...hits])];
    if(mode==='remove'){const excluded=new Set(hits);return [...before].filter(id=>!excluded.has(id));}
    throw new Error('El modo de selección no es válido.');
  }
  function createSampler(getElement){
    const cache=new Map();
    return strokes=>{
      const live=new Set(strokes.map(s=>s.id));for(const id of cache.keys())if(!live.has(id))cache.delete(id);
      const records=strokes.map(s=>{let c=cache.get(s.id);if(!c||c.d!==s.d){const node=getElement(s.id);if(!node)throw new Error('Los trazos no están listos para seleccionar.');c={d:s.d,length:node.getTotalLength()};cache.set(s.id,c);}return {s,c,want:Math.min(2048,Math.max(2,Math.ceil(c.length/2)+1))};});
      const extra=records.reduce((n,r)=>n+r.want-2,0),budget=500000-records.length*2,factor=extra>budget?budget/extra:1;
      return records.map(({s,c,want})=>{
        const count=2+Math.floor((want-2)*factor);
        if(c.count!==count){const node=getElement(s.id);c.points=Array.from({length:count},(_,i)=>{const p=node.getPointAtLength(c.length*i/(count-1));return [p.x,p.y];});c.count=count;}
        return {id:s.id,points:c.points,width:s.width,length:c.length,start:c.points[0],end:c.points.at(-1),closed:/[zZ]\s*$/.test(s.d)};
      });
    };
  }
  return {measure,select,combine,validPolygon,createSampler};
});
