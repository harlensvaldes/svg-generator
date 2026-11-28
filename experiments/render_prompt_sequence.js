// Same length-based reveal as the Studio preview, sampled at fixed progress.
async page => {
  await page.setViewportSize({width:1440,height:800});
  await page.goto('http://127.0.0.1:18767/');
  await page.evaluate(async()=>{
    const source=await (await fetch('base.svg')).text();
    document.body.innerHTML=`<style>body{margin:0;background:#ddd;font:18px sans-serif;display:flex;gap:10px;padding:10px}.cell{background:white;width:33%;height:760px;text-align:center}.cell svg{width:95%;height:700px}</style>` + [0.25,0.5,0.75].map(n=>`<div class="cell"><p>${n*100}% del recorrido</p>${source}</div>`).join('');
    document.querySelectorAll('.cell').forEach((cell,i)=>{
      const paths=[...cell.querySelectorAll('path')], lengths=paths.map(p=>Math.max(p.getTotalLength(),.001));
      let remaining=lengths.reduce((a,b)=>a+b,0)*[.25,.5,.75][i];
      paths.forEach((path,j)=>{
        const length=lengths[j];
        if(remaining<=0) path.style.visibility='hidden';
        else if(remaining<length){path.style.strokeDasharray=`${length} ${length}`;path.style.strokeDashoffset=String(length-remaining);}
        remaining-=length;
      });
    });
  });
  await page.screenshot({path:'output/playwright/secuencia-parametros.png',fullPage:true});
}
