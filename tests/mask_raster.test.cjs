const {test}=require('node:test');
const assert=require('node:assert/strict');
const fixtures=require('./fixtures/mask-brush.json');
const Raster=require('../studio/static/mask-raster.js');

for(const fixture of fixtures)test(fixture.name,()=>{
  const {width,height,edits,rows}=fixture,base=new Uint8Array(width*height);
  const mask=Raster.apply(base,width,height,edits);
  assert.deepEqual(Array.from(mask),rows.join('').split('').map(Number));
  assert.ok(base.every(x=>x===0),'apply must not mutate its source');
});

test('dirty rectangle clips the brush and leaves distant pixels unchanged',()=>{
  const mask=new Uint8Array(100);
  const bounds=Raster.paint(mask,10,10,{mode:'add',size:2,points:[[0,0],[3.5,0]]});
  assert.deepEqual(bounds,{x:0,y:0,width:5,height:1});
  assert.equal(mask[0],1);assert.equal(mask[99],0);
});

test('invalid gestures cannot partially modify a mask',()=>{
  const mask=new Uint8Array(100);
  for(const edit of [
    {mode:'paint',size:2,points:[[1,1]]},
    {mode:'add',size:0,points:[[1,1]]},
    {mode:'add',size:257,points:[[1,1]]},
    {mode:'add',size:2,points:[[1,1],[NaN,1]]},
    {mode:'add',size:2,points:[[11,1]]}
  ]){assert.throws(()=>Raster.paint(mask,10,10,edit));assert.ok(mask.every(x=>x===0));}
});

test('local preview appends edits, rebuilds undo and discards a cancelled gesture',()=>{
  const base=new Uint8Array(100);base[55]=1;
  const preview=new Raster.Preview(10,10,base);
  const add={mode:'add',size:1,points:[[2.5,2.5]]};
  const erase={mode:'remove',size:1,points:[[5.5,5.5]]};
  preview.render([]);const dirty=preview.render([add]);
  assert.ok(dirty.width<10&&dirty.height<10,'appending only invalidates the brush area');
  preview.render([add,erase]);assert.equal(preview.pixels[55],0);assert.equal(preview.pixels[22],1);
  preview.render([add]);assert.equal(preview.pixels[55],1,'undo restores the original ink');
  preview.paint(erase);assert.equal(preview.pixels[55],0);
  preview.render([add],true);assert.equal(preview.pixels[55],1,'cancel restores committed edits');
  preview.render([]);assert.equal(preview.pixels[22],0);assert.equal(base[55],1);
});

test('committing a tiny drag clears transient fallback pixels outside the final capsule',()=>{
  const preview=new Raster.Preview(3,3,new Uint8Array(9));preview.render([]);
  preview.paint({mode:'add',size:1,points:[[1,1]]});
  preview.paint({mode:'add',size:1,points:[[1,1],[0,1.5]]});
  preview.render([{mode:'add',size:1,points:[[1,1],[0,1.5]]}]);
  assert.deepEqual(Array.from(preview.pixels),[0,0,0,1,0,0,0,0,0]);
});

test('a second pointer cannot replace an active brush gesture',()=>{
  const vm=require('node:vm'),fs=require('node:fs');
  const source=fs.readFileSync(require('node:path').join(__dirname,'../studio/static/studio-editor.js'),'utf8');
  const handlers={};let captures=0;
  const first={pointerId:1,mode:'add',size:3,points:[[1,1]]};
  const context=vm.createContext({painting:first,mode:'mask',tool:'add',maskLoaded:true,maskImageRequest:0,
    $:s=>s==='#processing-dialog'?{open:false}:{value:'3'},cancelLiveMask(){},imagePoint:()=>[5,5],paintSegment(){},
    maskCanvas:{addEventListener:(name,fn)=>handlers[name]=fn,setPointerCapture(){captures++;}}});
  vm.runInContext(source.slice(source.indexOf("  maskCanvas.addEventListener('pointerdown'"),source.indexOf("  maskCanvas.addEventListener('pointermove'")),context);
  handlers.pointerdown({button:0,pointerId:2,preventDefault(){},stopPropagation(){}});
  assert.equal(context.painting,first);assert.equal(captures,0);
});
