async (page) => {
 const fs=require('fs');
 const root='C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/output/validation/TS-DB-MAGENTA-GENERATIVE-001';
 const entries=JSON.parse(fs.readFileSync(root+'/final-inputs.json','utf8'));
 const results=[];
 for(const e of entries){
  const dir=root+'/technical/'+e.id+'/'+e.variant;
  const svg=dir+'/run-1/strokes.svg';
  if(!fs.existsSync(svg))continue;
  if(fs.existsSync(dir+'/svg-preview.png'))continue;
  await page.goto('file:///'+svg);
  const box=await page.locator('svg').getAttribute('viewBox');
  const [, ,w,h]=box.split(/\s+/).map(Number);
  await page.setViewportSize({width:Math.ceil(w),height:Math.ceil(h)});
  await page.locator('svg').screenshot({path:dir+'/svg-preview.png',type:'png',omitBackground:false,scale:'css'});
  results.push({id:e.id,variant:e.variant,status:'PASS',viewBox:box});
 }
 const result={results,userAgent:await page.evaluate(()=>navigator.userAgent),browserVersion:page.context().browser()?.version(),scale:'css'};
 fs.writeFileSync(root+'/rendering.json',JSON.stringify(result,null,2));
 return result;
}
