const {chromium}=require(process.env.TRAZO_PLAYWRIGHT_CORE||'playwright-core');
const path=require('node:path'),assert=require('node:assert/strict');
(async()=>{const browser=await chromium.launch({headless:true,executablePath:process.env.TRAZO_CHROMIUM});try{
 const page=await browser.newPage();await page.goto('http://127.0.0.1:8766',{waitUntil:'networkidle'});
 await page.locator('#project-input').setInputFiles(path.resolve('output/productions/cinco-oficios-20261204/organizado.trazo'));
 await page.waitForFunction(()=>state.result&&!state.restoring&&StudioEditor.hasStrokes(),null,{timeout:90000});
 await page.locator('.editor-export-menu summary').click();await page.locator('#editor-export-professional-video').click();
 assert.equal(await page.locator('#video-width').inputValue(),'1920');assert.match(await page.locator('#video-summary').textContent(),/600 fotogramas/);
 await page.locator('#video-cancel').click();
 const result=await page.evaluate(async()=>{
  const prepared=await StudioEditor.professionalVideo.prepare({width:320,height:180,fps:24,duration:1,crf:20,background:'#ffffff',hand:false});
  let task;task=prepared.start({onProgress:p=>{if(p.accepted===2)task.cancel();}});
  try{await task.done;return {completed:true};}catch(error){return {completed:false,phase:task.progress().phase,name:error.name};}
 });
 assert.equal(result.completed,false);assert.equal(result.phase,'cancelled');
 const encoded=await page.evaluate(async()=>{const p=await StudioEditor.professionalVideo.prepare({width:320,height:180,fps:24,duration:1,crf:20,background:'#ffffff',hand:false});const run=p.start();const result=await run.done;return {bytes:result.blob.size,metadata:result.metadata,frames:result.plan.count};});
 assert.equal(encoded.frames,24);assert.equal(encoded.metadata.metadata.streams[0].nb_read_frames,'24');assert.ok(encoded.bytes>0);
 console.log('PASS: UI preparation, cancellation and small complete encode');
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
