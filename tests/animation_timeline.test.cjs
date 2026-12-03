const {test}=require('node:test');
const assert=require('node:assert/strict');
const {create}=require('../studio/static/animation-timeline.js');
function fixture(){
  let now=0,id=0;const frames=new Map(),updates=[];
  const timeline=create({now:()=>now,requestFrame:f=>{frames.set(++id,f);return id;},cancelFrame:id=>frames.delete(id),onUpdate:s=>updates.push(s)});
  return {timeline,frames,updates,tick(t){now=t;const jobs=[...frames.values()];frames.clear();for(const f of jobs)f(t);}};
}
test('clock runs without DOM and keeps drawing and color times separate at every speed',()=>{
  for(const rate of [1,2,3,5]){
    const f=fixture(),t=f.timeline;t.configure({drawingDuration:3000,rate,colorDuration:500,hasColor:true});t.play();
    f.tick(3000/rate);assert.equal(t.state().drawingProgress,1);assert.equal(t.state().colorProgress,0);
    f.tick(3000/rate+250);assert.equal(t.state().colorProgress,.5);
    f.tick(3000/rate+500);assert.equal(t.state().phase,'finished');assert.equal(f.frames.size,0);
  }
});
test('changing timing preserves the current phase and its progress',()=>{
  const f=fixture(),t=f.timeline;t.configure({drawingDuration:1000,hasColor:true});t.play();f.tick(1250);
  t.configure({rate:5,colorDuration:1000});assert.equal(t.state().drawingProgress,1);assert.equal(t.state().colorProgress,.5);
  f.tick(1750);assert.equal(t.state().phase,'finished');
});
test('a zero-second fade reveals color exactly at the last stroke',()=>{
  const f=fixture(),t=f.timeline;t.configure({drawingDuration:1000,colorDuration:0,hasColor:true});t.play();
  f.tick(999);assert.equal(t.state().colorProgress,0);f.tick(1000);assert.equal(t.state().colorProgress,1);assert.equal(t.state().phase,'finished');
});
test('seeking and disposing never leave a second playback loop running',()=>{
  const f=fixture(),t=f.timeline;t.play();t.play();assert.equal(f.frames.size,1);
  t.seek(10000);f.tick(500);assert.equal(t.state().elapsed,10500);
  t.pause();f.tick(1000);assert.equal(t.state().elapsed,10500);assert.equal(f.frames.size,0);
  t.restart();assert.equal(f.frames.size,1);t.dispose();assert.equal(f.frames.size,0);
});
