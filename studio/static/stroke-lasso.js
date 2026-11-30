/* Freehand SVG gesture controller; selection is committed only on pointerup. */
(function(root,factory){const selection=typeof module==='object'&&module.exports?require('./stroke-selection.js'):root.StrokeSelection;const api=factory(selection);if(typeof module==='object'&&module.exports)module.exports=api;else root.StrokeLasso=api;})(globalThis,S=>{
  'use strict';
  function attach(options){
    const {surface}=options,doc=surface.ownerDocument;
    const request=options.requestFrame||requestAnimationFrame,cancelFrame=options.cancelFrame||cancelAnimationFrame;
    const outline=doc.createElementNS('http://www.w3.org/2000/svg','path');outline.setAttribute('class','editor-lasso-outline');outline.setAttribute('fill-rule','evenodd');outline.setAttribute('pointer-events','none');
    let gesture=null,frame=null;
    function point(event){if(options.point)return options.point(event);const p=surface.createSVGPoint();p.x=event.clientX;p.y=event.clientY;const matrix=surface.getScreenCTM();if(!matrix)return null;const q=p.matrixTransform(matrix.inverse());return [q.x,q.y];}
    function valid(){return gesture&&options.active()&&gesture.token===options.token();}
    function append(event){const p=point(event);if(!p)return;const points=gesture.points,previous=points.at(-1),spacing=2*surface.viewBox.baseVal.width/Math.max(1,surface.getBoundingClientRect().width);if(Math.hypot(p[0]-previous[0],p[1]-previous[1])>=spacing){if(points.length>=512)gesture.points=points.filter((_,i)=>i%2===0);gesture.points.push(p);}}
    function preview(){frame=null;if(!valid()){cancel();return;}const points=gesture.points;outline.setAttribute('d',points.map((p,i)=>`${i?'L':'M'} ${p.join(' ')}`).join(' ')+' Z');const hits=S.select(gesture.geometry,points,gesture.criterion);options.preview(S.combine(gesture.before,hits,gesture.operation));}
    function cancel(){
      if(frame!==null){cancelFrame(frame);frame=null;}
      const previous=gesture;gesture=null;outline.remove();options.preview(null);
      if(previous&&surface.hasPointerCapture(previous.pointerId))surface.releasePointerCapture(previous.pointerId);
    }
    surface.addEventListener('pointerdown',event=>{
      if(gesture||event.button!==0||!options.active())return;
      const p=point(event);if(!p)return;
      event.preventDefault();event.stopPropagation();
      gesture={pointerId:event.pointerId,points:[p],geometry:options.geometry(),before:[...options.selection()],token:options.token(),criterion:options.criterion(),operation:event.altKey?'remove':event.shiftKey?'add':options.operation()};
      surface.append(outline);surface.setPointerCapture(event.pointerId);
    });
    surface.addEventListener('pointermove',event=>{
      if(!gesture||event.pointerId!==gesture.pointerId)return;if(!valid()){cancel();return;}
      event.preventDefault();const events=event.getCoalescedEvents?.();for(const sample of events?.length?events:[event])append(sample);
      if(frame===null)frame=request(preview);
    });
    surface.addEventListener('pointerup',event=>{
      if(!gesture||event.pointerId!==gesture.pointerId)return;
      event.preventDefault();event.stopPropagation();if(!valid()){cancel();return;}append(event);
      const previous=gesture,validShape=S.validPolygon(previous.points);
      const chosen=validShape?S.combine(previous.before,S.select(previous.geometry,previous.points,previous.criterion),previous.operation):null;
      cancel();if(chosen)options.commit(chosen);
    });
    for(const name of ['pointercancel','lostpointercapture'])surface.addEventListener(name,event=>{if(gesture&&event.pointerId===gesture.pointerId)cancel();});
    doc.addEventListener('keydown',event=>{if(gesture&&['Escape','Space'].includes(event.code)){if(event.code==='Escape'){event.preventDefault();event.stopPropagation();}cancel();}},true);
    return {cancel,isActive:()=>Boolean(gesture)};
  }
  return {attach};
});
