/* Isolated modal playback: the editor canvas and its document never change. */
(function(root){
  'use strict';
  function attach(options){
    const dialog=document.createElement('dialog');
    dialog.id='editor-animation-player';dialog.className='editor-animation-player';
    dialog.setAttribute('aria-labelledby','animation-player-title');
    dialog.innerHTML=`
      <header class="player-header"><div><h2 id="animation-player-title">Reproducción del dibujo</h2><p>Primero los trazos. Después, el color.</p></div><span class="player-status" role="status" aria-live="polite"></span><button type="button" class="player-close" aria-label="Cerrar reproducción" title="Cerrar (Esc)" autofocus>×</button></header>
      <div class="player-viewport"><div class="player-stage"><img class="player-color" alt="" aria-hidden="true"><svg role="img" aria-label="Dibujo animado"></svg><img class="player-hand drawing-hand" src="/static/drawing-hand.png" alt="" aria-hidden="true" hidden></div></div>
      <footer class="player-console">
        <div class="player-transport"><button type="button" class="player-play" data-playing="true">Pausar</button><button type="button" class="player-restart" aria-label="Reiniciar reproducción" title="Reiniciar"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 10a8 8 0 1 1 1 7M4 4v6h6"/></svg></button><input class="player-seek" aria-label="Avance de la reproducción" type="range" min="0" max="1000" value="0"><output class="player-clock" aria-label="Tiempo transcurrido y total">0 / 21 s</output></div>
        <div class="player-settings"><label class="player-microstroke-control"><span>Animación de microtrazos</span><select id="animation-microstrokes"><option value="draw">Dibujar con la mano</option><option value="reveal">Revelar sin desplazamiento de la mano</option></select></label><div class="player-speed-control"><span id="player-speed-label">Velocidad</span><div class="player-speeds" role="group" aria-labelledby="player-speed-label">${[1,2,3,5].map(value=>`<button type="button" data-player-speed="${value}" aria-pressed="${value===1}">${value}×</button>`).join('')}</div></div><label class="player-duration-control"><span>Trazado a 1×</span><span class="player-number"><input class="player-duration" aria-label="Duración del trazado a 1×, en segundos" type="number" min="1" max="3600" step="1" value="20"><span>s</span></span></label><label class="player-color-control"><span>Fundido del color</span><span class="player-number"><input class="player-color-duration" aria-label="Duración del fundido de color, en segundos" type="number" min="0" max="60" step="0.1" value="0.5"><span>s</span></span></label><div class="player-hand-controls"><label class="player-hand-toggle"><input class="player-show-hand" type="checkbox"><span>Mostrar mano</span></label><label class="player-hand-scale">Tamaño <input class="player-hand-size" type="range" min="60" max="140" step="5" value="100" aria-label="Tamaño de la mano"><output class="player-hand-value">100%</output></label></div><div class="player-duration-summary"><output class="player-total" aria-live="polite"></output><span>El color tiene su propio tiempo</span></div></div>
      </footer>`;
    document.body.append(dialog);
    // Playback controls are temporary; do not mark the editor document as changed.
    for(const type of ['input','change'])dialog.addEventListener(type,event=>event.stopPropagation());
    const $=s=>dialog.querySelector(s),drawing=$('svg'),color=$('.player-color'),play=$('.player-play'),restart=$('.player-restart'),seek=$('.player-seek'),status=$('.player-status');
    const speeds=[1,2,3,5].map(value=>$(`[data-player-speed="${value}"]`)),seconds=$('.player-duration'),totalLabel=$('.player-total'),hand=$('.player-hand'),stage=$('.player-stage');
    const clock=$('.player-clock'),colorSeconds=$('.player-color-duration');
    const showHand=$('.player-show-hand'),handSize=$('.player-hand-size'),handValue=$('.player-hand-value');
    const microstrokes=$('#animation-microstrokes');
    function refreshSettings(){microstrokes.value=options.playback?.().microstrokes||'draw';renderer.configure(options.playback?.());if(ready)paint(timeline.state());}
    microstrokes.addEventListener('change',()=>{options.setPlaybackSettings?.({microstrokes:microstrokes.value});refreshSettings();});
    let handEdited=false;
    let playbackRate=1;
    let ticket=0,snapshot=null,ready=false,baseDuration=20000,fadeDuration=500,durationEdited=false;
    const renderer=AnimationRenderer.create({drawing,color,hand,stage,handHeight:options.handHeight});
    const timeline=AnimationTimeline.create({onUpdate:paint});
    function release(){snapshot?.release();snapshot=null;color.removeAttribute('src');}
    function cleanup(){ticket++;timeline.dispose();ready=false;hand.hidden=true;release();}
    function close(){cleanup();if(dialog.open)dialog.close();}
    function paint(state){
      if(!ready)return;
      renderer.render(state,{enabled:showHand.checked,size:Number(handSize.value)});
      seek.value=String(Math.round(state.progress*1000));options.onProgress?.(state.drawingProgress);
      const currentSeconds=state.drawingProgress>=1?Math.ceil(state.drawingDuration/1000):Math.floor(state.elapsed/1000);
      clock.textContent=`${currentSeconds} / ${Math.ceil(state.drawingDuration/1000)} s`;
      seek.style.setProperty('--player-progress',`${Number(seek.value)/10}%`);
      const message=state.phase==='finished'?'Reproducción terminada':!state.running?'En pausa':state.phase==='color'?'Mostrando color…':'Dibujando…';
      if(status.textContent!==message)status.textContent=message;
      play.textContent=state.running?'Pausar':'Reproducir';play.setAttribute('data-playing',String(state.running));
      const drawingSeconds=state.drawingDuration/1000;
      totalLabel.textContent=`Trazado: ${Number.isInteger(drawingSeconds)?'':'≈ '}${Math.ceil(drawingSeconds)} s`;
    }
    function toggle(){if(ready){if(timeline.state().running)timeline.pause();else timeline.play();}}
    function timing(){timeline.configure({drawingDuration:baseDuration,rate:playbackRate,colorDuration:fadeDuration,hasColor:Boolean(snapshot?.url)});}
    async function show({progress=null,autoplay=true}={}){
      if(!options.available())return;
      close();const request=++ticket;
      renderer.clear();seek.value='0';
      play.disabled=restart.disabled=seek.disabled=seconds.disabled=colorSeconds.disabled=true;for(const button of speeds)button.disabled=true;
      status.textContent='Preparando reproducción…';dialog.showModal();
      try{
        renderer.load(options.source(),options.playback?.());microstrokes.value=options.playback?.().microstrokes||'draw';
        if(!durationEdited)baseDuration=Math.max(1,Math.min(3600,Math.round((Number(options.duration())||20000)/1000)))*1000;
        if(!handEdited){const settings=options.hand?.();showHand.checked=Boolean(settings?.enabled);handSize.value=String(settings?.size||100);}
        handSize.disabled=!showHand.checked;handValue.textContent=`${handSize.value}%`;
        seconds.value=String(baseDuration/1000);colorSeconds.value=String(fadeDuration/1000);
        snapshot=options.color();
        if(snapshot?.url){color.src=snapshot.url;await color.decode();}
        if(request!==ticket||!dialog.open)return;
        timing();ready=true;play.disabled=restart.disabled=seek.disabled=seconds.disabled=false;colorSeconds.disabled=!snapshot?.url;
        for(const button of speeds)button.disabled=false;
        timeline.restart(false);
        if(progress!==null)timeline.seek(Math.max(0,Math.min(1,progress))*timeline.state().drawingDuration);
        if(autoplay)timeline.play();
      }catch(error){if(request===ticket){close();options.onError(error.message||'No se pudo preparar la reproducción.');}}
    }
    play.addEventListener('click',toggle);restart.addEventListener('click',()=>{if(ready)timeline.restart();});
    for(const [index,button] of speeds.entries())button.addEventListener('click',()=>{
      playbackRate=[1,2,3,5][index];for(const choice of speeds)choice.setAttribute('aria-pressed',String(choice===button));timing();
    });
    seconds.addEventListener('change',()=>{
      const value=Number(seconds.value);
      if(!Number.isInteger(value)||value<1||value>3600){seconds.value=String(baseDuration/1000);return;}
      baseDuration=value*1000;durationEdited=true;timing();
    });
    colorSeconds.addEventListener('change',()=>{
      const value=Number(colorSeconds.value);
      if(!colorSeconds.value.trim()||!Number.isFinite(value)||value<0||value>60){colorSeconds.value=String(fadeDuration/1000);return;}
      fadeDuration=Math.round(value*1000);timing();
    });
    showHand.addEventListener('change',()=>{handEdited=true;handSize.disabled=!showHand.checked;paint(timeline.state());});
    handSize.addEventListener('input',()=>{handEdited=true;handValue.textContent=`${handSize.value}%`;paint(timeline.state());});
    seek.addEventListener('input',()=>{if(ready)timeline.seek(Number(seek.value)/1000*timeline.state().totalDuration);});
    $('.player-close').addEventListener('click',close);
    dialog.addEventListener('cancel',event=>{event.preventDefault();close();});
    dialog.addEventListener('close',()=>{if(!dialog.open)cleanup();});
    return {show,close,refreshSettings,isOpen:()=>dialog.open};
  }
  root.AnimationPlayer={attach};
})(globalThis);
