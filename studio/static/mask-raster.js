/* Binary capsule rasterization shared with svg_generator/mask_edits.py. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.MaskRaster=api;})(globalThis,()=>{
  'use strict';
  function validate(mask,width,height,edit){
    if(!Number.isInteger(width)||!Number.isInteger(height)||width<1||height<1||mask.length!==width*height)throw new Error('Las dimensiones de la máscara no son válidas.');
    if(!edit||!['add','remove'].includes(edit.mode)||!Number.isFinite(edit.size)||edit.size<1||edit.size>256||!Array.isArray(edit.points)||!edit.points.length||edit.points.length>200000)throw new Error('El pincel de tinta no es válido.');
    for(const point of edit.points)if(!Array.isArray(point)||point.length!==2||!point.every(Number.isFinite)||point[0]<0||point[0]>width||point[1]<0||point[1]>height)throw new Error('Las coordenadas del pincel no son válidas.');
  }
  function paint(mask,width,height,edit){
    validate(mask,width,height,edit);
    const radius=edit.size/2,r2=radius*radius,value=edit.mode==='add'?1:0,points=edit.points;
    let left=width,top=height,right=0,bottom=0;
    for(let i=0;i<Math.max(1,points.length-1);i++){
      const a=points[i],b=points[Math.min(i+1,points.length-1)],dx=b[0]-a[0],dy=b[1]-a[1],length=dx*dx+dy*dy;
      const x0=Math.max(0,Math.floor(Math.min(a[0],b[0])-radius)),y0=Math.max(0,Math.floor(Math.min(a[1],b[1])-radius));
      const x1=Math.min(width,Math.ceil(Math.max(a[0],b[0])+radius)),y1=Math.min(height,Math.ceil(Math.max(a[1],b[1])+radius));
      left=Math.min(left,x0);top=Math.min(top,y0);right=Math.max(right,x1);bottom=Math.max(bottom,y1);
      let covered=false;
      for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){
        const px=x+.5-a[0],py=y+.5-a[1],t=length?Math.max(0,Math.min(1,(px*dx+py*dy)/length)):0;
        const ex=px-t*dx,ey=py-t*dy;
        if(ex*ex+ey*ey<=r2){mask[y*width+x]=value;covered=true;}
      }
      // A tiny tap between pixel centers still affects its containing pixel.
      if(!covered)mask[Math.min(height-1,Math.floor(b[1]))*width+Math.min(width-1,Math.floor(b[0]))]=value;
    }
    return right>left&&bottom>top?{x:left,y:top,width:right-left,height:bottom-top}:null;
  }
  function apply(mask,width,height,edits){
    if(!Array.isArray(edits)||edits.length>2000||edits.reduce((n,e)=>n+(e?.points?.length||0),0)>200000)throw new Error('Las correcciones de tinta no son válidas.');
    const result=new Uint8Array(mask);
    for(const edit of edits)paint(result,width,height,edit);
    return result;
  }
  function union(a,b){
    if(!a)return b;if(!b)return a;
    const x=Math.min(a.x,b.x),y=Math.min(a.y,b.y);
    return {x,y,width:Math.max(a.x+a.width,b.x+b.width)-x,height:Math.max(a.y+a.height,b.y+b.height)-y};
  }
  class Preview {
    constructor(width,height,base){
      this.width=width;this.height=height;this.base=new Uint8Array(base);this.pixels=new Uint8Array(base);this.committed=new Uint8Array(base);this.signatures=[];this.rendered=false;this.transient=null;
    }
    paint(edit){const dirty=paint(this.pixels,this.width,this.height,edit);this.transient=union(this.transient,dirty);return dirty;}
    copyRegion(source,target,bounds){
      if(!bounds)return;
      for(let y=bounds.y;y<bounds.y+bounds.height;y++){
        const start=y*this.width+bounds.x;target.set(source.subarray(start,start+bounds.width),start);
      }
    }
    render(edits,force=false){
      const signatures=edits.map(edit=>JSON.stringify(edit));
      const append=!force&&this.rendered&&signatures.length>=this.signatures.length&&this.signatures.every((s,i)=>s===signatures[i]);
      let dirty=append?this.transient:{x:0,y:0,width:this.width,height:this.height};
      if(append)this.copyRegion(this.committed,this.pixels,this.transient);
      else this.pixels.set(this.base);
      for(let i=append?this.signatures.length:0;i<edits.length;i++){
        dirty=union(dirty,paint(this.pixels,this.width,this.height,edits[i]));
      }
      this.copyRegion(this.pixels,this.committed,dirty);this.transient=null;
      this.signatures=signatures;this.rendered=true;return dirty;
    }
  }
  return {paint,apply,Preview};
});
