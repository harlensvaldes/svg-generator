/* Read-only adapter. Geometry, inventory, filtering and labels belong to the
   shared deterministic toolkit; this file connects them to the existing UI. */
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
    function reset(){resetFilters();framed=false;page=1;$('#inspect-rest').value='normal';$('#inspect-ids').checked=false;lastFingerprint=null;inventory=null;visible.clear();}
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
