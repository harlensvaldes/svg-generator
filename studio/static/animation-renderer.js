/* Render normalized playback progress into an SVG and a separate color layer. */
(function(root){
  'use strict';
  const ns='http://www.w3.org/2000/svg';
  function create({drawing,color,hand,stage,handHeight}){
    let items=[],total=0,viewBox=[0,0,1,1];
    function clear(){items=[];total=0;drawing.replaceChildren();color.style.opacity='0';hand.hidden=true;}
    function load(source){
      clear();const parsed=new DOMParser().parseFromString(source,'image/svg+xml');
      const box=parsed.documentElement.getAttribute('viewBox');
      viewBox=(box||'').trim().split(/[\s,]+/).map(Number);
      if(viewBox.length!==4||!viewBox.every(Number.isFinite)||viewBox[2]<=0||viewBox[3]<=0)throw new Error('El dibujo no tiene dimensiones válidas.');
      drawing.setAttribute('viewBox',box);
      for(const path of parsed.querySelectorAll('path')){
        const copy=document.createElementNS(ns,'path');
        for(const name of ['d','fill','stroke','stroke-width','stroke-linecap','stroke-linejoin'])if(path.hasAttribute(name))copy.setAttribute(name,path.getAttribute(name));
        drawing.append(copy);const length=copy.getTotalLength(),span=Math.max(length,.001);
        copy.style.visibility='hidden';copy.style.strokeDasharray=length?`${length} ${length}`:'none';copy.style.strokeDashoffset=length;
        items.push({path:copy,length,span});total+=span;
      }
      if(!total)throw new Error('No hay trazos para animar.');
    }
    function render({drawingProgress,colorProgress},{enabled=false,size=100}={}){
      let remaining=total*drawingProgress,active=null;
      for(const item of items){
        const fraction=drawingProgress>=1?1:Math.max(0,Math.min(1,remaining/item.span));
        if(fraction>0&&fraction<1)active={path:item.path,distance:item.length*fraction};
        item.path.style.visibility=fraction>0?'visible':'hidden';item.path.style.strokeDashoffset=item.length*(1-fraction);remaining-=item.span;
      }
      color.style.opacity=String(colorProgress);hand.hidden=!active||!enabled;
      if(!hand.hidden){
        const point=active.path.getPointAtLength(active.distance),rect=stage.getBoundingClientRect();
        const scale=Math.min(rect.width/viewBox[2],rect.height/viewBox[3]),height=viewBox[3]*scale;
        hand.style.left=`${(rect.width-viewBox[2]*scale)/2+(point.x-viewBox[0])*scale}px`;
        hand.style.top=`${(rect.height-height)/2+(point.y-viewBox[1])*scale}px`;
        hand.style.height=`${handHeight?handHeight(height,rect.height,1,size):height*1.1*size/100}px`;
      }
    }
    return {load,render,clear};
  }
  root.AnimationRenderer={create};
})(globalThis);
