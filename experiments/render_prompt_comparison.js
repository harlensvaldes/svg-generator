// Run with playwright-cli against the local study directory. The result is a
// static comparison screenshot; it does not simulate VideoScribe.
async page => {
  const cases = [
    ['Original de trabajo', 'trabajo-1024.png'], ['Base: tinta 90', 'base.svg'],
    ['Umbral automático', 'auto.svg'], ['Simplificación 3 px', 'simplificar-3.svg'],
    ['Pupilas circulares', 'pupilas.svg'], ['Bordes exteriores 5 px', 'borde-5.svg'],
    ['Color base', 'color-base.png'], ['Color rellenado', 'color-relleno.png'],
    ['Sombras', 'sombras.png']
  ];
  await page.setViewportSize({width: 1440, height: 1680});
  await page.setContent(`<style>body{margin:0;background:#ddd;font:18px sans-serif}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;padding:12px}.cell{background:white;height:520px;text-align:center}.cell span{display:block;height:32px;padding-top:6px}.cell img{max-height:478px;max-width:95%;object-fit:contain}</style><div class="grid">${cases.map(([title,src])=>`<div class="cell"><span>${title}</span><img src="http://127.0.0.1:18767/${src}"></div>`).join('')}</div>`);
  await page.waitForFunction(() => [...document.images].every(i=>i.complete && i.naturalWidth>0), null, {timeout:30000});
  await page.screenshot({path:'output/playwright/comparacion-parametros.png',fullPage:true});
  console.log('SVG and PNG rendered successfully in Chromium.');
}
