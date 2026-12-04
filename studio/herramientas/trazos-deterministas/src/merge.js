/* Conservative exact concatenation and explicit straight proximity connectors.
   Segment parsing/reversal, comparison,
   rendering and document reference updates remain shared services. */
(function(root,factory){const node=typeof module==='object'&&module.exports,api=factory(node?require('./deletion.js'):root.TrazosDeterministas.deletion);if(node)module.exports=api;else root.TrazosDeterministas.merge=api;})(globalThis,deletion=>{
 'use strict';
 const QUERY_DEFAULTS={proximity:1,maxCandidates:500,maxChecks:50000,junctionPolicy:'tangent-continuous',mode:'exact',maxGap:1,maxTangentAngle:30,maxConnectorAngle:30,maxIntersectionChecks:20000};
 const CONFIG_SCHEMA={type:'object',properties:{...deletion.CONFIG_SCHEMA.properties,proximity:{type:'number',minimum:Number.MIN_VALUE},maxCandidates:{type:'integer',minimum:1,maximum:10000},maxChecks:{type:'integer',minimum:1,maximum:200000},junctionPolicy:{type:'string',enum:['tangent-continuous','round-opaque-explicit']},mode:{type:'string',enum:['exact','proximity']},maxGap:{type:'number',minimum:Number.MIN_VALUE},maxTangentAngle:{type:'number',minimum:0,maximum:180},maxConnectorAngle:{type:'number',minimum:0,maximum:180},maxIntersectionChecks:{type:'integer',minimum:1,maximum:200000}},additionalProperties:false};
 const pointEqual=(a,b)=>a[0]===b[0]&&a[1]===b[1],distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
 const KNOWN=new Set(['id','d','width','color','outer','exterior','zone','zonePinned','pass','passPinned','group','opacity','stroke-opacity','strokeOpacity','stroke-linecap','stroke-linejoin','linecap','linejoin','strokeLinecap','strokeLinejoin']);
 const issue=(code,message)=>({code,message});
 function bind(E,kit){
  const clone=E.clone,equal=kit.canonical.equal;
  function config(input={}){
   if(!input||typeof input!=='object'||Array.isArray(input)||![Object.prototype,null].includes(Object.getPrototypeOf(input)))throw Error('La configuración de fusión debe ser un objeto.');
   for(const key of Object.keys(input))if(!(key in CONFIG_SCHEMA.properties))throw Error('Configuración de fusión desconocida: '+key);
   const query={...QUERY_DEFAULTS};for(const key of Object.keys(query))if(input[key]!==undefined)query[key]=input[key];
   if(!['tangent-continuous','round-opaque-explicit'].includes(query.junctionPolicy))throw Error('Política de unión no admitida.');
   if(!['exact','proximity'].includes(query.mode))throw Error('Modalidad de fusión no admitida.');
   for(const [key,value]of Object.entries(query)){const schema=CONFIG_SCHEMA.properties[key];if(schema.type==='string')continue;if(!Number.isFinite(value)||value<schema.minimum||(schema.type==='integer'&&!Number.isInteger(value))||(schema.maximum!==undefined&&value>schema.maximum))throw Error('Configuración de fusión inválida: '+key);}
   const comparison=kit.deletion.config(Object.fromEntries(Object.entries(input).filter(([key])=>!(key in QUERY_DEFAULTS))));return {...comparison,...query};
  }
  const compareConfig=c=>Object.fromEntries(Object.keys(deletion.DEFAULTS).map(key=>[key,c[key]]));
  function conservativeBounds(parsed){
   let bounds=[...parsed.start,...parsed.start];const include=p=>{bounds=[Math.min(bounds[0],p[0]),Math.min(bounds[1],p[1]),Math.max(bounds[2],p[0]),Math.max(bounds[3],p[1])];};
   for(const s of parsed.segments){include(s.start);include(s.end);if(s.command==='C'){include(s.values.slice(0,2));include(s.values.slice(2,4));}
    if(s.command==='A'&&!pointEqual(s.start,s.end)){
     const rx=Math.abs(s.values[0]),ry=Math.abs(s.values[1]);
     if(rx&&ry){
      // The corrected SVG ellipse has maximal radius <= R, independently of
      // rotation. Its centre is <= R from the start, so this full-ellipse
      // envelope is conservative even for a major arc. No sampled bounds.
      const R=Math.max(rx,ry)*Math.max(1,distance(s.start,s.end)/(2*Math.min(rx,ry))),margin=2*R;
      include([s.start[0]-margin,s.start[1]-margin]);include([s.start[0]+margin,s.start[1]+margin]);
     }
    }
   }
   return bounds;
  }
  function context(document){E.validate(document);if(document.version!==2)throw Error('La fusión requiere un documento versión 2.');const map=new Map(),endpoints=new Map();
   document.strokes.forEach((s,index)=>{const parsed=E.pathSegments(s.d),info=kit.geometry.describe(s.d),entry={s,index,parsed,info,intersectionBounds:conservativeBounds(parsed)};map.set(s.id,entry);for(const p of [info.start,info.end]){const key=p.join(',');if(!endpoints.has(key))endpoints.set(key,[]);endpoints.get(key).push(s.id);}});
   const referenceIndex=new Map();const record=(id,path)=>{if(!referenceIndex.has(id))referenceIndex.set(id,[]);referenceIndex.get(id).push(path);};function scan(value,path){if(typeof value==='string'&&map.has(value))record(value,path);else if(Array.isArray(value))value.forEach((v,n)=>scan(v,path+'['+n+']'));else if(value&&typeof value==='object')for(const [key,v]of Object.entries(value)){if(map.has(key))record(key,path+'.'+key+' [key]');scan(v,path+'.'+key);}}
   for(const [key,value]of Object.entries(document))if(!['strokes','groups','manualOrder'].includes(key))scan(value,'document.'+key);for(const stroke of document.strokes)for(const [key,value]of Object.entries(stroke))if(!['id','d'].includes(key))scan(value,'stroke:'+stroke.id+'.'+key);for(const group of document.groups)for(const [key,value]of Object.entries(group))if(key!=='members')scan(value,'group:'+group.id+'.'+key);
   return {document,map,endpoints,referenceIndex};
  }
  function request(ctx,ids,reverseIds){if(!Array.isArray(ids)||ids.length!==2||new Set(ids).size!==2||ids.some(id=>typeof id!=='string'||!ctx.map.has(id)))throw Error('Se requieren exactamente dos IDs de recorridos existentes y distintos.');if(!Array.isArray(reverseIds)||new Set(reverseIds).size!==reverseIds.length||reverseIds.some(id=>!ids.includes(id)))throw Error('Las inversiones deben indicar IDs únicos de los dos recorridos seleccionados.');return ids.map(id=>ctx.map.get(id)).sort((a,b)=>a.index-b.index);}
  function oriented(entry,reverse){if(!reverse)return {...entry,d:entry.s.d,reversed:false};if(!entry.reversedCache){const d=E.reversePath(entry.s.d);entry.reversedCache={...entry,d,parsed:E.pathSegments(d),info:kit.geometry.describe(d),reversed:true};}return entry.reversedCache;}
  function tangent(entry,end){const seg=end?entry.parsed.segments.at(-1):entry.parsed.segments[0];if(seg.command==='A'){const walk=kit.geometry.walker(entry.d,1);return {vector:walk.at(end?1:0).direction,method:'sampled-arc',exact:false};}
   const origin=end?seg.end:seg.start,targets=seg.command==='C'?(end?[seg.values.slice(2,4),seg.values.slice(0,2),seg.start]:[seg.values.slice(0,2),seg.values.slice(2,4),seg.end]):[end?seg.start:seg.end];
   for(const p of targets){const v=end?[origin[0]-p[0],origin[1]-p[1]]:[p[0]-origin[0],p[1]-origin[1]];if(v[0]!==0||v[1]!==0)return {vector:v,method:'analytic-line-or-cubic',exact:true};}return {vector:[0,0],method:'degenerate',exact:false};
  }
  function visual(s){const out={};for(const [key,value]of Object.entries(s)){if(key==='id'||key==='d')continue;if(['opacity','stroke-opacity','strokeOpacity'].includes(key)&&value===1)continue;if(['stroke-linecap','stroke-linejoin','linecap','linejoin','strokeLinecap','strokeLinejoin'].includes(key)&&value==='round')continue;out[key]=value;}return out;}
  function memberships(ctx,id){return ctx.document.groups.filter(g=>g.members.includes(id)).map(g=>g.id).sort();}
  function refs(ctx,ids){return ids.flatMap(id=>ctx.referenceIndex.get(id)||[]);}
  const vectorAngle=(u,v)=>{const su=Math.max(...u.map(Math.abs)),sv=Math.max(...v.map(Math.abs));if(!Number.isFinite(su)||!Number.isFinite(sv)||!su||!sv)return null;const a=u.map(n=>n/su),b=v.map(n=>n/sv),angle=Math.atan2(Math.abs(a[0]*b[1]-a[1]*b[0]),a[0]*b[0]+a[1]*b[1])*180/Math.PI;return Number.isFinite(angle)?angle:null;};
  function intersections(ctx,ids,start,end,c,budget){
   const length=distance(start,end),ux=(end[0]-start[0])/length,uy=(end[1]-start[1])/length;
   const result={status:'clear',method:'conservative-line-predicates-and-cubic-control-hull-subdivision',checks:0,maxChecks:c.maxIntersectionChecks,maxDepth:32,contacts:[],reason:null,scope:'connector centerline versus all nonparticipant centerlines, including endpoint touches',limitations:['Finite-precision conservative centerline assessment; unresolved bounds or budgets reject.','Ink-width overlap, participant self-intersections, colorable regions and artistic intent are not certified.']};
   const spend=()=>{if(result.checks>=c.maxIntersectionChecks||(budget&&budget.checks>=budget.limit))return false;result.checks++;if(budget)budget.checks++;return true;};
   const finish=(status,id,segment,reason)=>{result.status=status;result.reason=reason;if(id!==null)result.contacts.push({id,segment,status,reason});return result;};
   const local=p=>[(p[0]-start[0])*ux+(p[1]-start[1])*uy,(p[1]-start[1])*ux-(p[0]-start[0])*uy];
   function assess(points,epsilon,depth=0){
    if(!spend())return {status:'indeterminate',reason:'intersection-budget'};
    if(points.some(p=>p.some(n=>!Number.isFinite(n))))return {status:'indeterminate',reason:'nonfinite-predicate'};
    const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]),minX=Math.min(...xs),maxX=Math.max(...xs),minY=Math.min(...ys),maxY=Math.max(...ys);
    if(minX>length+epsilon||maxX< -epsilon||minY>epsilon||maxY< -epsilon)return null;
    const p=points[0],q=points.at(-1),on=p=>p[1]===0&&p[0]>=0&&p[0]<=length;
    if(on(p)||on(q))return {status:'blocked',reason:'centerline-touch'};
    if(p[1]*q[1]<0&&Math.abs(p[1])>epsilon&&Math.abs(q[1])>epsilon){
     // Convex-hull containment plus opposite endpoint signs proves a cubic
     // crossing by continuity, without replacing the curve with a polyline.
     if(minX>epsilon&&maxX<length-epsilon)return {status:'blocked',reason:'centerline-crossing'};
     if(points.length===2){const x=p[0]+(q[0]-p[0])*(-p[1]/(q[1]-p[1]));if(x>epsilon&&x<length-epsilon)return {status:'blocked',reason:'centerline-crossing'};if(x< -epsilon||x>length+epsilon)return null;return {status:'indeterminate',reason:'near-endpoint-predicate'};}
    }
    if(points.length===2){if(p[1]===0&&q[1]===0&&maxX>=0&&minX<=length)return {status:'blocked',reason:'collinear-overlap'};return {status:'indeterminate',reason:'near-contact-predicate'};}
    if(depth>=result.maxDepth)return {status:'indeterminate',reason:'subdivision-depth'};
    const mid=(p,q)=>[p[0]/2+q[0]/2,p[1]/2+q[1]/2],a=mid(points[0],points[1]),b=mid(points[1],points[2]),d=mid(points[2],points[3]),e=mid(a,b),f=mid(b,d),g=mid(e,f);
    return assess([points[0],a,e,g],epsilon,depth+1)||assess([g,f,d,points[3]],epsilon,depth+1);
   }
   for(const entry of ctx.map.values()){
    if(ids.includes(entry.s.id))continue;
    if(!spend())return finish('indeterminate',entry.s.id,null,'intersection-budget');
    const bounds=entry.intersectionBounds,scale=Math.max(1,...start.map(Math.abs),...end.map(Math.abs),...bounds.map(Math.abs)),epsilon=64*Number.EPSILON*scale;
    if(bounds[0]>Math.max(start[0],end[0])+epsilon||bounds[2]<Math.min(start[0],end[0])-epsilon||bounds[1]>Math.max(start[1],end[1])+epsilon||bounds[3]<Math.min(start[1],end[1])-epsilon)continue;
    for(let n=0;n<entry.parsed.segments.length;n++){
     const s=entry.parsed.segments[n];
     if(s.command==='A')return finish('indeterminate',entry.s.id,n,'unsupported-arc-intersection');
     if(!['L','Z','C'].includes(s.command))return finish('indeterminate',entry.s.id,n,'unsupported-segment-intersection');
     const points=s.command==='C'?[s.start,s.values.slice(0,2),s.values.slice(2,4),s.end]:[s.start,s.end],v=assess(points.map(local),epsilon);
     if(v)return finish(v.status,entry.s.id,n,v.reason);
    }
   }
   return result;
  }
  function evaluate(ctx,ids,reverseIds,checkRefs=true,c=config(),budget){const junctionPolicy=c.junctionPolicy,[aa,bb]=request(ctx,ids,reverseIds),a=oriented(aa,reverseIds.includes(aa.s.id)),b=oriented(bb,reverseIds.includes(bb.s.id)),errors=[];
   if(ctx.document.orderPolicy!=='manual'||ctx.document.orderStale)errors.push(issue('MANUAL_SEQUENCE_REQUIRED','Esta modalidad requiere una secuencia manual vigente.'));
   if(ctx.document.manualOrder!==null&&!equal(ctx.document.manualOrder,ctx.document.strokes.map(s=>s.id)))errors.push(issue('MANUAL_ORDER_MISMATCH','El orden manual guardado no coincide con la secuencia efectiva; debe resolverse explícitamente antes de fusionar.'));
   if(b.index!==a.index+1)errors.push(issue('NON_CONSECUTIVE','Los recorridos no son consecutivos; no se desplazan otros recorridos.'));
   for(const e of [a,b]){
    if(e.parsed.segments.some(s=>s.command==='Z')||pointEqual(e.info.start,e.info.end))errors.push(issue('CLOSED_PATH','No se fusionan recorridos cerrados ni retornos al inicio.'));
    if(e.info.length<=e.s.width)errors.push(issue('COMPACT_MARK_REVIEW','Marca compacta: longitud menor o igual al grosor; requiere otra política explícita.'));
    const unknown=Object.keys(e.s).filter(k=>!KNOWN.has(k));if(unknown.length)errors.push(issue('UNSUPPORTED_ATTRIBUTES','Atributos sin política de fusión segura: '+unknown.join(', ')));
    for(const key of ['opacity','stroke-opacity','strokeOpacity'])if(e.s[key]!==undefined&&e.s[key]!==1)errors.push(issue('NON_OPAQUE','Solo se admite tinta opaca; la composición de caps transparentes puede cambiar.'));
    for(const key of ['stroke-linecap','stroke-linejoin','linecap','linejoin','strokeLinecap','strokeLinejoin'])if(e.s[key]!==undefined&&e.s[key]!=='round')errors.push(issue('CAP_JOIN_POLICY','Solo se admite la política round de caps y joins.'));
   }
   if(!equal(visual(a.s),visual(b.s)))errors.push(issue('INCOMPATIBLE_ATTRIBUTES','Grosores, colores, zonas, pasadas, fijaciones y demás atributos deben ser compatibles e iguales.'));
   const ga=memberships(ctx,a.s.id),gb=memberships(ctx,b.s.id);if(!equal(ga,gb))errors.push(issue('INCOMPATIBLE_GROUPS','Los recorridos deben tener las mismas pertenencias de grupo.'));
   const exact=pointEqual(a.info.end,b.info.start),gap=distance(a.info.end,b.info.start),mode=exact?'exact':c.mode;
   if(!exact&&c.mode==='exact')errors.push(issue('ENDPOINT_NOT_EXACT','Los extremos no coinciden exactamente; no se añaden conexiones ni se ajustan coordenadas.'));
   if(!exact&&c.mode==='proximity'&&gap>c.maxGap)errors.push(issue('GAP_EXCEEDS_MAXIMUM','La separación supera el máximo explícitamente autorizado.'));
   const ta=tangent(a,true),tb=tangent(b,false),na=Math.hypot(...ta.vector),nb=Math.hypot(...tb.vector),dot=ta.vector[0]*tb.vector[0]+ta.vector[1]*tb.vector[1],cross=ta.vector[0]*tb.vector[1]-ta.vector[1]*tb.vector[0],angle=vectorAngle(ta.vector,tb.vector);
   if(!ta.exact||!tb.exact||!na||!nb||!Number.isFinite(angle)||(mode==='exact'&&junctionPolicy==='tangent-continuous'&&(cross!==0||dot<=0)))errors.push(issue('TANGENT_CONTINUITY_POLICY','La política exacta predeterminada exige continuidad tangente analítica exacta y mismo sentido; las tangentes no demostradas se rechazan también con proximidad o round explícita.'));
   const connectorVector=[b.info.start[0]-a.info.end[0],b.info.start[1]-a.info.end[1]],angles={incoming:exact?null:vectorAngle(ta.vector,connectorVector),outgoing:exact?null:vectorAngle(connectorVector,tb.vector)};
   if(!exact&&c.mode==='proximity'){
    if(angle!==null&&angle>c.maxTangentAngle)errors.push(issue('TANGENT_ANGLE_EXCEEDS_MAXIMUM','Las tangentes superan la tolerancia angular autorizada.'));
    if(Object.values(angles).some(v=>v!==null&&v>c.maxConnectorAngle))errors.push(issue('CONNECTOR_ANGLE_EXCEEDS_MAXIMUM','El segmento de conexión supera la tolerancia respecto a una tangente.'));
   }
   if([a.info.end,b.info.start].some(p=>(ctx.endpoints.get(p.join(','))||[]).some(id=>id!==a.s.id&&id!==b.s.id)))errors.push(issue('BRANCHING_JUNCTION','Hay un tercer extremo en la unión; la bifurcación requiere una política explícita.'));
   if(pointEqual(a.info.start,b.info.end))errors.push(issue('CLOSED_RESULT','La fusión cerraría geométricamente el recorrido; no se aplica en esta modalidad.'));
   if(checkRefs){const unknownRefs=refs(ctx,[a.s.id,b.s.id]);if(unknownRefs.length)errors.push(issue('UNSUPPORTED_REFERENCES','Referencias seleccionadas fuera de miembros/orden soportados: '+unknownRefs.slice(0,8).join(', ')));}
   const intersectionAssessment=exact?{status:'not-required',method:'no-added-geometry',checks:0}:c.mode==='proximity'&&!errors.length?intersections(ctx,[a.s.id,b.s.id],a.info.end,b.info.start,c,budget):{status:'not-assessed',reason:'other-guards-rejected',checks:0};
   if(intersectionAssessment.status==='blocked')errors.push(issue('CONNECTOR_INTERSECTION','La conexión introduce un cruce, contacto o solapamiento con un tercero.'));
   if(intersectionAssessment.status==='indeterminate')errors.push(issue('CONNECTOR_INTERSECTION_INDETERMINATE','No se puede resolver conservadoramente la intersección de la conexión: '+intersectionAssessment.reason));
   const connector=!exact&&c.mode==='proximity'?{start:[...a.info.end],end:[...b.info.start],d:`M ${a.info.end.join(' ')} L ${b.info.start.join(' ')}`,length:gap,width:a.s.width,angles,distanceWidthRatio:gap/a.s.width,intersectionAssessment}:null;
   const opaque=[a.s,b.s].every(s=>['opacity','stroke-opacity','strokeOpacity'].every(key=>s[key]===undefined||s[key]===1)),roundCaps=[a.s,b.s].every(s=>['stroke-linecap','linecap','strokeLinecap'].every(key=>s[key]===undefined||s[key]==='round')),roundJoins=[a.s,b.s].every(s=>['stroke-linejoin','linejoin','strokeLinejoin'].every(key=>s[key]===undefined||s[key]==='round'));const capsJoinAssessment={policy:junctionPolicy,mode,opaque,caps:roundCaps?'round':'unsupported',joins:roundJoins?'round':'unsupported',tangentContinuous:ta.exact&&tb.exact&&na>0&&nb>0&&cross===0&&dot>0,analyticTangents:ta.exact&&tb.exact,angleDegrees:angle,geometricJustification:'With opaque equal-width round strokes, the ideal round join footprint is the union of incident segment footprints and round endpoint caps. The original segments are unchanged; proximity adds an explicitly declared straight segment. Anti-aliased raster compositing is not certified.',rasterEquivalent:false};const orientations=[a,b].map(e=>({id:e.s.id,reversed:e.reversed}));return {ids:[a.s.id,b.s.id],reverseIds:orientations.filter(e=>e.reversed).map(e=>e.id),eligible:errors.length===0,mode,exact,distance:gap,connector,intersectionAssessment,orientations,positions:[a.index+1,b.index+1],lengths:[a.info.length,b.info.length],widths:[a.s.width,b.s.width],attributes:[clone(a.s),clone(b.s)],groups:[ga,gb],tangents:{incoming:ta,outgoing:tb},angleDegrees:angle,capsJoinAssessment,warnings:['Identidad de segmentos no demuestra igualdad de raster ni equivalencia temporal. Caps/joins se limitan a tinta opaca round; la modalidad exacta conserva sus políticas y proximidad exige tolerancias explícitas y revisión raster.',...(!exact&&c.mode==='proximity'?['Una abertura puede ser deliberada: no se infiere intención artística por ser corta. Requiere elección explícita; puede cambiar topología, regiones coloreables y cronología.']:[])],rejections:errors,a,b};
  }
  function publicCandidate(value){const {a,b,...rest}=value;return rest;}
  function candidates(document,input={}){const c=config(input),ctx=context(document),items=[],stats={strokes:document.strokes.length,adjacentPairs:Math.max(0,document.strokes.length-1),checkedPairs:0,checkedOrientations:0,intersectionChecks:0},budget={checks:0,limit:c.maxIntersectionChecks};let reason=null;
   outer:for(let n=0;n<document.strokes.length-1;n++){if(stats.checkedPairs>=c.maxChecks){reason='check-limit';break;}stats.checkedPairs++;const ids=[document.strokes[n].id,document.strokes[n+1].id];for(const reversed of [[],[ids[0]],[ids[1]],ids]){stats.checkedOrientations++;const a=ctx.map.get(ids[0]),b=ctx.map.get(ids[1]),pa=reversed.includes(ids[0])?a.info.start:a.info.end,pb=reversed.includes(ids[1])?b.info.end:b.info.start;if(distance(pa,pb)>(c.mode==='proximity'?c.maxGap:c.proximity))continue;if(c.mode==='proximity'&&!pointEqual(pa,pb)&&budget.checks>=budget.limit){reason='intersection-check-limit';break outer;}const candidate=evaluate(ctx,ids,reversed,true,c,budget);items.push(publicCandidate(candidate));if(candidate.intersectionAssessment.reason==='intersection-budget'){reason='intersection-check-limit';break outer;}if(items.length>=c.maxCandidates){reason='candidate-limit';break outer;}}}
   stats.intersectionChecks=budget.checks;
   return {kind:'trazos-merge-candidates',version:1,status:reason?'partial':'complete',reason,config:c,stats,candidates:items,policy:c.junctionPolicy,limitations:['Exact mode requires endpoint identity; proximity adds one explicit straight segment within maxGap and angular tolerances.','Only adjacent effective manual sequence pairs are queried; no global optimization or automatic reversals.','The intersection budget counts third-stroke scans and hull predicates across the entire query; prepare has its own budget.','Unmodeled style, time and artistic meaning, including deliberate openings, are never inferred from geometry.']};
  }
  function prepare(document,ids,reverseIds=[],policyOrConfig='tangent-continuous'){const c=config(typeof policyOrConfig==='string'?{junctionPolicy:policyOrConfig}:policyOrConfig),ctx=context(document),v=evaluate(ctx,ids,reverseIds,true,c);if(!v.eligible)throw Object.assign(Error(v.rejections.map(e=>e.message).join(' ')),{code:'MERGE_INCOMPATIBLE',rejections:v.rejections,candidate:publicCandidate(v)});
   const added=v.connector?[{command:'L',start:[...v.connector.start],end:[...v.connector.end],values:[...v.connector.end]}]:[],expectedSegments=[...v.a.parsed.segments,...added,...v.b.parsed.segments],mergedData=[`M ${v.a.parsed.start.join(' ')}`,...expectedSegments.map(s=>s.command+(s.values.length?' '+s.values.join(' '):''))].join(' '),parsed=E.pathSegments(mergedData);
   if(!equal(expectedSegments,parsed.segments))throw Error('La concatenación no conserva exactamente los segmentos orientados.');
   const removed=v.b.s.id,resultId=v.a.s.id,base=kit.deletion.prepare(document,[removed]),next=base.next;next.strokes.find(s=>s.id===resultId).d=mergedData;E.validate(next);
   const unaffected=document.strokes.filter(s=>!v.ids.includes(s.id));if(!equal(unaffected,next.strokes.filter(s=>s.id!==resultId)))throw Error('No se conservan exactamente los recorridos no implicados.');
   const lengthBefore=v.lengths.reduce((sum,n)=>sum+n,0),lengthAfter=kit.geometry.describe(mergedData).length,mapping={resultId,sourceIds:[...v.ids],removedIds:[removed],reverseIds:[...v.reverseIds],policy:'retain-earliest-sequence-id',provenance:'Recorded externally in the simulation and transaction receipt; no new persistent document fields'};
   const integrity={ok:true,scope:v.mode==='exact'?'authorized-exact-stroke-merge':'authorized-proximity-stroke-merge',orientedSegmentsExact:true,addedSegments:added.length,removedSegments:0,unaffectedRecordsExact:true,unaffectedRelativeOrderExact:true,knownReferencesValid:true,emptyEntitiesPreserved:true,documentBefore:kit.canonical.fingerprint(document).value,documentAfter:kit.canonical.fingerprint(next).value,note:'Exact numeric original-segment conservation up to explicit reversals; one declared straight connector only in proximity. Not a raster or temporal equivalence certification.'};
   return {next,integrity,mapping,config:c,orientations:clone(v.orientations),capsJoinAssessment:clone(v.capsJoinAssessment),references:base.references,geometry:{mode:v.mode,connector:clone(v.connector),before:v.ids.map((id,n)=>({id,d:document.strokes.find(s=>s.id===id).d,oriented:n?v.b.d:v.a.d})),after:{id:resultId,d:mergedData},addedSegments:added.length,removedSegments:0,addedLength:v.connector?.length||0,removedLength:0,lengthBefore,lengthAfter,measuredLengthDelta:lengthAfter-lengthBefore},candidate:publicCandidate(v)};
  }
  async function connectorEvidence(document,prepared,c,options,frame){
   const connector=prepared.geometry.connector;if(!connector)return {coverage:null,render:null};
   // Probe removal measures the whole connector as selected ink and its exclusive
   // ink as loss against the UNION of the entire untouched original drawing.
   const probe=clone(document),known=new Set(probe.strokes.map(s=>s.id));let id='merge-connector-probe';while(known.has(id))id+='-x';
   probe.strokes.push({...clone(document.strokes.find(s=>s.id===prepared.mapping.resultId)),id,d:connector.d});
   if(probe.manualOrder!==null)probe.manualOrder.push(id);E.validate(probe);
   const compared=await kit.deletion.compareDocuments(probe,document,[id],compareConfig(c),options),source=compared.impact.coverage,limited=source.samplingLimitedIds.length>0,complete=source.status==='complete'&&!limited;
   const coverage={method:'shared-compareDocuments-connector-probe',status:complete?'complete':'partial',reason:source.reason||(limited?'sampling-limited':null),connectorInkArea:complete?source.selectedInkArea:null,exclusiveInkArea:complete?source.lostInkArea:null,overlappedInkArea:complete?source.selectedInkArea-source.lostInkArea:null,units:clone(source.units),sourceCoverage:clone(source),meaning:'Whole connector ink versus connector ink exclusive to the UNION of the complete original drawing. Binary sampled round-caps geometry; not raster, color or topology equivalence.',limitations:['No certified coverage-error bound; any sampling-limited candidate makes these derived areas indeterminate.']};
   const inventory=kit.inspector.inspect(kit.project.read(probe)),render=kit.render.view(inventory,{frame,focus:[id],rest:'normal',highlightColors:{[id]:'#ff8800'},labels:'none',markers:'none',minStroke:0,width:900,title:'Segmento nuevo resaltado · vista explicativa separada'});
   render.meta={...render.meta,kind:'connector-highlight',actualRasterComparison:false,connectorId:id};
   return {coverage,render};
  }
  async function simulate(document,ids,reverseIds=[],input={},options={}){
   document=clone(document);ids=clone(ids);reverseIds=clone(reverseIds);
   const c=config(input),prepared=prepare(document,ids,reverseIds,c);
   if(typeof kit.deletion.compareDocuments!=='function')throw Error('No está disponible el comparador documental compartido.');
   const comparison=await kit.deletion.compareDocuments(document,prepared.next,prepared.mapping.sourceIds,compareConfig(c),options),proximity=prepared.geometry.mode==='proximity',frame=comparison.impact.renders.before.meta.frame,local=await connectorEvidence(document,prepared,c,options,frame),inventory=kit.inspector.inspect(kit.project.read(document));
   const renders={...comparison.impact.renders};
   prepared.mapping.sourceIds.forEach((id,n)=>{renders[n?'originalB':'originalA']=kit.render.view(inventory,{frame,focus:[id],rest:'dim',labels:'none',markers:'none',minStroke:0,width:900,title:n?'Recorrido original B':'Recorrido original A'});});
   if(local.render)renders.connector=local.render;
   const warnings=[...(comparison.impact.warnings||[]),...prepared.candidate.warnings,
    'La cuenta de una interrupción menos describe solo el límite de entidades en la unión. Las inversiones explícitas pueden cambiar desplazamientos hacia recorridos vecinos y su cronología; no se demuestra equivalencia temporal.',
    proximity?'Se añade exclusivamente el segmento L declarado. Su tinta completa y su tinta exclusiva se estiman por separado frente a la unión del dibujo original. Una abertura deliberada no puede inferirse y la conexión requiere elección explícita.':'Los segmentos orientados se conservan exactamente y no se añade conexión. La concatenación cambia caps/joins, entidad y cronología: la simulación numérica no demuestra equivalencia raster.',
    'Las tangentes de arco no demostradas, transparencia, estilos desconocidos, marcas compactas y bifurcaciones se rechazan. El control de intersecciones de terceros es de líneas centrales: no certifica solapamiento de grosores, auto-intersecciones participantes, topología completa ni regiones cromáticas.'];
   if(local.coverage?.status==='partial')warnings.push('Tinta del conector INDETERMINADA: presupuesto o muestreo parcial; no inferir ausencia de tinta nueva.');
   const impact={...comparison.impact,kind:proximity?'trazos-proximity-merge-impact':'trazos-exact-merge-impact',version:1,status:comparison.impact.status==='partial'||local.coverage?.status==='partial'?'partial':'complete',config:c,mapping:clone(prepared.mapping),orientations:clone(prepared.orientations),capsJoinAssessment:clone(prepared.capsJoinAssessment),geometry:clone(prepared.geometry),intersectionAssessment:clone(prepared.candidate.intersectionAssessment),connectorCoverage:local.coverage,
    connectivity:{method:proximity?'endpoint-identity-remapping-and-straight-connector':'endpoint-identity-remapping',beforeEndpointContacts:clone(comparison.impact.connectivity),geometryPreserved:true,originalGeometryPreserved:true,geometricConnectivityLoss:false,addedGeometry:proximity,note:'Original geometry is not removed; endpoint identity/status may change and proximity adds one connector. This is not a full topology proof.'},
    references:clone(prepared.references),integrity:clone(prepared.integrity),removedLength:0,appearanceEquivalent:false,
    sequence:{before:document.strokes.length,after:prepared.next.strokes.length,independentEntitiesRemoved:1,penLiftsRemoved:1,penLiftsRemovedMeaning:'independent entity boundary at the merged junction only',relativeOrderPreserved:true,originalPositions:prepared.candidate.positions,reversals:clone(prepared.orientations.filter(e=>e.reversed)),lengthBefore:prepared.geometry.lengthBefore,lengthAfter:prepared.geometry.lengthAfter,addedLength:prepared.geometry.addedLength,temporalEquivalence:false},renders,warnings};
   return {next:prepared.next,impact,integrity:prepared.integrity,mapping:prepared.mapping,config:c,orientations:prepared.orientations,capsJoinAssessment:prepared.capsJoinAssessment};
  }
  return {candidates,prepare,simulate,config,configSchema:clone(CONFIG_SCHEMA),defaults:{...deletion.DEFAULTS,...QUERY_DEFAULTS}};
 }
 return {bind,CONFIG_SCHEMA,QUERY_DEFAULTS};
});
