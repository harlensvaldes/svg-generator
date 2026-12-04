/* Inspector adapter. Geometry, inventory, filtering and labels belong to the
   shared toolkit. Explicit deletion uses only the guarded document facade. */
(function(root,factory){
  const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.StrokeInspector=api;
})(globalThis,()=>{
  'use strict';
  function createReader(kit,source){
    let cached=null,builds=0;
    return {get builds(){return builds;},read(){
      try{
        for(let attempt=0;attempt<2;attempt++){
          const snapshot=kit.project.read(source(),{type:'activo',label:'Documento vigente del Studio'});
          const fingerprint=snapshot.fingerprint?.value;
          const inventory=cached?.snapshot.fingerprint.value===fingerprint?cached:kit.inspector.inspect(snapshot);
          if(inventory!==cached)builds++;
          if(!inventory.validation.ok)throw new Error(inventory.validation.error);
          if(fingerprint===kit.canonical.fingerprint(source()).value){cached=inventory;return inventory;}
        }
        throw new Error('No se obtuvo una captura coherente tras dos intentos. Vuelve a intentar.');
      }catch(error){cached=null;throw error;}
    }};
  }
  // Presentation only: one host for the existing diagnostic/edit workflows.
  function createToolsCard(zone,toolbar){
    const card=document.createElement('aside');card.id='editor-stroke-tools';card.className='editor-stroke-tools-card';card.hidden=true;
    card.setAttribute('aria-label','Diagnóstico y edición de trazos');
    card.innerHTML=`<header class="stroke-tools-header"><button type="button" class="stroke-tools-handle" aria-label="Mover tarjeta de diagnóstico y edición" title="Arrastra para mover; usa las flechas con el teclado"><span aria-hidden="true">⠿</span><strong>Diagnóstico y edición</strong></button><button type="button" class="stroke-tools-close" aria-label="Cerrar tarjeta de trazos" title="Cerrar">×</button></header>
      <nav class="stroke-tools-tabs" role="tablist" aria-label="Herramientas de trazos"></nav><div class="stroke-tools-body"></div>`;
    const launcher=document.createElement('button');launcher.type='button';launcher.id='editor-stroke-tools-toggle';launcher.textContent='Diagnóstico y edición';launcher.hidden=true;
    launcher.setAttribute('aria-controls',card.id);launcher.setAttribute('aria-expanded','false');toolbar.append(launcher);zone.append(card);
    const handle=card.querySelector('.stroke-tools-handle'),tabs=card.querySelector('.stroke-tools-tabs'),body=card.querySelector('.stroke-tools-body'),sections=new Map();
    let activeTab='merge',opened=false,available=false,position=null,drag=null;
    function place(x,y){
      position={x:Math.max(0,Math.min(x,zone.clientWidth-card.offsetWidth)),y:Math.max(0,Math.min(y,zone.clientHeight-card.offsetHeight))};
      Object.assign(card.style,{left:position.x+'px',top:position.y+'px',right:'auto'});
    }
    function location(){const a=card.getBoundingClientRect(),b=zone.getBoundingClientRect();return {x:a.left-b.left-zone.clientLeft,y:a.top-b.top-zone.clientTop};}
    function choose(name,focus=false){activeTab=name;for(const [id,item]of sections){const selected=id===name;item.tab.setAttribute('aria-selected',String(selected));item.tab.tabIndex=selected?0:-1;item.content.hidden=!selected;if(selected&&focus)item.tab.focus();}}
    function sync(enabled){available=enabled;launcher.hidden=!enabled;card.hidden=!opened||!enabled;launcher.setAttribute('aria-expanded',String(!card.hidden));if(!card.hidden){if(position)place(position.x,position.y);else place(Math.max(12,zone.clientWidth-card.offsetWidth-16),16);}}
    function close(){opened=false;sync(available);launcher.focus();}
    function show(name=activeTab){choose(name);opened=true;sync(available);if(!card.hidden)sections.get(name).tab.focus();}
    launcher.onclick=()=>card.hidden?show():close();card.querySelector('.stroke-tools-close').onclick=close;
    handle.addEventListener('pointerdown',event=>{if(event.button!==0)return;event.preventDefault();const p=location();drag={id:event.pointerId,x:event.clientX,y:event.clientY,p};handle.setPointerCapture(event.pointerId);handle.classList.add('is-dragging');});
    handle.addEventListener('pointermove',event=>{if(drag?.id===event.pointerId)place(drag.p.x+event.clientX-drag.x,drag.p.y+event.clientY-drag.y);});
    const stop=event=>{if(drag?.id===event.pointerId){drag=null;handle.classList.remove('is-dragging');}};
    for(const name of ['pointerup','pointercancel','lostpointercapture'])handle.addEventListener(name,stop);
    handle.addEventListener('keydown',event=>{const direction={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[event.key];if(!direction)return;event.preventDefault();event.stopPropagation();const p=location(),step=event.shiftKey?30:10;place(p.x+direction[0]*step,p.y+direction[1]*step);});
    card.addEventListener('keydown',event=>{if(event.key==='Escape'){event.preventDefault();close();}});
    card.addEventListener('wheel',event=>event.stopPropagation(),{passive:true});
    const resize=new ResizeObserver(()=>{if(position&&!card.hidden)place(position.x,position.y);});resize.observe(zone);resize.observe(card);
    return {sync,reset:()=>{opened=false;sync(available);},mount(name,label){
      const tab=document.createElement('button'),content=document.createElement('section');tab.type='button';tab.id='stroke-tools-tab-'+name;tab.textContent=label;tab.setAttribute('role','tab');content.id='stroke-tools-content-'+name;content.setAttribute('role','tabpanel');content.setAttribute('aria-labelledby',tab.id);tab.setAttribute('aria-controls',content.id);tabs.append(tab);body.append(content);sections.set(name,{tab,content});
      tab.onclick=()=>choose(name);tab.addEventListener('keydown',event=>{const keys=[...sections.keys()],i=keys.indexOf(name);let next;if(event.key==='ArrowRight')next=keys[(i+1)%keys.length];else if(event.key==='ArrowLeft')next=keys[(i+keys.length-1)%keys.length];else if(event.key==='Home')next=keys[0];else if(event.key==='End')next=keys.at(-1);else return;event.preventDefault();event.stopPropagation();choose(next,true);});
      choose(activeTab);return content;
    }};
  }
  function attach(o){
    const $=s=>document.querySelector(s),ns='http://www.w3.org/2000/svg';
    const panel=document.createElement('section');panel.id='editor-stroke-inspector';panel.className='editor-inspection';
    panel.setAttribute('aria-label','Inspector de trazos');
    panel.innerHTML=`<fieldset disabled><label for="inspect-id">Buscar ID real</label>
      <div class="inspect-search"><input id="inspect-id" type="search" placeholder="stroke-0001 o 1" autocomplete="off"><button type="button" id="inspect-reset">Quitar filtros</button></div>
      <div class="inspect-filters"><label>Zona<select id="inspect-zone"><option value="">Todas</option></select></label><label>Grupo<select id="inspect-group"><option value="">Todos</option></select></label><label>Pasada<select id="inspect-pass"><option value="">Todas</option><option value="main">Principal</option><option value="detail">Detalles</option><option value="micro">Microdetalle</option></select></label></div>
      <details id="inspect-options"><summary>Inspección visual</summary><div class="inspect-actions"><button type="button" id="inspect-frame">Encuadrar selección</button><button type="button" id="inspect-full">Vista completa</button><label>Resto<select id="inspect-rest"><option value="normal">Normal</option><option value="dim">Atenuar</option><option value="hide">Aislar selección</option></select></label><label><input id="inspect-ids" type="checkbox"> Mostrar IDs</label></div><div id="inspect-label-pages" hidden><button type="button" id="inspect-prev" aria-label="Página anterior de IDs">‹</button><span id="inspect-page"></span><button type="button" id="inspect-next" aria-label="Página siguiente de IDs">›</button></div></details></fieldset>
      <p id="inspect-status" role="status" aria-live="polite">Verificando inspector…</p>`;
    $('#editor-sequence-body').prepend(panel);
    const info=document.createElement('p');info.id='inspect-geometry';info.className='editor-help';$('#editor-selection-properties').append(info);
    let kit=null,reader=null,inventory=null,visible=new Set(),framed=false,page=1,error='',lastFingerprint=null;
    const query=()=>({ids:$('#inspect-id').value.trim()?[$('#inspect-id').value.trim()]:undefined,zones:$('#inspect-zone').value?[$('#inspect-zone').value]:undefined,groups:$('#inspect-group').value?[$('#inspect-group').value]:undefined,passes:$('#inspect-pass').value?[$('#inspect-pass').value]:undefined});
    const filtering=()=>['inspect-id','inspect-zone','inspect-group','inspect-pass'].some(id=>$(`#${id}`).value.trim());
    const selection=()=>new Set(o.selection());
    function options(id,items,all){
      const el=$(`#${id}`),value=el.value;el.replaceChildren(new Option(all,''));
      for(const item of items)el.add(new Option(`${item.name} (${item.count})`,item.id));
      el.value=items.some(item=>item.id===value)?value:'';
    }
    const tools=createToolsCard($('#drop-zone'),$('.editor-comparison'));
    const diagnosticPanel=TrazosDiagnosticPanel.attach(tools.mount('diagnostic','Diagnóstico'),{kit:()=>kit,inventory:()=>inventory,select:ids=>{o.select(ids);framed=true;o.render();}});
    const deletionPanel=TrazosDeletionPanel.attach(tools.mount('deletion','Eliminación'),{selection:()=>[...selection()]});
    const mergePanel=TrazosMergePanel.attach(tools.mount('merge','Fusión'),{selection:()=>[...selection()]});
    for(const host of document.querySelectorAll('#editor-stroke-tools [role=tabpanel]'))host.firstElementChild.open=true;
    function refresh(){
      if(!reader)return;
      try{
        inventory=reader.read();error='';
        if(inventory.snapshot.fingerprint.value!==lastFingerprint){
          options('inspect-zone',inventory.zones,'Todas');options('inspect-group',inventory.groups,'Todos');
          lastFingerprint=inventory.snapshot.fingerprint.value;
        }
        try{visible=new Set(kit.inspector.select(inventory,query()));}catch(e){visible=new Set();error=e.message;}
      }catch(e){inventory=null;visible=new Set();error=`Inspector no disponible: ${e.message}`;}
    }
    function matches(id){return reader?Boolean(inventory)&&visible.has(id):true;}
    function isVisible(id){const chosen=selection();return !o.active()||(matches(id)&&($('#inspect-rest').value!=='hide'||!chosen.size||chosen.has(id)));}
    function updateCount(){
      if(!inventory)return;
      const chosen=selection(),rest=$('#inspect-rest').value;
      const drawn=[...visible].filter(id=>rest!=='hide'||!chosen.size||chosen.has(id));
      $('#editor-sequence-count').textContent=`${inventory.counts.strokes} totales · ${drawn.length} visibles · ${chosen.size} seleccionados`;
    }
    function paint(){
      tools.sync(o.active()&&Boolean(inventory));
      diagnosticPanel.refresh();
      deletionPanel.refresh();mergePanel.refresh();
      if(!reader)return;
      const active=o.active(),chosen=selection(),rest=$('#inspect-rest').value,scoped=active&&(filtering()||(rest!=='normal'&&chosen.size>0)||framed);
      o.surface.parentElement.classList.toggle('editor-inspection-scoped',Boolean(scoped));
      const full=`0 0 ${o.document().width} ${o.document().height}`;
      o.surface.setAttribute('viewBox',full);
      o.surface.querySelector('[data-inspection-labels]')?.remove();
      for(const line of o.surface.querySelectorAll('[data-drawing-id],[data-stroke-id],[data-marker-id]')){
        const id=line.dataset.drawingId||line.dataset.strokeId||line.dataset.markerId;
        const hidden=active&&(!matches(id)||(chosen.size>0&&rest==='hide'&&!chosen.has(id)));
        line.style.display=hidden?'none':'';
        line.style.opacity=active&&chosen.size>0&&rest==='dim'&&!chosen.has(id)?'.12':'';
        // Hit targets follow the inspection scale, not the original full canvas.
      }
      const focused=[...chosen].filter(id=>visible.has(id));
      $('#inspect-frame').disabled=!focused.length;
      $('#inspect-full').disabled=!framed&&rest==='normal'&&!filtering();
      let labelStatus='';
      $('#inspect-label-pages').hidden=!$('#inspect-ids').checked;
      if(active&&inventory&&(framed&&focused.length||$('#inspect-ids').checked)){
        const bounds=o.surface.getBoundingClientRect();
        const viewOptions={focus:focused.length?focused:[...visible],rest:'hide',frame:framed&&focused.length?'focus':undefined,
          labels:$('#inspect-ids').checked?'focus':'none',labelText:'id',markers:'none',perPage:12,page,width:Math.max(200,bounds.width)};
        if(framed&&focused.length){const frame=kit.render.view(inventory,{...viewOptions,labels:'none'}).meta.frame;viewOptions.width=Math.max(200,Math.min(bounds.width,bounds.height*frame[2]/frame[3]));}
        const view=kit.render.view(inventory,viewOptions);
        if(framed&&focused.length)o.surface.setAttribute('viewBox',view.meta.frame.join(' '));
        if($('#inspect-ids').checked){
          const parsed=new DOMParser().parseFromString(view.svg,'image/svg+xml');
          const labels=parsed.querySelector('[data-trazos-labels]');
          if(labels){const overlay=document.createElementNS(ns,'g');overlay.dataset.inspectionLabels='true';overlay.setAttribute('stroke','none');overlay.style.pointerEvents='none';overlay.append(document.importNode(labels,true));o.surface.append(overlay);}
          page=view.meta.labels.page;
          $('#inspect-page').textContent=`IDs ${page}/${view.meta.labels.pages} · ${view.meta.labels.candidates} recorridos`;
          $('#inspect-prev').disabled=page===1;$('#inspect-next').disabled=page===view.meta.labels.pages;
          labelStatus=view.meta.labels.overlapped.length?' Algunas etiquetas próximas se solapan; selecciona menos trazos.':'';
        }
      }
      const vb=o.surface.viewBox.baseVal,width=o.surface.getBoundingClientRect().width;
      if(width)for(const hit of o.surface.querySelectorAll('[data-stroke-id]')){const stroke=inventory?.strokes.find(s=>s.id===hit.dataset.strokeId);if(stroke)hit.setAttribute('stroke-width',Math.max(stroke.width,10*vb.width/width));}
      if(width)for(const marker of o.surface.querySelectorAll('[data-marker-id]')){
        const stroke=inventory?.strokes.find(s=>s.id===marker.dataset.markerId),point=marker.tagName==='circle'?stroke?.geometry?.start:stroke?.geometry?.end;
        if(!point)continue;
        const fitted=Math.min(width,o.surface.getBoundingClientRect().height*vb.width/vb.height),scale=(vb.width/fitted)/(o.document().width/width);
        marker.setAttribute('transform',`translate(${point[0]} ${point[1]}) scale(${scale}) translate(${-point[0]} ${-point[1]})`);
        if(marker.tagName==='path')marker.setAttribute('stroke','none');
      }
      updateCount();
      const selectedItems=inventory?.strokes.filter(s=>chosen.has(s.id))||[],s=selectedItems[0];
      const fmt=n=>Number(n).toFixed(2),point=p=>p?.map(fmt).join(', ')||'—';
      info.textContent=selectedItems.length===1&&s.geometry?`Longitud ${fmt(s.geometry.length)} px · grosor ${fmt(s.width)} px. Inicio (${point(s.geometry.start)}) → final (${point(s.geometry.end)}). ${s.geometry.closed?'Recorrido cerrado.':'Recorrido abierto.'} Dirección: punto de inicio → flecha final.`:selectedItems.length?`${selectedItems.length} recorridos · longitud total ${fmt(selectedItems.reduce((sum,s)=>sum+(s.geometry?.length||0),0))} px. Selecciona uno para consultar sus extremos.`:'';
      const hiddenSelection=[...chosen].filter(id=>!visible.has(id)).length;
      $('#inspect-status').textContent=error||(hiddenSelection?`${hiddenSelection} seleccionados fuera del filtro. `:'')+(scoped?'Vista de inspección: capas de referencia ocultas. ':'Filtros visuales; la secuencia se conserva. ')+labelStatus;
      panel.dataset.fingerprint=inventory?.snapshot.fingerprint.value||'';panel.dataset.builds=String(reader.builds);
    }
    function resetFilters(){for(const id of ['inspect-id','inspect-zone','inspect-group','inspect-pass'])$(`#${id}`).value='';page=1;}
    function reset(){tools.reset();resetFilters();framed=false;page=1;$('#inspect-rest').value='normal';$('#inspect-ids').checked=false;lastFingerprint=null;inventory=null;visible.clear();deletionPanel.reset();mergePanel.reset();}
    for(const id of ['inspect-id','inspect-zone','inspect-group','inspect-pass','inspect-rest','inspect-ids'])$(`#${id}`).addEventListener(id==='inspect-id'?'input':'change',()=>{page=1;o.render();});
    $('#inspect-reset').addEventListener('click',()=>{resetFilters();o.render();});
    $('#inspect-frame').addEventListener('click',()=>{framed=true;o.render();});
    $('#inspect-full').addEventListener('click',()=>{framed=false;$('#inspect-rest').value='normal';resetFilters();o.render();});
    $('#inspect-prev').addEventListener('click',()=>{page--;o.render();});$('#inspect-next').addEventListener('click',()=>{page++;o.render();});
    const prefix='/herramientas/trazos-deterministas';
    Promise.all([fetch(`${prefix}/editor-document.lock.json`,{cache:'no-store'}).then(r=>{if(!r.ok)throw new Error('No se pudo leer el lock.');return r.json();}),
      fetch(document.querySelector('script[src*="/editor-document.js"]').src,{cache:'no-store'}).then(r=>{if(!r.ok)throw new Error('No se pudo verificar EditorDocument.');return r.text();})]).then(([lock,source])=>{
        const sha256Lf=globalThis.TrazosDeterministas.canonical.sha256(source.replace(/\r\n/g,'\n'));
        if(sha256Lf!==lock.sha256Lf)throw new Error('EditorDocument no coincide con la dependencia fijada. Recarga tras verificar la distribución.');
        kit=globalThis.TrazosDeterministas.create(globalThis.EditorDocument,{origin:'studio',path:lock.path,sha256Lf,pinned:lock.sha256Lf,matches:true});
        reader=createReader(kit,o.document);panel.querySelector('fieldset').disabled=false;o.render();
      }).catch(e=>{error=e.message;$('#inspect-status').textContent=`Inspector no disponible: ${error}`;});
    new ResizeObserver(()=>{if(reader&&o.active())paint();}).observe(o.surface);
    return {refresh,paint,matches,isVisible,filtering,reset,updateCount};
  }
  return {createReader,attach};
});
