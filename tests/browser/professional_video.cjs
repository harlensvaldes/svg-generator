/* Two acceptance exports from the same existing project, run one at a time. */
const {chromium}=require(process.env.TRAZO_PLAYWRIGHT_CORE||'playwright-core');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const name=process.argv[2];if(!['fullhd','4k'].includes(name))throw Error('Use fullhd or 4k');
 const [width,height,fps]=name==='fullhd'?[1920,1080,30]:[3840,2160,60];
 const root=path.resolve(__dirname,'../..'),out=path.join(root,'output/validation/TS-PROFESSIONAL-EXPORT-004');fs.mkdirSync(out,{recursive:true});
 const browser=await chromium.launch({headless:true,executablePath:process.env.TRAZO_CHROMIUM});
 try{
  const page=await browser.newPage(),errors=[];page.setDefaultTimeout(90000);page.on('pageerror',e=>errors.push(String(e)));
  await page.exposeFunction('reportVideoProgress',p=>{if(p.accepted%60===0||p.phase==='finalizing')console.log(JSON.stringify({name,...p}));});
  await page.goto('http://127.0.0.1:8765',{waitUntil:'networkidle'});
  await page.locator('#project-input').setInputFiles(path.join(root,'output/productions/cinco-oficios-20261204/organizado.trazo'));
  await page.waitForFunction(()=>state.result&&!state.restoring&&document.querySelector('#status-label').textContent==='Proyecto abierto'&&StudioEditor.hasStrokes(),null,{timeout:90000});
  const before=await page.evaluate(()=>JSON.stringify(StudioEditor.serialize()));
  const result=await page.evaluate(async spec=>{
   const prepared=await StudioEditor.professionalVideo.prepare(spec);const started=performance.now();
   const job=prepared.start({onProgress:p=>window.reportVideoProgress({phase:p.phase,accepted:p.accepted,frames:p.frames,elapsedMs:p.stats.elapsedMs})});
   const done=await job.done;const data=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=reject;reader.readAsDataURL(done.blob);});
   return {data,metadata:done.metadata,plan:done.plan,stats:done.stats,seconds:(performance.now()-started)/1000,heap:performance.memory?.usedJSHeapSize||null};
  },{width,height,fps,duration:20,crf:18,background:'#ffffff',hand:true,handSize:100,rate:1,microstrokes:'reveal'});
  const bytes=Buffer.from(result.data.split(',')[1],'base64');delete result.data;assert.ok(bytes.length);result.bytes=bytes.length;
  assert.equal(await page.evaluate(()=>JSON.stringify(StudioEditor.serialize())),before);assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(out,name+'.mp4'),bytes);fs.writeFileSync(path.join(out,name+'-run.json'),JSON.stringify(result,null,2));
  console.log(JSON.stringify({name,status:'completed',...result}));
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
