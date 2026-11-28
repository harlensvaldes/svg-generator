async page => {
  const cases=[['Auto (61)', 'auto.svg'], ['55', 'umbral-55.svg'], ['90', 'base.svg'],
    ['130', 'umbral-130.svg'], ['166', 'umbral-166.svg'], ['Todos los tonos, 90', 'tinta-todos.svg'],
    ['Color PNG', 'color-base.png'], ['Color SVG', 'color-base.svg']];
  await page.setViewportSize({width:1600,height:1200});
  await page.setContent(`<style>body{margin:0;background:#ddd;font:18px sans-serif}.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;padding:10px}.cell{background:white;height:570px;text-align:center}.cell span{display:block;height:35px;padding-top:8px}.cell img{height:515px;max-width:95%;object-fit:contain}</style><div class="grid">${cases.map(([label,src])=>`<div class="cell"><span>${label}</span><img src="http://127.0.0.1:18767/${src}"></div>`).join('')}</div>`);
  await page.waitForFunction(()=>[...document.images].every(i=>i.complete&&i.naturalWidth>0));
  await page.screenshot({path:'output/playwright/umbrales-parametros.png',fullPage:true});
}
