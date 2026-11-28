// Browser check of the processing modal, including a late job response.
// Start Studio on 127.0.0.1:18766 and run from an isolated about:blank tab.
async page => {
  const path='examples/referencias/estudio-nuevo/exploradora/trabajo-512.png';
  let mode='success', deletedLateJob=false;
  await page.route('**/api/demo',route=>route.fulfill({path,contentType:'image/png'}));
  await page.route('**/api/jobs**',async route=>{
    const request=route.request(), url=request.url(), method=request.method();
    if(method==='POST'&&url.endsWith('/api/jobs')) {
      if(mode==='error') return route.fulfill({status:422,contentType:'application/json',body:JSON.stringify({detail:'Error de prueba'})});
      if(mode==='late') {
        await new Promise(resolve=>setTimeout(resolve,1000));
        return route.fulfill({status:200,contentType:'application/json',body:JSON.stringify({id:'late-test'})});
      }
    }
    if(method==='DELETE'&&url.endsWith('/api/jobs/late-test')) {deletedLateJob=true;return route.fulfill({status:200,contentType:'application/json',body:'{}'});}
    if(method==='GET'&&mode==='success') await new Promise(resolve=>setTimeout(resolve,300));
    return route.continue();
  });
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.goto('http://127.0.0.1:18766/');
  await page.locator('#file-input').setInputFiles(path);
  await page.waitForFunction(()=>document.querySelector('#source-name').textContent==='trabajo-512.png');
  await page.locator('#generate').click();
  const modal=page.locator('#processing-dialog');
  if(!await modal.isVisible()||!await page.locator('#cancel-generation').evaluate(el=>document.activeElement===el)) throw new Error('Processing dialog did not open with focus');
  if(await page.locator('.processing-spinner').evaluate(el=>getComputedStyle(el).animationName)!=='none') throw new Error('Reduced motion preference ignored');
  await page.waitForFunction(()=>document.querySelector('#processing-stage').textContent!=='Preparando imagen',null,{timeout:30000});
  if(!(await page.locator('#processing-stage').textContent())) throw new Error('No processing stage');
  await page.screenshot({path:'output/playwright/studio-processing.png'});
  await page.waitForFunction(()=>document.querySelector('#status-label').textContent==='Capas generadas',null,{timeout:120000});
  if(await modal.isVisible()||await page.locator('#download-all').isDisabled()) throw new Error('Dialog did not close after completion');
  mode='late';
  await page.locator('#generate').click();
  if(!await modal.isVisible()) throw new Error('Dialog missing on second run');
  await page.keyboard.press('Escape');
  if(await modal.isVisible()||await page.locator('#status-label').textContent()!=='Cancelando') throw new Error('Escape did not cancel');
  await new Promise(resolve=>setTimeout(resolve,1600));
  if(!deletedLateJob||await modal.isVisible()||await page.locator('#download-all').isDisabled()) throw new Error('Late response was not cancelled safely');
  mode='error';
  await page.locator('#generate').click();
  await page.waitForFunction(()=>document.querySelector('#status-label').textContent==='No se pudo generar');
  if(await modal.isVisible()||await page.locator('#generate').isDisabled()) throw new Error('Dialog did not close after error');
  if(!String(await page.locator('#toast').textContent()).includes('Error de prueba')) throw new Error('Error message not shown');
  return {success:'ok',escapeAndLateResponse:'ok',error:'ok',reducedMotion:'ok'};
}
