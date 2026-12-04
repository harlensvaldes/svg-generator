/* Read-only deterministic frame evaluation; no encoder or real-time clock. */
(() => {
  'use strict';
  const maxSide=4096,maxPixels=16777216;
  function getCapabilities(){return {name:'animation-frames',version:1,entryPoint:'StudioEditor.animationFrames',fps:[24,25,30,60],maxSide,maxPixels,methods:['capture','durations','evaluate','schedule','render','dispose'],travel:'instantaneous',handOrientation:'fixed',codec:null};}
  async function copyImage(url){
    if(!url)return null;
    const response=await fetch(url);if(!response.ok)throw new Error('No se pudo copiar una capa.');
    const temporary=URL.createObjectURL(await response.blob()),img=new Image();
    try{await new Promise((resolve,reject)=>{img.onload=resolve;img.onerror=()=>reject(new Error('No se pudo cargar una capa.'));img.src=temporary;});return img;}
    finally{URL.revokeObjectURL(temporary);}
  }
  function toPng(canvas){return new Promise((resolve,reject)=>{try{canvas.toBlob(value=>value?resolve(value):reject(new Error('No se pudo crear el fotograma.')),'image/png');}catch(e){reject(e);}});}
  async function capture(settings={}){
    if(!state.result||!StudioEditor.hasStrokes())throw new Error('Abre un proyecto con trazos.');
    if(!animationColorIsReady())throw new Error(animationColorUnavailableMessage());
    const token={sequence:state.sequence,revision:state.revision,outer:outerRevision},source=StudioEditor.svg(),passesById={...StudioEditor.playbackPasses()},microstrokes=settings.microstrokes??getPlaybackSettings().microstrokes;
    if(!['draw','reveal'].includes(microstrokes))throw new Error('Modalidad de microtrazos no válida.');
    const enabled=Boolean(settings.hand?.enabled),size=settings.hand?.size??100;if(!Number.isFinite(size)||size<=0||size>400)throw new Error('Tamaño de mano no válido.');
    const colorSnapshot=snapshotAnimationColor(),hasColor=Boolean(colorSnapshot.url),timing={drawingDuration:settings.drawingDuration??20000,colorDuration:settings.colorDuration??500,rate:settings.rate??1,initialHold:settings.initialHold??0,finalHold:settings.finalHold??0,hasColor};
    try{
      AnimationTimeline.durations(timing);
      const [colorImage,hand]=await Promise.all([copyImage(colorSnapshot.url),copyImage(enabled?document.querySelector('#drawing-hand').src:null)]);
      if(token.sequence!==state.sequence||token.revision!==state.revision||token.outer!==outerRevision||!animationColorIsReady())throw new Error('El proyecto cambió durante la captura.');
      const svg=new DOMParser().parseFromString(source,'image/svg+xml').documentElement;
      let opts={svg,colorImage,includeHand:enabled,hand,size,microstrokes,passesById},disposed=false;
      const ensure=()=>{if(disposed)throw new Error('La instantánea ya está liberada.');};
      function renderer(width,height,graphics={}){return AnimationRenderer.createCanvas({...opts,width,height,background:graphics.background==='transparent'?null:graphics.background??'#ffffff',layers:{ink:true,color:true,shadows:false}});}
      function evaluate(time){ensure();const temporal=AnimationTimeline.evaluate(timing,time),r=renderer(1,1);try{return {...temporal,strokes:r.inspect(temporal.drawingProgress)};}finally{r.dispose();}}
      function schedule(fps,index){ensure();const s=AnimationTimeline.schedule(timing,fps),result={fps:s.fps,count:s.count,requestedDuration:s.requestedDuration,encodedDuration:s.encodedDuration,quantizationError:s.quantizationError};return index===undefined?result:{...result,frame:s.frame(index)};}
      async function render({time,width,height,background='#ffffff'}){
        ensure();if(!Number.isSafeInteger(width)||!Number.isSafeInteger(height)||width<1||height<1||width>maxSide||height>maxSide||width*height>maxPixels)throw new RangeError('Dimensiones no válidas.');
        if(background!=='transparent'&&!/^#[0-9a-f]{6}$/i.test(background))throw new Error('Fondo no válido.');
        const temporal=AnimationTimeline.evaluate(timing,time),r=renderer(width,height,{background});
        try{r.draw(temporal.drawingProgress,temporal.colorProgress);const strokes=r.inspect(temporal.drawingProgress),blob=await toPng(r.canvas);return {blob,width,height,temporal,strokes};}finally{r.dispose();}
      }
      function openRenderer({width,height,background='#ffffff'}){
        ensure();if(!Number.isSafeInteger(width)||!Number.isSafeInteger(height)||width<1||height<1||width>maxSide||height>maxSide||width*height>maxPixels)throw new RangeError('Dimensiones no válidas.');
        if(background!=='transparent'&&!/^#[0-9a-f]{6}$/i.test(background))throw new Error('Fondo no válido.');
        const r=renderer(width,height,{background});let busy=false,closed=false;
        return Object.freeze({async render(time){ensure();if(closed||busy)throw new Error('Renderizador ocupado o cerrado.');busy=true;try{const temporal=AnimationTimeline.evaluate(timing,time);r.draw(temporal.drawingProgress,temporal.colorProgress);return {blob:await toPng(r.canvas),temporal};}finally{busy=false;}},dispose(){if(busy)throw new Error('Renderizador ocupado.');if(!closed){closed=true;r.dispose();}}});
      }
      return Object.freeze({durations:()=>{ensure();return AnimationTimeline.durations(timing);},evaluate,schedule,render,openRenderer,dispose:()=>{disposed=true;opts=null;}});
    }finally{colorSnapshot.release();}
  }
  StudioEditor.animationFrames=Object.freeze({getCapabilities,capture});
})();
