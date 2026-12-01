async function renderPilot(page) {
 await page.goto('http://127.0.0.1:8774');
 return await page.evaluate(async()=>{
  const jobs=await(await fetch('render-jobs.json')).json();let count=0;
  for(const j of jobs){
   const exists=await fetch(j.target,{method:'HEAD'});if(exists.ok)continue;
   const text=await(await fetch(j.source)).text();const img=new Image();img.src='data:image/svg+xml;base64,'+btoa(text);await img.decode();
   const c=document.createElement('canvas');c.width=j.width;c.height=j.height;const ctx=c.getContext('2d');ctx.fillStyle='white';ctx.fillRect(0,0,c.width,c.height);ctx.drawImage(img,0,0);
   const result=await fetch('/',{method:'POST',body:JSON.stringify({path:j.target,data:c.toDataURL('image/png').split(',')[1]})});if(!result.ok)throw Error(j.target);count++;
  }
  return {new_previews:count,total_jobs:jobs.length,userAgent:navigator.userAgent,method:'native SVG Image decoded to white canvas, original dimensions, scale 1; PNG bytes saved unchanged'};
 });
}
