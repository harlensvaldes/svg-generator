/* Repeated real open/organize/save/reopen of historical A and C, without color edits.
   node tests/browser/flat_color_persistence.cjs --url <studio> --evidence <task-dir>
     --playwright <module> --browser <executable>
   Requires preserved A.trazo and C.trazo copies in the evidence directory.
   This checks saved flatColor literally, including every historical record. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const args=Object.fromEntries(Array.from({length:(process.argv.length-2)/2},(_,i)=>process.argv.slice(2+2*i,4+2*i)));
const {chromium}=require(args['--playwright']||'playwright');
const kit=require('../../studio/herramientas/trazos-deterministas/src/node.js').toolkit();
const folder=path.resolve(args['--evidence']||'artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001');
const write=(name,value)=>fs.writeFileSync(path.join(folder,name),JSON.stringify(value,null,2)+'\n');
async function main(){
  const browser=await chromium.launch({headless:true,...(args['--browser']?{executablePath:args['--browser']}:{})}),results=[],pageErrors=[];
  let page;
  const open=async(file)=>{if(page)await page.close();page=await browser.newPage({viewport:{width:1440,height:1000},acceptDownloads:true});page.on('pageerror',e=>pageErrors.push(e.message));
    await page.goto(args['--url']||'http://127.0.0.1:8773',{waitUntil:'networkidle'});assert.equal((await page.evaluate(()=>StudioEditor.organization.ready)).status,'ready');
    await page.locator('#project-input').setInputFiles(file);await page.getByText('Proyecto abierto',{exact:true}).waitFor({timeout:30000});
    await page.waitForFunction(()=>StudioEditor.organization.getDocument().status==='ok');};
  const save=async(name)=>{await page.locator('.editor-file-menu summary').click();const [download]=await Promise.all([page.waitForEvent('download'),page.locator('#save-project').click()]);const file=path.join(folder,name);await download.saveAs(file);return file;};
  try{
    for(const name of ['A','C']){
      const original=JSON.parse(fs.readFileSync(path.join(folder,`${name}.trazo`),'utf8'));let input=path.join(folder,`${name}.trazo`);
      for(let cycle=1;cycle<=2;cycle++){
        await open(input);const color=await page.evaluate(()=>StudioEditor.serializeFlatColor());assert.deepEqual(color,original.flatColor,'Opening must not create even an unused color record');
        const before=await page.evaluate(()=>StudioEditor.organization.getDocument());
        const result=await page.evaluate(({name,cycle})=>{const api=StudioEditor.organization,current=api.getDocument();return api.applyOrganization({requestId:`${name}-persistence-${cycle}`,expected:current.expected,operations:[{type:'permute',ids:current.document.strokes.map(s=>s.id).reverse()}]});},{name,cycle});
        assert.equal(result.status,'applied');assert.equal(result.historyEntries,1);
        const after=await page.evaluate(()=>StudioEditor.organization.getDocument());await page.locator('#editor-undo').click();assert.deepEqual((await page.evaluate(()=>StudioEditor.organization.getDocument())).document,before.document);
        await page.locator('#editor-redo').click();assert.deepEqual((await page.evaluate(()=>StudioEditor.organization.getDocument())).document,after.document);
        assert.deepEqual(await page.evaluate(()=>StudioEditor.serializeFlatColor()),original.flatColor);
        const saved=await save(`${name}-persistence-cycle-${cycle}.trazo`),savedProject=JSON.parse(fs.readFileSync(saved,'utf8'));
        assert.deepEqual(savedProject.flatColor,original.flatColor);assert.deepEqual(savedProject.editor.document,after.document);
        const integrity=kit.integrity.compare(kit.project.read(original),kit.project.read(savedProject));write(`${name}-cycle-${cycle}-project-integrity.json`,integrity);assert.equal(integrity.verdict,'PASS');
        await open(saved);assert.deepEqual(await page.evaluate(()=>StudioEditor.serializeFlatColor()),original.flatColor);assert.deepEqual((await page.evaluate(()=>StudioEditor.organization.getDocument())).document,after.document);
        results.push({reference:name,cycle,recordsBefore:Object.keys(original.flatColor.records).length,recordsAfter:Object.keys(savedProject.flatColor.records).length,allRecordsLiteral:true,colorStateLiteral:true,documentExact:true,undo:true,redo:true,globalIntegrity:integrity.verdict});input=saved;
      }
    }
    // Older projects may have saved layers but no editor envelope. They must
    // still hydrate editable strokes, without adding a color record on load.
    const legacy=JSON.parse(fs.readFileSync(path.join(folder,'A.trazo'),'utf8'));delete legacy.editor;
    const legacyPath=path.join(folder,'legacy-without-editor.trazo');write('legacy-without-editor.trazo',legacy);await open(legacyPath);
    const hydrated=await page.evaluate(()=>StudioEditor.organization.getDocument());assert.equal(hydrated.document.strokes.length,legacy.result.paths);assert.deepEqual(await page.evaluate(()=>StudioEditor.serializeFlatColor()),legacy.flatColor);
    const legacyCompatibility={strokes:hydrated.document.strokes.length,colorUnchanged:true,status:'PASS'};
    // Preserve a version referencing an older, still legitimate color snapshot.
    const versioned=JSON.parse(fs.readFileSync(path.join(folder,'C.trazo'),'utf8')),v=versioned.editor;
    const versionDocument=structuredClone(v.document);versionDocument.flatColorSnapshot={id:versioned.flatColor.clean};
    v.versions=[{name:'Versión conservada',document:versionDocument,result:structuredClone(versioned.result),sourceStrokes:v.sourceStrokes,maskApplied:v.maskApplied,appliedOptions:v.appliedOptions,options:versioned.options,colorEditor:versioned.colorEditor,title:v.title}];
    write('C-with-historical-version.trazo',versioned);await open(path.join(folder,'C-with-historical-version.trazo'));
    const versionSaved=await save('C-with-historical-version-saved.trazo'),versionProject=JSON.parse(fs.readFileSync(versionSaved,'utf8'));
    assert.deepEqual(versionProject.flatColor,versioned.flatColor);assert.deepEqual(versionProject.editor.versions,versioned.editor.versions);
    await open(versionSaved);assert.deepEqual(await page.evaluate(()=>StudioEditor.serializeFlatColor()),versioned.flatColor);assert.deepEqual(await page.evaluate(()=>StudioEditor.serialize().versions),versioned.editor.versions);
    const historicalVersion={status:'PASS',versions:1,olderSnapshot:versioned.flatColor.clean,records:Object.keys(versioned.flatColor.records).length,versionsAndColorLiteral:true};
    assert.deepEqual(pageErrors,[]);write('flatcolor-browser-results.json',{task:'TS-PROJECT-FLATCOLOR-PERSISTENCE-001',status:'PASS',results,legacyWithoutEditor:legacyCompatibility,historicalVersion,pageErrors});console.log(JSON.stringify({status:'PASS',results,legacyCompatibility,historicalVersion},null,2));
  }finally{await browser.close();}
}
main().catch(e=>{write('flatcolor-browser-failure.json',{message:e.message,stack:e.stack});console.error(e);process.exitCode=1;});
