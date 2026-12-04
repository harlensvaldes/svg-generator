/* Render the same logical instants as the encoded acceptance videos. */
const {chromium}=require(process.env.TRAZO_PLAYWRIGHT_CORE||'playwright-core');
const fs=require('node:fs'),path=require('node:path');
(async()=>{
 const root=path.resolve(__dirname,'../..'),out=path.join(root,'output/validation/TS-PROFESSIONAL-EXPORT-004');
 const browser=await chromium.launch({headless:true,executablePath:process.env.TRAZO_CHROMIUM});
 try{
  const page=await browser.newPage();await page.goto('http://127.0.0.1:8765',{waitUntil:'networkidle'});
  await page.locator('#project-input').setInputFiles(path.join(root,'output/productions/cinco-oficios-20261204/organizado.trazo'));
  await page.waitForFunction(()=>state.result&&!state.restoring&&document.querySelector('#status-label').textContent==='Proyecto abierto'&&StudioEditor.hasStrokes(),null,{timeout:90000});
  await page.evaluate(async()=>{window.reference=await StudioEditor.animationFrames.capture({drawingDuration:19500,colorDuration:500,rate:1,microstrokes:'reveal',hand:{enabled:true,size:100}});});
  for(const [name,width,height,fps] of [['fullhd',1920,1080,30],['4k',3840,2160,60]]){
   for(const [label,index] of [['initial',0],['middle',10*fps],['fade',Math.floor(19.75*fps)],['final',20*fps-1]]){
    const data=await page.evaluate(async({width,height,fps,index})=>{const time=reference.schedule(fps,index).frame.time,r=await reference.render({time,width,height,background:'#ffffff'});return await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=reject;reader.readAsDataURL(r.blob);});},{width,height,fps,index});
    fs.writeFileSync(path.join(out,`${name}-reference-${label}.png`),Buffer.from(data.split(',')[1],'base64'));
   }
  }
  await page.evaluate(()=>reference.dispose());console.log('PASS: reference frames rendered');
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
