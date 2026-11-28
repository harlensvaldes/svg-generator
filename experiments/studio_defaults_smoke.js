// Isolated browser check for new-session defaults and saved project settings.
// Start Studio on 127.0.0.1:18766, then run from an about:blank tab.
async page => {
  const path='examples/referencias/estudio-nuevo/exploradora/trabajo-512.png';
  await page.route('**/api/demo', route=>route.fulfill({path,contentType:'image/png'}));
  await page.addInitScript(()=>{
    const original=window.fetch;
    window.fetch=function(url,options){
      if(String(url)==='/api/jobs'&&options?.body instanceof FormData)
        window.__jobFields=Object.fromEntries([...options.body.entries()].filter(([,v])=>typeof v==='string'));
      return original.apply(this,arguments);
    };
  });
  await page.goto('http://127.0.0.1:18766/');
  await page.locator('#file-input').setInputFiles(path);
  await page.waitForFunction(()=>document.querySelector('#source-name').textContent==='trabajo-512.png');
  const defaults=await page.evaluate(()=>({
    threshold:document.querySelector('#threshold').value,
    thresholdEnabled:!document.querySelector('#threshold').disabled,
    auto:document.querySelector('#auto-threshold').checked,
    ink:document.querySelector('#ink-mode').value,
    simplify:document.querySelector('#simplify').value,
    simplifyLabel:document.querySelector('#simplify-value').textContent,
    shadows:document.querySelector('#shadows').checked,
    shadowOptionsHidden:document.querySelector('#shadow-options').classList.contains('hidden'),
    order:document.querySelector('#stroke-order').value,
    pupils:document.querySelector('#pupils').value,
    outer:document.querySelector('#outer-width').value,
    preprocessing:document.querySelector('#preprocessing').value,
    texture:document.querySelector('#suppress-dark-texture').checked,
    fill:document.querySelector('#color-fill-under-ink').checked,
    color:document.querySelector('#color-format').value
  }));
  if(defaults.threshold!=='90'||!defaults.thresholdEnabled||defaults.auto||defaults.ink!=='neutral'||
     defaults.simplify!=='3'||defaults.simplifyLabel!=='3,00 px'||defaults.shadows||!defaults.shadowOptionsHidden||
     defaults.order!=='proximity'||defaults.pupils!=='trace'||defaults.outer!==''||defaults.preprocessing!=='none'||
     defaults.texture||defaults.fill||defaults.color!=='png') throw new Error(`Incorrect initial defaults: ${JSON.stringify(defaults)}`);
  await page.locator('#generate').click();
  await page.waitForFunction(()=>document.querySelector('#status-label').textContent==='Capas generadas',null,{timeout:120000});
  const fields=await page.evaluate(()=>window.__jobFields);
  if(fields.threshold!=='90'||fields.ink_mode!=='neutral'||fields.simplify!=='3'||fields.shadows!=='false'||
     fields.stroke_order!=='proximity'||fields.pupils!=='trace') throw new Error(`Incorrect generation parameters: ${JSON.stringify(fields)}`);
  if(await page.locator('[data-toggle="shadows"]').isEnabled()) throw new Error('Default generation included shadows');
  await page.locator('#auto-threshold').check();
  await page.locator('#ink-mode').selectOption('all');
  await page.locator('#simplify').fill('1.1');
  await page.locator('#settings-tab-shadows').click();
  await page.locator('#shadows').check({force:true});
  const [download]=await Promise.all([page.waitForEvent('download'),page.locator('#save-project').click()]);
  const saved=await download.path();
  await page.reload();
  await page.locator('#project-input').setInputFiles(saved);
  await page.waitForFunction(()=>document.querySelector('#status-label').textContent==='Proyecto abierto');
  if(!await page.locator('#auto-threshold').isChecked()||!await page.locator('#threshold').isDisabled()||
     await page.locator('#ink-mode').inputValue()!=='all'||await page.locator('#simplify').inputValue()!=='1.1'||
     !await page.locator('#shadows').isChecked()||await page.locator('#shadow-options').evaluate(el=>el.classList.contains('hidden')))
    throw new Error('Saved project settings were not restored');
  return {defaults,fields,restoration:'ok'};
}
