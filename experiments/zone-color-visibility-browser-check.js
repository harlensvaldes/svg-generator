// Native UI regression; run with browser_run_code_unsafe against port 8772.
async (page) => {
  const root='C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/.worktrees/zone-color-visibility/';
  const context=await page.context().browser().newContext({viewport:{width:1600,height:1050},colorScheme:'light'});
  const p=await context.newPage(), checks=[], errors=[];
  const check=(name,pass)=>{checks.push({name,pass:Boolean(pass)});if(!pass)throw Error(name);};
  p.on('pageerror',error=>errors.push(error.message));
  const snapshot=()=>p.evaluate(()=>JSON.stringify({editor:StudioEditor.serialize(),svg:StudioEditor.svg(),
    files:state.result.files,enabled:state.enabled,dirty:state.dirty,revision:state.revision,
    selection:[...document.querySelectorAll('#editor-sequence-list [aria-pressed=true]')].map(n=>n.dataset.selectionId)}));
  const stable=()=>p.waitForFunction(()=>!document.querySelector('#toast').classList.contains('show')&&Number(getComputedStyle(document.querySelector('#toast')).opacity)===0);
  try {
    await p.goto('http://127.0.0.1:8772');
    await p.waitForFunction(()=>window.StudioEditor&&state.file);
    await p.locator('#file-input').setInputFiles(root+'examples/referencias/julio-cesar/julio-cesar.png');
    await p.waitForFunction(()=>state.file?.name==='julio-cesar.png');
    await p.locator('#generate').click();
    await p.waitForFunction(()=>state.result&&!document.querySelector('#processing-dialog').open);
    await p.locator('#editor-analyze-zones').click();
    await p.waitForFunction(()=>StudioEditor.serialize().document.zones.length>0);
    await p.locator('#editor-show-zones').check();
    const toggle=p.locator('#editor-show-color');
    check('zones offer an independent color visibility control',await toggle.count()===1);
    check('the color layer starts visible',await toggle.isChecked()&&await p.locator('#view-color').isVisible());
    await p.locator('#editor-sequence-list [data-selection-id]').first().click();
    const before=await snapshot();
    await stable();
    await p.screenshot({path:root+'experiments/evidence-studio-editor/zone-color-visibility/color-visible.png'});
    await toggle.uncheck();
    check('inspection hides the original color layer',!await p.locator('#view-color').isVisible());
    check('zones remain visible while illustration colors are hidden',await p.locator('#editor-show-zones').isChecked()&&await p.locator('.editor-zone-overlay path').count()>0);
    check('the toggle preserves document, palette, export, global eyes and selection',await snapshot()===before);
    await p.screenshot({path:root+'experiments/evidence-studio-editor/zone-color-visibility/color-hidden.png'});
    await p.locator('button[data-editor-mode=color]').click();
    check('Color keeps its normal color layer',await p.locator('#view-color').isVisible());
    await p.locator('button[data-editor-mode=traces]').click();
    check('returning to Traces remembers the inspection preference',!await toggle.isChecked()&&!await p.locator('#view-color').isVisible());
    await toggle.check();
    check('showing illustration color again is reversible',await p.locator('#view-color').isVisible());
    await p.locator('button[data-editor-mode=color]').click();
    await p.locator('#analyze-color-groups').click();
    await p.waitForFunction(()=>colorGroups&&!colorGroupsBusy&&colorGroupsPreview);
    await p.locator('button[data-editor-mode=traces]').click();
    const editedBefore=await snapshot();
    check('edited SVG color is visible before inspection',await p.locator('#view-color-groups').isVisible());
    await toggle.uncheck();
    check('inspection also hides the edited SVG color layer',!await p.locator('#view-color-groups').isVisible());
    check('edited color and SVG export remain unchanged',await snapshot()===editedBefore);
    await p.getByRole('button',{name:'Tema oscuro',exact:true}).click();
    check('the inspection preference survives a theme change',!await toggle.isChecked()&&!await p.locator('#view-color-groups').isVisible());
    await p.locator('[data-toggle=color]').click();
    check('a globally hidden color layer disables the contextual control clearly',await toggle.isDisabled()&&!await toggle.isChecked()&&Boolean(await p.locator('#editor-color-visibility-help').textContent()));
    await p.locator('[data-toggle=color]').click();
    check('restoring the global eye keeps the temporary inspection choice',!await toggle.isDisabled()&&!await toggle.isChecked()&&!await p.locator('#view-color-groups').isVisible());
    await stable();
    await p.screenshot({path:root+'experiments/evidence-studio-editor/zone-color-visibility/color-hidden-dark.png'});
    await p.setViewportSize({width:390,height:844});
    check('both zone and color controls are reachable on mobile',await toggle.isVisible()&&await p.locator('#editor-show-zones').isVisible());
    await p.waitForFunction(()=>document.documentElement.scrollWidth<=innerWidth);
    check('mobile has no horizontal page overflow',await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await p.screenshot({path:root+'experiments/evidence-studio-editor/zone-color-visibility/mobile.png'});
    await p.setViewportSize({width:1600,height:1050});
    p.on('dialog',dialog=>dialog.accept());
    await p.locator('#file-input').setInputFiles(root+'examples/referencias/julio-cesar/julio-cesar.png');
    await p.waitForFunction(()=>state.file&&state.result===null);
    check('the inspection control is disabled without a generated color layer',await toggle.isDisabled());
    await p.locator('#generate').click();
    await p.waitForFunction(()=>state.result&&!document.querySelector('#processing-dialog').open);
    check('a new source starts with color visible again',await toggle.isChecked()&&await p.locator('#view-color').isVisible());
    check('no uncaught browser errors',errors.length===0);
    return {checks,errors};
  } finally {await context.close();}
}
