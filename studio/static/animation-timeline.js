/* Playback clock and phases, independent of the DOM or any artwork renderer. */
(function(root){
  'use strict';
  const clamp=value=>Math.max(0,Math.min(1,value));
  function durations(config={}){
    const drawingDuration=config.drawingDuration??20000,rate=config.rate??1,colorDuration=config.colorDuration??500,initialHold=config.initialHold??0,finalHold=config.finalHold??0,hasColor=Boolean(config.hasColor);
    for(const [key,value] of Object.entries({drawingDuration,rate,colorDuration,initialHold,finalHold}))if(!Number.isFinite(value)||value<(key==='drawingDuration'||key==='rate'?Number.EPSILON:0))throw new RangeError(`Invalid ${key}`);
    const drawing=drawingDuration/rate,color=hasColor?colorDuration:0,total=initialHold+drawing+color+finalHold;
    if(!Number.isFinite(drawing)||!Number.isFinite(total))throw new RangeError('Invalid total duration');
    return {drawingDuration:drawing,colorDuration:color,initialHold,finalHold,totalDuration:total,rate,hasColor};
  }
  function evaluate(config,time){
    if(!Number.isFinite(time))throw new RangeError('Invalid time');
    const d=durations(config),elapsed=Math.max(0,Math.min(d.totalDuration,time)),drawTime=elapsed-d.initialHold,drawEnd=d.initialHold+d.drawingDuration,colorEnd=drawEnd+d.colorDuration;
    return {...d,elapsed,progress:clamp(elapsed/d.totalDuration),drawingProgress:clamp(drawTime/d.drawingDuration),colorProgress:d.hasColor?(d.colorDuration?clamp((elapsed-drawEnd)/d.colorDuration):Number(elapsed>=drawEnd)):0,
      phase:elapsed>=d.totalDuration?'finished':elapsed<d.initialHold?'initialHold':elapsed<drawEnd?'drawing':elapsed<colorEnd?'color':'finalHold'};
  }
  function schedule(config,fps){
    if(![24,25,30,60].includes(fps))throw new RangeError('Invalid FPS');
    const total=durations(config).totalDuration,count=Math.max(1,Math.round(total*fps/1000));if(!Number.isSafeInteger(count))throw new RangeError('Frame count too large');
    return {fps,count,requestedDuration:total,encodedDuration:count*1000/fps,quantizationError:count*1000/fps-total,
      frame(index){if(!Number.isInteger(index)||index<0||index>=count)throw new RangeError('Invalid frame');return {index,pts:index*1000/fps,time:index===count-1?total:Math.min(total,index*1000/fps)};}};
  }
  function create({onUpdate=()=>{},now=()=>performance.now(),requestFrame=callback=>requestAnimationFrame(callback),cancelFrame=id=>cancelAnimationFrame(id)}={}){
    let drawingDuration=20000,colorDuration=500,rate=1,hasColor=false;
    let elapsed=0,started=0,frame=null,running=false;
    const drawingTime=()=>drawingDuration/rate;
    const colorTime=()=>hasColor?colorDuration:0;
    const totalTime=()=>drawingTime()+colorTime();
    function state(){
      const {hasColor:_hasColor,initialHold:_initialHold,finalHold:_finalHold,...value}=evaluate({drawingDuration,colorDuration,rate,hasColor},elapsed);
      return {...value,running};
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
  root.AnimationTimeline={create,evaluate,durations,schedule};
  if(typeof module!=='undefined')module.exports=root.AnimationTimeline;
})(globalThis);
