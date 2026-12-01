// Run with the existing Playwright page; start render_server.py locally first.
// Invoke before extraction with phase='input', afterwards with phase='output'.
async function render(page,phase='input') {
 await page.goto('http://127.0.0.1:8769');
 return await page.evaluate(async phase=>{
  const rows=await(await fetch('matrix.json')).json();let count=0;
  const pairs=phase==='input'?[['original.svg','original.png']]:[['strokes.svg','strokes-preview.png'],['strokes-magenta-diagnostic.svg','strokes-magenta-diagnostic.png']];
  for(const r of rows)for(const [src,dest] of pairs){
   const resp=await fetch(r.id+'/'+src);if(!resp.ok)continue;
   const svg=await resp.text();const img=new Image();img.src='data:image/svg+xml;base64,'+btoa(svg);await img.decode();
   const c=document.createElement('canvas');c.width=256;c.height=256;const ctx=c.getContext('2d');
   ctx.fillStyle='white';ctx.fillRect(0,0,256,256);ctx.drawImage(img,0,0);
   const saved=await fetch('/',{method:'POST',body:JSON.stringify({path:r.id+'/'+dest,data:c.toDataURL('image/png').split(',')[1]})});
   if(!saved.ok)throw Error('PNG save failed');count++;
  }
  return {count,userAgent:navigator.userAgent,method:'SVG decoded to canvas PNG 256x256, white background'};
 },phase);
}
