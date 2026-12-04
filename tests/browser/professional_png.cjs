/* Integration and acceptance test against a running local Studio server. */
const {chromium}=require(process.env.TRAZO_PLAYWRIGHT_CORE || 'playwright-core');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const root=path.resolve(__dirname,'../..'),out=path.join(root,'output/validation/TS-PROFESSIONAL-EXPORT-002');fs.mkdirSync(out,{recursive:true});
 const browser=await chromium.launch({headless:true,executablePath:process.env.TRAZO_CHROMIUM});
 try{
  const page=await browser.newPage({viewport:{width:1440,height:900}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));
  await page.goto('http://127.0.0.1:8765',{waitUntil:'networkidle'});
  await page.locator('#project-input').setInputFiles(path.join(root,'output/productions/cinco-oficios-20261204/organizado.trazo'));
  await page.waitForFunction(()=>state.result&&!state.restoring&&document.querySelector('#status-label').textContent==='Proyecto abierto'&&StudioEditor.hasStrokes(),null,{timeout:90000});
  await page.locator('.editor-export-menu summary').click();await page.locator('#editor-export-professional-png').click();
  assert.equal(await page.locator('#png-width').inputValue(),'1680');
  await page.screenshot({path:path.join(out,'dialogo.png')});
  await page.locator('#png-preset').selectOption('fullhd');
  assert.equal(await page.locator('#png-width').inputValue(),'1920');assert.equal(await page.locator('#png-height').inputValue(),'1080');
  await page.locator('#professional-png-dialog button[value=cancel]').click();
  const checks=await page.evaluate(async()=>{
   const caps=StudioEditor.pngExport.getCapabilities();
   const rejects=[];for(const spec of [{width:0,height:1},{width:4097,height:1},{width:1.5,height:3},{width:5000,height:5000}]){
    try{await StudioEditor.pngExport.export({...spec,background:'white',layers:{ink:true,color:false,shadows:false}});rejects.push(false);}catch{rejects.push(true);}}
   const svg=new DOMParser().parseFromString('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><path d="M 1 5 L 9 5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"/></svg>','image/svg+xml').documentElement;
   const layer=document.createElement('canvas');layer.width=layer.height=10;const lc=layer.getContext('2d');lc.fillStyle='#ff0000';lc.fillRect(2,2,6,6);lc.fillStyle='white';lc.fillRect(4,3,2,2);
   function sample(width,height,background,layers){const r=AnimationRenderer.createCanvas({svg,width,height,background,layers,colorImage:layer});r.draw(1,1);const c=r.canvas.getContext('2d');return (x,y)=>Array.from(c.getImageData(x,y,1,1).data);}
   const transparent=sample(100,100,null,{ink:false,color:true,shadows:false});
   const custom=sample(100,100,'#00ff00',{ink:false,color:true,shadows:false});
   const ink=sample(100,100,null,{ink:true,color:false,shadows:false});
   const wide=sample(101,51,null,{ink:false,color:true,shadows:false});
   const tall=sample(51,101,null,{ink:false,color:true,shadows:false});
   const shadowRender=AnimationRenderer.createCanvas({svg,width:100,height:100,background:null,layers:{ink:false,color:false,shadows:true},shadowImage:layer});shadowRender.draw(1,1);
   const shadow=Array.from(shadowRender.canvas.getContext('2d').getImageData(30,30,1,1).data);shadowRender.dispose();
   const odd=await StudioEditor.pngExport.export({width:101,height:101,background:'transparent',layers:{ink:true,color:false,shadows:false}});
   return {caps,rejects,clear:transparent(0,0),red:transparent(30,30),white:transparent(50,35),green:custom(0,0),ink:ink(50,50),shadow,wideMargin:wide(0,25),tallMargin:tall(25,0),odd:[odd.width,odd.height]};
  });
  assert.ok(checks.rejects.every(Boolean));assert.deepEqual(checks.clear,[0,0,0,0]);assert.deepEqual(checks.red,[255,0,0,255]);assert.deepEqual(checks.white,[255,255,255,255]);assert.deepEqual(checks.green,[0,255,0,255]);assert.deepEqual(checks.shadow,[255,0,0,255]);assert.equal(checks.ink[3],255);assert.equal(checks.wideMargin[3],0);assert.equal(checks.tallMargin[3],0);assert.deepEqual(checks.odd,[101,101]);
  const before=await page.evaluate(()=>JSON.stringify(StudioEditor.serialize()));
  const runs=[['original',1680,945,'white',true,true],['fullhd',1920,1080,'white',true,true],['4k',3840,2160,'white',true,true],['transparente',1680,945,'transparent',true,true],['trazos',1680,945,'transparent',true,false],['color',1680,945,'transparent',false,true]];
  const results=[];
  for(const [name,width,height,background,ink,color] of runs){
   const result=await page.evaluate(async opts=>{const start=performance.now();const value=await StudioEditor.pngExport.export(opts);const data=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(reader.result);reader.onerror=reject;reader.readAsDataURL(value.blob);});return {data,seconds:(performance.now()-start)/1000,bytes:value.blob.size,placement:value.placement,heap:performance.memory?.usedJSHeapSize||null};},{width,height,background,layers:{ink,color,shadows:false}});
   fs.writeFileSync(path.join(out,name+'.png'),Buffer.from(result.data.split(',')[1],'base64'));delete result.data;results.push({name,width,height,...result});
  }
  assert.equal(await page.evaluate(()=>JSON.stringify(StudioEditor.serialize())),before);
  assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({results,checks},null,2));
  console.log(JSON.stringify(results));
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
