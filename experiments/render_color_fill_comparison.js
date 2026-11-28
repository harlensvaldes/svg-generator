// Compare the historical fill and the interior-sample fill over white.
async page => {
  await page.setViewportSize({width:1440,height:1200});
  await page.goto('http://127.0.0.1:18767/');
  await page.evaluate(async()=>{
    document.body.innerHTML='<style>body{margin:0;background:#ddd;font:20px sans-serif;display:flex;gap:10px;padding:10px}.cell{background:white;width:33%;height:1150px;text-align:center}.cell canvas{width:100%;display:block}</style>';
    const cases=[['Original','trabajo-1024.png'],['Relleno anterior','color-relleno-anterior.png'],['Muestras interiores','color-relleno-interior.png']];
    for(const [label,src] of cases){
      const cell=document.createElement('div');cell.className='cell';cell.innerHTML=`<p>${label}</p>`;
      const img=new Image();img.src=src;await img.decode();
      for(const zoom of [false,true]){
        const canvas=document.createElement('canvas');canvas.width=468;canvas.height=zoom?390:512;
        const ctx=canvas.getContext('2d');ctx.fillStyle='white';ctx.fillRect(0,0,canvas.width,canvas.height);
        if(zoom)ctx.drawImage(img,0,0,468,390,0,0,468,390);else ctx.drawImage(img,0,0,468,512);
        cell.append(canvas);
      }
      document.body.append(cell);
    }
  });
  await page.screenshot({path:'output/playwright/relleno-interior.png',fullPage:true});
}
