/* Still-image export uses the animation renderer and a read-only snapshot. */
(() => {
  'use strict';
  const presets={hd:1280,fullhd:1920,qhd:2560,uhd:3840};
  const limit=4096, pixels=16777216;
  const $=s=>document.querySelector(s);
  function capabilities(){return {name:'professional-png',version:1,entryPoint:'StudioEditor.pngExport',presets:['original','hd','fullhd','qhd','uhd','custom'],maxSide:limit,maxPixels:pixels,backgrounds:['transparent','white','#RRGGBB'],layers:{ink:Boolean(state.result&&StudioEditor.hasStrokes()),color:Boolean(state.urls.color||colorGroups),shadows:Boolean(state.urls.shadows)},source:{width:state.width,height:state.height},fourK:'subject to canvas and memory availability',methods:{getCapabilities:'read',export:'async: {width,height,background,layers} → {blob,width,height,placement}'}};}
  function dimensions(width,height){
    if(!Number.isSafeInteger(width)||!Number.isSafeInteger(height)||width<1||height<1||width>limit||height>limit||width*height>pixels)throw new Error('Dimensiones no válidas o superiores al límite de memoria (4096 px por lado y 16.777.216 píxeles).');
  }
  function placement(width,height,sourceWidth,sourceHeight){const scale=Math.min(width/sourceWidth,height/sourceHeight),w=sourceWidth*scale,h=sourceHeight*scale;return {x:(width-w)/2,y:(height-h)/2,width:w,height:h};}
  function image(url){return new Promise((resolve,reject)=>{if(!url){resolve(null);return;}const img=new Image();img.onload=()=>resolve(img);img.onerror=()=>reject(new Error('No se pudo cargar una capa para exportar.'));img.src=url;});}
  function png(canvas){return new Promise((resolve,reject)=>{try{canvas.toBlob(blob=>blob?resolve(blob):reject(new Error('El navegador no pudo codificar el PNG.')),'image/png');}catch(e){reject(e);}});}
  async function exportPng(spec){
    if(!spec||typeof spec!=='object')throw new Error('Indica los parámetros de exportación.');
    const {width,height,background}=spec,requested=spec.layers;dimensions(width,height);
    if(!requested||!['ink','color','shadows'].every(k=>typeof requested[k]==='boolean')||!['ink','color','shadows'].some(k=>requested[k]))throw new Error('Selecciona al menos una capa válida.');
    const layers={ink:requested.ink,color:requested.color,shadows:requested.shadows};
    if(background!=='transparent'&&background!=='white'&&!/^#[0-9a-f]{6}$/i.test(background))throw new Error('Fondo no válido.');
    if(!state.result||!StudioEditor.hasStrokes())throw new Error('Abre un proyecto con trazos.');
    if(layers.color&&!animationColorIsReady())throw new Error(animationColorUnavailableMessage());
    if(layers.color&&!state.urls.color&&!colorGroups)throw new Error('El proyecto no dispone de color.');
    if(layers.shadows&&!state.urls.shadows)throw new Error('El proyecto no dispone de sombras.');
    const token={sequence:state.sequence,revision:state.revision,outer:outerRevision},source=StudioEditor.svg(),sourceWidth=state.width,sourceHeight=state.height;
    const colorAbove=Boolean(colorGroups&&$('#color-groups-above').checked),colorSnapshot=layers.color?snapshotAnimationColor():null;
    try{
      const [colorImage,shadowImage]=await Promise.all([image(colorSnapshot?.url),image(layers.shadows?state.urls.shadows:null)]);
      if(token.sequence!==state.sequence||token.revision!==state.revision||token.outer!==outerRevision||(layers.color&&!animationColorIsReady()))throw new Error('El proyecto cambió durante la preparación de la exportación.');
      const svg=new DOMParser().parseFromString(source,'image/svg+xml').documentElement;
      const render=AnimationRenderer.createCanvas({svg,width,height,colorImage,shadowImage,background:background==='transparent'?null:background==='white'?'#ffffff':background,layers,colorAbove});
      try{
        if(render.canvas.width!==width||render.canvas.height!==height||!render.canvas.getContext('2d'))throw new Error('El navegador no admite este tamaño de lienzo.');
        render.draw(1,1);const blob=await png(render.canvas);
        if(token.sequence!==state.sequence||token.revision!==state.revision||token.outer!==outerRevision)throw new Error('El proyecto cambió durante la exportación.');
        return {blob,width,height,placement:placement(width,height,sourceWidth,sourceHeight)};
      }finally{render.dispose();}
    } finally {colorSnapshot?.release();}
  }
  StudioEditor.pngExport=Object.freeze({getCapabilities:capabilities,export:exportPng});
  const button=document.createElement('button');button.type='button';button.id='editor-export-professional-png';button.textContent='Composición · PNG profesional';$('.editor-export-menu .editor-menu-items').prepend(button);
  const dialog=document.createElement('dialog');dialog.id='professional-png-dialog';dialog.setAttribute('aria-labelledby','png-title');dialog.innerHTML=`<form method="dialog"><h2 id="png-title">Exportar PNG profesional</h2><label>Resolución <select id="png-preset"><option value="original">Original</option><option value="hd">HD</option><option value="fullhd">Full HD</option><option value="qhd">QHD</option><option value="uhd">4K</option><option value="custom">Personalizada</option></select></label><p><label>Ancho <input id="png-width" type="number" min="1" max="4096" required></label> × <label>Alto <input id="png-height" type="number" min="1" max="4096" required></label> px</p><p id="png-placement" role="status"></p><label>Fondo <select id="png-background"><option value="transparent">Transparente</option><option value="white">Blanco</option><option value="custom">Personalizado</option></select></label> <input id="png-color" type="color" value="#ffffff" aria-label="Color de fondo"><fieldset><legend>Capas</legend><label><input id="png-ink" type="checkbox" checked> Trazos</label> <label><input id="png-layer-color" type="checkbox" checked> Color</label> <label><input id="png-shadows" type="checkbox"> Sombras</label></fieldset><p id="png-status" role="status" aria-live="polite"></p><button value="cancel">Cerrar</button> <button type="button" id="png-start">Exportar</button></form>`;document.body.append(dialog);
  const preset=$('#png-preset'),w=$('#png-width'),h=$('#png-height');
  function update(){const W=Number(w.value),H=Number(h.value);if(W>0&&H>0&&state.width>0&&state.height>0){const p=placement(W,H,state.width,state.height);$('#png-placement').textContent=`Salida ${W} × ${H} px. Márgenes: horizontal ${p.x.toFixed(1)} px; vertical ${p.y.toFixed(1)} px por lado.`;}else $('#png-placement').textContent='Indica dimensiones válidas.';}
  function applyPreset(){if(preset.value==='custom'){update();return;}const side=presets[preset.value],scale=side?side/Math.max(state.width,state.height):1;w.value=Math.max(1,Math.round(state.width*scale));h.value=Math.max(1,Math.round(state.height*scale));update();}
  preset.addEventListener('change',applyPreset);for(const field of [w,h])field.addEventListener('input',()=>{preset.value='custom';update();});
  button.addEventListener('click',()=>{if(!state.result||!StudioEditor.hasStrokes()){toast('Abre un proyecto con trazos.');return;}$('#png-layer-color').disabled=!state.urls.color&&!colorGroups;$('#png-layer-color').checked=!$('#png-layer-color').disabled;$('#png-shadows').disabled=!state.urls.shadows;$('#png-shadows').checked=Boolean(state.urls.shadows);$('#png-status').textContent='';preset.value='original';applyPreset();dialog.showModal();});
  $('#png-start').addEventListener('click',async()=>{const start=$('#png-start');start.disabled=true;$('#png-status').textContent='Preparando PNG…';try{const result=await exportPng({width:Number(w.value),height:Number(h.value),background:$('#png-background').value==='custom'?$('#png-color').value:$('#png-background').value,layers:{ink:$('#png-ink').checked,color:$('#png-layer-color').checked,shadows:$('#png-shadows').checked}});const url=URL.createObjectURL(result.blob);download(url,`${state.packageName}-composicion.png`);setTimeout(()=>URL.revokeObjectURL(url),60000);dialog.close();toast('PNG exportado.');}catch(error){$('#png-status').textContent=error.message||'No se pudo exportar el PNG.';}finally{start.disabled=false;}});
})();
