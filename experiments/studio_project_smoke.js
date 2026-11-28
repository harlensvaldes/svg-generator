// Run through playwright-cli run-code --filename against a local Studio page.
// It only loads the new study image and keeps the project download temporary.
async page => {
  const path = 'examples/referencias/estudio-nuevo/exploradora/trabajo-512.png';
  await page.route('**/api/demo', route => route.fulfill({path, contentType:'image/png'}));
  await page.locator('#file-input').setInputFiles(path);
  await page.waitForFunction(() => document.querySelector('#source-name').textContent === 'trabajo-512.png');
  await page.locator('#stroke-order').selectOption('standing');
  await page.locator('#outer-width').selectOption('5');
  await page.locator('#settings-tab-color').click();
  await page.locator('#color-format').selectOption('both');
  await page.locator('#color-canvas').selectOption('full');
  await page.locator('#color-fill-under-ink').check();
  await page.locator('#color-smooth').check();
  const [draftDownload]=await Promise.all([page.waitForEvent('download'),page.locator('#save-project').click()]);
  const draft=await draftDownload.path();
  await page.reload();
  await page.locator('#project-input').setInputFiles(draft);
  await page.waitForFunction(() => document.querySelector('#status-label').textContent === 'Proyecto abierto');
  if(!await page.locator('#download-all').isDisabled()) throw new Error('Draft should not contain generated layers');
  if(await page.locator('#stroke-order').inputValue()!=='standing') throw new Error('Draft settings were not restored');
  await page.locator('#generate').click();
  await page.waitForFunction(() => document.querySelector('#status-label').textContent === 'Capas generadas', null, {timeout:120000});
  if(await page.locator('#project-dirty').isHidden()) throw new Error('Generation was not marked as unsaved');
  await page.locator('#settings-tab-strokes').click();
  const width=page.locator('#live-outer-width');
  if(await width.isEnabled() && Number(await width.getAttribute('max'))>=2) {
    await width.fill('2');
    await page.waitForFunction(() => !document.querySelector('#save-project').disabled);
  }
  await page.locator('#ink-mode').selectOption('neutral'); // pending setting, not regenerated
  const digest = () => page.evaluate(async () => {
    const blob=await (await fetch(state.urls.zip)).arrayBuffer();
    return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',blob))).map(n=>n.toString(16).padStart(2,'0')).join('');
  });
  const expectedZip=await digest();
  const expectedSvg=await page.evaluate(async () => (await fetch(state.urls.strokes)).text());
  const expectedWidth=await width.inputValue();
  const [download]=await Promise.all([page.waitForEvent('download'),page.locator('#save-project').click()]);
  const project=await download.path();
  if(!await page.locator('#project-dirty').isHidden()) throw new Error('Saved project remains marked dirty');
  await page.reload();
  await page.locator('#project-input').setInputFiles(project);
  await page.waitForFunction(() => document.querySelector('#status-label').textContent === 'Proyecto abierto');
  if(await page.locator('#ink-mode').inputValue()!=='neutral') throw new Error('Pending setting was not restored');
  if(await page.locator('#stroke-order').inputValue()!=='standing') throw new Error('Stroke order was not restored');
  if(await page.locator('#color-format').inputValue()!=='both' || await page.locator('#color-canvas').inputValue()!=='full') throw new Error('Color settings were not restored');
  if(!await page.locator('#color-fill-under-ink').isChecked() || !await page.locator('#color-smooth').isChecked()) throw new Error('Color adjustments were not restored');
  if(await width.inputValue()!==expectedWidth) throw new Error('Live outline width was not restored');
  if(await digest()!==expectedZip) throw new Error('ZIP changed after reopening');
  const actualSvg=await page.evaluate(async () => (await fetch(state.urls.strokes)).text());
  if(actualSvg!==expectedSvg) throw new Error('Stroke SVG changed after reopening');
  if(await page.locator('#project-dirty').isVisible()) throw new Error('Reopened project is marked dirty');
  await page.locator('#project-input').setInputFiles({name:'corrupt.trazo',mimeType:'application/json',buffer:Buffer.from('{invalid')});
  await page.waitForFunction(() => document.querySelector('#toast').textContent !== 'Proyecto abierto.');
  if(await digest()!==expectedZip || await page.locator('#status-label').textContent()!=='Proyecto abierto') throw new Error('Corrupt project replaced the session');
  await page.locator('[data-view="mask"]').click();
  if(!await page.locator('#view-mask').isVisible()) throw new Error('Mask preview is missing');
  await page.locator('[data-view="animation"]').click();
  await page.waitForFunction(() => document.querySelector('#play-animation').textContent==='Reproducir dibujo', null, {timeout:20000});
  const drawing=await page.evaluate(() => {
    const paths=[...document.querySelectorAll('#view-animation path')];
    return {total:paths.length,visible:paths.filter(path=>path.style.visibility==='visible').length};
  });
  if(!drawing.total || drawing.visible!==drawing.total) throw new Error('Animation did not reveal all paths');
  console.log('Studio project save/reopen, pending settings, color, mask, SVG, ZIP and animation: OK');
}
