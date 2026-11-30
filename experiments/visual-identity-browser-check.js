// Run with Playwright browser_run_code_unsafe against the temporary Studio preview.
async (page) => {
  const root = 'C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/.worktrees/visual-identity/';
  const output = root + 'experiments/evidence-studio-editor/visual-identity/';
  const browser = page.context().browser(), checks = [], errors = [];
  const context = await browser.newContext({viewport:{width:1600,height:1050}, colorScheme:'dark'});
  const p = await context.newPage();
  p.on('pageerror', error => errors.push(error.message));
  const check = (name, pass) => { checks.push({name, pass:Boolean(pass)}); if (!pass) throw Error(name); };
  const theme = () => p.evaluate(() => document.documentElement.dataset.theme);
  const choose = value => p.locator(`[data-theme-choice="${value}"]`).click();
  const system = async (target, value) => {
    await target.emulateMedia({colorScheme:value});
    await target.waitForFunction(value => matchMedia('(prefers-color-scheme: dark)').matches === (value === 'dark'), value);
    await target.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  };
  try {
    await p.goto('http://127.0.0.1:8768');
    await p.waitForFunction(() => window.StudioEditor && state.file);
    check('first use follows a dark system', await theme() === 'dark');
    check('the dark panel uses the approved petroleum', await p.locator('.topbar').evaluate(n => getComputedStyle(n).backgroundColor) === 'rgb(20, 44, 53)');
    await system(p, 'light');
    await p.waitForFunction(() => document.documentElement.dataset.theme === 'light');
    check('system changes are followed before an explicit choice', await theme() === 'light');
    check('following the system does not persist an explicit choice', await p.evaluate(() => localStorage.getItem(StudioTheme.STORAGE_KEY)) === null);
    await p.locator('[data-theme-choice="light"]').focus();
    await p.keyboard.press('ArrowRight');
    check('keyboard selects dark and moves focus', await p.locator('[data-theme-choice="dark"]').evaluate(n => n === document.activeElement && n.getAttribute('aria-pressed') === 'true'));
    await system(p, 'dark');
    await system(p, 'light');
    check('an explicit choice overrides subsequent system changes', await theme() === 'dark');
    await p.reload();
    await p.waitForFunction(() => window.StudioEditor && state.file);
    check('the explicit theme survives reload', await theme() === 'dark');
    await choose('light');
    check('light mesa uses the supplied ivory', await p.locator('.canvas-section').evaluate(n => getComputedStyle(n).backgroundColor) === 'rgb(245, 243, 238)');
    check('the official logo is decoded', await p.locator('.brand-logo').evaluate(n => n.complete && n.naturalWidth > 0));

    await p.locator('#project-input').setInputFiles(root + 'docs/assets/tutorial-trazos/maniqui-ejemplo.trazo');
    await p.waitForFunction(() => state.result && StudioEditor.serialize().document.zones.length > 0);
    await p.locator('button[data-editor-mode="traces"]').click();
    if (!await p.locator('#editor-zones-panel').isVisible()) await p.locator('#editor-zones-toggle').click();
    await p.locator('#editor-show-zones').check();
    for (const value of ['light','dark']) {
      await choose(value);
      const tabContrast = await p.evaluate(() => {
        const luminance = color => {
          const rgb = color.match(/[\d.]+/g).slice(0,3).map(Number).map(x => x/255).map(x => x <= .04045 ? x/12.92 : ((x+.055)/1.055)**2.4);
          return rgb[0]*.2126 + rgb[1]*.7152 + rgb[2]*.0722;
        };
        const active=document.querySelector('.settings-tab[aria-selected="true"]');
        const a=luminance(getComputedStyle(active,'::after').backgroundColor), b=luminance(getComputedStyle(document.querySelector('.settings-panel')).backgroundColor);
        return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
      });
      check(`active generation tab has a contrasting indicator in ${value} theme`, tabContrast >= 3);
      check(`zone overlays show translucent color without inherited outlines in ${value} theme`, await p.locator('.editor-zone-overlay path').evaluateAll(nodes =>
        nodes.length > 0 && nodes.every(node => getComputedStyle(node).stroke === 'none' && Number(getComputedStyle(node).fillOpacity) > 0 && Number(getComputedStyle(node).fillOpacity) < 1)));
    }
    await choose('light');
    await p.locator('#editor-sequence-list [data-selection-id]').first().click();
    await p.waitForFunction(() => {
      const toast=document.querySelector('#toast');
      return !toast.classList.contains('show') && Number(getComputedStyle(toast).opacity) === 0;
    });
    const before = await p.evaluate(() => ({editor:StudioEditor.serialize(), svg:StudioEditor.svg(),
      files:state.result.files, dirty:state.dirty, zoom:state.zoom,
      selected:[...document.querySelectorAll('#editor-sequence-list [aria-pressed=true]')].map(n => n.dataset.selectionId)}));
    check('selected stroke uses a theme-independent canvas selection token', await p.locator('#editor-stroke-canvas [data-drawing-id]').first().getAttribute('stroke') === 'var(--ui-canvas-selection)');
    await p.screenshot({path:output + 'studio-light.png'});
    await choose('dark');
    await p.screenshot({path:output + 'studio-dark.png'});
    const after = await p.evaluate(() => ({editor:StudioEditor.serialize(), svg:StudioEditor.svg(),
      files:state.result.files, dirty:state.dirty, zoom:state.zoom,
      selected:[...document.querySelectorAll('#editor-sequence-list [aria-pressed=true]')].map(n => n.dataset.selectionId)}));
    check('changing theme preserves the document, selection, zoom, dirty state and exported bytes', JSON.stringify(before) === JSON.stringify(after));
    check('SVG export contains artwork colors and no interface tokens', !after.svg.includes('--ui-'));
    check('zone colors remain distinct', await p.locator('#editor-groups-list [data-zone-id]').count() > 1);
    await p.locator('.editor-file-menu > summary').click();
    await p.screenshot({path:output + 'file-menu-dark.png'});
    await p.locator('.editor-file-menu > summary').click();
    await p.locator('#editor-versions').click();
    check('versions dialog follows dark surfaces', await p.locator('#editor-versions-dialog').evaluate(n => getComputedStyle(n).backgroundColor) === 'rgb(20, 44, 53)');
    await p.screenshot({path:output + 'versions-dark.png'});
    await p.locator('#editor-versions-dialog form button').click();
    await p.locator('button[data-editor-mode="mask"]').click();
    await p.locator('[data-editor-tool="remove"]').click();
    await choose('light');
    check('mask brush controls remain available after theme change', await p.locator('.editor-brush-controls').isVisible());
    await p.screenshot({path:output + 'mask-light.png'});

    const mobile = await context.newPage();
    await mobile.setViewportSize({width:390,height:844});
    await mobile.goto('http://127.0.0.1:8768');
    await mobile.waitForFunction(() => window.StudioEditor && state.file);
    const bounds = await mobile.evaluate(() => {
      const selectors=['.brand','.editor-file-menu','.project','.theme-switch','#focus-mode','.editor-export-menu'];
      return {width:innerWidth, scroll:document.documentElement.scrollWidth,
        boxes:selectors.map(s=>{const r=document.querySelector(s).getBoundingClientRect();return {selector:s,x:r.x,right:r.right,width:r.width};})};
    });
    const brand=bounds.boxes[0], file=bounds.boxes[1];
    check('mobile header reserves visible space for the official logo', brand.width >= 30 && brand.right <= file.x);
    check('mobile header keeps controls inside the viewport', bounds.scroll <= bounds.width && bounds.boxes.every(b => b.x >= 0 && b.right <= bounds.width));
    await mobile.screenshot({path:output + 'mobile-light.png'});
    await mobile.getByRole('button',{name:'Tema oscuro',exact:true}).click();
    await mobile.screenshot({path:output + 'mobile-dark.png'});
    await mobile.locator('#project-name').fill('Proyecto de prueba con un nombre largo para comprobar la cabecera del estudio y sus controles');
    await mobile.locator('#project-name').blur();
    for (const width of [320,375,600,601,768,801,810,1024,1280]) {
      await mobile.setViewportSize({width,height:844});
      const fits = await mobile.evaluate(() => {
        const elements=['.brand','.editor-file-menu','.project','.theme-switch','.editor-export-menu'];
        return document.documentElement.scrollWidth <= innerWidth && elements.every(selector => {
          const node=document.querySelector(selector), r=node.getBoundingClientRect();
          return getComputedStyle(node).display !== 'none' && r.width > 0 && r.x >= 0 && r.right <= innerWidth;
        });
      });
      check(`header retains branding and controls without horizontal overflow at ${width}px`, fits);
      if (width === 320) await mobile.screenshot({path:output + 'mobile-320.png'});
    }
    await mobile.close();
    await p.evaluate(() => localStorage.setItem(StudioTheme.STORAGE_KEY, 'invalid-theme'));
    await system(p, 'dark');
    await p.reload();
    await p.waitForFunction(() => window.StudioEditor && state.file);
    check('a malformed stored preference falls back to the system', await theme() === 'dark');

    const blockedContext = await browser.newContext({viewport:{width:1280,height:900},colorScheme:'dark'});
    try {
      await blockedContext.addInitScript(() => {
        Object.defineProperty(window, 'localStorage', {get() { throw new DOMException('Blocked', 'SecurityError'); }});
      });
      const blocked = await blockedContext.newPage();
      blocked.on('pageerror', error => errors.push(error.message));
      await blocked.goto('http://127.0.0.1:8768');
      await blocked.waitForFunction(() => window.StudioEditor && state.file);
      check('the real application starts when localStorage access is denied', await blocked.evaluate(() => document.documentElement.dataset.theme) === 'dark');
      await blocked.getByRole('button',{name:'Tema claro',exact:true}).click();
      await system(blocked, 'light');
      await system(blocked, 'dark');
      check('theme selection still works with blocked browser storage', await blocked.evaluate(() => document.documentElement.dataset.theme) === 'light');
    } finally { await blockedContext.close(); }
    check('browser execution has no uncaught errors', errors.length === 0);
    return {checks, errors};
  } finally { await context.close(); }
}
