(function(root){
  'use strict';
  const ns='http://www.w3.org/2000/svg';
  function attach(zone,options){
    const panel=document.createElement('section');panel.id='editor-animation-preview';panel.className='editor-animation-preview';panel.hidden=true;panel.setAttribute('aria-label','Vista previa de animacion');
    panel.innerHTML='<header><button type="button" class="preview-handle" aria-label="Mover vista previa con las flechas" title="Arrastra para mover la vista previa">Vista previa <span aria-hidden="true">&#10247;</span></button><button type="button" class="preview-close" aria-label="Cerrar vista previa">&#215;</button></header><div class="preview-canvas"><svg aria-label="Animacion de trazos" role="img"></svg></div><div class="preview-actions"><button type="button" class="preview-play">Reproducir</button><button type="button" class="preview-restart">Reiniciar</button><button type="button" class="preview-smaller" aria-label="Reducir vista previa">&#8722;</button><button type="button" class="preview-larger" aria-label="Ampliar vista previa">&#43;</button></div>';
    zone.append(panel);
    const $=selector=>panel.querySelector(selector),handle=$('.preview-handle'),drawing=$('svg'),play=$('.preview-play');
    let opened=false,source='',frame=0,elapsed=0,started=0,position=null,drag=null;
    const renderer=AnimationRenderer.create({drawing,color:{style:{}},hand:{hidden:true,style:{}},stage:panel});
    function paint(){renderer.render(AnimationTimeline.evaluate({drawingDuration:options.duration(),hasColor:false},elapsed));}
    function refreshSettings(){renderer.configure(options.playback?.());if(source)paint();}
    function stop(){if(frame)cancelAnimationFrame(frame);frame=0;play.textContent='Reproducir';}
    function reset(){stop();elapsed=0;paint();}
    function setSource(next){
      if(panel.hidden)return;
      if(source===next){refreshSettings();return;}source=next;stop();elapsed=0;renderer.clear();if(next){renderer.load(next,options.playback?.());paint();}
    }
    function step(now){
      elapsed=Math.min(options.duration(),now-started);paint();
      if(elapsed<options.duration())frame=requestAnimationFrame(step);else{frame=0;play.textContent='Reproducir';}
    }
    function togglePlay(){if(frame){elapsed=Math.min(options.duration(),performance.now()-started);stop();return;}if(!source)return;if(elapsed>=options.duration())reset();started=performance.now()-elapsed;play.textContent='Pausar';frame=requestAnimationFrame(step);}
    function currentPosition(){const a=zone.getBoundingClientRect(),b=panel.getBoundingClientRect();return {x:b.left-a.left-zone.clientLeft,y:b.top-a.top-zone.clientTop};}
    function place(x,y){position={x:Math.max(0,Math.min(x,Math.max(0,zone.clientWidth-panel.offsetWidth))),y:Math.max(0,Math.min(y,Math.max(0,zone.clientHeight-panel.offsetHeight)))};Object.assign(panel.style,{left:`${position.x}px`,top:`${position.y}px`,right:'auto',bottom:'auto'});}
    function fit(){if(!panel.hidden&&position)place(position.x,position.y);}
    function updateVisibility(){const hidden=!opened||!options.available();if(hidden&&!panel.hidden)stop();panel.hidden=hidden;if(!hidden){setSource(options.source());fit();}}
    function show(){opened=true;updateVisibility();if(!panel.hidden){setSource(options.source());reset();togglePlay();}}
    function close(){opened=false;stop();panel.hidden=true;options.onClose();}
    play.addEventListener('click',togglePlay);$('.preview-restart').addEventListener('click',()=>{reset();togglePlay();});$('.preview-close').addEventListener('click',close);
    for(const [selector,delta] of [['.preview-smaller',-60],['.preview-larger',60]])$(selector).addEventListener('click',()=>{const p=currentPosition(),width=Math.min(zone.clientWidth,Math.max(Math.min(160,zone.clientWidth),Math.min(panel.offsetWidth+delta,520)));panel.style.width=`${width}px`;place(p.x,p.y);});
    handle.addEventListener('pointerdown',event=>{if(event.button!==0)return;event.preventDefault();drag={id:event.pointerId,x:event.clientX,y:event.clientY,position:currentPosition()};handle.setPointerCapture(event.pointerId);handle.classList.add('is-dragging');});
    handle.addEventListener('pointermove',event=>{if(drag?.id===event.pointerId)place(drag.position.x+event.clientX-drag.x,drag.position.y+event.clientY-drag.y);});
    for(const name of ['pointerup','pointercancel','lostpointercapture'])handle.addEventListener(name,event=>{if(drag?.id===event.pointerId){drag=null;handle.classList.remove('is-dragging');}});
    handle.addEventListener('keydown',event=>{const directions={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]},direction=directions[event.key];if(!direction)return;event.preventDefault();event.stopPropagation();const p=currentPosition(),n=event.shiftKey?30:10;place(p.x+direction[0]*n,p.y+direction[1]*n);});
    panel.addEventListener('wheel',event=>event.stopPropagation(),{passive:true});new ResizeObserver(fit).observe(zone);
    return {show,close,updateVisibility,setSource,refreshSettings,isOpen:()=>opened};
  }
  root.AnimationPreview={attach};
})(globalThis);
