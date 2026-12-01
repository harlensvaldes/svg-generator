// Optional: call with an existing Playwright page after starting render_server.py.
// No Node filesystem imports required. Fixed canvas resolution, opaque white.
async function renderC1(page) {
 await page.goto('http://127.0.0.1:8771');
 return await page.evaluate(async()=>{
  const jobs=await(await fetch('render-jobs.json')).json();const results=[];
  for(const j of jobs){
   const svg=await(await fetch(j.source)).text();const img=new Image();
   img.src='data:image/svg+xml;base64,'+btoa(svg);await img.decode();
   const c=document.createElement('canvas');c.width=j.width;c.height=j.height;
   const ctx=c.getContext('2d');ctx.fillStyle='#FFFFFF';ctx.fillRect(0,0,j.width,j.height);ctx.drawImage(img,0,0);
   const response=await fetch('/',{method:'POST',body:JSON.stringify({path:j.target,data:c.toDataURL('image/png').split(',')[1]})});
   if(!response.ok)throw Error('Export failed: '+j.target);
   results.push({target:j.target,dimensions:[j.width,j.height]});
  }
  return {method:'SVG decoded to canvas; white opaque; scale 1; PNG RGB conversion of opaque alpha by local Pillow bridge',userAgent:navigator.userAgent,results};
 });
}
