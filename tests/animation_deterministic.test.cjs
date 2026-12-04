const {test}=require('node:test');
const assert=require('node:assert/strict');
const T=require('../studio/static/animation-timeline.js');
test('pure evaluation handles holds, drawing rate, color, boundaries and arbitrary order',()=>{
 const config={drawingDuration:2000,rate:2,colorDuration:500,initialHold:200,finalHold:300,hasColor:true};
 assert.equal(T.durations(config).totalDuration,2000);
 assert.equal(T.evaluate(config,0).phase,'initialHold');assert.equal(T.evaluate(config,200).drawingProgress,0);
 assert.equal(T.evaluate(config,700).drawingProgress,.5);assert.equal(T.evaluate(config,1200).colorProgress,0);
 assert.equal(T.evaluate(config,1450).colorProgress,.5);assert.equal(T.evaluate(config,1700).phase,'finalHold');
 assert.equal(T.evaluate(config,2000).phase,'finished');assert.equal(T.evaluate(config,2000).colorProgress,1);
 const first=T.evaluate(config,800);T.evaluate(config,1700);assert.deepEqual(T.evaluate(config,800),first);
 assert.equal(T.evaluate({...config,hasColor:false},1600).colorProgress,0);
 assert.equal(T.evaluate({...config,colorDuration:0},1200).colorProgress,1);
});
test('frame budgets are exact and expose endpoint and quantization policy',()=>{
 for(const fps of [24,25,30,60]){const s=T.schedule({drawingDuration:20000},fps);assert.equal(s.count,20*fps);assert.equal(s.frame(0).time,0);assert.equal(s.frame(s.count-1).time,20000);assert.equal(s.encodedDuration,20000);}
 const s=T.schedule({drawingDuration:1001},24);assert.equal(s.count,24);assert.equal(s.encodedDuration,1000);assert.equal(s.quantizationError,-1);assert.throws(()=>s.frame(24));assert.throws(()=>T.schedule({},29));
});
