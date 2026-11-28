// Geometry check in Chromium; this is not a VideoScribe import test.
async page => {
  await page.goto('http://127.0.0.1:18767/base.svg');
  const result=await page.evaluate(()=>{
    const root=document.documentElement, box=root.viewBox.baseVal;
    const paths=[...root.querySelectorAll('path')], seen=new Set();
    let duplicates=0, invalid=0, outside=0, multi=0;
    for(const p of paths){
      const d=p.getAttribute('d')||'', key=[d,p.getAttribute('stroke'),p.getAttribute('stroke-width')].join('|');
      if(seen.has(key))duplicates++;seen.add(key);
      if((d.match(/[Mm]/g)||[]).length!==1)multi++;
      const b=p.getBBox(),w=Number(p.getAttribute('stroke-width'))/2,length=p.getTotalLength();
      if(!Number.isFinite(length)||length<=0)invalid++;
      if(b.x-w<box.x-0.01||b.y-w<box.y-0.01||b.x+b.width+w>box.x+box.width+0.01||b.y+b.height+w>box.y+box.height+0.01)outside++;
    }
    return {viewBox:[box.x,box.y,box.width,box.height],paths:paths.length,duplicate_exact:duplicates,invalid_length:invalid,multiple_subpaths:multi,stroke_bounds_outside:outside};
  });
  return result;
}
