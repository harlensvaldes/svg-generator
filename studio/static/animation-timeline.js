/* Playback clock and phases, independent of the DOM or any artwork renderer. */
(function(root){
  'use strict';
  const clamp=value=>Math.max(0,Math.min(1,value));
  function create({onUpdate=()=>{},now=()=>performance.now(),requestFrame=callback=>requestAnimationFrame(callback),cancelFrame=id=>cancelAnimationFrame(id)}={}){
    let drawingDuration=20000,colorDuration=500,rate=1,hasColor=false;
    let elapsed=0,started=0,frame=null,running=false;
    const drawingTime=()=>drawingDuration/rate;
    const colorTime=()=>hasColor?colorDuration:0;
    const totalTime=()=>drawingTime()+colorTime();
    function state(){
      const drawing=drawingTime(),color=colorTime(),total=totalTime();
      return {elapsed,drawingDuration:drawing,colorDuration:color,totalDuration:total,rate,running,
        progress:clamp(elapsed/total),drawingProgress:clamp(elapsed/drawing),
        colorProgress:hasColor?(color?clamp((elapsed-drawing)/color):Number(elapsed>=drawing)):0,
        phase:elapsed>=total?'finished':elapsed>=drawing?'color':'drawing'};
    }
    const emit=()=>onUpdate(state());
    function sample(){if(running)elapsed=Math.min(totalTime(),Math.max(0,now()-started));}
    function halt(){if(frame!==null)cancelFrame(frame);frame=null;running=false;}
    function tick(time){
      frame=null;if(!running)return;
      elapsed=Math.min(totalTime(),Math.max(0,time-started));
      if(elapsed>=totalTime())running=false;
      emit();if(running)frame=requestFrame(tick);
    }
    function play(){
      if(running)return;
      if(elapsed>=totalTime())elapsed=0;
      started=now()-elapsed;running=true;emit();frame=requestFrame(tick);
    }
    function pause(){sample();halt();emit();}
    function seek(milliseconds){
      if(!Number.isFinite(milliseconds))return;
      elapsed=Math.max(0,Math.min(totalTime(),milliseconds));
      if(elapsed>=totalTime())halt();else if(running)started=now()-elapsed;
      emit();
    }
    function restart(autoplay=true){halt();elapsed=0;emit();if(autoplay)play();}
    function configure(changes){
      for(const key of ['drawingDuration','rate','colorDuration'])if(key in changes&&(!Number.isFinite(changes[key])||changes[key]<(key==='colorDuration'?0:Number.EPSILON)))throw new RangeError(`Invalid ${key}`);
      sample();const previous=state(),resume=running;halt();
      drawingDuration=changes.drawingDuration??drawingDuration;
      colorDuration=changes.colorDuration??colorDuration;
      rate=changes.rate??rate;hasColor=changes.hasColor??hasColor;
      elapsed=previous.phase==='drawing'?previous.drawingProgress*drawingTime():drawingTime()+previous.colorProgress*colorTime();
      if(previous.phase==='finished')elapsed=totalTime();
      emit();if(resume&&elapsed<totalTime())play();
    }
    return {state,configure,play,pause,seek,restart,dispose:halt};
  }
  root.AnimationTimeline={create};
  if(typeof module!=='undefined')module.exports=root.AnimationTimeline;
})(globalThis);
