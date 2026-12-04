/* One deterministic schedule shared by SVG playback and Canvas export. */
(function(root){
  'use strict';
  const ns='http://www.w3.org/2000/svg',clamp=x=>Math.max(0,Math.min(1,Number(x)||0));
  function prepare(items,{microstrokes='draw',passesById={}}={}){
    const spans=items.map(item=>Math.max(item.length,.001));
    const micro=items.map(item=>microstrokes==='reveal'&&passesById[item.id]==='micro');
    const allMicro=items.length>0&&micro.every(Boolean);
    const weights=spans.map((span,i)=>micro[i]&&!allMicro?0:span);
    const total=weights.reduce((a,b)=>a+b,0);let cursor=0;
    const starts=weights.map(span=>{const start=cursor;cursor+=span;return start;});
    return {sample(progress){
      const p=clamp(progress),distance=p*total;let active=null;
      const fractions=items.map((item,index)=>{
        const fraction=p>=1?1:micro[index]?(distance>=starts[index]?1:0):clamp((distance-starts[index])/weights[index]);
        if(fraction>0&&fraction<1)active={index,distance:item.length*fraction};
        return fraction;
      });
      return {fractions,active};
    }};
  }
  function create({drawing,color,hand,stage,handHeight,relativeHand=false}){
    let items=[],plan=prepare([]),planKey='',viewBox=[0,0,1,1];
    function clear(){items=[];plan=prepare([]);planKey='';drawing.replaceChildren();color.style.opacity='0';hand.hidden=true;}
    function configure(options={}){const key=JSON.stringify([options.microstrokes||'draw',items.map(item=>options.passesById?.[item.id])]);if(key!==planKey){plan=prepare(items,options);planKey=key;}}
    function load(source,options={}){
      clear();const parsed=new DOMParser().parseFromString(source,'image/svg+xml');
      const box=parsed.documentElement.getAttribute('viewBox');viewBox=(box||'').trim().split(/[\s,]+/).map(Number);
      if(viewBox.length!==4||!viewBox.every(Number.isFinite)||viewBox[2]<=0||viewBox[3]<=0)throw new Error('El dibujo no tiene dimensiones válidas.');
      drawing.setAttribute('viewBox',box);
      for(const path of parsed.querySelectorAll('path')){
        const copy=document.createElementNS(ns,'path');
        for(const name of ['id','d','fill','stroke','stroke-width','stroke-linecap','stroke-linejoin'])if(path.hasAttribute(name))copy.setAttribute(name,path.getAttribute(name));
        drawing.append(copy);const length=copy.getTotalLength();
        copy.style.visibility='hidden';copy.style.strokeDasharray=length?`${length} ${length}`:'none';copy.style.strokeDashoffset=length;
        items.push({id:path.getAttribute('id'),path:copy,length});
      }
      if(!items.length)throw new Error('No hay trazos para animar.');configure(options);
    }
    function render({drawingProgress,colorProgress=0},{enabled=false,size=100}={}){
      const state=plan.sample(drawingProgress);
      items.forEach((item,i)=>{const f=state.fractions[i];item.path.style.visibility=f>0?'visible':'hidden';item.path.style.strokeDashoffset=item.length*(1-f);});
      color.style.opacity=String(colorProgress);hand.hidden=!state.active||!enabled;hand.classList?.toggle('hidden',hand.hidden);
      if(!hand.hidden){
        const active=state.active,point=items[active.index].path.getPointAtLength(active.distance);
        if(relativeHand){hand.style.left=`${(point.x-viewBox[0])/viewBox[2]*100}%`;hand.style.top=`${(point.y-viewBox[1])/viewBox[3]*100}%`;}
        else{const rect=stage.getBoundingClientRect(),scale=Math.min(rect.width/viewBox[2],rect.height/viewBox[3]),height=viewBox[3]*scale;
          hand.style.left=`${(rect.width-viewBox[2]*scale)/2+(point.x-viewBox[0])*scale}px`;hand.style.top=`${(rect.height-height)/2+(point.y-viewBox[1])*scale}px`;
          hand.style.height=`${handHeight?handHeight(height,rect.height,1,size):height*1.1*size/100}px`;}
      }
      return state;
    }
    return {load,configure,render,clear};
  }
  function createCanvas({svg,width,height,includeHand=false,hand,size=100,colorImage=null,microstrokes='draw',passesById={}}){
    const box=svg.viewBox.baseVal,canvas=document.createElement('canvas'),completed=document.createElement('canvas');
    canvas.width=completed.width=width;canvas.height=completed.height=height;
    const ctx=canvas.getContext('2d'),base=completed.getContext('2d'),scale=Math.min(width/box.width,height/box.height);
    const x=(width-box.width*scale)/2,y=(height-box.height*scale)/2;
    const paths=[...svg.querySelectorAll('path')].map(element=>({id:element.getAttribute('id'),element,length:element.getTotalLength(),shape:new Path2D(element.getAttribute('d')),
      color:element.getAttribute('stroke')||'#000',width:Number(element.getAttribute('stroke-width'))||1,cap:element.getAttribute('stroke-linecap')||'butt',join:element.getAttribute('stroke-linejoin')||'miter'}));
    if(!paths.length)throw new Error('No hay trazos para exportar.');
    if(includeHand&&(!hand.complete||!hand.naturalWidth))throw new Error('No se pudo cargar la imagen de la mano.');
    const plan=prepare(paths,{microstrokes,passesById}),handHeight=height*1.1*size/100,handWidth=includeHand?handHeight*hand.naturalWidth/hand.naturalHeight:0;
    return {canvas,draw(progress,colorOpacity=0){
      const state=plan.sample(progress);
      base.setTransform(1,0,0,1,0,0);base.clearRect(0,0,width,height);base.setTransform(scale,0,0,scale,x-box.x*scale,y-box.y*scale);
      paths.forEach((item,i)=>{const f=state.fractions[i];if(f<=0)return;base.strokeStyle=item.color;base.lineWidth=item.width;base.lineCap=item.cap;base.lineJoin=item.join;
        base.setLineDash(f<1&&item.length?[item.length,item.length]:[]);base.lineDashOffset=item.length*(1-f);base.stroke(item.shape);});
      base.setLineDash([]);base.lineDashOffset=0;
      ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,width,height);ctx.fillStyle='#fff';ctx.fillRect(0,0,width,height);
      if(colorImage&&colorOpacity>0){ctx.save();ctx.globalAlpha=clamp(colorOpacity);ctx.drawImage(colorImage,x,y,box.width*scale,box.height*scale);ctx.restore();}
      ctx.drawImage(completed,0,0);
      if(includeHand&&state.active){const point=paths[state.active.index].element.getPointAtLength(state.active.distance);ctx.drawImage(hand,x+(point.x-box.x)*scale-handWidth*.0906,y+(point.y-box.y)*scale-handHeight*.0466,handWidth,handHeight);}
      return state;
    }};
  }
  const api={prepare,create,createCanvas};if(typeof module==='object'&&module.exports)module.exports=api;else root.AnimationRenderer=api;
})(globalThis);
