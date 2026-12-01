async (page) => {
  const root = 'C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/output/validation/TS-DB-EXTRACTION-001';
  await page.setViewportSize({width:1254,height:1254});
  const results=[];
  for(let n=1;n<=6;n++) {
    const id='DB-'+String(n).padStart(3,'0');
    await page.goto('file:///'+root+'/'+id+'/run-1/strokes.svg');
    await page.locator('svg').screenshot({path:root+'/'+id+'/svg-preview.png',type:'png',omitBackground:false,scale:'css'});
    results.push({id,status:'PASS',viewBox:await page.locator('svg').getAttribute('viewBox')});
  }
  return {results,userAgent:await page.evaluate(()=>navigator.userAgent),browserVersion:page.context().browser()?.version(),viewport:[1254,1254],scale:'css'};
}
