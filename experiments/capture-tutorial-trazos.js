// Playwright browser_run_code_unsafe: capture the documented native UI workflow.
async(page)=>{
  const p=await page.context().newPage(),errors=[];
  const root='C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/.worktrees/deterministic-groups/docs/assets/tutorial-trazos/';
  const snap=name=>p.screenshot({path:root+name+'.png'});
  const document=()=>p.evaluate(()=>StudioEditor.serialize().document);
  const groupRow=name=>p.locator('#editor-groups-list .editor-group-choose').filter({hasText:name});
  async function named(button,name,kind){await p.locator(button).click();await p.locator('#editor-group-name').fill(name);await p.locator('#editor-group-dialog button[value=create]').click();await p.waitForFunction(({name,kind})=>StudioEditor.serialize().document[kind].some(g=>g.name===name),{name,kind});}
  async function lasso(poly,add=false,capture){
    const points=await p.evaluate(poly=>{const m=document.querySelector('#editor-stroke-canvas').getScreenCTM();return poly.map(([x,y])=>({x:m.a*x+m.c*y+m.e,y:m.b*x+m.d*y+m.f}));},poly);
    if(add)await p.keyboard.down('Shift');await p.mouse.move(points[0].x,points[0].y);await p.mouse.down();for(const q of points.slice(1))await p.mouse.move(q.x,q.y,{steps:5});
    if(capture){await p.evaluate(()=>new Promise(requestAnimationFrame));await snap(capture);}await p.mouse.up();if(add)await p.keyboard.up('Shift');
  }
  const joint=(x,y,add)=>lasso([[x-11,y-11],[x+11,y-11],[x+11,y+11],[x-11,y+11],[x-11,y-11]],add);
  p.on('pageerror',e=>errors.push(e.message));
  try{
    await p.setViewportSize({width:1600,height:1050});await p.goto('http://127.0.0.1:8768');await p.waitForFunction(()=>state.file);
    await p.evaluate(()=>{setPanel('right',false);setPanel('left',true);if(layoutState.focus)document.querySelector('#focus-mode').click();setDirty(false);});
    await p.locator('#file-input').setInputFiles(root+'figura-magenta.png');await p.waitForFunction(()=>state.file?.name==='figura-magenta.png');
    await p.locator('#project-name').fill('Maniquí · tutorial de trazos');await p.locator('#project-name').blur();await p.locator('#ink-mode').selectOption('magenta');await p.waitForFunction(()=>StudioEditor.refreshMaskPreview());await snap('01-mascara-magenta');
    await p.locator('#generate').click();await p.waitForFunction(()=>state.result&&!document.querySelector('#processing-dialog').open);await snap('02-espacio-trazos');
    if(await p.locator('button[data-editor-mode=traces]').isDisabled())throw Error('Cannot return to traces');
    await p.locator('#editor-analyze-zones').click();await p.waitForFunction(()=>StudioEditor.serialize().document.zones.length>0);await snap('03-zonas-propuestas');
    const original=await document();await groupRow('Zona 1 ·').first().click();await snap('04-seleccionar-zona');
    await named('#editor-groups-list .editor-group-rename >> nth=0','Cabeza','zones');await snap('05-zona-renombrada');
    await p.locator('#editor-zones-close').click();await p.locator('[data-editor-tool=lasso]').click();
    await lasso([[806,575],[895,575],[895,739],[806,739],[806,575]],false,'06-lazo-mano');
    await p.locator('#editor-zones-toggle').click();await named('#editor-new-zone','Mano y muñeca','zones');await groupRow('Mano y muñeca').scrollIntoViewIfNeeded();await snap('07-zona-manual');
    await p.locator('#editor-zones-close').click();await joint(454,448,false);await joint(800,448,true);await joint(542,834,true);await joint(711,834,true);
    await p.locator('#editor-zones-toggle').click();await named('#editor-group','Articulaciones','groups');await groupRow('Articulaciones').scrollIntoViewIfNeeded();await snap('08-grupo-articulaciones');
    await p.locator('#editor-zones-close').click();await joint(542,834,false);await joint(711,834,true);await p.locator('#editor-zones-toggle').click();await named('#editor-group','Rodillas','groups');await groupRow('Rodillas').scrollIntoViewIfNeeded();await snap('09-grupos-solapados');
    await p.locator('#editor-versions').click();await p.locator('#editor-save-version').click();await p.locator('#editor-versions-dialog form button').click();
    await p.locator('#editor-clear-selection').click();await p.locator('#editor-groups-list').evaluate(n=>n.scrollTop=0);
    const beforeDrag=await document();await p.locator('[data-zone-id="zone-002"] .editor-zone-handle').dragTo(p.locator('[data-zone-id="zone-001"]'),{targetPosition:{x:80,y:3}});await snap('18-reordenar-zonas');
    const dragged=await document();if(dragged.zones[0].id!=='zone-002'||JSON.stringify(dragged.strokes)!==JSON.stringify(beforeDrag.strokes))throw Error('Zone move failed');
    await p.locator('#editor-undo').click();await p.locator('#editor-apply-order').click();await p.locator('#editor-sequence-list').evaluate(n=>n.scrollTop=0);await snap('10-orden-por-objeto');
    const objects=await document();await groupRow('Rodillas').click();await p.locator('#editor-pass-assignment').selectOption('main');await snap('11a-cambiar-pasada');
    if(!(await document()).orderStale)throw Error('Missing reapply notice');await p.locator('#editor-apply-order').click();await p.locator('#editor-clear-selection').click();await p.locator('[data-order-policy=passes]').click();await p.locator('#editor-groups-list').evaluate(n=>n.scrollTop=0);await p.locator('#editor-sequence-list').evaluate(n=>n.scrollTop=0);await snap('11-orden-por-pasadas');
    const passes=await document();await p.locator('[data-order-policy=manual]').click();
    if(JSON.stringify((await document()).strokes.map(s=>s.id))!==JSON.stringify(original.strokes.map(s=>s.id)))throw Error('Manual order not recovered');
    await groupRow('Articulaciones').click();let moves=0;
    while(!(await p.evaluate(()=>StudioEditor.serialize().document.groups[0].members.includes(StudioEditor.serialize().document.strokes[0].id)))){if(moves++>150)throw Error('Move limit');await p.locator('#editor-move-up').click();}
    await p.locator('#editor-sequence-list').evaluate(n=>n.scrollTop=0);await snap('12-orden-manual-grupo');
    const moved=await document();await p.locator('#editor-clear-selection').click();await p.locator('[data-editor-tool=select]').click();
    const head=await p.evaluate(()=>{const d=StudioEditor.serialize().document;return StudioEditor.geometry().filter(g=>d.strokes.find(s=>s.id===g.id).zone==='zone-001').sort((a,b)=>b.length-a.length)[0].id;});
    await p.locator(`[data-selection-id="${head}"]`).click();await p.locator('#editor-stroke-width').fill('4');await p.locator('#editor-stroke-width').press('Tab');await p.locator('#editor-reverse').click();await p.locator('#editor-zones-close').click();await p.locator('#editor-stroke-width').scrollIntoViewIfNeeded();await snap('13-propiedades-trazo');
    await p.locator('#editor-undo').click();await p.locator('#editor-undo').click();await p.locator('#editor-play').click();await p.locator('#editor-seek').fill('420');await p.locator('#editor-seek').dispatchEvent('input');await snap('14-revisar-animacion');
    await p.locator('button[data-editor-mode=traces]').click();await p.locator('#editor-zones-toggle').click();await groupRow('Articulaciones').click();await p.locator('#editor-play').click();await p.waitForFunction(()=>document.querySelector('.tab.active').dataset.view==='result',null,{timeout:20000});await snap('19-regreso-automatico');
    await p.locator('#editor-versions').click();await p.locator('#editor-save-version').click();await snap('15-versiones');await p.locator('#editor-versions-dialog form button').click();
    await p.locator('.editor-export-menu summary').click();await snap('16-exportar');await p.locator('.editor-export-menu summary').click();await p.locator('.editor-file-menu summary').click();await snap('17-guardar-proyecto');
    const [download]=await Promise.all([p.waitForEvent('download'),p.locator('#save-project').click()]);await download.saveAs(root+'maniqui-ejemplo.trazo');
    const final=await document();if(errors.length||final.strokes.length!==original.strokes.length||final.groups[0].members.length!==4||final.groups[1].members.length!==2)throw Error('Tutorial preservation failure');
    return {errors,captures:20,initial:{strokes:original.strokes.length,zones:original.zones.length},final:{strokes:final.strokes.length,zones:final.zones.length,groups:final.groups,first:final.strokes.slice(0,4).map(s=>s.id)},objectsStart:objects.strokes[0].zone,passesDifferent:JSON.stringify(objects.strokes.map(s=>s.id))!==JSON.stringify(passes.strokes.map(s=>s.id)),manualMoves:moves,versions:await p.evaluate(()=>StudioEditor.serialize().versions.length),originalGeometryPreserved:original.strokes.every(s=>final.strokes.some(f=>f.id===s.id&&f.d===s.d&&f.width===s.width))};
  }finally{await p.evaluate(()=>setDirty(false)).catch(()=>{});await p.close();}
}
