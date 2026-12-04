const {chromium}=require(process.env.TRAZO_PLAYWRIGHT_CORE||'playwright-core');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto');
(async()=>{
 const root=path.resolve(__dirname,'../..'),out=path.join(root,'output/validation/TS-PROFESSIONAL-EXPORT-003');fs.mkdirSync(out,{recursive:true});
 const browser=await chromium.launch({headless:true,executablePath:process.env.TRAZO_CHROMIUM});
 try{
  const page=await browser.newPage(),errors=[];page.on('pageerror',e=>errors.push(String(e)));
  await page.goto('http://127.0.0.1:8765',{waitUntil:'networkidle'});
  await page.locator('#project-input').setInputFiles(path.join(root,'output/productions/cinco-oficios-20261204/organizado.trazo'));
  await page.waitForFunction(()=>state.result&&!state.restoring&&document.querySelector('#status-label').textContent==='Proyecto abierto'&&StudioEditor.hasStrokes(),null,{timeout:90000});
  const before=await page.evaluate(()=>JSON.stringify(StudioEditor.serialize()));
  const info=await page.evaluate(async()=>{
   window.testFrames=await StudioEditor.animationFrames.capture({drawingDuration:19500,colorDuration:500,rate:1,microstrokes:'reveal',hand:{enabled:true,size:100}});
   const snapshot=testFrames,results={duration:snapshot.durations(),schedules:[24,25,30,60].map(fps=>snapshot.schedule(fps)),middle:snapshot.evaluate(5000),last:snapshot.evaluate(20000),first:snapshot.evaluate(0),repeat:snapshot.evaluate(5000)};
   const svg=new DOMParser().parseFromString('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 10"><path id="micro" d="M0 1L1 1" stroke="#000" stroke-width="1"/><path id="line" d="M0 5L20 5" stroke="#000" stroke-width="1"/></svg>','image/svg+xml').documentElement;
   const fixture=AnimationRenderer.createCanvas({svg,width:20,height:10,microstrokes:'reveal',passesById:{micro:'micro'},includeHand:false});results.fixture=fixture.inspect(.5);fixture.dispose();
   return results;
  });
  assert.equal(info.duration.totalDuration,20000);assert.deepEqual(info.schedules.map(s=>s.count),[480,500,600,1200]);
  assert.deepEqual(info.middle,info.repeat);assert.equal(info.first.drawingProgress,0);assert.equal(info.last.colorProgress,1);assert.equal(info.last.phase,'finished');
  assert.ok(info.middle.strokes.active);assert.ok(info.middle.strokes.hand);assert.deepEqual(info.fixture.revealedMicrostrokes,['micro']);
  async function frame(name,time,width,height){const result=await page.evaluate(async({time,width,height})=>{const r=await testFrames.render({time,width,height});const data=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=reject;reader.readAsDataURL(r.blob);});return {data,temporal:r.temporal};},{time,width,height});const bytes=Buffer.from(result.data.split(',')[1],'base64');fs.writeFileSync(path.join(out,name+'.png'),bytes);return crypto.createHash('sha256').update(bytes).digest('hex');}
  await frame('inicial',0,840,473);const hash1=await frame('mitad',10000,840,473);await frame('fundido',19750,840,473);await frame('final',20000,840,473);const hash2=await frame('mitad-repetida',10000,840,473);await frame('mitad-hd',10000,1680,945);assert.equal(hash1,hash2);
  assert.equal(await page.evaluate(()=>JSON.stringify(StudioEditor.serialize())),before);assert.deepEqual(errors,[]);
  await page.evaluate(()=>testFrames.dispose());
  fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({schedules:info.schedules,first:info.first,last:info.last,fixture:info.fixture,repeatHash:hash1},null,2));
  console.log('PASS: frame scheduling, sampling, repeated render and unchanged document');
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
