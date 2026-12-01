(function(root,factory){const api=factory(root);if(typeof module==='object'&&module.exports)module.exports=api;else root.FlatColorWorkspace=api;})(globalThis,root=>{
  'use strict';
  function createSession({stateApi,fetcher,makeForm,onChange=()=>{}}){
    let state=stateApi.create(),sketch=null,reference=null,controller=null,serial=0;
    function emit(){onChange(stateApi.serialize(state));}
    function cancel(){serial++;controller?.abort();controller=null;if(state.pending){state={...state,pending:false};emit();}}
    function inputs(files,hashes){cancel();state=stateApi.setInputs(state,hashes);sketch=files.sketch;reference=files.reference;emit();}
    function barriers(lines){cancel();state=stateApi.setBarriers(state,lines);emit();}
    function decision(value){state=stateApi.setDecision(state,value);emit();}
    async function analyze(options={}){
      if(!sketch||!reference)throw new Error('Selecciona el boceto y la referencia.');
      cancel();const request=++serial,revision=state.revision,requestSketch=sketch,requestReference=reference;controller=new AbortController();state={...state,pending:true};emit();
      try{
        const form=makeForm();form.append('sketch',requestSketch);form.append('reference',requestReference);form.append('options',JSON.stringify({...options,barriers:state.barriers}));
        const response=await fetcher('/api/flat-color/analyze',{method:'POST',body:form,signal:controller.signal});const payload=await response.json();
        if(request!==serial||requestSketch!==sketch||requestReference!==reference||revision!==state.revision)return false;
        if(!response.ok)throw new Error(typeof payload.detail==='string'?payload.detail:'No se pudieron proponer colores.');
        state=stateApi.acceptProposal(state,payload,revision);emit();return true;
      }finally{if(request===serial){controller=null;if(state.pending){state={...state,pending:false};emit();}}}
    }
    function snapshot(){return stateApi.serialize(state);}
    return {inputs,barriers,decision,analyze,cancel,snapshot};
  }
  const copy=value=>JSON.parse(JSON.stringify(value));
  const freeze=value=>{if(value&&typeof value==='object'){Object.values(value).forEach(freeze);Object.freeze(value);}return value;};
  const hash=value=>typeof value==='string'&&/^[a-f0-9]{64}$/.test(value);
  const MAX_BYTES=12*1024*1024,MAX_PIXELS=4000000;
  const error=message=>{throw new Error(message);};
  function stateApi(){return root.FlatColorState||(typeof require==='function'?require('./flat-color-state.js'):null);}
  function decodeRegionId(rgb){return (rgb[0]<<16)|(rgb[1]<<8)|rgb[2];}
  function bytesFromBase64(value){if(typeof value!=='string'||value.length>36*1024*1024||!value.length||value.length%4||!/^[A-Za-z0-9+/]*={0,2}$/.test(value))error('La imagen guardada no es válida.');return Uint8Array.from(atob(value),c=>c.charCodeAt(0));}
  async function digest(file){return Array.from(new Uint8Array(await root.crypto.subtle.digest('SHA-256',await file.arrayBuffer())),v=>v.toString(16).padStart(2,'0')).join('');}
  async function encodeFile(file){const bytes=new Uint8Array(await file.arrayBuffer());let value='';for(let i=0;i<bytes.length;i+=32768)value+=String.fromCharCode(...bytes.subarray(i,i+32768));return btoa(value);}
  function fileFromData(data,name,type){return new File([bytesFromBase64(data)],name,{type});}
  async function decodeImage(file){
    // decode_rgba() applies EXIF orientation once; match that canonical geometry.
    const bitmap=await root.createImageBitmap(file,{imageOrientation:'from-image'});
    if(!bitmap.width||!bitmap.height||bitmap.width*bitmap.height>MAX_PIXELS){bitmap.close();error('La imagen admite un máximo de 4 000 000 píxeles.');}
    return bitmap;
  }
  function validOptions(options,dimensions){
    if(!options||typeof options!=='object'||Array.isArray(options)||!Number.isInteger(options.palette_size)||options.palette_size<2||options.palette_size>32)error('Las opciones de color no son válidas.');
    const m=options.reference_to_sketch;
    if(m!==null&&m!==undefined){if(!Array.isArray(m)||m.length!==2||m.some(row=>!Array.isArray(row)||row.length!==3||row.some(v=>!Number.isFinite(v)))||m[0][0]<.25||m[0][0]>4||m[1][1]!==m[0][0]||m[0][1]!==0||m[1][0]!==0||Math.abs(m[0][2])>2*dimensions.width||Math.abs(m[1][2])>2*dimensions.height)error('El ajuste de la referencia no es válido.');}
    return true;
  }
  /* A snapshot is just {id}. Binary inputs, applied PNGs and proposal maps are
     immutable entries shared by every undo/version record. */
  function createWorkspaceModel(config={}){
    const S=config.stateApi||stateApi(),fetcher=config.fetcher||root.fetch.bind(root),makeForm=config.makeForm||(()=>new FormData()),decode=config.decodeImage||decodeImage,sha=config.digest||digest,encode=config.encodeFile||encodeFile,fromData=config.fileFromData||fileFromData;
    let records={},assets={},proposals={},current=null,clean=null,sketch=null,sketchHash=null,dimensions={width:0,height:0},serial=0,controller=null,pending=false,ready=Promise.resolve(),counter=0;
    const prefix=typeof root.crypto?.randomUUID==='function'?root.crypto.randomUUID():`${Date.now()}-${Math.random().toString(36).slice(2)}`;
    const id=kind=>`${kind}-${prefix}-${++counter}`;
    const emit=()=>config.onUpdate?.();
    function record(){return current?records[current]:null;}
    function expanded(r=record()){const s=copy(r?.state||S.create());s.proposal=s.proposalId?proposals[s.proposalId]:null;delete s.proposalId;s.pending=pending;return s;}
    function write(state,changes={},label){
      const previous=record(),compact=copy({...state,proposal:null});if(state.proposal){proposals[state.proposal.proposal_hash]||=freeze(copy(state.proposal));compact.proposalId=state.proposal.proposal_hash;}else compact.proposalId=null;delete compact.proposal;compact.pending=false;
      current=id('snapshot');records[current]={...(previous||{}),state:compact,options:{palette_size:12,reference_to_sketch:null},...copy(changes)};
      // Preserve current options when only decisions change.
      if(previous&&!Object.hasOwn(changes,'options'))records[current].options=copy(previous.options);
      emit();if(label)config.onChange?.(label,{id:current});return {id:current};
    }
    function cancel(){serial++;controller?.abort();controller=null;pending=false;emit();}
    function appliedChanged(before){if(before!==record()?.appliedId)config.onApplied?.();}
    function getSnapshot(){return current?{id:current}:null;}
    function hasSnapshot(snapshot){return snapshot==null||Boolean(snapshot&&typeof snapshot.id==='string'&&Object.hasOwn(records,snapshot.id));}
    function restoreSnapshot(snapshot){if(!hasSnapshot(snapshot))error('No se encuentra la revisión de color.');const next=snapshot?.id||clean;if(current===next)return;const before=record()?.appliedId;cancel();current=next;emit();appliedChanged(before);}
    function reset(file){
      cancel();const before=record()?.appliedId;Object.values(assets).forEach(a=>a.bitmap.close?.());sketch=file||null;sketchHash=null;records={};assets={};proposals={};current=null;dimensions=config.dimensions?.()||{width:0,height:0};
      write(S.create(),{referenceId:null,appliedId:null,appliedRevision:null,appliedProposalHash:null,sourceKey:id('original'),generatedKey:null});clean=current;appliedChanged(before);
      const source=file;ready=(async()=>{if(!source)return;const value=await sha(source);if(source!==sketch)return;sketchHash=value;dimensions=config.dimensions?.()||dimensions;})();return ready;
    }
    async function addAsset(file,kind,extra={}){
      if(!file||!['image/png','image/jpeg'].includes(file.type)||file.size>(kind==='reference'?MAX_BYTES:24*1024*1024))error('Selecciona una imagen PNG o JPEG de hasta 12 MiB.');
      const bitmap=await decode(file);let value;try{value=await sha(file);}catch(e){bitmap.close?.();throw e;}const existing=Object.values(assets).find(a=>a.kind===kind&&a.sha256===value);if(existing){bitmap.close?.();return existing;}return {id:id(kind),file,bitmap,kind,name:file.name,type:file.type,sha256:value,width:bitmap.width,height:bitmap.height,...extra};
    }
    async function setReference(file){
      if(config.canInteract?.()===false)return false;cancel();const ticket=serial;pending=true;emit();
      try{await ready;if(ticket!==serial)return false;if(!sketch||sketch.size>MAX_BYTES||dimensions.width*dimensions.height>MAX_PIXELS)error('La transferencia admite bocetos de hasta 12 MiB y 4 000 000 píxeles.');const asset=await addAsset(file,'reference');if(ticket!==serial){if(!assets[asset.id])asset.bitmap.close?.();return false;}
        assets[asset.id]=asset;const state=S.setInputs(expanded(),{sketch:sketchHash,reference:asset.sha256});pending=false;write(state,{referenceId:asset.id},'Cambiar referencia cromática');return true;
      }finally{if(ticket===serial){pending=false;emit();}}
    }
    function changeOptions(options){if(pending||config.canInteract?.()===false)return;validOptions(options,dimensions);cancel();const state=expanded();state.proposal=null;state.decisions={};state.revision++;write(state,{options},'Ajustar referencia cromática');}
    function barriers(lines){if(pending||config.canInteract?.()===false)return;const state=S.setBarriers({...expanded(),proposal:null},lines);for(const line of lines)for(const p of line)if(p[0]>=dimensions.width||p[1]>=dimensions.height)error('La barrera queda fuera del boceto.');cancel();write(state,{},'Editar barreras de color');}
    function decision(value){if(pending||config.canInteract?.()===false)return;const state=expanded(),next=S.setDecision({...state,proposal:state.proposal?{}:null},value);next.proposal=state.proposal;write(next,{},value.status==='locked'?'Conservar color original':'Ajustar color manual');}
    function renderDecisions(state){return state.proposal.regions.map(region=>{const decision=state.decisions[region.id];return decision.status==='locked'||decision.color===null?{region_id:region.id,color:null,status:'locked'}:{region_id:region.id,color:decision.color,status:'confirmed'};});}
    function formFor(state,r){const form=makeForm();form.append('sketch',sketch);form.append('reference',assets[r.referenceId].file);form.append('options',JSON.stringify({...r.options,barriers:state.barriers}));return form;}
    async function request(kind){
      if(pending||config.canInteract?.()===false)return false;const starting=current;await ready;if(starting!==current||pending)return false;const r=record(),state=expanded();if(!sketch||!r?.referenceId)error('Selecciona el boceto y la referencia cromática.');if(kind!=='analyze'&&!S.canApply(state))error('No hay una propuesta de color disponible para aplicar o exportar.');
      const ticket=++serial,snapshot=current,source=sketch;controller=new AbortController();pending=true;emit();
      try{
        const form=formFor(state,r);if(kind!=='analyze'){form.append('decisions',JSON.stringify(renderDecisions(state)));form.append('expected_proposal_hash',state.proposal.proposal_hash);}
        const response=await fetcher(`/api/flat-color/${kind}`,{method:'POST',body:form,signal:controller.signal});
        const payload=kind==='export'&&response.ok?await response.blob():await response.json();
        if(ticket!==serial||current!==snapshot||source!==sketch)return false;
        if(!response.ok)error(payload.detail==='The proposal is invalid or stale'?'La propuesta guardada ya no corresponde al algoritmo actual. Pulsa «Proponer y aplicar colores» para actualizarla.':typeof payload.detail==='string'?payload.detail:'No se pudo completar la transferencia de color.');
        if(kind==='analyze'){
          let next=S.acceptProposal(state,payload,state.revision);const bitmap=await decode(fromData(payload.region_map_png,'regiones.png','image/png'));if(bitmap.width!==dimensions.width||bitmap.height!==dimensions.height){bitmap.close?.();error('El mapa de regiones no coincide con el boceto.');}bitmap.close?.();
          let locked=false;for(const region of payload.regions)if(region.editable_area===0){next.decisions[region.id]={region_id:region.id,color:null,status:'locked'};locked=true;}if(locked)next.revision++;
          if(ticket!==serial||current!==snapshot)return false;pending=false;write(next,{},'Proponer colores');
        }else if(kind==='render'){
          if(!hash(payload.result_hash)||!payload.report||payload.report.protected_pixels_changed!==0||payload.report.outside_allowed_pixels_changed!==0)error('El resultado no supera la protección del boceto.');
          const asset=await addAsset(fromData(payload.composite_png,'boceto-coloreado.png','image/png'),'applied',{resultHash:payload.result_hash,sourceHash:sketchHash});
          if(asset.width!==dimensions.width||asset.height!==dimensions.height){asset.bitmap.close?.();error('El resultado no coincide con el tamaño del boceto.');}
          if(ticket!==serial||current!==snapshot){if(!assets[asset.id])asset.bitmap.close?.();return false;}assets[asset.id]=asset;pending=false;write(state,{appliedId:asset.id,appliedRevision:state.revision,appliedProposalHash:state.proposal.proposal_hash,sourceKey:asset.id},'Aplicar color al proyecto');config.onApplied?.();
        }else{config.onExport?.(payload);}
        return true;
      }catch(e){if(e.name==='AbortError'||ticket!==serial)return false;throw e;}finally{if(ticket===serial){controller=null;pending=false;emit();}}
    }
    function processingFile(){return assets[record()?.appliedId]?.file||sketch;}
    function sourceRevision(){return record()?.sourceKey||null;}
    function generated(){if(!record())return;write(expanded(),{generatedKey:sourceRevision()});}
    function isApplied(){const r=record();return Boolean(r?.appliedId&&r.appliedRevision===r.state?.revision&&r.appliedProposalHash===r.state?.proposalId);}
    function isPending(){const r=record();return Boolean(r&&(r.appliedId||r.generatedKey)&&r.sourceKey!==r.generatedKey);}
    function paintExportBlocker(){
      const r=record();if(!r?.referenceId)return '';
      if(isApplied())return isPending()?'Actualiza las capas para exportar el color aplicado.':'';
      if(!r.state.proposalId)return 'La referencia todavía no se ha aplicado. Pulsa «Proponer y aplicar colores» para iniciar la transferencia automática.';
      return 'La propuesta está lista para aplicarse. Pulsa «Aplicar color al proyecto» para volver a renderizarla.';
    }
    async function serialize(){await ready;const stored={version:1,sketchHash,current,clean,records:copy(records),proposals:copy(proposals),assets:{}},storedAssets={...assets};for(const [key,a] of Object.entries(storedAssets))stored.assets[key]={kind:a.kind,name:a.name,type:a.type,sha256:a.sha256,width:a.width,height:a.height,base64:await encode(a.file),...(a.kind==='applied'?{resultHash:a.resultHash,sourceHash:a.sourceHash}:{})};return stored;}
    async function prepare(saved,file,dims){
      if(!saved||saved.version!==1||!hash(saved.sketchHash)||!saved.records||!saved.proposals||!saved.assets||Object.keys(saved.records).length>10000||Object.keys(saved.assets).length>4096||!Object.hasOwn(saved.records,saved.current)||!Object.hasOwn(saved.records,saved.clean))error('El proyecto de color no es válido.');
      if(!file||await sha(file)!==saved.sketchHash)error('El color guardado no corresponde al boceto original.');
      if(!Number.isSafeInteger(dims?.width)||!Number.isSafeInteger(dims?.height)||dims.width<1||dims.height<1||(Object.keys(saved.assets).length||Object.keys(saved.proposals).length)&&dims.width*dims.height>MAX_PIXELS)error('El tamaño del boceto no es válido.');
      const decoded={};for(const key of Object.keys(saved.records))if(!/^snapshot-[A-Za-z0-9-]+$/.test(key))error('Una revisión de color no es válida.');for(const key of Object.keys(saved.assets))if(!/^(reference|applied)-[A-Za-z0-9-]+$/.test(key))error('Una imagen del proyecto de color no es válida.');
      try{
        for(const [key,a] of Object.entries(saved.assets)){
          if(!a||!['reference','applied'].includes(a.kind)||!hash(a.sha256)||typeof a.name!=='string'||a.name.length>512||!['image/png','image/jpeg'].includes(a.type)||a.kind==='applied'&&(a.type!=='image/png'||!hash(a.resultHash)||a.sourceHash!==saved.sketchHash))error('Una imagen del proyecto de color no es válida.');
          const source=fromData(a.base64,a.name,a.type);if(source.size>(a.kind==='reference'?MAX_BYTES:24*1024*1024)||await sha(source)!==a.sha256)error('Una imagen del proyecto de color está dañada.');
          const bitmap=await decode(source);decoded[key]={...a,file:source,bitmap,id:key};if(bitmap.width!==a.width||bitmap.height!==a.height||a.kind==='applied'&&(bitmap.width!==dims.width||bitmap.height!==dims.height))error('El tamaño de una imagen guardada no coincide.');
        }
        for(const [key,p] of Object.entries(saved.proposals)){
          if(key!==p.proposal_hash||p.source_sha256!==saved.sketchHash||!hash(key)||!Array.isArray(p.regions)||p.regions.length>65535)error('Una propuesta de color no es válida.');
          const bitmap=await decode(fromData(p.region_map_png,'regiones.png','image/png'));try{if(bitmap.width!==dims.width||bitmap.height!==dims.height)error('El mapa guardado no coincide con el boceto.');}finally{bitmap.close?.();}
        }
        for(const r of Object.values(saved.records)){
          if(!r||!r.state||typeof r.sourceKey!=='string'||r.sourceKey.length>200||r.generatedKey!==null&&typeof r.generatedKey!=='string'||r.referenceId!==null&&decoded[r.referenceId]?.kind!=='reference'||r.appliedId!==null&&decoded[r.appliedId]?.kind!=='applied'||r.appliedRevision!==undefined&&r.appliedRevision!==null&&(!Number.isSafeInteger(r.appliedRevision)||r.appliedRevision<0)||!r.appliedId&&r.appliedRevision!==undefined&&r.appliedRevision!==null||r.appliedProposalHash!==undefined&&r.appliedProposalHash!==null&&!hash(r.appliedProposalHash)||!r.appliedId&&r.appliedProposalHash!==undefined&&r.appliedProposalHash!==null)error('Una revisión de color no es válida.');
          validOptions(r.options,dims);const state=copy(r.state);state.proposal=state.proposalId?saved.proposals[state.proposalId]:null;if(state.proposalId&&!state.proposal)error('Falta una propuesta de color.');delete state.proposalId;S.validate(state);
          if(state.sketchHash!==null&&state.sketchHash!==saved.sketchHash||r.referenceId&&state.referenceHash!==decoded[r.referenceId].sha256||!r.referenceId&&state.referenceHash!==null||r.appliedId&&r.sourceKey!==r.appliedId||r.appliedRevision!==undefined&&r.appliedRevision!==null&&r.appliedRevision>state.revision)error('Las entradas de una revisión no coinciden.');
          for(const line of state.barriers)for(const p of line)if(p[0]>=dims.width||p[1]>=dims.height)error('Una barrera guardada está fuera del boceto.');
        }
        return decoded;
      }catch(e){Object.values(decoded).forEach(a=>a.bitmap.close?.());throw e;}
    }
    async function validate(saved,file,dims){const decoded=await prepare(saved,file,dims);Object.values(decoded).forEach(a=>a.bitmap.close?.());return true;}
    async function restore(saved,file=sketch){if(saved==null){await reset(file);return true;}const dims=config.dimensions?.()||dimensions,ticket=serial;const decoded=await prepare(saved,file,dims);if(ticket!==serial){Object.values(decoded).forEach(a=>a.bitmap.close?.());return false;}const before=record()?.appliedId;cancel();Object.values(assets).forEach(a=>a.bitmap.close?.());records=copy(saved.records);proposals=Object.fromEntries(Object.entries(saved.proposals).map(([key,p])=>[key,freeze(copy(p))]));assets=decoded;current=saved.current;clean=saved.clean;sketch=file;sketchHash=saved.sketchHash;dimensions=dims;ready=Promise.resolve();emit();appliedChanged(before);return true;}
    async function analyzeAndApply(){const analyzed=await request('analyze');return analyzed?request('render'):false;}
    return {reset,setReference,changeOptions,barriers,decision,analyze:analyzeAndApply,apply:()=>request('render'),export:()=>request('export'),cancel,busy:()=>pending,getSnapshot,restoreSnapshot,hasSnapshot,serialize,restore,validate,processingFile,sourceRevision,generated,isPending,isApplied,paintExportBlocker,state:expanded,record:()=>copy(record()),asset:key=>assets[key]||null,dimensions:()=>({...dimensions})};
  }
  async function validate(saved,sketchFile,dimensions){return createWorkspaceModel({fetcher:()=>{},dimensions:()=>dimensions}).validate(saved,sketchFile,dimensions);}
  function mount(host,callbacks={}){
    const document=host.ownerDocument,el=(tag,attrs={},text)=>{const n=document.createElement(tag);for(const [k,v]of Object.entries(attrs))n.setAttribute(k,v);if(text!==undefined)n.textContent=text;return n;};
    const markup=(n,html)=>{const t=document.createElement('template');t.innerHTML=html;n.append(t.content);};
    const panel=el('section',{class:'flat-color-workspace','aria-labelledby':'flat-color-title'});
    markup(panel,'<div class="flat-color-heading"><strong id="flat-color-title">Colorear desde referencia</strong><span>Colores planos · tinta original</span></div><div class="flat-color-inputs"><figure><img data-fc="sketch-thumb" alt="Boceto original" hidden><figcaption>Boceto</figcaption><span data-fc="sketch-name">Carga un boceto magenta.</span></figure><figure><img data-fc="reference-thumb" alt="Referencia cromática" hidden><figcaption>Referencia cromática</figcaption><button type="button" data-fc="reference-button">Elegir referencia</button><input data-fc="reference-file" type="file" accept="image/png,image/jpeg" hidden></figure></div><p>El boceto debe ser opaco, con tinta magenta e interiores blancos. PNG o JPEG, hasta 12 MiB y 4 millones de píxeles por imagen.</p><details class="flat-color-alignment"><summary>Ajustar referencia</summary><label>Paleta <input data-fc="palette" type="number" min="2" max="32" value="12"></label><label>Escala uniforme <input data-fc="scale" type="number" min="0.25" max="4" step="0.01" value="1"></label><label>Posición X (px) <input data-fc="x" type="number" step="1" value="0"></label><label>Posición Y (px) <input data-fc="y" type="number" step="1" value="0"></label><button type="button" data-fc="auto-align">Alineación automática</button></details><div class="flat-color-actions"><button type="button" class="flat-color-primary" data-fc="analyze">Proponer colores</button><button type="button" data-fc="cancel" hidden>Cancelar</button></div><p data-fc="status" role="status" aria-live="polite">Elige una referencia para comenzar.</p><button type="button" data-fc="open" aria-expanded="false">Inspeccionar en el visor</button><button type="button" data-fc="apply" disabled>Aplicar color al proyecto</button><button type="button" data-fc="export" disabled>Exportar colores planos · ZIP</button><p data-fc="applied" hidden>Color aplicado · actualiza las capas</p>');host.prepend(panel);
    const layer=el('div',{class:'flat-color-layer',hidden:''}),canvas=el('canvas',{'aria-label':'Comparación y selección de regiones de color',tabindex:'0'});layer.append(canvas);(callbacks.artboard||host).append(layer);
    const reviewer=el('aside',{class:'flat-color-reviewer','aria-labelledby':'flat-color-review-title',hidden:''});
    markup(reviewer,'<div class="flat-color-review-heading"><strong id="flat-color-review-title">Colores de referencia</strong><button type="button" data-fc="close" aria-label="Cerrar inspección de colores">×</button></div><div class="flat-color-review-body"><label>Vista <select data-fc="view"><option value="proposal">Propuesta</option><option value="overlay">Superposición</option><option value="sketch">Boceto</option><option value="reference">Referencia alineada</option></select></label><label data-fc="opacity-label" hidden>Opacidad de referencia <input data-fc="opacity" type="range" min="0" max="100" value="50"></label><p data-fc="count" role="status" aria-live="polite"></p><div class="flat-color-tools" role="group" aria-label="Herramientas de color"><button type="button" data-fc="select" aria-pressed="true">Seleccionar región</button><button type="button" data-fc="barrier" aria-pressed="false">Dibujar barrera</button></div><p data-fc="tool-help">Pulsa una región en el dibujo o elige una de la lista.</p><button type="button" data-fc="clear-barriers">Quitar barreras</button><div data-fc="selection" hidden><strong data-fc="selected-name"></strong><p data-fc="selected-status"></p><div data-fc="candidates" class="flat-color-candidates" aria-label="Colores candidatos"></div><label>Color manual <input data-fc="manual" type="color" value="#ffffff"></label><button type="button" data-fc="confirm">Aplicar color manual</button><button type="button" data-fc="lock">Bloquear · conservar original</button><p data-fc="reasons"></p></div><div data-fc="regions" class="flat-color-regions" aria-label="Regiones de color"></div><details data-fc="tiny"><summary data-fc="tiny-summary">Regiones diminutas</summary><div data-fc="tiny-regions" class="flat-color-regions"></div></details></div>');(callbacks.viewer||host).append(reviewer);
    const $=key=>panel.querySelector(`[data-fc="${key}"]`)||reviewer.querySelector(`[data-fc="${key}"]`);
    let visible=false,reviewOpen=false,selected=null,tool='select',line=null,map=null,mapKey=null,sketchBitmap=null,sketchUrl=null,referenceUrl=null,referenceKey=null,preview=null,paintTicket=0,listLimit=100,tinyLimit=100;
    const saveBlob=blob=>{const url=URL.createObjectURL(blob),a=el('a',{href:url,download:'colores-planos.zip'});a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
    const model=createWorkspaceModel({dimensions:callbacks.dimensions,canInteract:callbacks.canInteract,onChange:callbacks.changed,onApplied:callbacks.applied,onUpdate:()=>{render();callbacks.updated?.();},onExport:saveBlob});
    const run=fn=>async(...args)=>{try{await fn(...args);}catch(e){callbacks.toast?.(e.message||'No se pudo completar la transferencia de color.');}};
    function visibility(){panel.hidden=!visible;layer.hidden=!(visible&&reviewOpen&&sketchBitmap);reviewer.hidden=!(visible&&reviewOpen);$('open').setAttribute('aria-expanded',String(reviewOpen));if(visible&&reviewOpen)draw();}
    function setVisible(value){visible=Boolean(value);visibility();}
    function matrix(){const r=model.record();return r?.options.reference_to_sketch||model.state().proposal?.transform||[[1,0,0],[0,1,0]];}
    async function prepareMap(proposal){
      const key=proposal?.proposal_hash;if(key===mapKey)return;mapKey=key;map=null;preview=null;const ticket=++paintTicket;if(!proposal)return;
      try{const bitmap=await decodeImage(fileFromData(proposal.region_map_png,'regiones.png','image/png'));const off=el('canvas');off.width=bitmap.width;off.height=bitmap.height;const ctx=off.getContext('2d',{willReadFrequently:true});ctx.drawImage(bitmap,0,0);bitmap.close();const pixels=ctx.getImageData(0,0,off.width,off.height);if(ticket!==paintTicket)return;map={pixels:pixels.data,width:off.width,height:off.height};draw();}catch(e){if(ticket===paintTicket)callbacks.toast?.('No se pudo abrir el mapa de regiones.');}
    }
    function draw(){
      if(!visible||!reviewOpen)return;const dims=callbacks.dimensions?.()||model.dimensions();if(!dims.width||!dims.height)return;if(canvas.width!==dims.width||canvas.height!==dims.height){canvas.width=dims.width;canvas.height=dims.height;}const ctx=canvas.getContext('2d'),state=model.state(),view=$('view').value;ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,canvas.width,canvas.height);ctx.imageSmoothingEnabled=false;ctx.fillStyle='#fff';ctx.fillRect(0,0,canvas.width,canvas.height);
      if(sketchBitmap&&view!=='reference')ctx.drawImage(sketchBitmap,0,0);
      const ref=model.asset(model.record()?.referenceId);if(ref&&(view==='reference'||view==='overlay')){const m=matrix();ctx.save();ctx.globalAlpha=view==='overlay'?Number($('opacity').value)/100:1;ctx.setTransform(m[0][0],0,0,m[1][1],m[0][2],m[1][2]);ctx.drawImage(ref.bitmap,0,0);ctx.restore();}
      if(map&&(view==='proposal'||view==='overlay')){
        const image=ctx.getImageData(0,0,canvas.width,canvas.height),pixels=image.data,source=map.pixels;const colors=state.proposal?.regions.map(region=>{const d=state.decisions[region.id];return d?.color&&d.status!=='locked'?[parseInt(d.color.slice(1,3),16),parseInt(d.color.slice(3,5),16),parseInt(d.color.slice(5,7),16)]:null;})||[];
        const ids=state.proposal?.regions.map(r=>r.id)||[],review=state.proposal?.assignments.map(a=>a.status==='review')||[],selectedIndex=ids.indexOf(selected)+1;for(let i=0;i<source.length;i+=4){const n=(source[i]<<16)|(source[i+1]<<8)|source[i+2];if(!n)continue;const color=colors[n-1];if(color&&view==='proposal'){pixels[i]=color[0];pixels[i+1]=color[1];pixels[i+2]=color[2];pixels[i+3]=255;}if(n===selectedIndex){pixels[i]=Math.round(pixels[i]*.65+242*.35);pixels[i+1]=Math.round(pixels[i+1]*.65+140*.35);pixels[i+2]=Math.round(pixels[i+2]*.65+53*.35);}else if(review[n-1]&&((i/4%canvas.width+Math.floor(i/4/canvas.width))%12<2)){pixels[i]=200;pixels[i+1]=70;pixels[i+2]=35;}}
        ctx.putImageData(image,0,0);
      }
      ctx.save();ctx.strokeStyle='#008fbc';ctx.lineWidth=Math.max(1,canvas.width/700);ctx.setLineDash([canvas.width/150,canvas.width/250]);for(const points of [...state.barriers,...(line?[line]:[])]){ctx.beginPath();points.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.stroke();}ctx.restore();
    }
    const labels={review:'Candidato con baja confianza',proposed:'Candidato automático',confirmed:'Color asignado',locked:'Original conservado'};
    const reasons={insufficient_alignment:'La alineación necesita revisión.',insufficient_samples:'Pocas muestras de color.',insufficient_coverage:'La referencia no cubre toda la región.',ambiguous_color:'Hay varios colores en esta región.',low_margin:'Los candidatos tienen un soporte similar.',no_editable_pixels:'Esta región conserva el original porque no tiene píxeles autorizados para relleno.'};
    function choose(id){selected=id;tool='select';render();}
    function render(){
      const state=model.state(),r=model.record(),busy=model.busy()||callbacks.canInteract?.()===false,proposal=state.proposal,regions=proposal?.regions||[],lowConfidenceCount=proposal?.assignments.filter(a=>a.status==='review').length||0,applied=model.isApplied(),ref=model.asset(r?.referenceId);
      if(selected&&!state.decisions[selected])selected=null;
      $('reference-button').textContent=ref?'Cambiar referencia':'Elegir referencia';$('reference-button').disabled=busy||!callbacks.sketch?.();$('analyze').textContent='Proponer y aplicar colores';$('analyze').disabled=busy||!ref||!callbacks.sketch?.();$('cancel').hidden=!model.busy();$('apply').textContent=applied?'Reaplicar color al proyecto':'Aplicar color al proyecto';$('apply').disabled=busy||!stateApi().canApply(state);$('export').disabled=$('apply').disabled;$('clear-barriers').disabled=busy||!state.barriers.length;$('barrier').disabled=busy||!ref;$('select').disabled=busy;$('confirm').textContent='Aplicar color manual';
      $('status').textContent=model.busy()?'Procesando colores…':proposal?`${regions.length} regiones · ${lowConfidenceCount} con señales de baja confianza${applied?' · Colores aplicados automáticamente.':''}${proposal.ineffective_barriers?' · Una barrera no divide ninguna región.':''}`:ref?'Referencia preparada. Ajusta lo necesario y pulsa «Proponer y aplicar colores».':'Elige una referencia para comenzar.';
      $('count').textContent=proposal?`${lowConfidenceCount} de ${regions.length} regiones con señales de baja confianza${applied?'. Transferencia aplicada automáticamente.':''}`:'Sin propuesta. Ajusta la referencia y propone colores.';$('applied').hidden=!model.isPending();
      for(const key of ['palette','scale','x','y','auto-align'])$(key).disabled=busy;const m=matrix();if(document.activeElement!==$('palette'))$('palette').value=r?.options.palette_size||12;for(const [key,value]of [['scale',m[0][0]],['x',m[0][2]],['y',m[1][2]]])if(document.activeElement!==$(key))$(key).value=value;
      $('opacity-label').hidden=$('view').value!=='overlay';$('select').setAttribute('aria-pressed',String(tool==='select'));$('barrier').setAttribute('aria-pressed',String(tool==='barrier'));canvas.classList.toggle('drawing-barrier',tool==='barrier');$('tool-help').textContent=tool==='barrier'?'Arrastra sobre el boceto para separar superficies. Las barreras solo afectan al color; después vuelve a proponer.':'Pulsa una región en el dibujo o elige una de la lista.';
      for(const key of ['regions','tiny-regions','candidates'])$(key).replaceChildren();let tiny=0,large=0;
      for(const region of regions){const small=region.tiny||region.area<25;if(small){tiny++;if(!$('tiny').open||tiny>tinyLimit)continue;}else if(++large>listLimit)continue;const d=state.decisions[region.id],assignment=proposal.assignments.find(a=>a.region_id===region.id),status=assignment?.status==='review'?(d.status==='locked'?'Original conservado · baja confianza':'Candidato con baja confianza'):labels[d.status],button=el('button',{type:'button','aria-pressed':String(selected===region.id),class:'flat-color-region'},`${region.id.slice(1)} · ${status}`);const swatch=el('span',{class:'flat-color-swatch','aria-hidden':'true'});swatch.style.backgroundColor=d.color||'transparent';button.prepend(swatch);button.disabled=busy;button.addEventListener('click',()=>choose(region.id));$(small?'tiny-regions':'regions').append(button);}
      for(const [key,total,limit]of [['regions',large,listLimit],['tiny-regions',tiny,tinyLimit]])if(total>limit){const more=el('button',{type:'button'},`Mostrar 100 más (${limit} de ${total})`);more.addEventListener('click',()=>{if(key==='regions')listLimit+=100;else tinyLimit+=100;render();});$(key).append(more);}
      $('tiny').hidden=!tiny;$('tiny-summary').textContent=`Regiones diminutas · ${tiny} (menos de 25 px)`;$('selection').hidden=!selected;
      if(selected){const d=state.decisions[selected],assignment=proposal.assignments.find(a=>a.region_id===selected),region=regions.find(value=>value.id===selected),editable=Boolean(region?.editable_area);$('selected-name').textContent=`Región ${selected.slice(1)}`;$('selected-status').textContent=assignment?.status==='review'?(d.status==='locked'?'Original conservado · baja confianza':'Candidato con baja confianza'):labels[d.status];$('manual').value=d.color||'#ffffff';$('reasons').textContent=(assignment.reasons||[]).map(r=>reasons[r]||r).join(' ');for(const candidate of assignment.candidates||[]){const color=Array.isArray(candidate)?candidate[0]:candidate.color;const button=el('button',{type:'button',title:color,'aria-label':`Elegir ${color}`},color);button.style.setProperty('--swatch',color);button.disabled=busy||!editable;button.addEventListener('click',()=>{$('manual').value=color;});$('candidates').append(button);}for(const key of ['manual','confirm','lock'])$(key).disabled=busy||!editable;}
      if(referenceKey!==r?.referenceId){referenceKey=r?.referenceId;if(referenceUrl){URL.revokeObjectURL(referenceUrl);referenceUrl=null;}if(ref){referenceUrl=URL.createObjectURL(ref.file);$('reference-thumb').src=referenceUrl;$('reference-thumb').hidden=false;}else{$('reference-thumb').removeAttribute('src');$('reference-thumb').hidden=true;}}
      prepareMap(proposal);draw();
    }
    $('reference-button').addEventListener('click',()=>$('reference-file').click());$('reference-file').addEventListener('change',run(async()=>{const file=$('reference-file').files[0];$('reference-file').value='';if(file&&await model.setReference(file)){reviewOpen=true;visibility();}}));
    $('analyze').addEventListener('click',run(async()=>{reviewOpen=true;visibility();await model.analyze();}));$('apply').addEventListener('click',run(()=>model.apply()));$('export').addEventListener('click',run(()=>model.export()));$('cancel').addEventListener('click',()=>model.cancel());$('open').addEventListener('click',()=>{reviewOpen=!reviewOpen;visibility();});$('close').addEventListener('click',()=>{reviewOpen=false;visibility();$('open').focus();});$('view').addEventListener('change',render);$('opacity').addEventListener('input',draw);$('tiny').addEventListener('toggle',render);
    for(const key of ['palette','scale','x','y'])$(key).addEventListener('change',run(()=>{const options={palette_size:Number($('palette').value),reference_to_sketch:key==='palette'?model.record().options.reference_to_sketch:[[Number($('scale').value),0,Number($('x').value)],[0,Number($('scale').value),Number($('y').value)]]};model.changeOptions(options);}));$('auto-align').addEventListener('click',run(()=>model.changeOptions({palette_size:Number($('palette').value),reference_to_sketch:null})));
    $('confirm').addEventListener('click',()=>model.decision({region_id:selected,color:$('manual').value,status:'confirmed'}));$('lock').addEventListener('click',()=>model.decision({region_id:selected,color:null,status:'locked'}));$('clear-barriers').addEventListener('click',()=>model.barriers([]));$('select').addEventListener('click',()=>{tool='select';render();});$('barrier').addEventListener('click',()=>{tool='barrier';render();});
    const point=event=>{const rect=canvas.getBoundingClientRect();return [Math.max(0,Math.min(canvas.width-1,Math.floor((event.clientX-rect.left)*canvas.width/rect.width))),Math.max(0,Math.min(canvas.height-1,Math.floor((event.clientY-rect.top)*canvas.height/rect.height)))];};
    canvas.addEventListener('pointerdown',event=>{if(event.button!==0||model.busy()||callbacks.canInteract?.()===false)return;if(tool==='barrier'){event.preventDefault();event.stopPropagation();line=[point(event)];canvas.setPointerCapture(event.pointerId);}else if(map){event.preventDefault();event.stopPropagation();const [x,y]=point(event),i=(y*map.width+x)*4,n=decodeRegionId(map.pixels.subarray(i,i+3));choose(model.state().proposal?.regions[n-1]?.id||null);}});
    canvas.addEventListener('pointermove',event=>{if(!line)return;const p=point(event),last=line[line.length-1];if(line.length<2048&&(p[0]!==last[0]||p[1]!==last[1]))line.push(p);draw();});canvas.addEventListener('pointerup',run(event=>{if(!line)return;event.stopPropagation();const points=line;line=null;if(points.length>1)model.barriers([...model.state().barriers,points]);draw();}));canvas.addEventListener('pointercancel',()=>{line=null;draw();});canvas.addEventListener('keydown',event=>{if(event.key==='Escape'){event.preventDefault();event.stopPropagation();line=null;tool='select';render();}});
    reviewer.addEventListener('keydown',event=>{if(event.key==='Escape'){event.preventDefault();event.stopPropagation();reviewOpen=false;visibility();$('open').focus();}});
    for(const node of [panel,reviewer]){node.addEventListener('wheel',event=>event.stopPropagation(),{passive:true});for(const type of ['pointerdown','dragenter','dragleave','dragover','drop'])node.addEventListener(type,event=>event.stopPropagation());}
    const reset=async file=>{selected=null;map=null;mapKey=null;line=null;reviewOpen=false;paintTicket++;sketchBitmap?.close?.();sketchBitmap=null;visibility();if(sketchUrl)URL.revokeObjectURL(sketchUrl);sketchUrl=file?URL.createObjectURL(file):null;$('sketch-thumb').hidden=!file;if(file){$('sketch-thumb').src=sketchUrl;$('sketch-name').textContent=file.name;}else{$('sketch-thumb').removeAttribute('src');$('sketch-name').textContent='Carga un boceto magenta.';}const resetting=model.reset(file);const source=file;if(source){try{const bitmap=await decodeImage(source);if(callbacks.sketch?.()===source){sketchBitmap=bitmap;visibility();}else bitmap.close();}catch(e){/* Existing Studio formats may exceed this feature's limits. */}}await resetting;render();};
    render();visibility();return {...model,reset,setVisible,refresh:render};
  }
  return {createSession,createWorkspaceModel,decodeRegionId,validate,mount};
});
