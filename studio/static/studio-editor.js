/* The manual workspace connects the editor document to existing Studio IO. */
(() => {
  'use strict';
  const E=EditorDocument, ns='http://www.w3.org/2000/svg';
  let history=E.history(E.create(1,1)), selected=new Set(), mode='mask', tool='select';
  let sourceStrokes=null, appliedMask=[], appliedOptions='', versions=[], pendingVersion=null;
  let restoring=false, changingMode=false, lastSvg='', painting=null, panning=null, dragIds=[];
  const strokeDragType='application/x-trazostudio-stroke';let strokeDragToken=null;
  let maskImageRequest=0, listLimit=250, maskLoaded=false, maskRefreshTimer=0;
  let playbackOrigin=null;
  let flatWorkspace=null,flatReady=Promise.resolve();
  let strokeInspector=null;
  let traceColorVisible=true; // Inspection only; never saved in the drawing or layer settings.
  let localMask=null, maskBaseFile=null, maskBaseKey='', maskImageData=null;
  const doc=()=>history.present;
  const activeView=()=>$('.tab.active')?.dataset.view;
  const svgNode=(tag,attrs={})=>{const node=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))node.setAttribute(k,String(v));return node;};
  function element(tag,attrs={},text){const node=document.createElement(tag);for(const[k,v]of Object.entries(attrs))node.setAttribute(k,v);if(text!=null)node.textContent=text;return node;}
  function insert(parent,markup){const template=document.createElement('template');template.innerHTML=markup;parent.append(template.content);}
  function encode(text){return btoa(unescape(encodeURIComponent(text)));}
  function decode(text){return decodeURIComponent(escape(atob(text)));}
  function optionsKey(){return JSON.stringify(Object.fromEntries(projectFields.filter(id=>!['show-hand','hand-size'].includes(id)).map(id=>[id,projectOptions()[id]])));}
  function maskPending(){return JSON.stringify(doc().maskEdits)!==JSON.stringify(appliedMask);}
  function currentColor(){return colorGroups?{svg:colorGroups.svg,inset:colorGroups.inset,colors:{...colorGroups.colors},regions:E.clone(colorGroups.regions||[]),showStrokes:$('#color-groups-strokes').checked,above:$('#color-groups-above').checked}:null;}

  // Move existing controls, preserving their listeners and accessibility hooks.
  const fileMenu=element('details',{class:'editor-menu editor-file-menu'});
  insert(fileMenu,'<summary>Archivo</summary><div class="editor-menu-items"></div>');
  const topActions=$('.top-actions');$('.topbar').insertBefore(fileMenu,$('.top-divider'));
  for(const id of ['open-top','open-project','save-project'])fileMenu.lastElementChild.append($(`#${id}`));
  insert(topActions,'<div class="editor-history-actions" role="group" aria-label="Historial"><button type="button" id="editor-undo" title="Deshacer (Ctrl+Z)" aria-label="Deshacer" disabled>↶</button><button type="button" id="editor-redo" title="Rehacer (Ctrl+Mayús+Z)" aria-label="Rehacer" disabled>↷</button></div><button type="button" class="button ghost" id="editor-versions" disabled>Versiones</button><details class="editor-menu editor-export-menu"><summary>Exportar <span aria-hidden="true">⌄</span></summary><div class="editor-menu-items"><button type="button" id="editor-export-svg" disabled>Trazos editados · SVG</button><button type="button" id="editor-export-zip" disabled>Resultado editado · ZIP</button><button type="button" id="editor-export-inkscape" disabled>SVG para Inkscape</button><button type="button" id="editor-export-animation" disabled>Vista previa · GIF / MP4</button><hr><span>Resultado del motor</span></div></details>');
  $('.editor-export-menu .editor-menu-items').append($('#download-all'));
  $('#editor-versions').setAttribute('aria-label','Versiones del resultado');$('#editor-versions').title='Versiones del resultado';
  topActions.prepend($('.editor-history-actions'));topActions.append($('.editor-export-menu'));
  const title=$('#project-name');title.contentEditable='plaintext-only';title.setAttribute('role','textbox');title.setAttribute('aria-label','Nombre del proyecto');title.setAttribute('spellcheck','false');
  $('.project').append($('#project-dirty'));
  title.addEventListener('keydown',event=>{if(event.key==='Enter'){event.preventDefault();title.blur();}});
  title.addEventListener('blur',()=>{title.textContent=title.textContent.trim().slice(0,120)||'Sin título';markDirty();});
  const toolbar=$('.canvas-toolbar');
  const modes=element('nav',{class:'editor-modes','aria-label':'Espacios de trabajo'});
  insert(modes,'<button type="button" data-editor-mode="mask" aria-pressed="true">Máscara</button><button type="button" data-editor-mode="traces" aria-pressed="false" disabled>Trazos</button><button type="button" data-editor-mode="color" aria-pressed="false" disabled>Color</button>');
  toolbar.prepend(modes);$('.tabs').hidden=true;
  const comparison=element('div',{class:'editor-comparison'});
  insert(comparison,'<button type="button" id="editor-original" aria-pressed="false">Ver original</button><label><input type="checkbox" id="editor-compare"> Superponer original</label><label class="editor-opacity" for="editor-opacity">Opacidad <input id="editor-opacity" type="range" min="0" max="100" value="35"><output id="editor-opacity-value">35%</output></label><span id="editor-pending" role="status" aria-live="polite"></span>');
  toolbar.after(comparison);
  const brushControls=element('div',{class:'editor-brush-controls',role:'group','aria-label':'Tamaño de la herramienta de tinta',hidden:''});
  insert(brushControls,'<strong id="editor-brush-tool">Añadir tinta</strong><label for="editor-brush-size">Tamaño</label><input type="range" id="editor-brush-size" min="1" max="256" step="1" value="8" aria-describedby="editor-brush-size-help"><input type="number" id="editor-brush-size-number" min="1" max="256" step="1" value="8" aria-label="Tamaño del pincel en píxeles" aria-describedby="editor-brush-size-help"><span>px</span><span id="editor-brush-size-help">Píxeles de la imagen original</span>');
  comparison.after(brushControls);
  const zone=$('#drop-zone'), artboard=$('#artboard');
  const tools=element('div',{class:'editor-tools',role:'toolbar','aria-label':'Herramientas del lienzo'});
  insert(tools,'<button type="button" data-editor-tool="select" title="Seleccionar (V)" aria-label="Seleccionar" aria-pressed="true"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 3 12 10-6 1-3 6z"/></svg></button><button type="button" data-editor-tool="pan" title="Desplazar (H o espacio)" aria-label="Desplazar" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 13V5a2 2 0 0 1 4 0v6-7a2 2 0 0 1 4 0v7-4a2 2 0 0 1 4 0v8c0 5-3 7-7 7-3 0-5-2-7-5l-3-4a2 2 0 0 1 3-2l2 2Z"/></svg></button><button type="button" data-editor-tool="add" title="Añadir tinta (B)" aria-label="Añadir tinta" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m4 18 11-11 3 3L7 21H4zM16 3h6m-3-3v6"/></svg></button><button type="button" data-editor-tool="remove" title="Quitar tinta (E)" aria-label="Quitar tinta" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m3 14 10-10 8 8-9 9H9zM8 9l8 8M15 21h7"/></svg></button>');
  zone.prepend(tools);
  const reference=element('img',{id:'editor-reference',class:'canvas-layer',alt:'','aria-hidden':'true'});artboard.prepend(reference);
  const maskCanvas=element('canvas',{id:'editor-mask-canvas',class:'canvas-layer','aria-label':'Máscara editable de tinta'});artboard.append(maskCanvas);
  const screen=svgNode('svg',{id:'editor-stroke-canvas',class:'canvas-layer','aria-label':'Selección de trazos'});artboard.append(screen);
  const brushCursor=element('div',{class:'editor-brush-cursor','aria-hidden':'true'});document.body.append(brushCursor);
  const sequence=element('section',{class:'editor-sequence','aria-labelledby':'editor-sequence-title'});
  insert(sequence,'<div class="editor-sequence-header"><button type="button" id="editor-sequence-toggle" aria-expanded="true" aria-controls="editor-sequence-body"><span aria-hidden="true">⌄</span> <strong id="editor-sequence-title">Secuencia de dibujo</strong></button><span id="editor-sequence-count">Genera trazos para ordenarlos</span><button type="button" id="editor-play" disabled>▶ Reproducir</button></div><div id="editor-sequence-body"><div class="editor-sequence-actions"><button type="button" id="editor-move-up" disabled title="Mover antes">↑ Antes</button><button type="button" id="editor-move-down" disabled title="Mover después">↓ Después</button><button type="button" id="editor-group" disabled>Agrupar</button><button type="button" id="editor-ungroup" disabled>Desagrupar</button><button type="button" id="editor-clear-selection" disabled>Quitar selección</button><label class="editor-seek">Avance <input id="editor-seek" type="range" min="0" max="1000" value="0" disabled></label></div><div id="editor-sequence-list" aria-label="Orden de grupos y trazos"><p class="editor-empty">El motor propondrá una secuencia. Aquí podrás cambiarla.</p></div></div>');
  const playback=element('div',{class:'editor-playback','aria-label':'Vista previa del dibujo'});
  playback.append(sequence.querySelector('#editor-play'),sequence.querySelector('.editor-seek'));
  $('.canvas-footer').prepend(playback);
  const previewButton=element('button',{type:'button',id:'editor-preview-toggle','aria-controls':'editor-animation-preview','aria-expanded':'false',disabled:''},'Vista previa');playback.append(previewButton);
  const animationPreview=AnimationPreview.attach(zone,{available:()=>Boolean(state.result&&doc().strokes.length&&mode!=='mask'&&activeView()==='result'),source:()=>svg(),duration:()=>animationDuration,onClose:()=>previewButton.setAttribute('aria-expanded','false')});
  previewButton.addEventListener('click',()=>{if(animationPreview.isOpen())animationPreview.close();else{animationPreview.show();previewButton.setAttribute('aria-expanded','true');}});

  const inspector=$('.settings-content');
  const selectionProperties=element('section',{id:'editor-selection-properties',class:'editor-properties',hidden:''});
  insert(selectionProperties,'<strong id="editor-selection-title">Selección</strong><p id="editor-selection-description"></p><label for="editor-stroke-width">Grosor del trazo</label><div class="editor-unit-input"><input type="number" id="editor-stroke-width" min="0.1" max="1000" step="0.1"><span>px</span></div><button type="button" id="editor-reverse">Invertir dirección</button><p class="editor-help">El punto marca el inicio y la flecha, el sentido del dibujo.</p>');
  const brushProperties=element('section',{id:'editor-brush-properties',class:'editor-properties'});
  insert(brushProperties,'<strong>Corrección de tinta</strong><p id="editor-tool-description">Selecciona Añadir tinta o Quitar tinta para retocar la máscara.</p><p class="editor-help">Ajusta el tamaño junto al lienzo. El pincel y la goma comparten el valor elegido, medido en píxeles de la imagen original.</p>');
  inspector.prepend(sequence,selectionProperties,brushProperties,$('#mask-panel'),$('#color-groups-panel'));
  const colorResultsPanel=element('aside',{id:'editor-color-results',class:'color-groups-panel','aria-label':'Colores detectados',hidden:''});
  const colorResultsHandle=element('button',{type:'button',class:'editor-color-results-handle','aria-label':'Mover panel de colores con las flechas',title:'Arrastra para mover el panel; usa las flechas con el teclado'},'Colores detectados  ⠇');
  colorResultsPanel.append(colorResultsHandle,$('#color-groups-results'));zone.append(colorResultsPanel);
  let colorPanelPosition=null,colorPanelDrag=null;
  function placeColorPanel(x,y){
    const width=zone.clientWidth,height=zone.clientHeight;
    colorPanelPosition={x:Math.max(0,Math.min(x,Math.max(0,width-colorResultsPanel.offsetWidth))),y:Math.max(0,Math.min(y,Math.max(0,height-colorResultsPanel.offsetHeight)))};
    Object.assign(colorResultsPanel.style,{left:`${colorPanelPosition.x}px`,top:`${colorPanelPosition.y}px`,right:'auto',bottom:'auto'});
  }
  function currentColorPanelPosition(){
    const panel=colorResultsPanel.getBoundingClientRect(),area=zone.getBoundingClientRect();
    return {x:panel.left-area.left-zone.clientLeft,y:panel.top-area.top-zone.clientTop};
  }
  colorResultsHandle.addEventListener('pointerdown',event=>{
    if(event.button!==0)return;event.preventDefault();const position=currentColorPanelPosition();
    colorPanelDrag={id:event.pointerId,x:event.clientX,y:event.clientY,position};colorResultsHandle.setPointerCapture(event.pointerId);
    colorResultsHandle.classList.add('is-dragging');
  });
  colorResultsHandle.addEventListener('pointermove',event=>{
    if(!colorPanelDrag||event.pointerId!==colorPanelDrag.id)return;
    placeColorPanel(colorPanelDrag.position.x+event.clientX-colorPanelDrag.x,colorPanelDrag.position.y+event.clientY-colorPanelDrag.y);
  });
  function endColorPanelDrag(event){if(colorPanelDrag?.id===event.pointerId){colorPanelDrag=null;colorResultsHandle.classList.remove('is-dragging');}}
  colorResultsHandle.addEventListener('pointerup',endColorPanelDrag);colorResultsHandle.addEventListener('pointercancel',endColorPanelDrag);colorResultsHandle.addEventListener('lostpointercapture',endColorPanelDrag);
  colorResultsHandle.addEventListener('keydown',event=>{
    const directions={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]},direction=directions[event.key];if(!direction)return;
    event.preventDefault();event.stopPropagation();const position=currentColorPanelPosition(),step=event.shiftKey?30:10;placeColorPanel(position.x+direction[0]*step,position.y+direction[1]*step);
  });
  new ResizeObserver(()=>{if(colorPanelPosition&&!colorResultsPanel.hidden)placeColorPanel(colorPanelPosition.x,colorPanelPosition.y);}).observe(zone);
  colorResultsPanel.addEventListener('wheel',event=>event.stopPropagation(),{passive:true});
  function syncColorResults(){
    const hidden=mode!=='color'||activeView()!=='result'||$('#color-groups-results').hidden;
    if(colorResultsPanel.hidden!==hidden){colorResultsPanel.hidden=hidden;fitCanvas();if(!hidden&&colorPanelPosition)placeColorPanel(colorPanelPosition.x,colorPanelPosition.y);}
  }
  new MutationObserver(syncColorResults).observe($('#color-groups-results'),{attributes:true,attributeFilter:['hidden']});

  $('#editor-move-up').textContent='↑ Subir';$('#editor-move-down').textContent='↓ Bajar';
  const generation=element('details',{id:'editor-generation',class:'editor-generation'});insert(generation,'<summary>Ajustes de generación</summary>');
  generation.addEventListener('toggle',()=>inspector.classList.toggle('editor-generation-open',generation.open));
  generation.append($('.settings-tabs'));for(const id of ['settings-strokes','settings-color','settings-shadows'])generation.append($(`#${id}`));inspector.append(generation);
  const colorDownloads=element('details',{class:'editor-color-downloads'});insert(colorDownloads,'<summary>Descargas de color</summary>');
  for(const section of $$('#settings-color .color-downloads'))colorDownloads.append(section);$('#color-groups-panel').append(colorDownloads);
  $('.settings-title h2').textContent='Propiedades';$('.settings-title p').textContent='Herramientas y selección';
  $('.left-note').hidden=true;$('#toggle-color-editor').hidden=true;
  insert(document.body,'<dialog id="editor-group-dialog" class="editor-dialog"><form method="dialog"><h2>Crear grupo de dibujo</h2><label for="editor-group-name">Nombre</label><input id="editor-group-name" maxlength="100" required placeholder="Por ejemplo, Cara"><div class="editor-dialog-actions"><button value="cancel" formnovalidate>Cancelar</button><button value="create" class="editor-primary">Crear grupo</button></div></form></dialog><dialog id="editor-versions-dialog" class="editor-dialog"><h2>Versiones del resultado</h2><p>Conserva un punto de retorno antes de seguir experimentando. Se guardan hasta cinco versiones dentro del proyecto.</p><button type="button" id="editor-save-version">Guardar versión actual</button><div id="editor-version-list"></div><form method="dialog"><button>Cerrar</button></form></dialog>');

  const workspace=StrokeWorkspace.attach({document:doc,selection:()=>[...selected],change,select:ids=>select(ids),render,toast,surface:screen,mode:()=>mode,tool:()=>tool,
    visible:id=>!strokeInspector||strokeInspector.isVisible(id),
    inspectionCount:()=>strokeInspector?.updateCount(),
    setColorVisible:setTraceColorVisible,selectTool:()=>{workspace.cancelLasso();tool='select';setView('result');syncStatus();syncVisibility();},
    interactive:()=>mode==='traces'&&activeView()==='result'&&state.enabled.strokes&&!$('#processing-dialog').open,
    token:()=>`${state.sequence}:${state.revision}`,file:()=>state.file,result:()=>state.result,processing:()=>$('#processing-dialog').open,
    pending:()=>maskPending()||Boolean(state.result&&appliedOptions&&optionsKey()!==appliedOptions)});
  strokeInspector=StrokeInspector.attach({document:doc,selection:()=>[...selected],render,surface:screen,active:()=>mode==='traces'&&activeView()==='result'});
  function flatSourceChanged(){
    maskImageRequest++;localMask=null;maskLoaded=false;maskBaseFile=null;cancelLiveMask();colorGroupsRequest++;colorGroupsAbort?.abort();colorGroupsBusy=false;
    setOuterExportReady(true);colorGroupsReady(true);syncStatus();syncVisibility();
    if(activeView()==='mask')scheduleLiveMask();
  }
  flatWorkspace=FlatColorWorkspace.mount(inspector,{artboard,viewer:zone,sketch:()=>state.file,dimensions:()=>({width:state.width,height:state.height}),canInteract:()=>!$('#processing-dialog').open,
    toast,changed:(label,snapshot)=>{const next=E.clone(doc());next.flatColorSnapshot=snapshot;change(label,next);},
    applied:flatSourceChanged,updated:syncPaintExport});
  function processingSourceFile(){return flatWorkspace?.processingFile()||state.file;}
  function flatColorPending(){return Boolean(flatWorkspace?.isPending());}
  function paintExportBlocker(){return flatWorkspace?.paintExportBlocker()||'';}
  function syncFlatSnapshot(){if(flatWorkspace&&doc().flatColorSnapshot?.id!==flatWorkspace.getSnapshot()?.id)flatWorkspace.restoreSnapshot(doc().flatColorSnapshot);}
  async function restoreFlatColor(saved,file){const source=file||state.file;await flatReady;if(source!==state.file)return false;return flatWorkspace.restore(saved,source);}
  async function validateFlatColorProject(project,file,dimensions){
    if(!project.flatColor){if(project.editor?.document.flatColorSnapshot||project.editor?.versions.some(v=>v.document.flatColorSnapshot))throw new Error('Faltan los datos de transferencia de color.');return;}
    await FlatColorWorkspace.validate(project.flatColor,file,dimensions);
    for(const document of [project.editor?.document,...(project.editor?.versions||[]).map(v=>v.document)]){
      const ref=document?.flatColorSnapshot;if(ref&&(!Object.hasOwn(project.flatColor.records,ref.id)))throw new Error('Falta una versi\u00f3n de color.');
    }
  }
  function svg(){
    const root=svgNode('svg',{xmlns:ns,version:'1.1',width:`${doc().width}px`,height:`${doc().height}px`,viewBox:`0 0 ${doc().width} ${doc().height}`});
    for(const s of doc().strokes)root.append(svgNode('path',{id:s.id,d:s.d,fill:'none',stroke:s.color,'stroke-width':s.width,'stroke-linecap':'round','stroke-linejoin':'round',...(s.outer?{'data-outline':'outer'}:{})}));
    return new XMLSerializer().serializeToString(root);
  }
  function recordFromSvg(encoded){
    const parsed=new DOMParser().parseFromString(decode(encoded),'image/svg+xml');
    return [...parsed.querySelectorAll('path')].map((p,i)=>({id:p.id||`stroke-${String(i+1).padStart(4,'0')}`,d:E.normalizePath(p.getAttribute('d')),width:Number(p.getAttribute('stroke-width')),color:p.getAttribute('stroke')||'#000000',outer:p.getAttribute('data-outline')==='outer',group:null}));
  }
  function validateResult(result){
    const document=E.create(result.width,result.height);document.strokes=recordFromSvg(result.files['trazos.svg'].data);E.validate(document);
    if(document.strokes.length!==result.paths)throw new Error('El número de trazos no coincide con el SVG del proyecto.');
  }
  function change(label,next){
    if(!state.file||$('#processing-dialog').open)return;
    try {if(E.commit(history,label,next)){markDirty();render();if(activeView()==='mask')scheduleLiveMask();}}
    catch(error){toast(error.message);if(activeView()==='mask'){refreshMaskPreview(true);scheduleLiveMask();}}
  }
  function setTraceColorVisible(visible){traceColorVisible=Boolean(visible);syncTraceColorVisibility();}
  function syncTraceColorVisibility(){
    const inspecting=mode==='traces'&&activeView()==='result',available=Boolean(state.urls.color),enabled=Boolean(state.enabled.color);
    const toggle=$('#editor-show-color');toggle.checked=available&&enabled&&traceColorVisible;toggle.disabled=!inspecting||!available||!enabled;
    $('#editor-color-visibility-help').textContent=!available?'No hay capa de color en este resultado.':!inspecting?'Disponible al volver a la edición de Trazos.':!enabled?'Activa Color en Capas para mostrarlo aquí.':'Solo cambia la vista de Trazos.';
    artboard.classList.toggle('editor-hide-trace-color',inspecting&&!traceColorVisible);
  }
  function syncVisibility(){
    syncColorResults();animationPreview.updateVisibility();syncTraceColorVisibility();
    flatWorkspace?.setVisible(mode==='color'&&activeView()!=='animation'&&activeView()!=='mask');
    const view=activeView(),editing=view==='result'&&Boolean(state.result)&&state.enabled.strokes;
    screen.style.display=editing?'block':'none';screen.style.pointerEvents=editing&&mode==='traces'&&['select','lasso'].includes(tool)?'auto':'none';
    screen.style.zIndex=mode==='color'&&$('#color-groups-above').checked?'0':'3';
    $('#region-selection-toggle').hidden=mode!=='color'||view!=='result';
    if(editing)$('#view-strokes').classList.add('hidden');
    const masking=view==='mask';maskCanvas.style.display=masking?'block':'none';
    if(masking)$('#view-mask').classList.add('hidden');
    reference.src=state.sourceUrl||'';reference.style.display=$('#editor-compare').checked&&view!=='original'&&view!=='animation'?'block':'none';
    reference.style.opacity=Number($('#editor-opacity').value)/100;
    maskCanvas.style.mixBlendMode=$('#editor-compare').checked?'multiply':'normal';
    $('#editor-original').setAttribute('aria-pressed',String(view==='original'));
    selectionProperties.hidden=mode!=='traces'||!selected.size;
    brushProperties.hidden=mode!=='mask';
    brushControls.hidden=mode!=='mask'||view!=='mask'||!['add','remove'].includes(tool);
    $('#editor-brush-tool').textContent=tool==='remove'?'Quitar tinta':'Añadir tinta';
    tools.querySelectorAll('[data-editor-tool="add"],[data-editor-tool="remove"]').forEach(b=>b.hidden=mode!=='mask');
    zone.classList.toggle('editor-panning',tool==='pan');zone.classList.toggle('editor-painting',masking&&['add','remove'].includes(tool));
    brushCursor.hidden=true;
    sequence.hidden=mode!=='traces'||!state.result;
    playback.hidden=mode==='mask'||!state.result;
    workspace.renderOverlay();
    strokeInspector?.paint();
  }
  function render(){
    syncFlatSnapshot();
    strokeInspector?.refresh();
    const ids=new Set(doc().strokes.map(s=>s.id));selected=new Set([...selected].filter(id=>ids.has(id)));
    const positions=doc().strokes.map((s,i)=>selected.has(s.id)?i:-1).filter(i=>i>=0);
    if(positions.length)listLimit=Math.max(listLimit,Math.max(...positions)+100);
    screen.setAttribute('viewBox',`0 0 ${doc().width} ${doc().height}`);screen.replaceChildren();
    const geometry=svgNode('g'),hits=svgNode('g');screen.append(geometry,hits);
    for(const s of doc().strokes){
      const line=svgNode('path',{d:s.d,fill:'none',stroke:selected.has(s.id)?'var(--ui-canvas-selection)':($('#highlight-outer').checked&&s.outer?'#d777ba':s.color),'stroke-width':s.width,'stroke-linecap':'round','stroke-linejoin':'round','data-drawing-id':s.id});
      geometry.append(line);
      const hit=svgNode('path',{d:s.d,fill:'none',stroke:'transparent','stroke-width':Math.max(s.width,10*doc().width/Math.max(1,artboard.getBoundingClientRect().width)),'pointer-events':'stroke','data-stroke-id':s.id});
      hits.append(hit);
      hit.addEventListener('click',event=>{if(tool!=='select')return;event.stopPropagation();select([s.id],event.shiftKey);});
      if(selected.has(s.id)){
        const length=line.getTotalLength(),a=line.getPointAtLength(0),b=line.getPointAtLength(length),near=line.getPointAtLength(Math.max(0,length-2));
        const radius=Math.max(2,doc().width/Math.max(1,artboard.getBoundingClientRect().width)*3);
        geometry.append(svgNode('circle',{'data-marker-id':s.id,cx:a.x,cy:a.y,r:radius,fill:'var(--ui-canvas-selection)',stroke:'white','stroke-width':radius/3}));
        const angle=Math.atan2(b.y-near.y,b.x-near.x),r=radius*2;
        geometry.append(svgNode('path',{'data-marker-id':s.id,d:`M ${b.x} ${b.y} L ${b.x-r*Math.cos(angle-.5)} ${b.y-r*Math.sin(angle-.5)} L ${b.x-r*Math.cos(angle+.5)} ${b.y-r*Math.sin(angle+.5)} Z`,fill:'var(--ui-canvas-selection)'}));
      }
    }
    if(state.result&&doc().strokes.length){
      const source=svg();if(source!==lastSvg){lastSvg=source;if(animationPreview.isOpen())animationPreview.setSource(source);const encoded=encode(source);state.result.files['trazos.svg'].data=encoded;state.result.paths=doc().strokes.length;$('#footer-text').textContent=`${doc().strokes.length} trazos \u00b7 ${doc().width} \u00d7 ${doc().height} px`;
        if(state.urls.strokes)URL.revokeObjectURL(state.urls.strokes);state.urls.strokes=blobUrl(encoded,'image/svg+xml');$('#view-strokes').src=state.urls.strokes;prepareAnimation(source);}
    }
    renderSequence();renderProperties();syncStatus();syncVisibility();
    const focused=[...selected].at(-1);
    if(focused&&mode==='traces'&&activeView()==='result')$('#editor-sequence-list').querySelector(`[data-selection-id="${CSS.escape(focused)}"]`)?.scrollIntoView({block:'nearest',inline:'nearest'});
  }
  function select(ids,extend=false){
    if(!extend)selected=new Set(ids);else for(const id of ids)selected.has(id)?selected.delete(id):selected.add(id);
    const positions=doc().strokes.map((s,i)=>selected.has(s.id)?i:-1).filter(i=>i>=0);
    const last=positions.length?Math.max(...positions):-1;if(last>=listLimit)listLimit=last+100;
    render();
    const focused=[...selected].at(-1);
    if(focused)$('#editor-sequence-list').querySelector(`[data-selection-id="${CSS.escape(focused)}"]`)?.scrollIntoView({block:'nearest',inline:'nearest'});
  }
  const collapsedSequenceZones=new Set();
  function renderSequence(){
    const list=$('#editor-sequence-list'),focusId=list.contains(document.activeElement)?document.activeElement.dataset.selectionId:null;
    list.replaceChildren();const filtered=doc().strokes.filter(s=>!strokeInspector||strokeInspector.matches(s.id)),shown=filtered.slice(0,listLimit),shownIds=new Set(shown.map(s=>s.id));
    function row(s,index,parent){
      const node=element('div',{class:`editor-sequence-row${selected.has(s.id)?' selected':''}`,draggable:'true','data-row-id':s.id});
      const choose=element('button',{type:'button','data-selection-id':s.id,'aria-pressed':String(selected.has(s.id))},`${String(index+1).padStart(3,'0')}   ${s.id}`);
      choose.addEventListener('click',event=>select([s.id],event.shiftKey));node.append(choose);
      node.addEventListener('dragstart',event=>{dragIds=selected.has(s.id)?[...selected]:[s.id];strokeDragToken=`${state.sequence}:${state.revision}`;event.dataTransfer.setData(strokeDragType,s.id);event.dataTransfer.setData('text/plain',s.id);event.dataTransfer.effectAllowed='move';});
      node.addEventListener('dragend',clearStrokeDrag);
      node.addEventListener('dragover',event=>{if(!isStrokeDrag(event))return;event.preventDefault();node.classList.add('drop-before');});
      node.addEventListener('dragleave',()=>node.classList.remove('drop-before'));
      node.addEventListener('drop',event=>{if(!isStrokeDrag(event))return;event.preventDefault();event.stopPropagation();const ids=dragIds;clearStrokeDrag();requestMove(ids,s.id);});parent.append(node);
    }
    if(doc().orderPolicy==='objects'){
      const indexes=new Map(doc().strokes.map((s,i)=>[s.id,i]));
      const zoneIds=new Set(doc().zones.map(z=>z.id));
      function zoneGroup(key,name,strokes){
        if(!strokes.length)return;
        const group=element('details',{class:'editor-sequence-group'});
        group.open=!collapsedSequenceZones.has(key)||Boolean(strokeInspector?.filtering())||strokes.some(s=>selected.has(s.id));
        group.addEventListener('toggle',()=>{if(group.open)collapsedSequenceZones.delete(key);else collapsedSequenceZones.add(key);});
        group.append(element('summary',{},`${name} (${strokes.length})`));
        for(const s of strokes)if(shownIds.has(s.id))row(s,indexes.get(s.id),group);
        list.append(group);
      }
      for(const zone of doc().zones)zoneGroup(`zone:${zone.id}`,zone.name,filtered.filter(s=>s.zone===zone.id));
      const unassigned=filtered.filter(s=>!zoneIds.has(s.zone));
      if(unassigned.length)zoneGroup('unassigned','Sin zona',unassigned);
    }else for(const s of shown)row(s,doc().strokes.indexOf(s),list);
    if(!doc().strokes.length)list.append(element('p',{class:'editor-empty'},'El motor propondrá una secuencia. Aquí podrás cambiarla.'));
    if(doc().strokes.length&&!filtered.length)list.append(element('p',{class:'editor-empty'},'Ningún trazo coincide con los filtros.'));
    if(listLimit<filtered.length){const more=element('button',{type:'button',class:'editor-show-more'},'Mostrar más trazos');more.addEventListener('click',()=>{listLimit+=250;renderSequence();});list.append(more);}
    if(focusId)list.querySelector(`[data-selection-id="${CSS.escape(focusId)}"]`)?.focus({preventScroll:true});
  }
  function requestMove(ids,beforeId){
    if(!ids.length||ids.includes(beforeId))return;
    change('Reordenar dibujo',E.move(doc(),ids,beforeId));
  }
  function isStrokeDrag(event){return dragIds.length>0&&strokeDragToken===`${state.sequence}:${state.revision}`&&[...event.dataTransfer.types].includes(strokeDragType);}
  function clearStrokeDrag(){dragIds=[];strokeDragToken=null;$('#editor-sequence-list').querySelectorAll('.drop-before').forEach(node=>node.classList.remove('drop-before'));}
  function moveSelection(direction){
    const order=doc().strokes,indices=order.map((s,i)=>selected.has(s.id)?i:-1).filter(i=>i>=0);if(!indices.length)return;
    const first=Math.min(...indices),last=Math.max(...indices);
    if(direction<0&&first>0)requestMove([...selected],order[first-1].id);
    if(direction>0&&last<order.length-1)requestMove([...selected],order[last+2]?.id??null);
  }
  function renderProperties(){
    const selectedStrokes=doc().strokes.filter(s=>selected.has(s.id));$('#editor-selection-title').textContent=selectedStrokes.length===1?selectedStrokes[0].id.replace('stroke-','Trazo '):`${selectedStrokes.length} trazos`;
    $('#editor-selection-description').textContent=selectedStrokes.length?'Mayús + clic añade o quita recorridos de la selección.':'';
    const widths=new Set(selectedStrokes.map(s=>s.width));
    $('#editor-stroke-width').value=widths.size===1?selectedStrokes[0].width:'';
    $('#editor-stroke-width').placeholder=widths.size>1?'Varios':'—';
    $('#editor-tool-description').textContent=tool==='add'?'Añade únicamente píxeles a la selección de tinta.':tool==='remove'?'Retira únicamente píxeles de la selección de tinta.':'Selecciona Añadir tinta o Quitar tinta para retocar la máscara.';
  }
  function syncStatus(){
    const ready=Boolean(state.result&&doc().strokes.length),busy=$('#processing-dialog').open;
    $('#editor-undo').disabled=!history.past.length||busy;$('#editor-redo').disabled=!history.future.length||busy;
    $('#editor-undo').title=history.past.length?`Deshacer: ${history.past.at(-1).label} (Ctrl+Z)`:'Deshacer (Ctrl+Z)';
    $('#editor-redo').title=history.future.length?`Rehacer: ${history.future.at(-1).label} (Ctrl+Mayús+Z)`:'Rehacer (Ctrl+Mayús+Z)';
    for(const id of ['editor-export-svg','editor-export-zip','editor-export-inkscape','editor-export-animation','editor-play','editor-preview-toggle','editor-versions','editor-seek'])$(`#${id}`).disabled=!ready||busy;
    for(const id of ['editor-move-up','editor-move-down','editor-group','editor-clear-selection'])$(`#${id}`).disabled=!selected.size||busy;
    $('#editor-ungroup').disabled=!doc().groups.some(g=>g.members.some(id=>selected.has(id)))||busy;
    $('button[data-editor-mode="traces"]').disabled=!ready;$('button[data-editor-mode="color"]').disabled=!state.file||busy;
    $('#editor-sequence-count').textContent=ready?`${doc().strokes.length} trazos${selected.size?` · ${selected.size} seleccionados`:''}`:'Genera trazos para ordenarlos';
    const pending=flatColorPending()||maskPending()||(state.result&&appliedOptions&&optionsKey()!==appliedOptions);
    $('#editor-pending').textContent=flatColorPending()?'Color aplicado \u00b7 actualiza las capas':pending?'Cambios pendientes de generar':state.result?'Resultado actualizado':'Prepara la selección de tinta';
    $('#editor-pending').classList.toggle('pending',Boolean(pending));
    if(!busy)$('#generate span').textContent=state.result?'Actualizar trazado':'Generar capas';
    for(const b of tools.querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset.editorTool===tool));
    workspace.renderControls();
    strokeInspector?.updateCount();
    syncPaintExport();
    if(flatColorPending()){for(const id of ['download-all','download-edited-svg','download-edited-png','download-edited-zip','download-original-png','download-paint-package','editor-export-svg','editor-export-zip','editor-export-inkscape','editor-export-animation'])$(`#${id}`).disabled=true;}
  }
  function setMode(next){
    if(changingMode||!state.file||(next==='traces'&&!state.result))return;workspace.cancelLasso();changingMode=true;mode=next;
    try {
      $$('button[data-editor-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.editorMode===mode)));
      document.body.dataset.editorMode=mode;tool='select';
      if(mode==='traces'&&!layoutState.focus&&window.innerWidth>800&&layoutState.rightCollapsed)setPanel('right',false);
      $('.settings-title h2').textContent=mode==='traces'?'Trazos':mode==='mask'?'Máscara':'Color';
      $('.settings-title p').textContent=mode==='traces'?'Orden y selección':mode==='mask'?'Selección de tinta':'Paleta y zonas';
      setView(mode==='mask'?'mask':state.result?'result':'original');
      selectSettingsTab($(`#settings-tab-${mode==='color'?'color':'strokes'}`));setColorEditorOpen(mode==='color'&&Boolean(state.result));
      if(mode==='mask')scheduleLiveMask();
      $('#editor-generation').open=!state.result&&mode!=='mask';
      syncVisibility();syncStatus();fitCanvas();
    }finally{changingMode=false;}
  }
  function maskOptionsKey(){
    const options=StrokePresets.strokeRequestValues(strokeControlValues());
    return JSON.stringify(['threshold','ink_mode','preprocessing','suppress_dark_texture'].map(key=>options[key]));
  }
  function drawMaskPixels(bounds){
    if(!bounds)return;
    const {x,y,width,height}=bounds,pixels=localMask.pixels,rgba=maskImageData.data,stride=doc().width;
    for(let row=y;row<y+height;row++)for(let col=x;col<x+width;col++){
      const index=row*stride+col,offset=index*4,value=pixels[index]?0:255;
      rgba[offset]=rgba[offset+1]=rgba[offset+2]=value;rgba[offset+3]=255;
    }
    maskCanvas.getContext('2d').putImageData(maskImageData,0,0,x,y,width,height);
  }
  function refreshMaskPreview(force=false){
    if(!localMask||maskBaseFile!==processingSourceFile()||maskBaseKey!==maskOptionsKey()) {maskLoaded=false;return false;}
    if(!painting)drawMaskPixels(localMask.render(doc().maskEdits,force));
    maskLoaded=true;syncVisibility();return true;
  }
  function maskPreview(encoded){
    const request=++maskImageRequest,image=new Image(),file=processingSourceFile(),key=maskOptionsKey();
    image.onload=()=>{
      if(request!==maskImageRequest||painting||file!==processingSourceFile()||key!==maskOptionsKey())return;
      maskCanvas.width=doc().width;maskCanvas.height=doc().height;
      const ctx=maskCanvas.getContext('2d');ctx.drawImage(image,0,0);
      maskImageData=ctx.getImageData(0,0,doc().width,doc().height);
      const pixels=new Uint8Array(doc().width*doc().height);
      for(let i=0;i<pixels.length;i++)pixels[i]=maskImageData.data[i*4]<128?1:0;
      localMask=new MaskRaster.Preview(doc().width,doc().height,pixels);maskBaseFile=file;maskBaseKey=key;refreshMaskPreview(true);
    };
    image.src=`data:image/png;base64,${encoded}`;
  }
  function imagePoint(event){const rect=maskCanvas.getBoundingClientRect();return [Math.max(0,Math.min(doc().width,(event.clientX-rect.left)/rect.width*doc().width)),Math.max(0,Math.min(doc().height,(event.clientY-rect.top)/rect.height*doc().height))];}
  function paintSegment(a,b){drawMaskPixels(localMask.paint({mode:painting.mode,size:painting.size,points:[a,b]}));}
  maskCanvas.addEventListener('pointerdown',event=>{
    if(painting||event.button!==0||mode!=='mask'||!['add','remove'].includes(tool)||!maskLoaded||$('#processing-dialog').open)return;
    event.preventDefault();event.stopPropagation();cancelLiveMask();maskImageRequest++;
    painting={mode:tool,size:Number($('#editor-brush-size').value),points:[imagePoint(event)],pointerId:event.pointerId};maskCanvas.setPointerCapture(event.pointerId);paintSegment(painting.points[0],painting.points[0]);
  });
  maskCanvas.addEventListener('pointermove',event=>{
    if(!painting||event.pointerId!==painting.pointerId)return;
    for(const sample of event.getCoalescedEvents?.()||[event]){const point=imagePoint(sample),previous=painting.points.at(-1);if(Math.hypot(point[0]-previous[0],point[1]-previous[1])>=.5){painting.points.push(point);paintSegment(previous,point);}}
  });
  function endPaint(event,cancel=false){if(!painting||event.pointerId!==painting.pointerId)return;const gesture=painting;painting=null;if(maskCanvas.hasPointerCapture(event.pointerId))maskCanvas.releasePointerCapture(event.pointerId);
    if(cancel){refreshMaskPreview(true);scheduleLiveMask();return;}delete gesture.pointerId;const next=E.clone(doc());next.maskEdits.push(gesture);change(gesture.mode==='add'?'Añadir tinta':'Quitar tinta',next);}
  maskCanvas.addEventListener('pointerup',event=>endPaint(event));maskCanvas.addEventListener('pointercancel',event=>endPaint(event,true));
  zone.addEventListener('pointermove',event=>{const visible=mode==='mask'&&['add','remove'].includes(tool)&&activeView()==='mask';brushCursor.hidden=!visible;if(visible){const diameter=Number($('#editor-brush-size').value)*maskCanvas.getBoundingClientRect().width/doc().width;brushCursor.style.width=brushCursor.style.height=`${Math.max(3,diameter)}px`;brushCursor.style.left=`${event.clientX}px`;brushCursor.style.top=`${event.clientY}px`;}});
  zone.addEventListener('pointerleave',()=>brushCursor.hidden=true);
  zone.addEventListener('pointerdown',event=>{if(event.button!==0||tool!=='pan'||event.target.closest('button,.editor-zones-panel,#editor-color-results,#editor-animation-preview'))return;event.preventDefault();event.stopPropagation();panning={x:event.clientX,y:event.clientY,id:event.pointerId};zone.setPointerCapture(event.pointerId);},true);
  zone.addEventListener('pointermove',event=>{if(!panning||panning.id!==event.pointerId)return;maskZoomOffset.x+=event.clientX-panning.x;maskZoomOffset.y+=event.clientY-panning.y;panning.x=event.clientX;panning.y=event.clientY;setZoom(state.zoom,true);});
  for(const name of ['pointerup','pointercancel'])zone.addEventListener(name,event=>{if(panning?.id===event.pointerId){panning=null;if(zone.hasPointerCapture(event.pointerId))zone.releasePointerCapture(event.pointerId);}});
  screen.addEventListener('click',event=>{if(tool==='select'&&event.target===screen&&!event.shiftKey)select([]);});

  function captureVersion(){return {name:`Versión ${new Date().toLocaleTimeString('es',{hour:'2-digit',minute:'2-digit',second:'2-digit'})}`,document:E.clone(doc()),result:E.clone(state.result),sourceStrokes,maskApplied:E.clone(appliedMask),appliedOptions,options:projectOptions(),colorEditor:currentColor(),title:title.textContent};}
  function remember(snapshot){if(!snapshot?.result)return;versions.unshift(snapshot);versions=versions.slice(0,5);}
  function restoreColor(editor){
    if(!editor)return;colorGroups={svg:editor.svg,inset:editor.inset,colors:{...editor.colors},regions:E.clone(editor.regions||[])};
    $('#analyze-color-groups').hidden=true;$('#color-groups-inset').value=String(editor.inset);$('#color-groups-strokes').checked=editor.showStrokes;$('#color-groups-above').checked=editor.above;renderColorGroups();
  }
  function renderVersions(){const list=$('#editor-version-list');list.replaceChildren();if(!versions.length)list.append(element('p',{},'Todavía no hay versiones guardadas. Al regenerar se conservará el resultado anterior.'));
    versions.forEach((version,index)=>{const button=element('button',{type:'button',class:'editor-version'},`${version.name} · ${version.document.strokes.length} trazos`);button.addEventListener('click',()=>{const current=captureVersion();versions.splice(index,1);restoreVersion(version);remember(current);$('#editor-versions-dialog').close();});list.append(button);});}
  function restoreVersion(version){
    workspace.reset();strokeInspector?.reset();
    restoring=true;state.restoring=true;
    try {
      for(const id of projectFields){const input=$(`#${id}`);if(input.type==='checkbox')input.checked=version.options[id];else input.value=version.options[id];}
      showResults(E.clone(version.result));history=E.history(version.document);sourceStrokes=version.sourceStrokes;appliedMask=E.clone(version.maskApplied);selected.clear();lastSvg='';maskLoaded=false;
      title.textContent=version.title;restoreColor(version.colorEditor);appliedOptions=version.appliedOptions??optionsKey();setMode('traces');render();
    }finally{restoring=false;state.restoring=false;markDirty();}
  }
  function validateEditor(project){
    const data=project.editor;if(!data||data.version!==1||!['mask','traces','color'].includes(data.mode)||typeof data.title!=='string'||data.title.length>120||!Array.isArray(data.versions)||data.versions.length>5)throw new Error('La edición del proyecto no es válida.');
    function validateSnapshot(snapshot,result){
      E.validate(snapshot.document);E.validate({...E.create(snapshot.document.width,snapshot.document.height),maskEdits:snapshot.maskApplied});
      if(result&&(snapshot.document.width!==result.width||snapshot.document.height!==result.height))throw new Error('La edición no coincide con las capas.');
      if(snapshot.sourceStrokes!=null){if(!result||typeof snapshot.sourceStrokes!=='string')throw new Error('Los trazos originales no son válidos.');validateSvg(snapshot.sourceStrokes,result.width,result.height);}
      if(snapshot.appliedOptions!=null&&(typeof snapshot.appliedOptions!=='string'||snapshot.appliedOptions.length>10000))throw new Error('Los ajustes aplicados no son válidos.');
    }
    validateSnapshot(data,project.result);
    for(const version of data.versions){
      if(!version||typeof version.name!=='string'||version.name.length>100||typeof version.title!=='string'||version.title.length>120||!version.result)throw new Error('La versión guardada no es válida.');
      validateSnapshot(version,version.result);
      if(version.document.width!==data.document.width||version.document.height!==data.document.height)throw new Error('La versión guardada corresponde a otra imagen.');
      validateProject({...project,editor:undefined,result:version.result,options:version.options,colorEditor:version.colorEditor,ui:{...project.ui,view:'result'}});
    }
    if(project.result&&data.document.strokes.length!==project.result.paths)throw new Error('La secuencia no coincide con las capas del proyecto.');
  }
  function loaded(){flatReady=flatWorkspace.reset(state.file);animationPreview.close();workspace.reset();strokeInspector?.reset();traceColorVisible=true;history=E.history(E.create(state.width,state.height));selected.clear();versions=[];pendingVersion=null;sourceStrokes=null;appliedMask=[];appliedOptions='';lastSvg='';maskLoaded=false;localMask=null;maskBaseFile=null;maskBaseKey='';maskImageData=null;listLimit=250;maskZoomOffset={x:0,y:0};manualZoom=false;setZoom(1);maskCanvas.width=state.width;maskCanvas.height=state.height;setMode('mask');render();const file=state.file;flatReady.then(()=>{if(file===state.file&&!history.past.length){history.present.flatColorSnapshot=flatWorkspace.getSnapshot();syncStatus();}}).catch(error=>toast(error.message));}
  function generated(data){
    if(restoring)return;animationPreview.close();workspace.reset();strokeInspector?.reset();const edits=E.clone(doc().maskEdits),next=E.create(data.width,data.height);next.strokes=recordFromSvg(data.files['trazos.svg'].data);next.maskEdits=edits;
    // Saved layers still hydrate legacy projects without editor data. Only an
    // actual generation may add a color revision; opening a project is a read.
    if(!state.restoring)flatWorkspace.generated();next.flatColorSnapshot=flatWorkspace.getSnapshot();
    if(pendingVersion)remember(pendingVersion);pendingVersion=null;history=E.history(next);selected.clear();sourceStrokes=data.files['trazos.svg'].data;appliedMask=E.clone(edits);appliedOptions=optionsKey();lastSvg='';maskLoaded=false;setMode('traces');render();
  }
  function restore(data,legacyUi){
    animationPreview.close();workspace.reset();strokeInspector?.reset();
    if(!data){if(state.result)setMode(legacyUi?.settingsTab==='color'||legacyUi?.view==='color-groups'?'color':'traces');return;}
    history=E.history(data.document);versions=data.versions.map(v=>({...E.clone(v),document:E.upgrade(v.document)}));sourceStrokes=data.sourceStrokes;appliedMask=E.clone(data.maskApplied);appliedOptions=data.appliedOptions??optionsKey();title.textContent=data.title;lastSvg='';selected.clear();setMode(data.mode);render();
  }
  function changedView(){if(activeView()!=='animation')playbackOrigin=null;if(changingMode)return;syncVisibility();syncStatus();}
  function serialize(){return {version:1,document:E.clone(doc()),sourceStrokes,maskApplied:E.clone(appliedMask),appliedOptions,versions:E.clone(versions),title:title.textContent.slice(0,120),mode};}
  function canExport(){if(flatColorPending()){toast('Actualiza las capas para exportar el color aplicado.');return false;}if(!state.result||!doc().strokes.length)return false;if(maskPending()){toast('Actualiza el trazado para exportar las correcciones de tinta. El resultado anterior sigue disponible en Versiones.');return false;}return true;}
  function exportSvg(){if(!canExport())return;const url=URL.createObjectURL(new Blob([svg()],{type:'image/svg+xml'}));download(url,`${state.packageName}-trazos-editados.svg`);setTimeout(()=>URL.revokeObjectURL(url),1000);}
  async function exportZip(){
    if(!canExport())return;if(colorGroups){await exportEditedPackage();return;}
    const sequence=state.sequence,revision=state.revision,form=new FormData();form.append('file',new Blob([Uint8Array.from(atob(state.result.zip),c=>c.charCodeAt(0))],{type:'application/zip'}),'capas.zip');form.append('strokes',new Blob([svg()],{type:'image/svg+xml'}),'trazos.svg');
    $('#editor-export-zip').disabled=true;
    try {const response=await fetch('/api/export-strokes',{method:'POST',body:form});if(!response.ok){let message;try{message=(await response.json()).detail;}catch{}throw new Error(message||'No se pudo preparar el resultado editado.');}
      const blob=await response.blob();if(sequence!==state.sequence||revision!==state.revision)throw new Error('El proyecto cambió; vuelve a exportar.');const url=URL.createObjectURL(blob);download(url,`${state.packageName}-resultado-editado.zip`);setTimeout(()=>URL.revokeObjectURL(url),1000);
    }catch(error){toast(error.message);}finally{syncStatus();}
  }

  $$('button[data-editor-mode]').forEach(b=>b.addEventListener('click',()=>setMode(b.dataset.editorMode)));
  $$('[data-editor-tool]').forEach(b=>b.addEventListener('click',()=>{workspace.cancelLasso();tool=b.dataset.editorTool;if(['add','remove'].includes(tool)&&activeView()!=='mask')setView('mask');renderProperties();syncStatus();syncVisibility();}));
  $('#editor-original').addEventListener('click',()=>activeView()==='original'?setMode(mode):setView('original'));
  $('#editor-compare').addEventListener('change',syncVisibility);$('#editor-opacity').addEventListener('input',()=>{$('#editor-opacity-value').textContent=`${$('#editor-opacity').value}%`;syncVisibility();});
  function setBrushSize(value){
    if(String(value).trim()===''||!Number.isFinite(Number(value)))return false;
    const size=Math.min(256,Math.max(1,Math.round(Number(value))));
    $('#editor-brush-size').value=String(size);$('#editor-brush-size-number').value=String(size);
    const diameter=size*maskCanvas.getBoundingClientRect().width/Math.max(1,doc().width);
    brushCursor.style.width=brushCursor.style.height=`${Math.max(3,diameter)}px`;
    return true;
  }
  $('#editor-brush-size').addEventListener('input',event=>setBrushSize(event.target.value));
  $('#editor-brush-size-number').addEventListener('input',event=>setBrushSize(event.target.value));
  $('#editor-brush-size-number').addEventListener('blur',event=>{if(!setBrushSize(event.target.value))setBrushSize($('#editor-brush-size').value);});
  $('#editor-undo').addEventListener('click',()=>{if(E.undo(history)){markDirty();render();if(activeView()==='mask')scheduleLiveMask();}});
  $('#editor-redo').addEventListener('click',()=>{if(E.redo(history)){markDirty();render();if(activeView()==='mask')scheduleLiveMask();}});
  $('#editor-move-up').addEventListener('click',()=>moveSelection(-1));$('#editor-move-down').addEventListener('click',()=>moveSelection(1));
  $('#editor-clear-selection').addEventListener('click',()=>select([]));
  $('#editor-sequence-list').addEventListener('dragover',event=>{if(isStrokeDrag(event))event.preventDefault();});
  $('#editor-sequence-list').addEventListener('drop',event=>{if(!isStrokeDrag(event))return;event.preventDefault();const ids=dragIds;clearStrokeDrag();requestMove(ids,null);});
  $('#editor-reverse').addEventListener('click',()=>{const next=E.clone(doc());for(const s of next.strokes)if(selected.has(s.id))s.d=E.reversePath(s.d);change('Invertir dirección',next);});
  $('#editor-stroke-width').addEventListener('change',()=>{if(!$('#editor-stroke-width').value.trim())return;const width=Number($('#editor-stroke-width').value),next=E.clone(doc());for(const s of next.strokes)if(selected.has(s.id))s.width=width;change('Cambiar grosor',next);});
  $('#editor-sequence-toggle').addEventListener('click',()=>{const open=$('#editor-sequence-toggle').getAttribute('aria-expanded')!=='true';$('#editor-sequence-toggle').setAttribute('aria-expanded',String(open));$('#editor-sequence-body').hidden=!open;sequence.classList.toggle('is-collapsed',!open);fitCanvas();});
  $('#editor-play').addEventListener('click',()=>{
    const previous=activeView()==='animation'&&playbackOrigin?.sequence===state.sequence?playbackOrigin:{sequence:state.sequence,mode,tool,zoom:state.zoom,manualZoom,offset:{...maskZoomOffset},layers:activeView()==='result'?{...state.enabled}:null,checker:artboard.classList.contains('checker')};playbackOrigin=previous;
    setView('animation',()=>{
      if(previous.sequence!==state.sequence||activeView()!=='animation')return;
      playbackOrigin=null;$('#editor-seek').value='1000';setMode(previous.mode);tool=previous.tool;
      if(previous.layers){state.enabled={...previous.layers};syncLayers();}artboard.classList.toggle('checker',previous.checker);syncResultBackground();
      maskZoomOffset={...previous.offset};setZoom(previous.zoom,previous.manualZoom);syncStatus();syncVisibility();
    });monitorPlayback();
  });
  function monitorPlayback(){if(!animationFrame)return;$('#editor-seek').value=Math.min(1000,(performance.now()-animationStarted)/animationDuration*1000);requestAnimationFrame(monitorPlayback);}
  $('#editor-seek').addEventListener('input',()=>{if(!state.result)return;if(activeView()!=='animation')setView('animation');stopAnimation();const paths=[...$('#view-animation').querySelectorAll('path')],total=paths.reduce((n,p)=>n+Math.max(.001,p.getTotalLength()),0);let remaining=total*Number($('#editor-seek').value)/1000;for(const p of paths){const length=p.getTotalLength(),span=Math.max(.001,length),fraction=Math.max(0,Math.min(1,remaining/span));p.style.visibility=fraction>0?'visible':'hidden';p.style.strokeDasharray=`${length} ${length}`;p.style.strokeDashoffset=length*(1-fraction);remaining-=span;}});
  $('#editor-versions').addEventListener('click',()=>{renderVersions();$('#editor-versions-dialog').showModal();});
  $('#editor-save-version').addEventListener('click',()=>{remember(captureVersion());markDirty();renderVersions();});
  $('#editor-export-svg').addEventListener('click',exportSvg);$('#editor-export-inkscape').addEventListener('click',exportSvg);$('#editor-export-zip').addEventListener('click',exportZip);
  $('#editor-export-animation').addEventListener('click',()=>{setView('animation');$('#open-animation-export').click();});
  $('#highlight-outer').addEventListener('change',render);$('#color-groups-above').addEventListener('change',syncVisibility);
  document.addEventListener('input',event=>{if(event.target.closest('#editor-generation,#mask-panel')){syncStatus();clearTimeout(maskRefreshTimer);maskRefreshTimer=setTimeout(syncStatus,350);}});
  document.addEventListener('change',event=>{if(event.target.closest('#editor-generation,#mask-panel'))syncStatus();});
  new MutationObserver(syncStatus).observe($('#processing-dialog'),{attributes:true,attributeFilter:['open']});
  let spaceTool=null;
  document.addEventListener('keydown',event=>{
    if(event.defaultPrevented||document.querySelector('dialog[open]')||event.target.matches('input,textarea,select')||event.target.isContentEditable)return;
    if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==='z'){event.preventDefault();$(event.shiftKey?'#editor-redo':'#editor-undo').click();return;}
    if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==='y'){event.preventDefault();$('#editor-redo').click();return;}
    if(event.ctrlKey||event.metaKey||event.altKey||event.target.closest('.editor-zones-panel,.flat-color-workspace,.flat-color-reviewer'))return;
    if(event.code==='Space'&&!event.repeat&&(event.target===document.body||event.target.closest('#drop-zone'))){event.preventDefault();spaceTool=tool;tool='pan';syncVisibility();}
    else if(event.key==='ArrowUp'&&selected.size&&mode==='traces'){event.preventDefault();moveSelection(-1);}
    else if(event.key==='ArrowDown'&&selected.size&&mode==='traces'){event.preventDefault();moveSelection(1);}
    else {const key={v:'select',h:'pan',b:'add',e:'remove',l:'lasso'}[event.key.toLowerCase()];if(key&&(!['add','remove'].includes(key)||mode==='mask')&&(key!=='lasso'||mode==='traces')){workspace.cancelLasso();tool=key;syncStatus();syncVisibility();}}
  });
  document.addEventListener('keyup',event=>{if(event.code==='Space'&&spaceTool!==null){tool=spaceTool;spaceTool=null;syncStatus();syncVisibility();}});
  document.addEventListener('click',event=>{for(const menu of $$('.editor-menu'))if(!menu.contains(event.target))menu.open=false;});
  function refreshStrokes(){lastSvg='';render();if(activeView()==='animation')playAnimation();}
  function setOuterWidth(width){const next=E.clone(doc());for(const stroke of next.strokes)if(stroke.outer)stroke.width=width;change('Cambiar grosor exterior',next);}
  window.StudioEditor={processingSourceFile,flatColorPending,paintExportBlocker,serializeFlatColor:()=>flatWorkspace.serialize(),restoreFlatColor,validateFlatColorProject,flatColorBusy:()=>flatWorkspace.busy(),dockedInspector:true,localMaskPreview:true,refreshMaskPreview,loaded,generated,changedView,maskPreview,layersChanged:syncVisibility,svg,serialize,restore,validateProject:validateEditor,validateResult,refreshStrokes,setOuterWidth,maskEdits:()=>E.clone(doc().maskEdits),hasStrokes:()=>Boolean(doc().strokes.length),geometry:workspace.geometry,analyzeGroups:workspace.analyze,beginGeneration:()=>{flatWorkspace.cancel();workspace.reset();strokeInspector?.reset();pendingVersion=state.result?captureVersion():null;},select,setMode};
  window.StudioEditor.organization=StructuredOrganization.attach(E,{
    read:doc,scope:()=>history,revision:()=>state.revision,
    available:()=>Boolean(state.file&&state.result&&doc().strokes.length&&!state.restoring&&!restoring&&!$('#processing-dialog').open&&!workspace.isBusy()&&!flatWorkspace.busy()),
    commit:(next,label)=>E.commit(history,label,next),
    afterCommit:()=>{markDirty();render();if(activeView()==='mask')scheduleLiveMask();},
    selection:()=>[...selected],select,
    historyInfo:()=>({past:history.past.length,future:history.future.length,limit:history.limit}),
  });
  document.body.classList.add('manual-studio');brushCursor.hidden=true;
  if(state.file){loaded();if(state.result)generated(state.result);}else{syncStatus();syncVisibility();}
})();
