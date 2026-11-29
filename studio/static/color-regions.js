/* Isolate one connected fill from the M/L/Z even-odd paths emitted by Studio. */
(function(root) {
  'use strict';
  function contains(points, x, y) {
    let inside=false;
    for(let i=0,j=points.length-1;i<points.length;j=i++) {
      const [xi,yi]=points[i], [xj,yj]=points[j];
      if((yi>y)!==(yj>y) && x<(xj-xi)*(y-yi)/(yj-yi)+xi) inside=!inside;
    }
    return inside;
  }
  function parse(d) {
    // Legacy SVGs may contain relative or curved commands; do not interpret
    // them as absolute polygons or silently alter their geometry.
    if(typeof d!=='string'||/[mlzacqhstvACQHSTV]/.test(d)) return null;
    const parts=d.match(/M\s+[^M]*?Z/gi);
    if(!parts||parts.join(' ').replace(/\s+/g,' ').trim()!==d.replace(/\s+/g,' ').trim()) return null;
    const rings=[];
    for(const part of parts) {
      const numbers=(part.match(/[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?/gi)||[]).map(Number);
      if(numbers.length<6||numbers.length%2||numbers.some(n=>!Number.isFinite(n))) return null;
      const points=[];
      for(let i=0;i<numbers.length;i+=2) points.push([numbers[i],numbers[i+1]]);
      let area=0;
      for(let i=0,j=points.length-1;i<points.length;j=i++) area+=points[j][0]*points[i][1]-points[i][0]*points[j][1];
      rings.push({part,points,area:Math.abs(area)});
    }
    return rings;
  }
  function splitPath(d,x,y) {
    const rings=parse(d);
    if(!rings||!Number.isFinite(x)||!Number.isFinite(y)) return null;
    const hits=rings.map((ring,index)=>contains(ring.points,x,y)?index:-1).filter(index=>index>=0);
    if(!hits.length||hits.length%2===0) return null;
    const outer=hits.reduce((a,b)=>rings[a].area<=rings[b].area?a:b);
    const selected=new Set([outer]);
    for(let i=0;i<rings.length;i++) {
      if(i===outer||rings[i].area>=rings[outer].area) continue;
      const [px,py]=rings[i].points[0];
      if(!contains(rings[outer].points,px,py)) continue;
      let parent=-1;
      for(let j=0;j<rings.length;j++) {
        if(i!==j&&rings[j].area>rings[i].area&&contains(rings[j].points,px,py)&&
           (parent<0||rings[j].area<rings[parent].area)) parent=j;
      }
      if(parent===outer) selected.add(i);
    }
    return {selected:rings.filter((_,i)=>selected.has(i)).map(r=>r.part).join(' '),
      remaining:rings.filter((_,i)=>!selected.has(i)).map(r=>r.part).join(' ')};
  }
  const api={splitPath};
  if(typeof module!=='undefined'&&module.exports) module.exports=api;
  else root.ColorRegions=api;
})(globalThis);
