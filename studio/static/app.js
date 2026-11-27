const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const state = {file:null, sourceUrl:null, urls:{}, enabled:{original:true,strokes:false,color:false,shadows:false}, zoom:1, sequence:0, width:1, height:1};
const names = {original:'original',strokes:'trazos',color:'color',shadows:'sombras'};
const input = $('#file-input');
let toastTimer;
let animationFrame=0, animationStarted=0, animationPaths=[], animationDuration=12000;
function toast(message) { const e=$('#toast'); e.textContent=message; e.classList.add('show'); clearTimeout(toastTimer); toastTimer=setTimeout(()=>e.classList.remove('show'),6000); }
function revokeResults() {
  stopAnimation(); $('#view-animation').replaceChildren(); $('[data-view="animation"]').disabled=true;
  Object.values(state.urls).forEach(URL.revokeObjectURL); state.urls={};
  $('#warnings').classList.add('hidden'); $('#warnings').textContent='';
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
}
function setView(view) {
  stopAnimation(); const result=view==='result', animated=view==='animation'; state.enabled.original=view==='original';
  for(const k of ['strokes','color','shadows']) state.enabled[k]=result&&Boolean(state.urls[k]);
  $('#artboard').classList.toggle('checker',result); $('#view-animation').classList.toggle('hidden',!animated);
  $('#play-animation').classList.toggle('hidden',!animated);
  $$('.tab').forEach(t=>t.classList.toggle('active',t.dataset.view===view)); syncLayers();
  if(animated) playAnimation();
}
function loadFile(file,demo=false) {
  if(!file||!['image/png','image/jpeg'].includes(file.type)) return toast('Selecciona una imagen PNG o JPEG.');
  if(file.size>12*1024*1024) return toast('La imagen debe pesar como máximo 12 MB.');
  const request=++state.sequence, url=URL.createObjectURL(file), probe=new Image();
  probe.onload=()=>{
    if(request!==state.sequence){URL.revokeObjectURL(url);return;}
    if(state.sourceUrl) URL.revokeObjectURL(state.sourceUrl); state.sourceUrl=url; state.file=file; revokeResults();
    $('#source-thumb').src=url; $('#view-original').src=url;
    $('#source-name').textContent=demo?'Julio César':file.name;
    $('#source-meta').textContent=demo?'Imagen de ejemplo':`${(file.size/1024/1024).toFixed(2)} MB · ${file.type==='image/png'?'PNG':'JPEG'}`;
    $('#project-name').textContent=demo?'Julio César':file.name.replace(/\.[^.]+$/,'');
    $('#canvas-dimensions').textContent=`${probe.naturalWidth} × ${probe.naturalHeight} px`;
    state.width=probe.naturalWidth; state.height=probe.naturalHeight; fitCanvas();
    $('#footer-text').textContent=`${demo?'Imagen de ejemplo':'Imagen cargada'} · lista para generar`;
    $('#status-label').textContent='Listo para crear'; $('#generate').disabled=false; $('#generate span').textContent='Generar capas'; setView('original');
  };
  probe.onerror=()=>{URL.revokeObjectURL(url);if(request===state.sequence){$('#generate').disabled=!state.file;$('#generate span').textContent='Generar capas';$('#status-label').textContent=state.file?'Listo para crear':'Abre una imagen';}toast('No se ha podido abrir la imagen.');}; probe.src=url;
}
function blobUrl(data,mime) {return URL.createObjectURL(new Blob([Uint8Array.from(atob(data),c=>c.charCodeAt(0))],{type:mime}));}
function download(url,name) {const a=document.createElement('a'); a.href=url; a.download=name; document.body.append(a); a.click(); a.remove();}
async function generate() {
  if(!state.file) return toast('Abre una imagen para comenzar.');
  const sequence=++state.sequence, form=new FormData(); form.append('file',state.file);
  if(!$('#auto-threshold').checked) form.append('threshold',$('#threshold').value);
  if($('#stroke-width').value) form.append('width',$('#stroke-width').value);
  form.append('simplify',$('#simplify').value); form.append('pupils',$('#pupils').value); form.append('shadows',$('#shadows').checked);
  form.append('strength',Number($('#strength').value)/100); form.append('spacing',$('#spacing').value);
  $('#generate').disabled=true; $('#generate span').textContent='Generando capas…'; $('#status-label').textContent='Procesando imagen'; $('#footer-text').textContent='Esto puede tardar unos segundos';
  try {
    const response=await fetch('/api/convert',{method:'POST',body:form}), data=await response.json();
    if(!response.ok) throw new Error(typeof data.detail==='string'?data.detail:'Revisa los parámetros de conversión.');
    if(sequence!==state.sequence) return;
    revokeResults(); const mapping={'trazos.svg':'strokes','color.png':'color','sombras.png':'shadows'};
    for(const [name,file] of Object.entries(data.files)) {const key=mapping[name]; state.urls[key]=blobUrl(file.data,file.mime); $(`#view-${key}`).src=state.urls[key]; $(`[data-toggle="${key}"]`).disabled=false; $(`[data-layer="${key}"]`).classList.remove('unavailable');}
    state.urls.zip=blobUrl(data.zip,'application/zip'); $('#download-all').disabled=false; $('[data-view="result"]').disabled=false;
    prepareAnimation(atob(data.files['trazos.svg'].data)); $('[data-view="animation"]').disabled=false;
    const downloads=document.createElement('div'); downloads.id='individual-downloads'; downloads.className='individual-downloads';
    for(const [key,label,name] of [['strokes','SVG','trazos.svg'],['color','Color','color.png'],['shadows','Sombras','sombras.png']]) {
      if(!state.urls[key]) continue; const button=document.createElement('button'); button.textContent=`↓ ${label}`; button.addEventListener('click',()=>download(state.urls[key],name)); downloads.append(button);
    }
    $('.settings-bottom').prepend(downloads); $('#status-label').textContent='Capas generadas'; $('#footer-text').textContent=`${data.paths} trazos · ${data.width} × ${data.height} px`; setView('result');
    if(data.warnings?.length) {const box=$('#warnings'); box.textContent='Avisos del motor: '+data.warnings.map(translateWarning).join(' '); box.classList.remove('hidden');}
  } catch(error) {if(sequence===state.sequence) {$('#status-label').textContent='No se pudo generar'; $('#footer-text').textContent='Revisa la imagen y vuelve a intentarlo'; toast(error.message||'No se ha podido conectar con el motor.');}}
  finally {if(sequence===state.sequence) {$('#generate').disabled=false; $('#generate span').textContent='Generar capas';}}
}
['#open-top','#open-rail','#open-side','#source-card'].forEach(s=>$(s).addEventListener('click',()=>input.click()));
input.addEventListener('change',()=>{loadFile(input.files[0]);input.value='';}); $('#generate').addEventListener('click',generate);
$('#download-all').addEventListener('click',()=>state.urls.zip&&download(state.urls.zip,'trazo-studio-capas.zip'));
$$('[data-toggle]').forEach(b=>b.addEventListener('click',()=>{if($('.tab.active').dataset.view==='animation') setView('result'); const k=b.dataset.toggle;state.enabled[k]=!state.enabled[k];syncLayers();}));
$$('.tab').forEach(b=>b.addEventListener('click',()=>setView(b.dataset.view)));
$('#auto-threshold').addEventListener('change',()=>{$('#threshold').disabled=$('#auto-threshold').checked;$('#threshold-value').textContent=$('#auto-threshold').checked?'Automático':$('#threshold').value;});
$('#threshold').addEventListener('input',()=>{$('#threshold-value').textContent=$('#threshold').value;});
$('#strength').addEventListener('input',()=>{$('#strength-value').textContent=`${$('#strength').value}%`;});
$('#spacing').addEventListener('input',()=>{$('#spacing-value').textContent=`${$('#spacing').value} px`;});
$('#shadows').addEventListener('change',()=>{$('#shadow-options').classList.toggle('hidden',!$('#shadows').checked);});
$('#simplify').addEventListener('input',()=>{$('#simplify-value').textContent=`${Number($('#simplify').value).toFixed(2).replace('.',',')} px`;});
$('#background-toggle').addEventListener('click',()=>$('#artboard').classList.toggle('checker'));
function stopAnimation() {
  cancelAnimationFrame(animationFrame); animationFrame=0;
  $('#play-animation').textContent='Reproducir dibujo';
}
function prepareAnimation(source) {
  const parsed=new DOMParser().parseFromString(source,'image/svg+xml'), target=$('#view-animation');
  target.replaceChildren(); target.setAttribute('viewBox',parsed.documentElement.getAttribute('viewBox'));
  // Copy only generated paths; exported SVG remains untouched.
  for(const path of parsed.querySelectorAll('path')) target.append(document.importNode(path,true));
  animationPaths=[];
}
function playAnimation() {
  stopAnimation();
  const target=$('#view-animation');
  animationPaths=[...target.querySelectorAll('path')].map(path=>{
    path.style.visibility='hidden';
    const length=path.getTotalLength();
    return {path,length,span:Math.max(length,0.001)};
  });
  const total=animationPaths.reduce((sum,item)=>sum+item.span,0);
  if(!total) {toast('No hay trazos para animar.');return;}
  for(const {path,length} of animationPaths) {
    path.style.strokeDasharray=length ? `${length} ${length}` : 'none';
    path.style.strokeDashoffset=length;
  }
  $('#play-animation').textContent='Reiniciar dibujo'; animationStarted=performance.now();
  function frame(now) {
    const complete=now-animationStarted>=animationDuration;
    let remaining=Math.min(1,(now-animationStarted)/animationDuration)*total;
    for(const {path,length,span} of animationPaths) {
      const drawn=complete?span:Math.min(span,Math.max(0,remaining));
      path.style.visibility=drawn>0?'visible':'hidden';
      path.style.strokeDashoffset=length*(1-drawn/span);
      remaining-=span;
    }
    if(now-animationStarted<animationDuration) animationFrame=requestAnimationFrame(frame);
    else {animationFrame=0;$('#play-animation').textContent='Reproducir dibujo';}
  }
  animationFrame=requestAnimationFrame(frame);
}
$('#play-animation').addEventListener('click',playAnimation);
function setZoom(v) {state.zoom=Math.max(.5,Math.min(2,v));$('#artboard').style.transform=`scale(${state.zoom})`;$('#zoom-label').textContent=`${Math.round(state.zoom*100)}%`;}
function fitCanvas() {const zone=$('#drop-zone'), scale=Math.min(zone.clientWidth*.85/state.width,zone.clientHeight*.78/state.height); if(scale>0){$('#artboard').style.width=`${state.width*scale}px`;$('#artboard').style.height=`${state.height*scale}px`;}}
function translateWarning(w) {
  const known={
    'Multiple ink colors were reduced to one stroke color.':'Los trazos se han reducido a un solo color.',
    'Boundary stroke geometry was adjusted to keep its full width inside the canvas.':'Se han ajustado trazos próximos al borde.',
    'Dark neutral outlines are omitted from the PNG.':'Los contornos oscuros se omiten de la capa de color.',
    'Experimental shadows assume convex closed regions; depth, holes and cast shadows are not inferred.':'Las sombras son una aproximación geométrica experimental.',
    'Background could not be identified reliably; all visible regions were retained.':'No se ha podido identificar el fondo; se han conservado las regiones visibles.'
  }; return known[w]||w;
}
window.addEventListener('resize',fitCanvas);
for(const s of ['#threshold','#auto-threshold','#stroke-width','#simplify','#pupils','#shadows','#strength','#spacing']) $(s).addEventListener('change',()=>{if(state.urls.zip) $('#footer-text').textContent='Ajustes modificados · vuelve a generar para aplicarlos';});
$('#zoom-in').addEventListener('click',()=>setZoom(state.zoom+.1)); $('#zoom-out').addEventListener('click',()=>setZoom(state.zoom-.1)); $('#zoom-fit').addEventListener('click',()=>setZoom(1));
const zone=$('#drop-zone');
for(const n of ['dragenter','dragover']) zone.addEventListener(n,e=>{e.preventDefault();zone.classList.add('dragging');});
for(const n of ['dragleave','drop']) zone.addEventListener(n,e=>{e.preventDefault();zone.classList.remove('dragging');});
zone.addEventListener('drop',e=>loadFile(e.dataTransfer.files[0])); $('#threshold').disabled=true;
fetch('/api/demo').then(r=>{if(!r.ok)throw new Error();return r.blob();}).then(b=>{if(state.sequence===0)loadFile(new File([b],'julio-cesar.png',{type:'image/png'}),true);}).catch(()=>{if(!state.file){$('#status-label').textContent='Abre una imagen';toast('Abre una imagen PNG o JPEG para comenzar.');}});
