/* Thin merge consumer of the existing controlled-edit workflow. Shared stale,
   busy, raster, comparison, receipt and history behavior stays in deletion-panel. */
(function(root,factory){const common=typeof module==='object'&&module.exports?require('./deletion-panel.js'):root.TrazosDeletionPanel,api=factory(common);if(typeof module==='object'&&module.exports)module.exports=api;else root.TrazosMergePanel=api;})(globalThis,common=>{
 'use strict';
 const DEFAULTS={mode:'exact',maxGap:1,maxTangentAngle:30,maxConnectorAngle:30,maxIntersectionChecks:20000};
 const sameIds=(a,b)=>{if(!Array.isArray(a)||!Array.isArray(b)||a.length!==b.length)return false;const x=[...a].sort(),y=[...b].sort();return x.every((id,n)=>id===y[n]);};
 const configKey=c=>JSON.stringify(Object.entries(mergeConfig(c)).sort(([a],[b])=>a.localeCompare(b)));
 function mergeConfig(input={}){
  if(!input||typeof input!=='object'||Array.isArray(input))throw Error('Configuración de fusión: se requiere un objeto.');
  const c={...DEFAULTS,...input};if(!['exact','proximity'].includes(c.mode))throw Error('Configuración de fusión: modalidad no admitida.');
  for(const key of ['maxGap','maxTangentAngle','maxConnectorAngle','maxIntersectionChecks'])if(!Number.isFinite(c[key])||(key==='maxGap'?c[key]<=0:key==='maxIntersectionChecks'?c[key]<1||!Number.isInteger(c[key]):c[key]<0||c[key]>180))throw Error('Configuración de fusión no válida: '+key);
  return c;
 }
 function withTurnPolicy(config,enabled){const next={...config};if(enabled)next.junctionPolicy='round-opaque-explicit';else delete next.junctionPolicy;return next;}
 const actualMode=impact=>impact.geometry?.mode||impact.mode||impact.config?.mode||'exact';
 function canApplyImpact(impact){const intersection=impact.geometry?.connector?.intersectionAssessment||impact.intersectionAssessment;return actualMode(impact)!=='proximity'||impact.status==='complete'&&impact.coverage?.status==='complete'&&impact.connectorCoverage?.status==='complete'&&intersection?.status==='clear';}
 function controllerOptions(reversal,configuration){return {simulateMethod:'simulateMergeStrokes',applyMethod:'mergeStrokes',normalizeConfig:mergeConfig,canApplyImpact,validateIds:ids=>{if(ids.length!==2)throw Error('Selecciona exactamente dos recorridos para esta modalidad de fusión.');},extraRequestFields:()=>({reverseIds:[...reversal()]}),isCurrent:r=>sameIds(r.reverseIds||[],reversal())&&(!configuration||configKey(r.config)===configKey(configuration()))};}
 function createController(getApi,selection,reversal=()=>[],configuration){return common.createController(getApi,selection,controllerOptions(reversal,configuration));}
 function describeImpact(impact){
  const g=impact.geometry||{},connector=g.connector||impact.connector,coverage=impact.connectorCoverage||{},fmt=n=>typeof n==='number'&&Number.isFinite(n)?n.toFixed(3):'no disponible',mode=actualMode(impact),intersection=impact.intersectionAssessment||connector?.intersectionAssessment||impact.candidate?.intersectionAssessment;
  return [
   `Modalidad real: ${mode==='proximity'?'proximidad (añade una recta)':'exacta (sin geometría nueva)'}. Modalidad solicitada: ${impact.config?.mode==='proximity'?'proximidad':'exacta'}. Longitud añadida: ${fmt(g.addedLength)} px.`,
   'Fusión hipotética. IDs y procedencia: '+JSON.stringify(impact.mapping||impact.idMapping||impact.provenance||{}),
   'Orientaciones explícitas: '+JSON.stringify(impact.orientations||impact.reverseIds||[])+'. Se conservan los segmentos originales orientados.',
   ...(connector?['Recta nueva: '+JSON.stringify(connector.start)+' → '+JSON.stringify(connector.end)+'. Ángulos (grados): '+JSON.stringify(connector.angles||{})+'. Relación distancia/grosor: '+fmt(connector.distanceWidthRatio)+'.']:[]),
   ...(mode==='proximity'?[
    `Tinta total del segmento: ${fmt(coverage.connectorInkArea)} px². Tinta nueva exclusiva respecto a la unión de todo el dibujo original: ${fmt(coverage.exclusiveInkArea)} px². Comparación del segmento: ${coverage.status==='complete'?'completa según los límites activos':'PARCIAL o no resuelta; aplicación deshabilitada'}.`,
    'Intersecciones del segmento: '+JSON.stringify(intersection||{status:'no disponible'})+'. El método acotado no certifica toda la topología de tinta ni las regiones coloreables.',
    'Una abertura puede ser deliberada. Conectar exige una decisión explícita; una distancia corta no demuestra una mejora. El resaltado del segmento se muestra aparte y no interviene en la comparación raster anterior/posterior.'
   ]:['Extremos coincidentes: se conserva la política de unión exacta y no se añade ninguna recta.']),
   'Una comparación parcial o numérica no demuestra equivalencia gráfica. La fusión y las inversiones pueden cambiar la reproducción y las regiones coloreables.'
  ];
 }
 function attach(container,o){
  const el=(tag,text)=>{const n=document.createElement(tag);if(text)n.textContent=text;return n;},reversed=new Set(),controls=[],api=()=>o.api?.()||globalThis.StudioEditor?.organization;let configuration;
  const workflow=common.attachWorkflow(container,{...o,workflow:{title:'Fusión controlada',name:'fusión',slug:'fusion',className:'trazos-merge-panel',defaultConfig:DEFAULTS,explanation:'Selecciona dos recorridos abiertos, consecutivos en la secuencia manual y compatibles. Exacta conserva la geometría. Proximidad añade exclusivamente una recta entre los extremos: no suaviza ni desplaza curvas. Toda inversión y aplicación son explícitas.',controllerOptions:controllerOptions(()=>[...reversed],()=>JSON.parse(configuration.value)),describeImpact,extraViewEntries:[['originalA','Recorrido original A'],['originalB','Recorrido original B'],['connector','Segmento nuevo resaltado (vista aparte)']],onRefresh:({busy})=>{for(const control of controls)control.disabled=busy;}}});
  configuration=workflow.settings.querySelector('textarea');
  const section=el('details'),heading=el('summary','Modalidad, tolerancias y orientación explícita'),choices=el('div'),find=el('button','Consultar candidatos de fusión'),result=el('div'),turnLabel=el('label'),turn=el('input'),modeLabel=el('label'),mode=el('select');
  section.open=true;find.type='button';mode.setAttribute('aria-label','Modalidad de fusión');for(const [value,title]of [['exact','Exacta (sin geometría nueva)'],['proximity','Proximidad (añade una recta)']]){const option=el('option',title);option.value=value;mode.append(option);}modeLabel.append(el('span','Modalidad de fusión '),mode);modeLabel.style.display='block';controls.push(mode,turn,find);
  section.append(heading,modeLabel,el('p','Los valores iniciales son ajustes de partida, no umbrales óptimos universales. No se buscan parámetros automáticamente.'));
  const numeric=[];
  for(const [key,title,min,max,step]of [
   ['maxGap','Separación máxima (px)',String(Number.MIN_VALUE),null,'any'],
   ['maxTangentAngle','Tolerancia de continuidad tangente (grados)','0','180','any'],
   ['maxConnectorAngle','Tolerancia de dirección del conector (grados)','0','180','any'],
   ['maxIntersectionChecks','Máximo de comprobaciones de intersección','1',null,'1']
  ]){const label=el('label'),input=el('input');input.type='number';input.min=min;if(max!==null)input.max=max;input.step=step;input.setAttribute('aria-label',title);label.append(el('span',title+' '),input);label.style.display='block';section.append(label);controls.push(input);numeric.push([key,input]);input.addEventListener('input',()=>changeConfig(c=>({...c,[key]:input.value===''?null:Number(input.value)})));}
  turn.type='checkbox';turn.setAttribute('aria-label','Evaluar unión redonda opaca con giro');turnLabel.append(turn,document.createTextNode(' Evaluar unión redonda opaca con giro (solo extremos coincidentes)'));turnLabel.style.display='block';
  section.append(el('p','La separación debe ser mayor que cero. Las tolerancias angulares admiten de 0 a 180 grados y solo se usan para la conexión por proximidad.'),turnLabel,el('p','La política de giro conserva su alcance exacto: se usa en extremos coincidentes, también bajo modalidad Proximidad. Por defecto exige continuidad tangente exacta. La alternativa requiere tinta opaca y caps/joins redondos compatibles; debes revisar su comparación raster.'),choices,find,result);workflow.panel.insertBefore(section,workflow.settings);
  function syncControls(){try{const c=mergeConfig(JSON.parse(configuration.value));mode.value=c.mode;for(const [key,input]of numeric)input.value=String(c[key]);turn.checked=c.junctionPolicy==='round-opaque-explicit';}catch{ /* Keep the edited value visible; simulation validates before contacting the service. */ }}
  function changeConfig(update){if(workflow.phase==='applying'){syncControls();return;}try{configuration.value=JSON.stringify(update(JSON.parse(configuration.value)));configuration.dispatchEvent(new Event('input',{bubbles:true}));}catch(e){workflow.reset();result.replaceChildren(el('p','Configuración no válida: '+e.message));}}
  mode.addEventListener('change',()=>changeConfig(c=>({...c,mode:mode.value})));
  turn.addEventListener('change',()=>changeConfig(c=>withTurnPolicy(c,turn.checked)));
  configuration.addEventListener('input',()=>{syncControls();result.replaceChildren();try{mergeConfig(JSON.parse(configuration.value));}catch(e){result.append(el('p','Configuración no válida: '+e.message));}});
  let shown='';
  function refresh(){const ids=o.selection(),key=ids.join('\u0000');if(key!==shown){shown=key;reversed.clear();choices.replaceChildren();for(const id of ids){const label=el('label'),input=el('input');input.type='checkbox';input.value=id;input.addEventListener('change',()=>{if(workflow.phase==='applying'){input.checked=reversed.has(id);return;}input.checked?reversed.add(id):reversed.delete(id);workflow.reset();});label.append(input,document.createTextNode(' Invertir explícitamente '+id));label.style.cssText='display:block;overflow-wrap:anywhere';choices.append(label);}result.replaceChildren();workflow.reset();}for(const input of choices.querySelectorAll('input'))input.disabled=workflow.busy;workflow.refresh();}
  find.onclick=async()=>{try{find.disabled=true;const source=api().getDocument(),snapshot=configuration.value;if(source.status!=='ok')throw Error('No hay documento disponible');const response=await api().findMergeCandidates({...mergeConfig(JSON.parse(snapshot)),maxCandidates:10000,maxChecks:50000});const now=api().getDocument();if(JSON.stringify(source.expected)!==JSON.stringify(now.expected)||snapshot!==configuration.value)throw Error('Documento o configuración cambiados; vuelve a consultar.');const report=response.report||response.candidatesReport||response;const all=Array.isArray(report.candidates)?report.candidates:Array.isArray(response.candidates)?response.candidates:[];const selected=new Set(o.selection());const candidates=selected.size===2?all.filter(c=>{const ids=c.ids||c.strokeIds||c.participants?.map(p=>p.id)||[];return ids.length===2&&ids.every(id=>selected.has(id));}):all.slice(0,30);result.replaceChildren(el('p',`${candidates.length} candidatos mostrados${selected.size===2?' para la selección':' (máximo 30; selección mediante el inspector)'}. Estado: ${report.status||response.status}.`));const pre=el('pre',JSON.stringify({...report,candidates},null,2));pre.style.cssText='max-height:300px;overflow:auto;white-space:pre-wrap';result.append(pre);if(!candidates.length)result.append(el('p','No se encontró un candidato en el informe acotado. Consulta la evidencia y selecciona dos recorridos concretos; simular evaluará sus incompatibilidades.'));}catch(e){result.replaceChildren(el('p',e.message));}finally{find.disabled=workflow.busy;}};
  syncControls();refresh();return {refresh,reset:()=>{reversed.clear();shown='';workflow.reset();refresh();},get impact(){return workflow.impact;}};
 }
 return {createController,withTurnPolicy,mergeConfig,describeImpact,attach};
});
