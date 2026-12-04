const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const state = {file:null, sourceUrl:null, urls:{}, result:null, enabled:{original:true,strokes:false,color:false,shadows:false}, zoom:1, sequence:0, width:1, height:1, packageName:'imagen', dirty:false, revision:0, restoring:false};
const names = {original:'original',strokes:'trazos',color:'color',shadows:'sombras'};
const input = $('#file-input');
let toastTimer;
let currentJob=null;
let outerSource=null, outerZip=null, outerPreviewUrl=null, outerTimer=null, outerRevision=0, exportedOuterWidth=null;
let animationFrame=0, animationStarted=0, animationPaths=[], animationDuration=12000;
let animationColorSnapshot=null;
let colorGroups=null, colorGroupsPreview=null, colorGroupsRequest=0, colorGroupsBusy=false, colorGroupsAbort=null, colorGroupsTimer=null, selectedColorGroup=null;
let selectedColorRegions=[], regionSelectionMode=false;
let colorEditorOpen=false;
let colorPackageBusy=false;
let paintPackageBusy=false;
let paintExportBlocked=false;
let maskLiveRequest=0, maskLiveTimer=null, maskLiveAbort=null, maskLiveUrl=null;
let maskZoomOffset={x:0,y:0};
function toast(message) { const e=$('#toast'); e.textContent=message; e.classList.add('show'); clearTimeout(toastTimer); toastTimer=setTimeout(()=>e.classList.remove('show'),6000); }
function setDirty(value) {state.dirty=value;$('#project-dirty').hidden=!value;}
function markDirty() {if(state.file&&!state.restoring){state.revision++;setDirty(true);}}
function confirmReplace() {return !state.dirty||window.confirm('Hay cambios sin guardar. ¿Quieres reemplazar el proyecto actual?');}
window.addEventListener('beforeunload',event=>{if(state.dirty){event.preventDefault();event.returnValue='';}});
function revokeResults() {
  cancelLiveMask(); if(maskLiveUrl) URL.revokeObjectURL(maskLiveUrl); maskLiveUrl=null;
  colorGroupsRequest++; colorGroups=null; colorGroupsBusy=false; selectedColorGroup=null; selectedColorRegions=[]; regionSelectionMode=false; $('#region-selection-toggle').setAttribute('aria-pressed','false'); $('#drop-zone').classList.remove('selecting-color-regions'); clearTimeout(colorGroupsTimer);
  $('#selected-color-region').hidden=true;
  $('#color-analysis-overlay').hidden=true;
  if(colorGroupsAbort) colorGroupsAbort.abort(); colorGroupsAbort=null;
  if(colorGroupsPreview) URL.revokeObjectURL(colorGroupsPreview); colorGroupsPreview=null;
  $('#view-color-groups').removeAttribute('src'); colorEditorOpen=false;
  $('#color-groups-results').hidden=true; $('#color-groups-status').textContent='Pulsa «Analizar colores» para preparar la vista editable.'; $('#analyze-color-groups').hidden=false; $('#analyze-color-groups').textContent='Analizar colores';
  $('#color-download-status').textContent='Genera las capas para preparar las descargas.';
  $('#download-edited-svg').disabled=true; $('#download-edited-png').disabled=true; $('#download-edited-zip').disabled=true; $('#download-original-png').disabled=true;
  $('#download-paint-package').disabled=true; $('#paint-export-status').textContent='Genera las capas para preparar esta exportación.';
  clearTimeout(outerTimer); outerRevision++; outerSource=null; outerZip=null; exportedOuterWidth=null;
  if(outerPreviewUrl) {URL.revokeObjectURL(outerPreviewUrl);outerPreviewUrl=null;}
  $('#highlight-outer').disabled=true; $('#highlight-outer').checked=false;
  $('#live-outer-width').disabled=true; $('#live-outer-value').textContent='—';
  $('#outer-hint').textContent='Activa la detección y genera las capas para ajustar y resaltar los bordes.';
  stopAnimation(); $('#view-animation').replaceChildren(); $('[data-view="animation"]').disabled=true;
  $('#animation-color').removeAttribute('src');
  if(animationColorSnapshot) animationColorSnapshot.release(); animationColorSnapshot=null;
  $('#view-mask').removeAttribute('src'); $('[data-view="mask"]').disabled=true;
  Object.values(state.urls).forEach(URL.revokeObjectURL); state.urls={};
  state.result=null; updateThresholdLabel(); $('#texture-suggestion').hidden=true;
  $('#download-all').disabled=true; $('#individual-downloads')?.remove(); $('[data-view="result"]').disabled=true;
  for(const k of ['strokes','color','shadows']) {state.enabled[k]=false; $(`[data-toggle="${k}"]`).disabled=true; $(`[data-layer="${k}"]`).classList.add('unavailable'); $(`#view-${k}`).removeAttribute('src');}
}
function syncLayers() {
  for(const [k,visible] of Object.entries(state.enabled)) {
    $(`#view-${k}`).classList.toggle('hidden',!visible); const b=$(`[data-toggle="${k}"]`);
    b.classList.toggle('on',visible); b.setAttribute('aria-pressed',String(visible)); b.setAttribute('aria-label',`${visible?'Ocultar':'Mostrar'} ${names[k]}`);
    $(`[data-layer="${k}"]`).classList.toggle('selected',visible);
  }
  $('#layer-count').textContent=String(1+['strokes','color','shadows'].filter(k=>state.urls[k]).length).padStart(2,'0');
  syncColorPreview();
  if(typeof syncRegionSelectionControl==='function') syncRegionSelectionControl();
  globalThis.StudioEditor?.layersChanged();
}
function syncColorPreview() {
  const active=$('.tab.active').dataset.view==='result', simplified=active&&state.enabled.color&&Boolean(colorGroups);
  $('#view-color-groups').classList.toggle('hidden',!simplified);
  if(simplified) $('#view-color').classList.add('hidden');
  else $('#view-color').classList.toggle('hidden',!active||!state.enabled.color);
}
function syncResultBackground() {
  const zone=$('#drop-zone');
  zone.classList.toggle('result-checker',zone.classList.contains('result-stage') && $('#artboard').classList.contains('checker'));
}
function setView(view,onPlaybackComplete) {
  if(view!=='result'&&view!=='color-groups'&&typeof regionSelectionMode!=='undefined'&&regionSelectionMode) setRegionSelectionMode(false);
  if(view==='color-groups') {view='result';colorEditorOpen=true;}
  if(!globalThis.StudioEditor&&$('.tab.active')?.dataset?.view!==view) maskZoomOffset={x:0,y:0};
  stopAnimation(); const result=view==='result', animated=view==='animation'; state.enabled.original=view==='original';
  for(const k of ['strokes','color','shadows']) state.enabled[k]=result&&Boolean(state.urls[k]);
  $('#color-groups-strokes').checked=state.enabled.strokes;
  $('#color-groups-panel').hidden=!result||!colorEditorOpen;
  $('#toggle-color-editor').hidden=!result; $('#toggle-color-editor').setAttribute('aria-expanded',String(result&&colorEditorOpen));
  $('#artboard').classList.toggle('group-color-above',result&&$('#color-groups-above').checked);
  $('#artboard').classList.toggle('checker',result); $('#view-animation').classList.toggle('hidden',!animated);
  $('#view-mask').classList.toggle('hidden',view!=='mask');
  $('#mask-panel').hidden=view!=='mask';
  $('#drop-zone').classList.toggle('animation-stage',animated);
  $('#drop-zone').classList.toggle('mask-stage',view==='mask');
  $('#drop-zone').classList.toggle('result-stage',result); syncResultBackground();
  $('#background-toggle').disabled=animated;
  $('#background-toggle').title=animated?'La animación utiliza fondo blanco':'Cambiar fondo';
  $('#play-animation').classList.toggle('hidden',!animated);
  $('#open-animation-export').classList.toggle('hidden',!animated);
  $('#hand-option').classList.toggle('hidden',!animated);
  $$('.tab').forEach(t=>{const selected=t.dataset.view===view;t.classList.toggle('active',selected);t.setAttribute('aria-selected',String(selected));t.tabIndex=selected?0:-1;});
  $('#drop-zone').setAttribute('aria-labelledby',`view-tab-${view}`); syncLayers();
  if(view==='mask' && typeof scheduleLiveMask==='function') {syncLiveMaskControls();scheduleLiveMask();}
  else if(typeof cancelLiveMask==='function') cancelLiveMask();
  fitCanvas();
  setZoom(state.zoom,manualZoom);
  if(animated) playAnimation(onPlaybackComplete);
  globalThis.StudioEditor?.changedView(view);
}
function loadFile(file,demo=false,onLoaded=null) {
  if(!file||!['image/png','image/jpeg'].includes(file.type)) return toast('Selecciona una imagen PNG o JPEG.');
  if(file.size>12*1024*1024) return toast('La imagen debe pesar como máximo 12 MB.');
  cancelJob(); closeProcessing(); const request=++state.sequence, revision=state.revision, url=URL.createObjectURL(file), probe=new Image();
  probe.onload=()=>{
    if(request!==state.sequence){URL.revokeObjectURL(url);return;}
    if(revision!==state.revision){URL.revokeObjectURL(url);$('#generate').disabled=!state.file;$('#generate span').textContent='Generar capas';toast('La sesión cambió mientras se abría la imagen.');return;}
    if(state.sourceUrl) URL.revokeObjectURL(state.sourceUrl); state.sourceUrl=url; state.file=file; resetProjectPersistence(); revokeResults(); $('[data-view="mask"]').disabled=false;
    $('#source-thumb').src=url; $('#view-original').src=url;
    $('#source-name').textContent=demo?'Julio César':file.name;
    $('#source-meta').textContent=demo?'Imagen de ejemplo':`${(file.size/1024/1024).toFixed(2)} MB · ${file.type==='image/png'?'PNG':'JPEG'}`;
    $('#project-name').textContent=demo?'Julio César':file.name.replace(/\.[^.]+$/,'');
    $('#canvas-dimensions').textContent=`${probe.naturalWidth} × ${probe.naturalHeight} px`;
    state.width=probe.naturalWidth; state.height=probe.naturalHeight; fitCanvas();
    $('#footer-text').textContent=`${demo?'Imagen de ejemplo':'Imagen cargada'} · lista para generar`;
    $('#status-label').textContent='Listo para crear'; $('#generate').disabled=false; $('#save-project').disabled=false; $('#generate span').textContent='Generar capas'; setView('original');
    globalThis.StudioEditor?.loaded();
    if(onLoaded)Promise.resolve(onLoaded()).catch(error=>toast(error.message||'No se pudo restaurar el proyecto.')); else if(demo) setDirty(false); else markDirty();
  };
  probe.onerror=()=>{URL.revokeObjectURL(url);if(request===state.sequence){$('#generate').disabled=!state.file;$('#generate span').textContent='Generar capas';$('#status-label').textContent=state.file?'Listo para crear':'Abre una imagen';}toast('No se ha podido abrir la imagen.');}; probe.src=url;
}
function blobUrl(data,mime) {return URL.createObjectURL(new Blob([Uint8Array.from(atob(data),c=>c.charCodeAt(0))],{type:mime}));}
function download(url,name) {const a=document.createElement('a'); a.href=url; a.download=name; document.body.append(a); a.click(); a.remove();}
function colorGroupsReady(ready) {
  ready=ready&&!globalThis.StudioEditor?.flatColorPending?.()&&Boolean(colorGroups)&&!colorGroupsBusy&&!colorGroups.unresolved&&Number($('#color-groups-inset').value)===colorGroups.inset;
  $('#download-edited-svg').disabled=!ready;
  $('#download-edited-png').disabled=!ready;
  const zip=$('#download-edited-zip');
  if(zip) zip.disabled=!ready||colorPackageBusy||$('#download-all').disabled;
  if(typeof syncRegionSelectionControl==='function') syncRegionSelectionControl();
}
function editedColorDocument() {
  const doc=new DOMParser().parseFromString(atob(colorGroups.svg),'image/svg+xml');
  const paths=[...doc.documentElement.children];
  for(const path of paths) {
    const original=path.getAttribute('fill').toLowerCase();
    path._originalColor=original;
    if(colorGroups.colors[original]) path.setAttribute('fill',colorGroups.colors[original]);
  }
  let unresolved=0;
  for(const [index,region] of (colorGroups.regions||[]).entries()) {
    const path=paths.find(item=>item._originalColor===region.original);
    const split=path&&ColorRegions.splitPath(path.getAttribute('d'),region.x,region.y);
    if(!split) {unresolved++;continue;}
    const part=path.cloneNode(false);
    part.setAttribute('id',`region-edit-${index+1}`);part.setAttribute('d',split.selected);part.setAttribute('fill',region.color);
    part._originalColor=region.original;part._regionIndex=index;
    path.setAttribute('d',split.remaining);path.parentNode.insertBefore(part,path.nextSibling);
  }
  for(const path of paths) if(!path.getAttribute('d')) path.remove();
  colorGroups.unresolved=unresolved;
  return doc;
}
function colorRegionAt(doc,x,y) {
  for(const path of [...doc.documentElement.children].reverse()) {
    const split=ColorRegions.splitPath(path.getAttribute('d'),x,y);
    if(split) return {path,split,original:path._originalColor,index:path._regionIndex,color:path.getAttribute('fill').toLowerCase()};
  }
  return null;
}
function editedColorSvg() {return new XMLSerializer().serializeToString(editedColorDocument());}
// Animation and GIF use an unhighlighted, independent snapshot of the visible color.
function animationColorIsReady() {
  if(globalThis.StudioEditor?.flatColorPending?.())return false;
  return !colorGroupsBusy&&(!colorGroups||(!colorGroups.unresolved&&Number($('#color-groups-inset').value)===colorGroups.inset));
}
function animationColorUnavailableMessage() {
  if(globalThis.StudioEditor?.flatColorPending?.())return 'Actualiza las capas para previsualizar el color aplicado.';
  if(colorGroups?.unresolved) return 'Recupera el margen anterior o restaura las zonas editadas antes de continuar.';
  return colorGroupsBusy?'Espera a que termine la actualización del margen de protección.':'Vuelve a analizar los colores para aplicar el margen de protección.';
}
function snapshotAnimationColor() {
  if(!animationColorIsReady()) throw new Error(animationColorUnavailableMessage());
  if(!colorGroups) return {url:state.urls.color||null,release(){}};
  const url=URL.createObjectURL(new Blob([editedColorSvg()],{type:'image/svg+xml'}));
  return {url,release(){URL.revokeObjectURL(url);}};
}
function syncAnimationColor() {
  const next=snapshotAnimationColor();
  if(next.url) $('#animation-color').src=next.url;
  else $('#animation-color').removeAttribute('src');
  if(animationColorSnapshot) animationColorSnapshot.release();
  animationColorSnapshot=next;
}
function updateColorGroupsPreview() {
  if(!colorGroups) return;
  const doc=editedColorDocument();
  const warning=$('#color-region-warning'),resetRegions=$('#reset-color-regions');
  if(warning) {warning.hidden=!colorGroups.unresolved;warning.textContent=colorGroups.unresolved?'Hay zonas editadas que no existen con este margen. Recupera el margen anterior o restaura las zonas editadas.':'';}
  if(resetRegions) resetRegions.hidden=!(colorGroups.regions||[]).length;
  if(selectedColorGroup) {
    for(const path of doc.documentElement.children) {
      if(path._originalColor===selectedColorGroup) {
        path.setAttribute('stroke','#b149ed'); path.setAttribute('stroke-width','3');
        path.setAttribute('stroke-linejoin','round');
      } else path.setAttribute('opacity','0.2');
    }
  }
  if(typeof selectedColorRegions!=='undefined'&&selectedColorRegions.length) {
    const hits=selectedColorRegions.map(region=>colorRegionAt(doc,region.x,region.y)).filter(Boolean);
    for(const hit of hits) {
      const outline=hit.path.cloneNode(false);outline.setAttribute('d',hit.split.selected);
      outline.setAttribute('fill','none');outline.setAttribute('stroke','#b149ed');outline.setAttribute('stroke-width','3');
      outline.setAttribute('stroke-linejoin','round');doc.documentElement.appendChild(outline);
    }
  }
  const svg=new XMLSerializer().serializeToString(doc);
  if(colorGroupsPreview) URL.revokeObjectURL(colorGroupsPreview);
  colorGroupsPreview=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'}));
  $('#view-color-groups').src=colorGroupsPreview;
  syncColorPreview();
}
function renderColorGroups() {
  if(!colorGroups) return;
  const doc=new DOMParser().parseFromString(atob(colorGroups.svg),'image/svg+xml');
  const list=$('#color-groups-list'), focused=document.activeElement;
  const focusedRow=focused&&list.contains?.(focused)?focused.closest('.color-groups-row'):null;
  const focusedColor=focusedRow?.getAttribute('data-original-color'), focusedIndex=focusedRow?[...focusedRow.children].indexOf(focused):-1;
  list.replaceChildren();
  const paths=[...doc.documentElement.children]; let contours=0;
  if(selectedColorGroup&&!paths.some(path=>path.getAttribute('fill').toLowerCase()===selectedColorGroup)) selectedColorGroup=null;
  for(const path of paths) {
    const original=path.getAttribute('fill').toLowerCase(), count=(path.getAttribute('d').match(/M\s/g)||[]).length;
    contours+=count;
    const row=document.createElement('div'), picker=document.createElement('input'), text=document.createElement('button'), reset=document.createElement('button');
    row.className='color-groups-row'; row.setAttribute('data-original-color',original); picker.type='color'; picker.value=colorGroups.colors[original]||original;
    picker.setAttribute('aria-label',`Cambiar color ${original}`); text.className='color-groups-info';
    text.type='button'; text.setAttribute('aria-label',`Resaltar zonas del color ${original}`);
    text.setAttribute('aria-pressed',String(selectedColorGroup===original));
    row.classList.toggle('selected',selectedColorGroup===original);
    text.textContent=`${original} · ${count.toLocaleString('es-ES')} contornos`;
    reset.type='button'; reset.textContent='Restaurar'; reset.setAttribute('aria-label',`Restaurar color ${original}`);
    const setColor=value=>{if(value===original) delete colorGroups.colors[original]; else colorGroups.colors[original]=value; picker.value=value; updateColorGroupsPreview();markDirty();};
    picker.addEventListener('input',()=>setColor(picker.value.toLowerCase()));
    reset.addEventListener('click',()=>setColor(original));
    row.addEventListener('click',event=>{
      if(typeof selectedColorRegions!=='undefined') selectedColorRegions=[];
      const selected=$('#selected-color-region');if(selected) selected.hidden=true;
      selectedColorGroup=event.target===picker||event.target===reset?original:(selectedColorGroup===original?null:original);
      for(const item of list.children) {
        const active=item===row&&selectedColorGroup===original;
        item.classList.toggle('selected',active); item.children[1].setAttribute('aria-pressed',String(active));
      }
      updateColorGroupsPreview();
    });
    row.append(picker,text,reset);list.append(row);
  }
  $('#color-groups-stats').textContent=`${paths.length} grupos · ${contours.toLocaleString('es-ES')} contornos (incluyen huecos)`;
  $('#color-groups-results').hidden=false; updateColorGroupsPreview(); colorGroupsReady(!colorGroupsBusy);
  if(focusedRow) {
    const row=[...list.children].find(item=>item.getAttribute('data-original-color')===focusedColor);
    (row?.children[focusedIndex]||$('#color-groups-status')).focus();
  }
}
async function requestColorGroups(form,signal) {
  let response;
  try {
    response=await fetch('/api/color-groups',{method:'POST',body:form,signal});
  } catch(error) {
    if(error.name==='AbortError') throw error;
    throw new Error('No se pudo conectar con el servidor de Studio. Comprueba que siga abierto y pulsa «Reintentar análisis».');
  }
  const data=await response.json();
  if(!response.ok) throw new Error(typeof data.detail==='string'?data.detail:'No se pudieron analizar los colores.');
  return data;
}
async function analyzeColorGroups() {
  if(!state.file||!state.result) return;
  if(globalThis.StudioEditor?.flatColorPending?.())return toast('Actualiza las capas antes de analizar.');
  clearTimeout(colorGroupsTimer); if(colorGroupsAbort) colorGroupsAbort.abort();
  const request=++colorGroupsRequest, sequence=state.sequence, file=state.file, form=new FormData(), inset=Number($('#color-groups-inset').value);
  const options=state.result.color_group_options||{smooth:$('#color-smooth').checked};
  const processingFile=globalThis.StudioEditor?.processingSourceFile?.()||file;
  form.append('file',processingFile);if(processingFile!==file)form.append('ink_source',file); form.append('smooth',options.smooth); form.append('fill_under_ink',options.fill_under_ink??$('#color-fill-under-ink').checked); form.append('inset',inset); form.append('simplified_only','true');
  form.append('ink_mode',options.ink_mode||'all'); form.append('magenta_sensitivity',options.magenta_sensitivity??50); form.append('neutral_sensitivity',options.neutral_sensitivity??50);
  for(const key of ['magenta_detector','magenta_amplitude','magenta_minimum','magenta_luminance']) if(options[key]!=null) form.append(key,options[key]);
  form.append('mask_edits',JSON.stringify(options.mask_edits||[]));
  const controller=new AbortController(); colorGroupsAbort=controller; colorGroupsBusy=true; colorGroupsReady(false);
  $('#color-analysis-overlay').hidden=false;
  if(document.activeElement===$('#analyze-color-groups')) $('#color-groups-status').focus();
  $('#analyze-color-groups').hidden=true; $('#color-groups-status').textContent='Actualizando colores…'; $('#color-download-status').textContent='Preparando color simplificado…';
  try {
    const data=await requestColorGroups(form,controller.signal);
    if(request!==colorGroupsRequest||sequence!==state.sequence||file!==state.file) return;
    if(data.width!==state.width||data.height!==state.height) throw new Error('Las dimensiones del análisis no coinciden.');
    validateSvg(data.simplified,state.width,state.height,true);
    const colors=colorGroups?.colors||{},regions=colorGroups?.regions||[]; colorGroups={svg:data.simplified,inset,colors,regions}; colorGroupsBusy=false;
    $('#color-groups-status').textContent='Colores listos. Selecciona una fila para resaltar sus zonas.'; $('#color-download-status').textContent='Color simplificado listo para descargar o exportar con las capas.';
    renderColorGroups(); markDirty();
  } catch(error) {
    if(request===colorGroupsRequest&&sequence===state.sequence&&error.name!=='AbortError') {
      $('#color-groups-status').textContent=error.message||'No se pudieron analizar los colores.';
      $('#color-download-status').textContent='No se pudo preparar el color. Abre Grupos de color para reintentar.';
      $('#analyze-color-groups').textContent='Reintentar análisis'; $('#analyze-color-groups').hidden=false;
    }
  } finally {if(request===colorGroupsRequest) {colorGroupsBusy=false;colorGroupsAbort=null;$('#color-analysis-overlay').hidden=true;if(typeof syncRegionSelectionControl==='function') syncRegionSelectionControl();}}
}
$('#analyze-color-groups').addEventListener('click',analyzeColorGroups);
$('#color-groups-inset').addEventListener('change',()=>{
  if(!state.file||!state.result) return;
  if(globalThis.StudioEditor?.flatColorPending?.())return toast('Actualiza las capas antes de analizar.');
  if(!colorGroups&&!colorGroupsBusy) {markDirty();return;}
  colorGroupsRequest++; if(colorGroupsAbort) colorGroupsAbort.abort(); colorGroupsAbort=null;
  $('#color-analysis-overlay').hidden=false;
  markDirty(); colorGroupsBusy=true; colorGroupsReady(false); $('#color-groups-status').textContent='Actualizando margen…'; $('#color-download-status').textContent='Actualizando margen…';
  clearTimeout(colorGroupsTimer);colorGroupsTimer=setTimeout(analyzeColorGroups,300);
});
function syncRegionSelectionControl() {
  const button=$('#region-selection-toggle'); if(!button) return;
  const result=$('.tab.active').dataset.view==='result';
  button.hidden=!result;
  button.disabled=!colorGroups||colorGroupsBusy||!state.enabled.color;
  button.title=button.disabled?'Analiza los colores y muestra la capa de color para seleccionar zonas':'Seleccionar zonas de color';
  $('#drop-zone').classList.toggle('selecting-color-regions',result&&regionSelectionMode&&!button.disabled);
}
function setRegionSelectionMode(enabled) {
  regionSelectionMode=enabled;
  $('#region-selection-toggle').setAttribute('aria-pressed',String(enabled));
  if(!enabled) {selectedColorRegions=[];$('#selected-color-region').hidden=true;if(colorGroups) updateColorGroupsPreview();}
  syncRegionSelectionControl();
}
function updateRegionSelectionControls() {
  const section=$('#selected-color-region');
  if(!colorGroups||!selectedColorRegions.length) {section.hidden=true;return;}
  const doc=editedColorDocument(),hits=selectedColorRegions.map(region=>colorRegionAt(doc,region.x,region.y)).filter(Boolean);
  section.hidden=!hits.length;if(!hits.length) return;
  $('#region-selection-count').textContent=`${hits.length} ${hits.length===1?'zona seleccionada':'zonas seleccionadas'}`;
  $('#region-color').value=hits[0].color;
  $('#reset-color-region').textContent=hits.length===1?'Restaurar esta zona':'Restaurar zonas seleccionadas';
}
$('#region-selection-toggle').addEventListener('click',()=>{
  if(!regionSelectionMode&&!colorEditorOpen) setColorEditorOpen(true);
  setRegionSelectionMode(!regionSelectionMode);
});
$('#reset-color-groups').addEventListener('click',()=>{if(colorGroups){colorGroups.colors={};colorGroups.regions=[];selectedColorRegions=[];$('#selected-color-region').hidden=true;renderColorGroups();markDirty();}});
$('#artboard').addEventListener('click',event=>{
  if(!regionSelectionMode||!colorEditorOpen||!colorGroups||colorGroupsBusy||!state.enabled.color||$('.tab.active').dataset.view!=='result') return;
  const rect=$('#artboard').getBoundingClientRect();
  const x=(event.clientX-rect.left)*state.width/rect.width,y=(event.clientY-rect.top)*state.height/rect.height;
  const hit=colorRegionAt(editedColorDocument(),x,y);
  if(!hit) {if(!event.shiftKey) selectedColorRegions=[];updateRegionSelectionControls();updateColorGroupsPreview();return;}
  const region={x,y,original:hit.original};
  if(event.shiftKey) {
    const index=selectedColorRegions.findIndex(item=>item.original===hit.original&&ColorRegions.splitPath(hit.split.selected,item.x,item.y));
    if(index>=0) selectedColorRegions.splice(index,1);else selectedColorRegions.push(region);
  } else selectedColorRegions=[region];
  selectedColorGroup=null;updateRegionSelectionControls();renderColorGroups();
});
$('#region-color').addEventListener('input',event=>{
  if(!colorGroups||!selectedColorRegions.length||colorGroupsBusy) return;
  const value=event.target.value.toLowerCase(),regions=colorGroups.regions||(colorGroups.regions=[]),doc=editedColorDocument();
  const hits=selectedColorRegions.map(item=>colorRegionAt(doc,item.x,item.y)).filter(Boolean);
  const net=hits.reduce((n,hit)=>n+(Number.isInteger(hit.index)?(value===(colorGroups.colors[hit.original]||hit.original)?-1:0):(value===(colorGroups.colors[hit.original]||hit.original)?0:1)),0);
  if(regions.length+net>4096) {event.target.value=hits[0]?.color||value;toast('Se ha alcanzado el l\u00edmite de zonas editadas.');return;}
  for(const selected of selectedColorRegions) {
    const hit=colorRegionAt(editedColorDocument(),selected.x,selected.y);if(!hit) continue;
    const base=colorGroups.colors[hit.original]||hit.original;
    if(value===base) {if(Number.isInteger(hit.index)) regions.splice(hit.index,1);}
    else if(Number.isInteger(hit.index)) regions[hit.index].color=value;
    else regions.push({original:hit.original,x:selected.x,y:selected.y,color:value});
  }
  updateColorGroupsPreview();colorGroupsReady(true);markDirty();
});
$('#reset-color-region').addEventListener('click',()=>{
  if(!colorGroups||!selectedColorRegions.length||colorGroupsBusy) return;
  let changed=false;
  for(const selected of selectedColorRegions) {
    const hit=colorRegionAt(editedColorDocument(),selected.x,selected.y);
    if(hit&&Number.isInteger(hit.index)) {colorGroups.regions.splice(hit.index,1);changed=true;}
  }
  updateRegionSelectionControls();updateColorGroupsPreview();colorGroupsReady(true);if(changed) markDirty();
});
$('#deselect-color-region').addEventListener('click',()=>{selectedColorRegions=[];updateRegionSelectionControls();updateColorGroupsPreview();});
$('#reset-color-regions').addEventListener('click',()=>{if(colorGroups){colorGroups.regions=[];selectedColorRegions=[];$('#selected-color-region').hidden=true;updateColorGroupsPreview();colorGroupsReady(true);markDirty();}});
function setColorEditorOpen(open) {
  colorEditorOpen=open;
  const active=$('.tab.active').dataset.view==='result';
  $('#color-groups-panel').hidden=!active||!open;
  $('#toggle-color-editor').setAttribute('aria-expanded',String(active&&open));
  if(!open&&typeof regionSelectionMode!=='undefined'&&regionSelectionMode) setRegionSelectionMode(false);
  if(!open&&(selectedColorGroup||(typeof selectedColorRegions!=='undefined'&&selectedColorRegions.length))) {
    selectedColorGroup=null;if(typeof selectedColorRegions!=='undefined') selectedColorRegions=[];
    const selected=$('#selected-color-region');if(selected) selected.hidden=true;renderColorGroups();
  }
  fitCanvas();
}
$('#toggle-color-editor').addEventListener('click',()=>setColorEditorOpen(!colorEditorOpen));
$('#close-color-editor').addEventListener('click',()=>{setColorEditorOpen(false);$('#toggle-color-editor').focus();});
$('#color-groups-panel').addEventListener('wheel',event=>event.stopPropagation());
$('#color-groups-strokes').addEventListener('change',()=>{if($('.tab.active').dataset.view==='result'){state.enabled.strokes=$('#color-groups-strokes').checked&&Boolean(state.urls.strokes);syncLayers();}markDirty();});
$('#color-groups-above').addEventListener('change',()=>{$('#artboard').classList.toggle('group-color-above',$('.tab.active').dataset.view==='result'&&$('#color-groups-above').checked);markDirty();});
$('#download-edited-svg').addEventListener('click',()=>{
  if(!colorGroups||colorGroupsBusy||colorGroups.unresolved) return;const url=URL.createObjectURL(new Blob([editedColorSvg()],{type:'image/svg+xml'}));
  download(url,`${state.packageName}-color-simplificado.svg`);setTimeout(()=>URL.revokeObjectURL(url),1000);
});
$('#download-edited-png').addEventListener('click',async()=>{
  if(!colorGroups||colorGroupsBusy||colorGroups.unresolved) return;
  const svg=editedColorSvg(), width=state.width, height=state.height, name=state.packageName, sequence=state.sequence, revision=state.revision;
  try {
    const blob=await rasterizeEditedColor(svg,width,height);
    if(sequence!==state.sequence||revision!==state.revision||colorGroupsBusy) throw new Error('El proyecto cambió mientras se preparaba el PNG.');
    const target=URL.createObjectURL(blob);download(target,`${name}-color-simplificado.png`);setTimeout(()=>URL.revokeObjectURL(target),1000);
  } catch(error) {toast(error.message||'No se pudo generar el PNG.');}
});
$('#download-original-png').addEventListener('click',()=>{if(state.urls.colorPng) download(state.urls.colorPng,`${state.packageName}-color-original.png`);});
function editedExportSnapshot() {
  return {sequence:state.sequence,revision:state.revision,result:state.result,groups:colorGroups,
    inset:Number($('#color-groups-inset').value),outerRevision};
}
function editedExportIsCurrent(snapshot) {
  return snapshot.sequence===state.sequence&&snapshot.revision===state.revision&&snapshot.result===state.result&&
    snapshot.groups===colorGroups&&snapshot.inset===Number($('#color-groups-inset').value)&&
    snapshot.inset===colorGroups?.inset&&snapshot.outerRevision===outerRevision&&!colorGroupsBusy&&!$('#download-all').disabled;
}
async function rasterizeEditedColor(svg,width,height) {
  const url=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'})), img=new Image();
  try {
    await new Promise((resolve,reject)=>{img.onload=resolve;img.onerror=()=>reject(new Error('No se pudo preparar el PNG.'));img.src=url;});
    const canvas=document.createElement('canvas');canvas.width=width;canvas.height=height;
    const ctx=canvas.getContext('2d');if(!ctx) throw new Error('El navegador no pudo preparar el PNG.');
    ctx.drawImage(img,0,0,width,height);
    const blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/png'));
    if(!blob) throw new Error('El navegador no pudo generar el PNG.');
    return blob;
  } finally {URL.revokeObjectURL(url);}
}
async function exportEditedPackage() {
  if(!colorGroups||colorGroupsBusy||colorGroups.unresolved||colorPackageBusy||!state.result?.zip||$('#download-all').disabled||
      Number($('#color-groups-inset').value)!==colorGroups.inset) return;
  const snapshot=editedExportSnapshot(),svg=editedColorSvg(),name=state.packageName;
  colorPackageBusy=true;colorGroupsReady(true);
  $('#color-download-status').textContent='Preparando el resultado editado…';
  try {
    const png=await rasterizeEditedColor(svg,state.width,state.height);
    if(!editedExportIsCurrent(snapshot)) throw new Error('El proyecto cambió; vuelve a exportar el resultado.');
    const form=new FormData();
    form.append('file',new Blob([Uint8Array.from(atob(snapshot.result.zip),c=>c.charCodeAt(0))],{type:'application/zip'}),'capas.zip');
    form.append('color_svg',new Blob([svg],{type:'image/svg+xml'}),'color.svg');
    form.append('color_png',png,'color.png');
    if(globalThis.StudioEditor?.hasStrokes()) form.append('strokes',new Blob([StudioEditor.svg()],{type:'image/svg+xml'}),'trazos.svg');
    const response=await fetch('/api/export-edited',{method:'POST',body:form});
    if(!response.ok) {
      if(response.status===404) throw new Error('Reinicia el servidor de Studio para habilitar la exportación del resultado editado.');
      let detail;try{detail=(await response.json()).detail;}catch{} throw new Error(typeof detail==='string'?detail:'No se pudo preparar el ZIP editado.');
    }
    const archive=await response.blob();
    if(!editedExportIsCurrent(snapshot)) throw new Error('El proyecto cambió; vuelve a exportar el resultado.');
    const url=URL.createObjectURL(archive);download(url,`${name}-resultado-editado.zip`);setTimeout(()=>URL.revokeObjectURL(url),1000);
    $('#color-download-status').textContent='Resultado editado listo para descargar.';
  } catch(error) {
    if(snapshot.sequence===state.sequence) {$('#color-download-status').textContent=error.message||'No se pudo preparar el ZIP editado.';toast($('#color-download-status').textContent);}
  } finally {colorPackageBusy=false;colorGroupsReady(true);}
}
$('#download-edited-zip').addEventListener('click',exportEditedPackage);
$('#download-paint-package')?.addEventListener('click',async()=>{
  const blocker=globalThis.StudioEditor?.paintExportBlocker?.();
  if(blocker){syncPaintExport();toast(blocker);return;}
  if(paintPackageBusy||!state.file||!state.result?.mask_preview_png||!state.result.files?.['trazos.svg']||$('#download-all').disabled) return;
  if(!animationColorIsReady()) {toast(animationColorUnavailableMessage());return;}
  const file=state.file,result=state.result,sequence=state.sequence,revision=state.revision,name=state.packageName,outer=outerRevision;
  const groups=colorGroups,inset=groups?.inset,svg=groups&&(Object.keys(groups.colors).length||(groups.regions||[]).length)?editedColorSvg():null;
  const current=()=>sequence===state.sequence&&revision===state.revision&&result===state.result&&outer===outerRevision&&
    groups===colorGroups&&(!groups||inset===Number($('#color-groups-inset').value))&&animationColorIsReady()&&!$('#download-all').disabled;
  const button=$('#download-paint-package'),status=$('#paint-export-status');
  paintPackageBusy=true;button.disabled=true;status.textContent='Preparando las guías de pintado…';
  try {
    const form=new FormData(),processingFile=globalThis.StudioEditor?.processingSourceFile?.()||file;form.append('file',processingFile);if(processingFile!==file)form.append('ink_source',file);
    form.append('mask',new Blob([Uint8Array.from(atob(result.mask_preview_png),c=>c.charCodeAt(0))],{type:'image/png'}),'mascara.png');
    form.append('strokes',new Blob([Uint8Array.from(atob(result.files['trazos.svg'].data),c=>c.charCodeAt(0))],{type:'image/svg+xml'}),'trazos.svg');
    form.append('brush_width',$('#paint-brush-width').value);
    form.append('ink_mode',result.color_group_options?.ink_mode||'all');
    if(svg) {
      const edited=await rasterizeEditedColor(svg,state.width,state.height);
      if(!current()) throw new Error('El proyecto cambió; vuelve a exportar el pintado.');
      form.append('edited_color',edited,'color-editado.png');
    } else if(result.color_group_options?.mask_edits?.some(edit=>edit.mode==='remove')) {
      const png=result.color_export_png||result.files['color.png']?.data;
      const repaired=png?new Blob([Uint8Array.from(atob(png),c=>c.charCodeAt(0))],{type:'image/png'}):
        await rasterizeEditedColor(atob(result.files['color.svg'].data),state.width,state.height);
      if(!current()) throw new Error('El proyecto cambió; vuelve a exportar el pintado.');
      form.append('edited_color',repaired,'color-reparado.png');
    }
    const response=await fetch('/api/paint-reveal',{method:'POST',body:form});
    if(!response.ok) {let detail;try{detail=(await response.json()).detail;}catch{}throw new Error(typeof detail==='string'?detail:'No se pudo preparar el pintado.');}
    const archive=await response.blob();
    if(!current()) throw new Error('El proyecto cambió; vuelve a exportar el pintado.');
    const url=URL.createObjectURL(archive);download(url,`${name}-pintado-por-capas.zip`);setTimeout(()=>URL.revokeObjectURL(url),1000);
    status.textContent='Paquete preparado. Importa primero las líneas y después el color guiado.';
  } catch(error) {if(sequence===state.sequence){status.textContent=error.message||'No se pudo preparar el pintado.';toast(status.textContent);}}
  finally {paintPackageBusy=false;syncPaintExport();}
});
function syncPaintExport(){
  const blocker=globalThis.StudioEditor?.paintExportBlocker?.()||'',status=$('#paint-export-status');
  $('#download-paint-package').disabled=Boolean(blocker)||paintPackageBusy||!state.result?.mask_preview_png||$('#download-all').disabled;
  if(blocker)status.textContent=blocker;
  else if(paintExportBlocked)status.textContent=state.result?'Preparado para exportar las capas de pintado.':'Genera las capas para preparar esta exportación.';
  paintExportBlocked=Boolean(blocker);
}
function setOuterExportReady(ready) {
  ready=ready&&!globalThis.StudioEditor?.flatColorPending?.();
  $('#download-all').disabled=!ready;
  $('#save-project').disabled=!state.file;
  const button=$('#download-strokes'); if(button) button.disabled=!ready;
  syncPaintExport();
  colorGroupsReady(true);
}
function renderOuterPreview() {
  if(!outerSource) return;
  if(globalThis.StudioEditor?.hasStrokes()) {StudioEditor.refreshStrokes();return;}
  const doc=outerSource.cloneNode(true), width=$('#live-outer-width').value;
  for(const path of doc.querySelectorAll('path[data-outline="outer"]')) {
    path.setAttribute('stroke-width',width);
    if($('#highlight-outer').checked) path.setAttribute('stroke','#ed3e61');
  }
  const svg=new XMLSerializer().serializeToString(doc);
  if(outerPreviewUrl) URL.revokeObjectURL(outerPreviewUrl);
  outerPreviewUrl=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'}));
  $('#view-strokes').src=outerPreviewUrl;
  prepareAnimation(svg);
  if($('.tab.active').dataset.view==='animation') playAnimation();
}
function activateResultStrokes() {
  if($('.tab.active').dataset.view!=='result') setView('result');
  state.enabled.strokes=true; syncLayers();
}
$('#highlight-outer').addEventListener('change',()=>{activateResultStrokes();renderOuterPreview();});
$('#live-outer-width').addEventListener('input',()=>{
  if(!outerSource||!outerZip) return;
  if(globalThis.StudioEditor?.hasStrokes()) {
    const width=Number($('#live-outer-width').value);
    $('#live-outer-value').textContent=`${width.toFixed(1).replace('.',',')} px`;
    activateResultStrokes();
    StudioEditor.setOuterWidth(width);return;
  }
  const width=$('#live-outer-width').value, revision=++outerRevision, sequence=state.sequence;
  $('#live-outer-value').textContent=`${Number(width).toFixed(1).replace('.',',')} px`;
  activateResultStrokes(); renderOuterPreview(); setOuterExportReady(false);
  $('#outer-hint').textContent='Actualizando los archivos de descarga…';
  clearTimeout(outerTimer);
  outerTimer=setTimeout(async()=>{
    try {
      const form=new FormData();form.append('file',outerZip,'capas.zip');form.append('width',width);
      const response=await fetch('/api/outer-width',{method:'POST',body:form}), data=await response.json();
      if(!response.ok) throw new Error(data.detail||'No se pudo actualizar la descarga.');
      if(revision!==outerRevision||sequence!==state.sequence) return;
      URL.revokeObjectURL(state.urls.strokes); URL.revokeObjectURL(state.urls.zip);
      state.urls.strokes=blobUrl(data.svg,'image/svg+xml'); state.urls.zip=blobUrl(data.zip,'application/zip');
      if(state.result) {state.result.files['trazos.svg'].data=data.svg;state.result.zip=data.zip;}
      exportedOuterWidth=width; setOuterExportReady(true);
      $('#outer-hint').textContent=outerHint();
    } catch(error) {
      if(revision===outerRevision&&sequence===state.sequence) {
        $('#outer-hint').textContent='No se actualizaron las descargas; mueve el control para reintentar.'; toast(error.message);
      }
    }
  },250);
});
function outerHint() {
  const max=Number($('#live-outer-width').max);
  return max<12?`Color solo en vista · máximo ${max} px por el margen del lienzo; genera con más grosor para ampliarlo.`:'Color solo en vista · el grosor se aplica a las descargas.';
}
function cancelJob() {
  if(currentJob) {fetch(`/api/jobs/${currentJob}`,{method:'DELETE'}).catch(()=>{});currentJob=null;}
}
function closeProcessing() {
  const dialog=$('#processing-dialog'); if(dialog.open) dialog.close();
}
$('#cancel-generation').addEventListener('click',()=>{
  ++state.sequence; cancelJob(); $('#generate').disabled=!state.file; $('#save-project').disabled=!state.file; $('#generate span').textContent='Generar capas';
  closeProcessing(); $('#status-label').textContent='Cancelando';
  $('#footer-text').textContent='La operación se detendrá al terminar la etapa actual';
});
$('#processing-dialog').addEventListener('cancel',event=>{event.preventDefault();$('#cancel-generation').click();});
async function generate() {
  if(!state.file) return toast('Abre una imagen para comenzar.');
  if(colorGroups&&(Object.keys(colorGroups.colors).length||(colorGroups.regions||[]).length||colorGroups.inset!==0||Number($('#color-groups-inset').value)!==colorGroups.inset)&&
     !window.confirm('Al generar las capas de nuevo se reemplazarán los colores editados y el margen de protección. ¿Quieres continuar?')) return;
  const sequence=++state.sequence,form=new FormData(),processingFile=globalThis.StudioEditor?.processingSourceFile?.()||state.file;form.append('file',processingFile);if(processingFile!==state.file)form.append('ink_source',state.file);
  if(globalThis.StudioEditor) form.append('mask_edits',JSON.stringify(StudioEditor.maskEdits()));
  clearTimeout(outerTimer); outerRevision++;
  if(outerSource && exportedOuterWidth!==null) {$('#live-outer-width').value=exportedOuterWidth;$('#live-outer-value').textContent=`${Number(exportedOuterWidth).toFixed(1).replace('.',',')} px`;renderOuterPreview();setOuterExportReady(true);}
  for(const [key,value] of Object.entries(StrokePresets.strokeRequestValues(strokeControlValues()))) form.append(key,value);
  form.append('shadows',$('#shadows').checked);
  form.append('color_format',$('#color-format').value);
  form.append('color_fill_under_ink',$('#color-fill-under-ink').checked);
  form.append('color_smooth',$('#color-smooth').checked);
  form.append('strength',Number($('#strength').value)/100); form.append('spacing',$('#spacing').value);
  $('#generate').disabled=true; $('#save-project').disabled=true; $('#generate span').textContent='Generando capas…'; $('#status-label').textContent='Procesando imagen'; $('#footer-text').textContent='Esto puede tardar unos segundos';
  $('#processing-stage').textContent='Preparando imagen'; $('#processing-dialog').showModal();
  try {
    const response=await fetch('/api/jobs',{method:'POST',body:form}), created=await response.json();
    if(!response.ok) throw new Error(typeof created.detail==='string'?created.detail:'Revisa los parámetros de conversión.');
    if(sequence!==state.sequence) {fetch(`/api/jobs/${created.id}`,{method:'DELETE'}).catch(()=>{});return;}
    currentJob=created.id;
    const labels={preparing:'Preparando imagen',tracing:'Detectando trazos',outlining:'Identificando bordes exteriores',ordering:'Ordenando trazos',exporting:'Creando SVG',color:'Generando color',shadows:'Generando sombras',packaging:'Preparando descarga',completed:'Finalizando'};
    let data;
    while(sequence===state.sequence) {
      const statusResponse=await fetch(`/api/jobs/${created.id}`), job=await statusResponse.json();
      if(!statusResponse.ok) throw new Error(job.detail||'No se pudo consultar la conversión.');
      if(sequence!==state.sequence) return;
      if(job.status==='completed') {data=job.result;break;}
      if(job.status==='failed') throw new Error(job.error||'No se pudo generar.');
      if(job.status==='cancelled') throw new Error('Conversión cancelada.');
      $('#status-label').textContent=labels[job.stage]||'Procesando imagen';
      $('#processing-stage').textContent=labels[job.stage]||'Procesando imagen';
      $('#footer-text').textContent=job.stage==='ordering'&&job.count>=1000?`${job.count} trazos detectados · muchos fragmentos pueden ralentizar el proceso`:(labels[job.stage]||'Procesando imagen');
      await new Promise(resolve=>setTimeout(resolve,500));
    }
    if(sequence!==state.sequence) return;
    cancelJob();
    globalThis.StudioEditor?.beginGeneration();
    showResults(data); markDirty();
  } catch(error) {if(sequence===state.sequence) {$('#status-label').textContent='No se pudo generar'; $('#footer-text').textContent='Revisa la imagen y vuelve a intentarlo'; toast(error.message||'No se ha podido conectar con el motor.');}}
  finally {if(sequence===state.sequence) {cancelJob(); $('#generate').disabled=false; $('#save-project').disabled=!state.file; $('#generate span').textContent='Generar capas'; closeProcessing();}}
}
function showResults(data) {
    globalThis.StudioEditor?.validateResult(data);
    revokeResults(); state.result=data; updateThresholdLabel();
    updateTextureSuggestion();
    const mapping={'trazos.svg':'strokes','color.png':'colorPng','color.svg':'colorSvg','sombras.png':'shadows'};
    for(const [name,file] of Object.entries(data.files)) state.urls[mapping[name]]=blobUrl(name==='color.png'&&data.color_export_png?data.color_export_png:file.data,file.mime);
    state.urls.color=data.color_preview_png?blobUrl(data.color_preview_png,'image/png'):(data.files['color.png']?blobUrl(data.files['color.png'].data,'image/png'):state.urls.colorSvg);
    if(state.urls.color) $('#animation-color').src=state.urls.color;
    for(const key of ['strokes','color','shadows']) if(state.urls[key]) {$(`#view-${key}`).src=state.urls[key]; $(`[data-toggle="${key}"]`).disabled=false; $(`[data-layer="${key}"]`).classList.remove('unavailable');}
    $('#color-layer-format').textContent=state.urls.colorPng?'PNG transparente':'SVG vectorial';
    state.packageName=data.package_name; state.urls.zip=blobUrl(data.zip,'application/zip'); $('#download-all').disabled=false; $('[data-view="result"]').disabled=false;
    $('#download-original-png').disabled=!state.urls.colorPng;
    $('#color-download-status').textContent='Abre Grupos de color y pulsa Analizar colores para preparar las descargas.';
    if(data.mask_preview_png) {state.urls.mask=blobUrl(data.mask_preview_png,'image/png');$('#view-mask').src=state.urls.mask;}
    $('[data-view="mask"]').disabled=!state.file;
    $('#download-paint-package').disabled=!data.mask_preview_png; $('#paint-export-status').textContent='Preparado para exportar las capas de pintado.';
    prepareAnimation(atob(data.files['trazos.svg'].data)); $('[data-view="animation"]').disabled=false;
    const parsed=new DOMParser().parseFromString(atob(data.files['trazos.svg'].data),'image/svg+xml');
    const outerPaths=parsed.querySelectorAll('path[data-outline="outer"]');
    if(outerPaths.length) {
      outerSource=parsed; outerZip=new Blob([Uint8Array.from(atob(data.zip),c=>c.charCodeAt(0))],{type:'application/zip'});
      exportedOuterWidth=outerPaths[0].getAttribute('stroke-width');
      $('#live-outer-width').max=Math.max(1,data.outer_width_max||1);
      $('#live-outer-width').value=exportedOuterWidth; $('#live-outer-value').textContent=`${Number(exportedOuterWidth).toFixed(1).replace('.',',')} px`;
      $('#live-outer-width').disabled=data.outer_width_max<1; $('#highlight-outer').disabled=false;
      $('#outer-hint').textContent=data.outer_width_max<1?'No hay margen para ajustar el grosor sin recortar el dibujo.':outerHint();
    } else if($('#outer-width').value) $('#outer-hint').textContent='No se han detectado bordes exteriores para ajustar.';
    const downloads=document.createElement('div'); downloads.id='individual-downloads'; downloads.className='individual-downloads';
    for(const [key,label,name] of [['strokes','Trazos SVG','trazos.svg'],['shadows','Sombras','sombras.png']]) {
      if(!state.urls[key]) continue; const button=document.createElement('button'); button.id=`download-${key}`; button.textContent=`↓ ${label}`; button.addEventListener('click',()=>!globalThis.StudioEditor?.flatColorPending?.()&&download(state.urls[key],`${state.packageName}-${name}`)); downloads.append(button);
    }
    $('.settings-bottom').prepend(downloads); $('#status-label').textContent='Capas generadas'; $('#footer-text').textContent=`${data.paths} trazos · ${data.width} × ${data.height} px`; setView('result');
    globalThis.StudioEditor?.generated(data);
    setOuterExportReady(true);
    $('#download-original-png').disabled=!state.urls.colorPng;
}
['#open-top','#open-rail','#open-side','#source-card'].forEach(s=>$(s).addEventListener('click',()=>input.click()));
input.addEventListener('change',()=>{const file=input.files[0];input.value='';if(file&&confirmReplace()) loadFile(file);}); $('#generate').addEventListener('click',generate);
$('#download-all').addEventListener('click',()=>!globalThis.StudioEditor?.flatColorPending?.()&&state.urls.zip&&download(state.urls.zip,`${state.packageName}-capas.zip`));
$$('[data-toggle]').forEach(b=>b.addEventListener('click',()=>{if($('.tab.active').dataset.view==='animation') setView('result'); const k=b.dataset.toggle;state.enabled[k]=!state.enabled[k];if(k==='strokes') $('#color-groups-strokes').checked=state.enabled.strokes;syncLayers();}));
$$('.tab').forEach(b=>b.addEventListener('click',()=>setView(b.dataset.view)));
$('.tabs').addEventListener('keydown',event=>{
  if(!['ArrowLeft','ArrowRight','Home','End'].includes(event.key)) return;
  const tabs=$$('.tab').filter(tab=>!tab.disabled), current=tabs.indexOf(document.activeElement);
  if(current<0) return;
  event.preventDefault();
  const next=event.key==='Home'?0:event.key==='End'?tabs.length-1:(current+(event.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length;
  setView(tabs[next].dataset.view);tabs[next].focus();
});
const settingsTabs=$$('.settings-tab');
function selectSettingsTab(tab, focus=false) {
  for(const item of settingsTabs) {
    const selected=item===tab;
    item.setAttribute('aria-selected',String(selected)); item.tabIndex=selected?0:-1;
    document.getElementById(item.getAttribute('aria-controls')).hidden=!selected;
  }
  $('.settings-content').scrollTop=0;
  if(focus) tab.focus();
}
settingsTabs.forEach((tab,index)=>{
  tab.addEventListener('click',()=>selectSettingsTab(tab));
  tab.addEventListener('keydown',event=>{
    let next;
    if(event.key==='ArrowRight') next=(index+1)%settingsTabs.length;
    else if(event.key==='ArrowLeft') next=(index-1+settingsTabs.length)%settingsTabs.length;
    else if(event.key==='Home') next=0;
    else if(event.key==='End') next=settingsTabs.length-1;
    else return;
    event.preventDefault(); selectSettingsTab(settingsTabs[next],true);
  });
});
function updateThresholdLabel() {
  const automatic=$('#auto-threshold').checked, magenta=$('#ink-mode').value==='magenta', last=state.result;
  $('#threshold').disabled=automatic||magenta; $('#auto-threshold').disabled=magenta;
  $('#threshold-magenta-help').hidden=!magenta;
  $('#neutral-sensitivity-control').hidden=$('#ink-mode').value!=='neutral';
  $('#neutral-sensitivity-value').textContent=$('#neutral-sensitivity').value;
  const detector=$('#magenta-detector');
  const v2=magenta && detector?.value==='v2';
  if(detector) {
    $('#magenta-detector-control').hidden=!magenta; $('#magenta-v2-controls').hidden=!v2;
    $('#magenta-luminance').disabled=!$('#magenta-luminance-enabled').checked;
    for(const id of ['magenta-amplitude','magenta-minimum','magenta-luminance']) document.getElementById(id+'-value').textContent=document.getElementById(id).value;
  }
  $('#magenta-sensitivity-control').hidden=!magenta||v2;
  $('#magenta-sensitivity-value').textContent=$('#magenta-sensitivity').value;
  $('#suppress-dark-texture').disabled=magenta; $('#texture-magenta-help').hidden=!magenta;
  updateTextureSuggestion();
  $('#threshold-value').textContent=magenta?'No se utiliza':automatic?(last?.threshold_automatic&&Number.isInteger(last.threshold_used)?`Auto · último: ${last.threshold_used}`:'Automático'):$('#threshold').value;
}
$('#auto-threshold').addEventListener('change',updateThresholdLabel);
$('#ink-mode').addEventListener('change',updateThresholdLabel);
$('#magenta-detector').addEventListener('change',updateThresholdLabel);
$('#magenta-luminance-enabled').addEventListener('change',updateThresholdLabel);
for(const id of ['magenta-amplitude','magenta-minimum','magenta-luminance']) document.getElementById(id).addEventListener('input',updateThresholdLabel);
$('#magenta-v2-reset').addEventListener('click',()=>{ for(const [id,value] of Object.entries({'magenta-amplitude':'15','magenta-minimum':'20','magenta-luminance':'128'})) document.getElementById(id).value=value; $('#magenta-luminance-enabled').checked=false; updateThresholdLabel(); selectStrokePreset('custom'); markDirty(); scheduleLiveMask(); });
$('#neutral-sensitivity').addEventListener('input',()=>{$('#neutral-sensitivity-value').textContent=$('#neutral-sensitivity').value;});
$('#magenta-sensitivity').addEventListener('input',()=>{$('#magenta-sensitivity-value').textContent=$('#magenta-sensitivity').value;});
$('#threshold').addEventListener('input',()=>{$('#threshold-value').textContent=$('#threshold').value;});
$('#strength').addEventListener('input',()=>{$('#strength-value').textContent=`${$('#strength').value}%`;});
$('#spacing').addEventListener('input',()=>{$('#spacing-value').textContent=`${$('#spacing').value} px`;});
$('#shadows').addEventListener('change',()=>{$('#shadow-options').classList.toggle('hidden',!$('#shadows').checked);});
$('#simplify').addEventListener('input',()=>{$('#simplify-value').textContent=`${Number($('#simplify').value).toFixed(2).replace('.',',')} px`;});
$('#min-path-length').addEventListener('input',()=>{$('#min-path-value').textContent=Number($('#min-path-length').value)?`${$('#min-path-length').value} px`:'Desactivado';});
function strokeControlValues() {
  return Object.fromEntries(Object.keys(StrokePresets.presetValues('cartoon')).map(id=>{
    const element=document.getElementById(id); return [id,element.type==='checkbox'?element.checked:element.value];
  }));
}
function selectStrokePreset(name) {
  $('#stroke-preset').value=name;
  $('#stroke-preset-help').textContent=name==='custom'?'Los valores reflejan tus ajustes manuales.':StrokePresets.presets[name].help;
}
function applyStrokePreset(name) {
  const values=StrokePresets.presetValues(name);
  for(const [id,value] of Object.entries(values)) {
    const element=document.getElementById(id); if(element.type==='checkbox') element.checked=value; else element.value=value;
  }
  updateThresholdLabel();
  for(const id of ['simplify','min-path-length']) document.getElementById(id).dispatchEvent(new Event('input'));
  updateTextureSuggestion(); selectStrokePreset(name); syncLiveMaskControls(); scheduleLiveMask();
}
const liveMaskFields=['threshold','auto-threshold','ink-mode','magenta-sensitivity','neutral-sensitivity','magenta-detector','magenta-amplitude','magenta-minimum','magenta-luminance-enabled','magenta-luminance','preprocessing','suppress-dark-texture','pupils'];
function syncLiveMaskControls() {
  const magenta=$('#ink-mode').value==='magenta';
  $('#mask-threshold-help').textContent=magenta?'El umbral no se utiliza con tinta magenta.':
    'Un valor mayor detecta tonos más claros y puede incluir ruido.';
}
function cancelLiveMask() {
  maskLiveRequest++; clearTimeout(maskLiveTimer); maskLiveTimer=null;
  if(maskLiveAbort) maskLiveAbort.abort(); maskLiveAbort=null;
  $('#mask-analysis-overlay').hidden=true;
}
function scheduleLiveMask() {
  if(!state.file||$('.tab.active')?.dataset.view!=='mask') return;
  if(globalThis.StudioEditor?.refreshMaskPreview?.()) {
    cancelLiveMask();return;
  }
  cancelLiveMask(); const request=maskLiveRequest, sequence=state.sequence, file=state.file,workingFile=globalThis.StudioEditor?.processingSourceFile?.()||state.file;
  $('#mask-analysis-overlay').hidden=false;
  $('#mask-live-status').textContent='Actualizando la máscara…';
  maskLiveTimer=setTimeout(async()=>{
    const controller=new AbortController(); maskLiveAbort=controller;
    const form=new FormData(); form.append('file',workingFile); if(workingFile!==file) form.append('ink_source',file);
    const options=StrokePresets.strokeRequestValues(strokeControlValues());
    for(const key of ['threshold','ink_mode','magenta_sensitivity','neutral_sensitivity','magenta_detector','magenta_amplitude','magenta_minimum','magenta_luminance','preprocessing','suppress_dark_texture','pupils'])
      if(options[key]!==undefined) form.append(key,options[key]);
    if(globalThis.StudioEditor) {
      if(!StudioEditor.localMaskPreview)form.append('mask_edits',JSON.stringify(StudioEditor.maskEdits()));
      form.set('pupils','trace');
    }
    try {
      const response=await fetch('/api/mask-preview',{method:'POST',body:form,signal:controller.signal});
      const data=await response.json();
      if(!response.ok) throw new Error(typeof data.detail==='string'?data.detail:'No se pudo calcular la máscara.');
      if(request!==maskLiveRequest||sequence!==state.sequence||file!==state.file||workingFile!==(globalThis.StudioEditor?.processingSourceFile?.()||state.file)||$('.tab.active')?.dataset.view!=='mask') return;
      if(data.width!==state.width||data.height!==state.height||!data.mask_preview_png) throw new Error('La máscara no coincide con la imagen.');
      const url=blobUrl(data.mask_preview_png,'image/png'); $('#view-mask').src=url;
      globalThis.StudioEditor?.maskPreview(data.mask_preview_png);
      if(maskLiveUrl) URL.revokeObjectURL(maskLiveUrl); maskLiveUrl=url;
      const auto=$('#auto-threshold').checked && $('#ink-mode').value!=='magenta';
      if(auto && Number.isInteger(data.threshold_used)) $('#threshold-value').textContent=`Auto · ${data.threshold_used}`;
      $('#mask-live-status').textContent=data.ink_pixels===0?'No se ha seleccionado tinta con estos ajustes.': 'Vista actualizada. Pulsa Generar capas para aplicar los ajustes.';
    } catch(error) {
      if(error.name!=='AbortError'&&request===maskLiveRequest&&sequence===state.sequence)
        $('#mask-live-status').textContent=error.message||'No se pudo actualizar la máscara.';
    } finally {
      if(maskLiveAbort===controller) maskLiveAbort=null;
      if(request===maskLiveRequest) $('#mask-analysis-overlay').hidden=true;
    }
  },300);
}
for(const id of liveMaskFields) {
  const source=$(`#${id}`);
  source.addEventListener(['threshold','magenta-sensitivity','neutral-sensitivity','magenta-amplitude','magenta-minimum','magenta-luminance'].includes(id)?'input':'change',()=>{syncLiveMaskControls();scheduleLiveMask();});
}
$('#mask-panel').addEventListener('wheel',event=>event.stopPropagation());
function setStrokeAdvanced(open) {
  $('#stroke-advanced-toggle').setAttribute('aria-expanded',String(open));
  $('#stroke-advanced').hidden=!open;
}
$('#stroke-preset').addEventListener('change',event=>{
  if(event.target.value==='custom') return;
  applyStrokePreset(event.target.value);
  if(state.urls.zip) $('#footer-text').textContent='Ajustes modificados · vuelve a generar para aplicarlos';
});
for(const container of ['#settings-strokes','#mask-panel']) for(const type of ['input','change']) $(container).addEventListener(type,event=>{
  if(!state.restoring && event.target.matches('input, select') && event.target.id!=='stroke-preset') selectStrokePreset('custom');
});
$('#stroke-advanced-toggle').addEventListener('click',()=>{
  setStrokeAdvanced($('#stroke-advanced-toggle').getAttribute('aria-expanded')!=='true'); markDirty();
});
$('#background-toggle').addEventListener('click',()=>{$('#artboard').classList.toggle('checker');syncResultBackground();});
function stopAnimation() {
  cancelAnimationFrame(animationFrame); animationFrame=0;
  $('#artboard').classList.remove('reveal-animation-color');
  $('#drawing-hand').classList.add('hidden');
  $('#play-animation').textContent='Reproducir dibujo';
}
function prepareAnimation(source) {
  const parsed=new DOMParser().parseFromString(source,'image/svg+xml'), target=$('#view-animation');
  target.replaceChildren(); target.setAttribute('viewBox',parsed.documentElement.getAttribute('viewBox'));
  // Copy only geometry and presentation attributes, never event handlers or children.
  for(const path of parsed.querySelectorAll('path')) {
    const safe=document.createElementNS('http://www.w3.org/2000/svg','path');
    for(const name of ['id','d','fill','stroke','stroke-width','stroke-linecap','stroke-linejoin'])
      if(path.hasAttribute(name)) safe.setAttribute(name,path.getAttribute(name));
    target.append(safe);
  }
  animationPaths=[];
}
function playAnimation(onComplete) {
  stopAnimation();
  if(!animationColorIsReady()) {
    $('#animation-color').removeAttribute('src');
    if(animationColorSnapshot) animationColorSnapshot.release(); animationColorSnapshot=null;
    toast(animationColorUnavailableMessage());return;
  }
  syncAnimationColor();
  const target=$('#view-animation');
  const renderer=AnimationRenderer.create({drawing:target,color:{style:{}},hand:$('#drawing-hand'),stage:$('#artboard'),relativeHand:true});
  renderer.load(new XMLSerializer().serializeToString(target),{...getPlaybackSettings(),passesById:typeof StudioEditor!=='undefined'?StudioEditor.playbackPasses():{}});
  $('#play-animation').textContent='Reiniciar dibujo';animationStarted=performance.now();
  function frame(now) {
    const progress=Math.min(1,(now-animationStarted)/animationDuration);
    renderer.configure({...getPlaybackSettings(),passesById:typeof StudioEditor!=='undefined'?StudioEditor.playbackPasses():{}});
    renderer.render({drawingProgress:progress},{enabled:$('#show-hand').checked});
    if(progress<1)animationFrame=requestAnimationFrame(frame);
    else{animationFrame=0;$('#play-animation').textContent='Reproducir dibujo';if(animationColorSnapshot?.url)$('#artboard').classList.add('reveal-animation-color');if(typeof onComplete==='function')onComplete();}
  }
  animationFrame=requestAnimationFrame(frame);
}
$('#show-hand').addEventListener('change',()=>{if(!$('#show-hand').checked) $('#drawing-hand').classList.add('hidden');});
$('#hand-size').addEventListener('input',()=>{
  const size=Number($('#hand-size').value);
  updateAnimationHandSize();
  $('#hand-size-value').textContent=`${size}%`;
});
$('#play-animation').addEventListener('click',playAnimation);
let manualZoom=false;
function animationHandHeight(boardHeight, viewportHeight, zoom, requestedPercent) {
  // The marker tip is 4.66% down the image; the arm must cross the bottom edge
  // even when the tip is at the top of the centered drawing.
  const requested=boardHeight*1.1*requestedPercent/100;
  const reachesEdge=(viewportHeight/(2*zoom)+boardHeight/2+2/zoom)/.9534;
  return Math.max(requested,reachesEdge);
}
function updateAnimationHandSize() {
  const zone=$('#drop-zone'), board=$('#artboard'), hand=$('#drawing-hand'), size=Number($('#hand-size').value);
  const height=parseFloat(board.style.height);
  hand.style.height=zone.classList.contains('animation-stage') && height>0 && zone.clientHeight>0
    ? `${animationHandHeight(height,zone.clientHeight,state.zoom,size)}px` : `${size*1.1}%`;
}
function setZoom(v, manual=false) {manualZoom=manual;const max=$('#drop-zone').classList.contains('animation-stage')?1:2;state.zoom=Math.max(.5,Math.min(max,v));$('#artboard').style.transform=`translate(${maskZoomOffset.x}px, ${maskZoomOffset.y}px) scale(${state.zoom})`;$('#zoom-label').textContent=`${Math.round(state.zoom*100)}%`;updateAnimationHandSize();}
function zoomMaskAtPoint(clientX,clientY,nextZoom) {
  const oldZoom=state.zoom, zoom=Math.max(.5,Math.min(2,nextZoom));
  const rect=$('#artboard').getBoundingClientRect(), ratio=zoom/oldZoom;
  maskZoomOffset.x+=(clientX-(rect.left+rect.width/2))*(1-ratio);
  maskZoomOffset.y+=(clientY-(rect.top+rect.height/2))*(1-ratio);
  setZoom(zoom,true);
}
function fitCanvas() {
  const zone=$('#drop-zone'), {docked,editorHeight}=updateEditorLayout();
  const availableWidth=zone.clientWidth-(docked?284:0);
  const scale=Math.min(availableWidth*.92/state.width,(zone.clientHeight-editorHeight)*.90/state.height);
  if(scale>0){$('#artboard').style.width=`${state.width*scale}px`;$('#artboard').style.height=`${state.height*scale}px`;updateAnimationHandSize();}
}
function updateEditorLayout() {
  const zone=$('#drop-zone'), manual=Boolean(globalThis.StudioEditor?.dockedInspector);
  const color=$(manual?'#editor-color-results':'#color-groups-panel'), mask=$('#mask-panel');
  const panel=!color.hidden?color:!manual&&!mask.hidden?mask:null;
  const docked=Boolean(panel)&&zone.clientWidth>=620, bottom=Boolean(panel)&&!docked;
  zone.classList.toggle('color-editor-docked',docked);
  zone.classList.toggle('color-editor-bottom',bottom);
  const editorHeight=bottom?panel.offsetHeight:0;
  zone.style.setProperty('--editor-height',`${editorHeight}px`);
  return {docked,editorHeight};
}
window.addEventListener('resize',()=>{if(!manualZoom||$('#drop-zone').classList.contains('animation-stage')) fitCanvas();else {updateEditorLayout();updateAnimationHandSize();}});
document.addEventListener('input',event=>{if(event.target.matches('input, select') && !event.target.closest('.editor-inspection,.editor-stroke-tools-card,#animation-export-dialog,.editor-comparison,.editor-seek,.editor-brush-controls,.editor-grouping-controls,.editor-lasso-controls,.editor-zone-properties,#editor-brush-properties,.editor-dialog') && event.target.id!=='file-input' && event.target.id!=='project-input' && event.target.id!=='animation-microstrokes-default') markDirty();});
document.addEventListener('change',event=>{if(event.target.matches('input, select') && !event.target.closest('.editor-inspection,.editor-stroke-tools-card,#animation-export-dialog,.editor-comparison,.editor-seek,.editor-brush-controls,.editor-grouping-controls,.editor-lasso-controls,.editor-zone-properties,#editor-brush-properties,.editor-dialog') && event.target.id!=='file-input' && event.target.id!=='project-input' && event.target.id!=='animation-microstrokes-default') markDirty();});
document.addEventListener('click',event=>{
  if(event.target.closest('.tab, .settings-tab, [data-toggle], #background-toggle, #zoom-out, #zoom-in, #zoom-fit')) markDirty();
});
function updateTextureSuggestion() {$('#texture-suggestion').hidden=$('#ink-mode').value==='magenta'||!state.result?.suggest_texture_reduction||$('#suppress-dark-texture').checked;}
$('#suppress-dark-texture').addEventListener('change',updateTextureSuggestion);
for(const s of ['#threshold','#auto-threshold','#ink-mode','#magenta-sensitivity','#neutral-sensitivity','#preprocessing','#suppress-dark-texture','#stroke-width','#outer-width','#simplify','#min-path-length','#stroke-order','#pupils','#color-format','#color-fill-under-ink','#color-smooth','#shadows','#strength','#spacing']) $(s).addEventListener('change',()=>{if(state.urls.zip) $('#footer-text').textContent='Ajustes modificados · vuelve a generar para aplicarlos';});

// A local, versioned JSON project preserves both pending settings and the last generated result.
const projectFields=['threshold','auto-threshold','ink-mode','magenta-sensitivity','neutral-sensitivity','magenta-detector','magenta-amplitude','magenta-minimum','magenta-luminance-enabled','magenta-luminance','preprocessing','suppress-dark-texture','stroke-width','outer-width','simplify','min-path-length','stroke-order','pupils','color-format','color-fill-under-ink','color-smooth','shadows','strength','spacing','show-hand','hand-size','animation-microstrokes'];
// Compatibility defaults are execution values, not an implicit format migration.
const projectOptionDefaults={'animation-microstrokes':'draw','magenta-detector':'classic','magenta-amplitude':'15','magenta-minimum':'20','magenta-luminance-enabled':false,'magenta-luminance':'128','neutral-sensitivity':'50','magenta-sensitivity':'50','min-path-length':'0','stroke-order':'proximity','color-fill-under-ink':false,'color-smooth':false};
const projectLimit=128*1024*1024;
function resetProjectPersistence() {
  state.projectBase=null; state.projectOptionSource=null; state.projectOptionBaseline=null; state.projectOptionTouched=new Set();
  state.playbackMicrostrokes=getNewPlaybackDefaults().microstrokes;
}
function effectiveProjectOptions(options) {
  return {...projectOptionDefaults,...options};
}
function getPlaybackSettings() {return {microstrokes:state.playbackMicrostrokes||'draw'};}
function validPlaybackSettings(settings) {
  return Boolean(settings&&!Array.isArray(settings)&&Object.keys(settings).length===1&&Object.hasOwn(settings,'microstrokes')&&['draw','reveal'].includes(settings.microstrokes));
}
function getNewPlaybackDefaults() {
  if(!state.newPlaybackDefaults){
    let preference=null;
    try {preference=JSON.parse(window.localStorage?.getItem('trazostudio.playback.v1')||'null');} catch (_) { /* Browser preferences may be unavailable. */ }
    state.newPlaybackDefaults=validPlaybackSettings(preference)?{...preference}:{microstrokes:'reveal'};
  }
  return {...state.newPlaybackDefaults};
}
function setNewPlaybackDefaults(settings) {
  if(!validPlaybackSettings(settings))throw new Error('Los ajustes de reproducción no son válidos.');
  state.newPlaybackDefaults={...settings};
  try {window.localStorage?.setItem('trazostudio.playback.v1',JSON.stringify(settings));} catch (_) { /* Keep the explicit preference for this session. */ }
  const control=document.getElementById('animation-microstrokes-default');if(control)control.value=settings.microstrokes;
  return getNewPlaybackDefaults();
}
function setPlaybackSettings(settings) {
  if(!validPlaybackSettings(settings)) throw new Error('Los ajustes de reproducción no son válidos.');
  state.playbackMicrostrokes=settings.microstrokes;
  if(!state.projectOptionTouched)state.projectOptionTouched=new Set();
  state.projectOptionTouched.add('animation-microstrokes');
  markDirty();
  if(typeof StudioEditor!=='undefined')StudioEditor.refreshPlaybackSettings?.();
  return getPlaybackSettings();
}
function readProjectControls() {
  return Object.fromEntries(projectFields.map(id=>{if(id==='animation-microstrokes')return [id,getPlaybackSettings().microstrokes];const el=document.getElementById(id);return [id,el.type==='checkbox'?el.checked:el.value];}));
}
function restoreProjectOptions(options) {
  const effective=effectiveProjectOptions(options);
  for(const id of projectFields) {if(id==='animation-microstrokes'){state.playbackMicrostrokes=effective[id];continue;}const el=document.getElementById(id);if(el.type==='checkbox') el.checked=effective[id];else el.value=effective[id];}
}
function rememberProjectOptions(options) {
  state.projectOptionSource=structuredClone(options); state.projectOptionBaseline=readProjectControls(); state.projectOptionTouched=new Set();
}
function rememberProject(project) {
  state.projectBase=structuredClone(project); rememberProjectOptions(project.options);
}
function trackProjectOption(event) {
  if(!state.restoring&&state.projectOptionSource&&projectFields.includes(event.target.id)) state.projectOptionTouched.add(event.target.id);
}
document.addEventListener('input',trackProjectOption);
document.addEventListener('change',trackProjectOption);
function readBase64(file) {
  return new Promise((resolve,reject)=>{
    const reader=new FileReader(); reader.onerror=()=>reject(new Error('No se pudo leer la imagen.'));
    reader.onload=()=>resolve(String(reader.result).split(',')[1]); reader.readAsDataURL(file);
  });
}
function projectOptions() {
  const current=readProjectControls();
  if(!state.projectOptionSource)return current;
  const options=structuredClone(state.projectOptionSource);
  for(const id of projectFields) if(state.projectOptionTouched.has(id)||current[id]!==state.projectOptionBaseline[id]) options[id]=current[id];
  return options;
}
function validateSvg(encoded,width,height,color=false) {
  const text=atob(encoded), doc=new DOMParser().parseFromString(text,'image/svg+xml'), root=doc.documentElement;
  if(root.localName!=='svg'||root.namespaceURI!=='http://www.w3.org/2000/svg'||doc.querySelector('parsererror')||root.getAttribute('viewBox')!==`0 0 ${width} ${height}`) throw new Error('El SVG del proyecto no es válido.');
  const rootAttrs=new Set(['xmlns','version','width','height','viewBox']);
  const pathAttrs=new Set(['id','data-outline','d','fill','fill-rule','stroke','stroke-width','stroke-linecap','stroke-linejoin']);
  for(const attr of root.attributes) if(!rootAttrs.has(attr.name)) throw new Error('El SVG contiene atributos no admitidos.');
  for(const path of root.children) {
    if(path.localName!=='path'||path.namespaceURI!==root.namespaceURI||path.children.length) throw new Error('El SVG contiene elementos no admitidos.');
    for(const attr of path.attributes) if(!pathAttrs.has(attr.name)) throw new Error('El SVG contiene atributos no admitidos.');
    if(!/^[MLCAZmlcaz0-9.,eE+\-\s]+$/.test(path.getAttribute('d')||'') ||
       !/^(none|#[0-9a-fA-F]{6})$/.test(path.getAttribute('fill')||'') ||
       !/^(none|#[0-9a-fA-F]{6})$/.test(path.getAttribute('stroke')||'')) throw new Error('El trazado del proyecto no es válido.');
    if(!color && (path.getAttribute('fill')!=='none'||!Number.isFinite(Number(path.getAttribute('stroke-width')))||Number(path.getAttribute('stroke-width'))<=0)) throw new Error('El grosor del proyecto no es válido.');
    for(const name of ['stroke-linecap','stroke-linejoin']) if(path.hasAttribute(name)&&path.getAttribute(name)!=='round') throw new Error('El estilo del proyecto no es válido.');
    if(path.hasAttribute('fill-rule')&&path.getAttribute('fill-rule')!=='evenodd') throw new Error('El estilo del proyecto no es válido.');
  }
}
function validateProject(project) {
  if(!project||project.format!=='trazo-studio'||project.version!==1||!project.source||!project.options||!project.ui) throw new Error('El formato de proyecto no es compatible.');
  const effectiveOptions=effectiveProjectOptions(project.options);
  if(!['image/png','image/jpeg'].includes(project.source.type)||typeof project.source.name!=='string'||project.source.name.length>255||typeof project.source.data!=='string') throw new Error('La imagen del proyecto no es válida.');
  const bytes=Uint8Array.from(atob(project.source.data),c=>c.charCodeAt(0));
  if(!bytes.length||bytes.length>12*1024*1024) throw new Error('La imagen del proyecto supera el límite permitido.');
  for(const id of projectFields) {
    if(id==='animation-microstrokes'){if(!['draw','reveal'].includes(effectiveOptions[id]))throw new Error('Los ajustes del proyecto no son válidos.');continue;}
    const el=document.getElementById(id), value=effectiveOptions[id];
    if(el.type==='checkbox') {if(typeof value!=='boolean') throw new Error('Los ajustes del proyecto no son válidos.');}
    else if(typeof value!=='string'||(el.tagName==='SELECT'&&![...el.options].some(o=>o.value===value))||
            (el.type==='range'&&(!Number.isFinite(Number(value))||value.trim()===''||Number(value)<Number(el.min)||Number(value)>Number(el.max)))) throw new Error('Los ajustes del proyecto no son válidos.');
  }
  if(!['original','result','mask','animation','color-groups'].includes(project.ui.view)||!['strokes','color','shadows'].includes(project.ui.settingsTab)||
     !Number.isFinite(project.ui.zoom)||project.ui.zoom<0.5||project.ui.zoom>2||typeof project.ui.checker!=='boolean'||typeof project.ui.highlight!=='boolean'||
     !project.ui.layers||!['original','strokes','color','shadows'].every(k=>typeof project.ui.layers[k]==='boolean')) throw new Error('La vista del proyecto no es válida.');
  StrokePresets.normalizePresetUi(project.ui);
  const result=project.result;
  if(result!==null) {
    if(!result||!Number.isInteger(result.width)||!Number.isInteger(result.height)||result.width<1||result.height<1||result.width*result.height>16000000||
       !Number.isInteger(result.paths)||result.paths<0||!Number.isFinite(result.outer_width_max??0)||typeof result.package_name!=='string'||!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(result.package_name)||
       !Array.isArray(result.warnings)||!result.warnings.every(w=>typeof w==='string')||!result.files||!result.files['trazos.svg']||typeof result.zip!=='string') throw new Error('Las capas del proyecto no son válidas.');
    const allowed={'trazos.svg':'image/svg+xml','color.svg':'image/svg+xml','color.png':'image/png','sombras.png':'image/png'};
    for(const [name,file] of Object.entries(result.files)) {
      if(!allowed[name]||!file||file.mime!==allowed[name]||typeof file.data!=='string') throw new Error('Las capas del proyecto no son válidas.');
      const decoded=atob(file.data);
      if(name.endsWith('.svg')) validateSvg(file.data,result.width,result.height,name==='color.svg');
      else if(!decoded.startsWith('\x89PNG\r\n\x1a\n')) throw new Error('El PNG del proyecto no es válido.');
    }
    for(const name of ['color_preview_png','color_export_png','mask_preview_png']) if(result[name]!=null && (typeof result[name]!=='string'||!atob(result[name]).startsWith('\x89PNG\r\n\x1a\n'))) throw new Error('El PNG del proyecto no es válido.');
    if(!atob(result.zip).startsWith('PK\x03\x04')) throw new Error('El archivo de capas del proyecto no es válido.');
    globalThis.StudioEditor?.validateResult(result);
  } else if(!['original','mask'].includes(project.ui.view)) throw new Error('La vista guardada necesita capas generadas.');
  if(project.colorEditor!=null) {
    const editor=project.colorEditor;
    if(!result||typeof editor.svg!=='string'||!Number.isInteger(editor.inset)||editor.inset<0||editor.inset>3||
       !editor.colors||typeof editor.colors!=='object'||Array.isArray(editor.colors)||Object.keys(editor.colors).length>256||
       !Object.entries(editor.colors).every(([key,value])=>/^#[0-9a-f]{6}$/.test(key)&&typeof value==='string'&&/^#[0-9a-f]{6}$/.test(value))||
       (editor.regions!==undefined&&(!Array.isArray(editor.regions)||editor.regions.length>4096||!editor.regions.every(r=>r&&
         typeof r.original==='string'&&typeof r.color==='string'&&/^#[0-9a-f]{6}$/.test(r.original)&&/^#[0-9a-f]{6}$/.test(r.color)&&Number.isFinite(r.x)&&Number.isFinite(r.y)&&
         r.x>=0&&r.x<result.width&&r.y>=0&&r.y<result.height)))||
       typeof editor.showStrokes!=='boolean'||typeof editor.above!=='boolean') throw new Error('Los colores del proyecto no son válidos.');
    validateSvg(editor.svg,result.width,result.height,true);
  } else if(project.ui.view==='color-groups') throw new Error('El proyecto no contiene grupos de color.');
  if(project.editor!=null) {
    if(!globalThis.StudioEditor) throw new Error('Esta versión no admite la edición manual del proyecto.');
    StudioEditor.validateProject(project);
  }
  return new File([bytes],project.source.name,{type:project.source.type});
}
function projectDownloadName(title) {
  let name=String(title??'').trim().replace(/\.trazo$/i,'').replace(/[\\/:*?"<>|\u0000-\u001f]+/g,'-').slice(0,120).replace(/[. ]+$/g,'');
  if(!name)name='Sin título';
  if(/^(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)/i.test(name))name='_'+name;
  return `${name}.trazo`;
}
async function saveProject() {
  if(!state.file||$('#save-project').disabled) return;
  if(globalThis.StudioEditor?.flatColorBusy?.())return toast('Espera a que termine la transferencia de color.');
  if(colorGroupsBusy||(colorGroups&&Number($('#color-groups-inset').value)!==colorGroups.inset)) return toast('Espera a que termine el análisis de colores antes de guardar.');
  const file=state.file, sequence=state.sequence, revision=state.revision;
  try {
    const source=await readBase64(file);
    if(sequence!==state.sequence||revision!==state.revision||file!==state.file||$('#save-project').disabled||colorGroupsBusy) throw new Error('La sesión cambió; vuelve a guardar el proyecto.');
    const base=state.projectBase;
    const project={...base,format:'trazo-studio',version:1,source:{...base?.source,name:file.name,type:file.type,data:source},options:projectOptions(),result:state.result,
      colorEditor:colorGroups?{...base?.colorEditor,svg:colorGroups.svg,inset:colorGroups.inset,colors:{...colorGroups.colors},regions:(colorGroups.regions||[]).map(r=>({...r})),showStrokes:$('#color-groups-strokes').checked,above:$('#color-groups-above').checked}:null,
      ui:{...base?.ui,view:$('.tab.active').dataset.view,settingsTab:$('.settings-tab[aria-selected="true"]').id.replace('settings-tab-',''),
          layers:{...base?.ui?.layers,...state.enabled},zoom:state.zoom,checker:$('#artboard').classList.contains('checker'),highlight:$('#highlight-outer').checked,
          strokePreset:$('#stroke-preset').value,advancedOpen:$('#stroke-advanced-toggle').getAttribute('aria-expanded')==='true'}};
    if(globalThis.StudioEditor){project.editor={...base?.editor,...StudioEditor.serialize()};if(StudioEditor.serializeFlatColor)project.flatColor=await StudioEditor.serializeFlatColor();}
    if(sequence!==state.sequence||revision!==state.revision||file!==state.file||globalThis.StudioEditor?.flatColorBusy?.())throw new Error('La sesión cambió; vuelve a guardar el proyecto.');
    if(sequence!==state.sequence||revision!==state.revision||file!==state.file)throw new Error('La sesi\u00f3n cambi\u00f3; vuelve a guardar el proyecto.');
    if(sequence!==state.sequence||revision!==state.revision)throw new Error('La sesi\u00f3n cambi\u00f3.');
    const blob=new Blob([JSON.stringify(project)],{type:'application/json'});
    if(blob.size>projectLimit) throw new Error('El proyecto supera el límite de 128 MB.');
    const name=projectDownloadName(project.editor?.title??$('#project-name')?.textContent);
    const url=URL.createObjectURL(blob); download(url,name); setTimeout(()=>URL.revokeObjectURL(url),1000);
    setDirty(false); toast('Proyecto guardado en Descargas.');
  } catch(error) {toast(error.message||'No se pudo guardar el proyecto.');}
}
async function openProject(file) {
  if(!file) return;
  const sequence=state.sequence, revision=state.revision;
  try {
    if(file.size>projectLimit) throw new Error('El proyecto supera el límite de 128 MB.');
    const project=JSON.parse(await file.text()), image=validateProject(project);
    // Verify image decoding and dimensions before replacing the current session.
    const url=URL.createObjectURL(image), probe=new Image();
    await new Promise((resolve,reject)=>{probe.onload=resolve;probe.onerror=()=>reject(new Error('La imagen del proyecto no se puede abrir.'));probe.src=url;}).finally(()=>URL.revokeObjectURL(url));
    if(sequence!==state.sequence||revision!==state.revision) throw new Error('La sesión cambió mientras se abría el proyecto.');
    if(project.result&&(project.result.width!==probe.naturalWidth||project.result.height!==probe.naturalHeight)) throw new Error('Las dimensiones del proyecto no coinciden.');
    if(project.editor&&(project.editor.document.width!==probe.naturalWidth||project.editor.document.height!==probe.naturalHeight)) throw new Error('La edición no coincide con la imagen del proyecto.');
    if(globalThis.StudioEditor?.validateFlatColorProject)await StudioEditor.validateFlatColorProject(project,image,{width:probe.naturalWidth,height:probe.naturalHeight});
    if(sequence!==state.sequence||revision!==state.revision)throw new Error('La sesi\u00f3n cambi\u00f3 mientras se abr\u00eda el proyecto.');
    loadFile(image,false,async()=>{
      const restoreSequence=state.sequence;
      if(globalThis.StudioEditor?.restoreFlatColor&&await StudioEditor.restoreFlatColor(project.flatColor,image)===false)return;
      if(image!==state.file||restoreSequence!==state.sequence)return;
      state.restoring=true;
      try {
      restoreProjectOptions(project.options);
      for(const id of ['threshold','magenta-sensitivity','neutral-sensitivity','simplify','min-path-length','strength','spacing','hand-size']) document.getElementById(id).dispatchEvent(new Event('input'));
      for(const id of ['auto-threshold','shadows']) document.getElementById(id).dispatchEvent(new Event('change'));
      const presetUi=StrokePresets.normalizePresetUi(project.ui);
      selectStrokePreset(presetUi.strokePreset); setStrokeAdvanced(presetUi.advancedOpen);
      selectSettingsTab(document.getElementById(`settings-tab-${project.ui.settingsTab}`));
      if(project.result) {
        showResults(project.result);
        if(project.ui.highlight&&!$('#highlight-outer').disabled) {$('#highlight-outer').checked=true;renderOuterPreview();}
        if(project.colorEditor) {
          colorGroups={svg:project.colorEditor.svg,inset:project.colorEditor.inset,colors:{...project.colorEditor.colors},regions:(project.colorEditor.regions||[]).map(r=>({...r}))};
          $('#analyze-color-groups').hidden=true;
          $('#color-groups-inset').value=String(colorGroups.inset);$('#color-groups-strokes').checked=project.colorEditor.showStrokes;$('#color-groups-above').checked=project.colorEditor.above;
          $('#color-groups-status').textContent='Colores restaurados. Selecciona una fila para resaltar sus zonas.';$('#color-download-status').textContent='Color simplificado listo para descargar o exportar con las capas.';renderColorGroups();
        }
        setView(project.ui.view);
      } else if(project.ui.view==='mask') setView('mask');
      globalThis.StudioEditor?.restore(project.editor,project.ui);
      setView(project.ui.view);
      for(const key of Object.keys(state.enabled)) state.enabled[key]=project.ui.layers[key]&&Boolean(key==='original'||state.urls[key]);
      if(project.ui.view==='color-groups') state.enabled.color=Boolean(state.urls.color);
      $('#color-groups-strokes').checked=state.enabled.strokes;
      syncLayers();
      $('#artboard').classList.toggle('checker',project.ui.view!=='animation'&&project.ui.checker);
      syncResultBackground();
      setZoom(project.ui.zoom,project.ui.zoom!==1); $('#status-label').textContent='Proyecto abierto';
      $('#footer-text').textContent=project.result?'Proyecto restaurado · revisa los ajustes antes de generar':'Proyecto restaurado · listo para generar';
      rememberProject(project); setDirty(false); toast('Proyecto abierto.');
      } finally {state.restoring=false;}
    });
  } catch(error) {toast(error.message||'No se pudo abrir el proyecto.');}
}
$('#save-project').addEventListener('click',saveProject);
$('#open-project').addEventListener('click',()=>$('#project-input').click());
$('#project-input').addEventListener('change',()=>{const file=$('#project-input').files[0];$('#project-input').value='';if(file&&confirmReplace()) openProject(file);});
$('#zoom-in').addEventListener('click',()=>setZoom(state.zoom+.1,true)); $('#zoom-out').addEventListener('click',()=>setZoom(state.zoom-.1,true)); $('#zoom-fit').addEventListener('click',()=>{maskZoomOffset={x:0,y:0};setZoom(1);fitCanvas();});
const zone=$('#drop-zone');
zone.addEventListener('wheel',event=>{
  const mask=zone.classList.contains('mask-stage');
  if((!mask&&!zone.classList.contains('result-stage')&&!zone.classList.contains('animation-stage')) || event.ctrlKey || event.metaKey || event.deltaY===0) return;
  event.preventDefault(); const next=state.zoom+(event.deltaY<0?.1:-.1);
  if(mask) zoomMaskAtPoint(event.clientX,event.clientY,next); else setZoom(next,true);
},{passive:false});
for(const n of ['dragenter','dragover']) zone.addEventListener(n,e=>{e.preventDefault();zone.classList.add('dragging');});
for(const n of ['dragleave','drop']) zone.addEventListener(n,e=>{e.preventDefault();zone.classList.remove('dragging');});
zone.addEventListener('drop',e=>{const file=e.dataTransfer.files[0];if(file&&confirmReplace()) loadFile(file);}); applyStrokePreset('cartoon');
fetch('/api/demo').then(r=>{if(!r.ok)throw new Error();return r.blob();}).then(b=>{if(state.sequence===0)loadFile(new File([b],'julio-cesar.png',{type:'image/png'}),true);}).catch(()=>{if(!state.file){$('#status-label').textContent='Abre una imagen';toast('Abre una imagen PNG o JPEG para comenzar.');}});

// Sidebar visibility is a browser preference, not part of the project file.
let layoutStorage=null;
try { layoutStorage=window.localStorage; } catch (_) { /* Storage may be unavailable. */ }
const layoutState={...WorkspaceLayout.loadSidebars(layoutStorage,window.innerWidth<1100),focus:false};
const workspace=$('.workspace');
function renderWorkspace() {
  for(const side of ['left','right']) {
    const collapsed=layoutState[`${side}Collapsed`], toggle=$(`#${side}-panel-toggle`);
    const content=$(`#${side}-panel-content`), mini=$(`#${side}-panel-mini`);
    if((collapsed && content.contains(document.activeElement)) || (!collapsed && mini.contains(document.activeElement))) toggle.focus();
    workspace.classList.toggle(`${side}-collapsed`,collapsed);
    content.hidden=collapsed; mini.hidden=!collapsed;
    toggle.setAttribute('aria-expanded',String(!collapsed));
    const label=`${collapsed?'Expandir':'Contraer'} panel ${side==='left'?'izquierdo':'derecho'} (${side==='left'?'[':']'})`;
    toggle.setAttribute('aria-label',label); toggle.title=label;
  }
  if(layoutState.focus && (workspace.querySelector('.rail').contains(document.activeElement)||
      $('.left-panel').contains(document.activeElement)||$('.settings-panel').contains(document.activeElement))) $('#focus-mode').focus();
  workspace.classList.toggle('focus-mode',layoutState.focus);
  $('#focus-mode').setAttribute('aria-pressed',String(layoutState.focus));
  $('#exit-focus').hidden=!layoutState.focus;
}
function setPanel(side,collapsed) {
  layoutState[`${side}Collapsed`]=collapsed;
  WorkspaceLayout.saveSidebars(layoutStorage,layoutState);
  renderWorkspace();
}
function setFocusMode(value) {
  if(!value && document.activeElement===$('#exit-focus')) $('#focus-mode').focus();
  layoutState.focus=value; renderWorkspace();
}
for(const side of ['left','right']) $(`#${side}-panel-toggle`).addEventListener('click',()=>setPanel(side,!layoutState[`${side}Collapsed`]));
$('#focus-mode').addEventListener('click',()=>setFocusMode(!layoutState.focus));
$('#exit-focus').addEventListener('click',()=>setFocusMode(false));
for(const button of document.querySelectorAll('[data-expand-left]')) button.addEventListener('click',()=>{
  setPanel('left',false); document.getElementById(button.dataset.expandLeft).focus();
});
for(const button of document.querySelectorAll('[data-expand-settings]')) button.addEventListener('click',()=>{
  setPanel('right',false); selectSettingsTab(document.getElementById(`settings-tab-${button.dataset.expandSettings}`),true);
});
$('#mini-generate').addEventListener('click',()=>$('#generate').click());
$('#mini-cancel').addEventListener('click',()=>$('#cancel-generation').click());
function syncMiniGeneration() {
  const busy=$('#processing-dialog').open;
  $('#mini-generate').disabled=$('#generate').disabled;
  $('#mini-cancel').hidden=!busy; $('#mini-processing').hidden=!busy;
}
new MutationObserver(syncMiniGeneration).observe($('#generate'),{attributes:true,childList:true,subtree:true});
new MutationObserver(syncMiniGeneration).observe($('#processing-dialog'),{attributes:true,attributeFilter:['open']});
syncMiniGeneration();
document.addEventListener('keydown',event=>{
  if(event.defaultPrevented||event.repeat||event.ctrlKey||event.metaKey||event.altKey||document.querySelector('dialog[open]')) return;
  const target=event.target;
  if(target instanceof Element && (target.matches('input, textarea, select')||target.isContentEditable)) return;
  if(event.key==='Escape' && layoutState.focus) {event.preventDefault();setFocusMode(false);}
  else if(event.key.toLowerCase()==='f') {event.preventDefault();setFocusMode(!layoutState.focus);}
  else if(!layoutState.focus && (event.key==='['||event.key===']')) {
    event.preventDefault(); const side=event.key==='['?'left':'right'; setPanel(side,!layoutState[`${side}Collapsed`]);
  }
});
let fitTimer;
if(typeof ResizeObserver!=='undefined') new ResizeObserver(()=>{
  clearTimeout(fitTimer); fitTimer=setTimeout(()=>{if(!manualZoom||$('#drop-zone').classList.contains('animation-stage')) fitCanvas();else {updateEditorLayout();updateAnimationHandSize();}},200);
}).observe($('#drop-zone'));
renderWorkspace();
// General browser preference: applies only when creating the next project.
const newPlaybackDefaultControl=document.getElementById('animation-microstrokes-default');
newPlaybackDefaultControl.value=getNewPlaybackDefaults().microstrokes;
newPlaybackDefaultControl.addEventListener('change',()=>setNewPlaybackDefaults({microstrokes:newPlaybackDefaultControl.value}));
