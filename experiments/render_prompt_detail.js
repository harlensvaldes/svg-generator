// Visual check of simplification and compositing in an isolated browser.
async page => {
  const cases=[
    ['Referencia', ['trabajo-1024.png']],
    ['Simplificación 0 px', ['simplificar-0.svg']],
    ['Simplificación 0,65 px', ['base.svg']],
    ['Simplificación 1,5 px', ['simplificar-1_5.svg']],
    ['Simplificación 3 px', ['simplificar-3.svg']],
    ['Color base + trazos', ['color-base.png','base.svg']],
    ['Relleno bajo tinta + trazos', ['color-relleno.png','base.svg']],
    ['Relleno y suavizado + trazos', ['color-relleno-suavizado.png','base.svg']]
  ];
  await page.setViewportSize({width: 1600, height: 1540});
  await page.setContent(`<style>body{margin:0;background:#ddd;font:18px sans-serif}.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;padding:10px}.cell{background:white;height:740px;text-align:center}.title{height:35px;padding-top:8px}.images{position:relative;width:100%;height:680px}.images img{position:absolute;top:0;left:0;width:100%;height:100%;object-fit:contain}</style><div class="grid">${cases.map(([title,srcs])=>`<div class="cell"><div class="title">${title}</div><div class="images">${srcs.map(src=>`<img src="http://127.0.0.1:18767/${src}">`).join('')}</div></div>`).join('')}</div>`);
  await page.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0));
  await page.screenshot({path:'output/playwright/detalle-parametros.png',fullPage:true});
}
