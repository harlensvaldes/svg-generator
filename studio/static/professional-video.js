/* Professional offline export: one frame in flight, no MediaRecorder. */
(() => {
 'use strict';
 const $=s=>document.querySelector(s),endpoint='/api/professional-video';
 async function request(url,options){const response=await fetch(endpoint+url,options);if(!response.ok){const error=await response.json().catch(()=>({}));throw new Error(error.detail||`Error del servicio (${response.status}).`);}return response;}
 async function getCapabilities(){return (await request('/capabilities')).json();}
 async function prepare(spec){
  if(!spec||![24,25,30,60].includes(spec.fps)||!Number.isInteger(spec.crf)||spec.crf<0||spec.crf>51||!Number.isSafeInteger(spec.width)||!Number.isSafeInteger(spec.height)||spec.width<2||spec.height<2||spec.width%2||spec.height%2||spec.width>4096||spec.height>4096||spec.width*spec.height>16777216||!Number.isFinite(spec.duration)||spec.duration<1||spec.duration>3600||!/^#[0-9a-f]{6}$/i.test(spec.background))throw new Error('Configuración inválida: dimensiones pares, FPS, duración, fondo y calidad son obligatorios.');
  const caps=await getCapabilities();if(!caps.available)throw new Error('FFmpeg, ffprobe o libx264 no están disponibles.');
  const color=StudioEditor.pngExport.getCapabilities().layers.color,fade=color?Math.min(.5,spec.duration):0,rate=spec.rate??1;
  if(!Number.isFinite(rate)||rate<=0||rate>20||spec.duration<=fade)throw new Error('Velocidad o duración inválidas.');
  const snapshot=await StudioEditor.animationFrames.capture({drawingDuration:(spec.duration-fade)*1000*rate,colorDuration:fade*1000,rate,microstrokes:spec.microstrokes??getPlaybackSettings().microstrokes,hand:{enabled:Boolean(spec.hand),size:spec.handSize??100}});
  const plan=snapshot.schedule(spec.fps), settings={...spec}, duration=snapshot.durations();let used=false;
  function dispose(){if(!used){used=true;snapshot.dispose();}}
  function start({onProgress=()=>{}}={}){
   if(used)throw new Error('Preparación ya utilizada.');used=true;
   let jobId=null,cancelled=false;const aborter=new AbortController();let phase='preparing',accepted=0,metadata=null;const stats={started:performance.now(),renderMs:0,uploadMs:0,maxRenderMs:0};
   const cancel=async()=>{cancelled=true;if(jobId){aborter.abort();await fetch(endpoint+'/jobs/'+jobId,{method:'DELETE'}).catch(()=>{});}};
   const progress=()=>({phase,accepted,frames:plan.count,metadata,stats:{...stats,elapsedMs:performance.now()-stats.started}});
   const done=(async()=>{let render=null;try{
    const created=await (await request('/jobs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({width:settings.width,height:settings.height,fps:settings.fps,frames:plan.count,crf:settings.crf}),signal:aborter.signal})).json();jobId=created.jobId;
    if(cancelled)throw new DOMException('Cancelado','AbortError');
    render=snapshot.openRenderer({width:settings.width,height:settings.height,background:settings.background});phase='rendering';onProgress(progress());
    for(let i=0;i<plan.count;i++){
     if(cancelled)throw new DOMException('Cancelado','AbortError');
     const frame=snapshot.schedule(settings.fps,i).frame,begin=performance.now(),rendered=await render.render(frame.time),elapsed=performance.now()-begin;stats.renderMs+=elapsed;stats.maxRenderMs=Math.max(stats.maxRenderMs,elapsed);
     const upload=performance.now();await request(`/jobs/${jobId}/frames/${i}`,{method:'PUT',body:rendered.blob,headers:{'Content-Type':'image/png'},signal:aborter.signal});stats.uploadMs+=performance.now()-upload;accepted=i+1;onProgress(progress());
    }
    phase='finalizing';onProgress(progress());metadata=await (await request(`/jobs/${jobId}/finish`,{method:'POST',signal:aborter.signal})).json();
    const blob=await (await request(`/jobs/${jobId}/result`,{signal:aborter.signal})).blob();jobId=null;phase='completed';onProgress(progress());return {blob,metadata,plan,stats:progress().stats};
   }catch(error){phase=cancelled?'cancelled':'failed';if(jobId)await fetch(endpoint+'/jobs/'+jobId,{method:'DELETE'}).catch(()=>{});onProgress(progress());throw error;
   }finally{if(render)render.dispose();snapshot.dispose();}})();
   return Object.freeze({done,cancel,progress});
  }
  return Object.freeze({plan,duration,start,dispose});
 }
 StudioEditor.professionalVideo=Object.freeze({getCapabilities,prepare});
 const button=document.createElement('button');button.type='button';button.textContent='Animación · MP4 profesional';button.id='editor-export-professional-video';$('.editor-export-menu .editor-menu-items').prepend(button);
 const dialog=document.createElement('dialog');dialog.id='professional-video-dialog';dialog.setAttribute('aria-labelledby','video-title');dialog.innerHTML=`<form method="dialog"><h2 id="video-title">Exportar MP4 profesional</h2><label>Resolución <select id="video-preset"><option value="1280">HD</option><option value="1920" selected>Full HD</option><option value="2560">QHD</option><option value="3840">4K UHD</option><option value="custom">Personalizada</option></select></label><p><label>Ancho <input id="video-width" type="number" min="2" max="4096"></label> × <label>Alto <input id="video-height" type="number" min="2" max="4096"></label> px</p><p><label>FPS <select id="video-fps"><option>24</option><option>25</option><option selected>30</option><option>60</option></select></label> <label>Duración <input id="video-duration" type="number" min="1" max="3600" value="20"> s</label></p><p><label>Calidad CRF <input id="video-crf" type="number" min="0" max="51" value="18"></label> <label>Fondo <input id="video-background" type="color" value="#ffffff"></label></p><label><input id="video-hand" type="checkbox" checked> Mostrar mano</label><p id="video-summary"></p><progress id="video-progress" max="100" value="0" hidden></progress><p id="video-status" role="status" aria-live="polite"></p><button id="video-cancel" value="cancel">Cerrar</button> <button type="button" id="video-start">Exportar</button></form>`;document.body.append(dialog);
 const preset=$('#video-preset'),w=$('#video-width'),h=$('#video-height');let current=null,preparing=false,cancelPreparation=false;
 function summary(){const fps=Number($('#video-fps').value),duration=Number($('#video-duration').value),count=Math.max(1,Math.round(duration*fps));$('#video-summary').textContent=`${w.value} × ${h.value} px · ${count} fotogramas · duración prevista ${(count/fps).toFixed(3)} s. Dimensiones impares se rechazan.`;}
 function size(){if(preset.value!=='custom'){const scale=Number(preset.value)/Math.max(state.width,state.height);w.value=Math.round(state.width*scale);h.value=Math.round(state.height*scale);}summary();}
 preset.addEventListener('change',size);for(const field of [w,h])field.addEventListener('input',()=>{preset.value='custom';summary();});for(const id of ['video-fps','video-duration'])$('#'+id).addEventListener('input',summary);
 button.addEventListener('click',()=>{if(!state.result||!StudioEditor.hasStrokes()){toast('Abre un proyecto con trazos.');return;}preset.value='1920';size();$('#video-status').textContent='';$('#video-progress').hidden=true;dialog.showModal();});
 function cancelUI(event){if(current||preparing){event.preventDefault();cancelPreparation=true;if(current)current.cancel();$('#video-status').textContent='Cancelando…';}}
 $('#video-cancel').addEventListener('click',cancelUI);dialog.addEventListener('cancel',cancelUI);
 $('#video-start').addEventListener('click',async()=>{const controls=[...dialog.querySelectorAll('input,select,#video-start')];const spec={width:Number(w.value),height:Number(h.value),fps:Number($('#video-fps').value),duration:Number($('#video-duration').value),crf:Number($('#video-crf').value),background:$('#video-background').value,hand:$('#video-hand').checked,handSize:Number($('#hand-size').value)};controls.forEach(e=>e.disabled=true);preparing=true;cancelPreparation=false;$('#video-progress').hidden=false;$('#video-status').textContent='Preparando…';try{const prepared=await prepare(spec);preparing=false;if(cancelPreparation){prepared.dispose();throw new DOMException('Cancelado','AbortError');}current=prepared.start({onProgress:p=>{$('#video-progress').value=Math.round(100*p.accepted/p.frames);$('#video-status').textContent=p.phase==='finalizing'?'Finalizando y verificando MP4…':`Renderizando y codificando: ${p.accepted} de ${p.frames}`;}});const result=await current.done;const url=URL.createObjectURL(result.blob);download(url,`${state.packageName}-profesional.mp4`);setTimeout(()=>URL.revokeObjectURL(url),60000);dialog.close();toast('MP4 profesional exportado.');}catch(error){$('#video-status').textContent=error.name==='AbortError'?'Exportación cancelada.':error.message;}finally{preparing=false;current=null;controls.forEach(e=>e.disabled=false);}});
})();
