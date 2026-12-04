/* Local structured organization contract. One document model, one real commit.
   No DOM dependencies in prepare() or create(); attach() verifies the dependency. */
(function(root,factory){
  const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.StructuredOrganization=api;
})(globalThis,()=>{
  'use strict';
  const VERSION='0.1.0-rc.2',CONTRACT=1,MAX_REQUESTS=1000;
  const object=value=>value!==null&&typeof value==='object'&&!Array.isArray(value);
  const error=(code,message)=>{throw Object.assign(new Error(message),{code});};
  const string={type:'string',minLength:1,maxLength:128};
  const name={type:'string',minLength:1,maxLength:100};
  const ids={type:'array',items:string,uniqueItems:true,maxItems:50000};
  const ref={anyOf:[string,{type:'object',properties:{ref:string},required:['ref'],additionalProperties:false}]};
  const nullableRef={anyOf:[ref,{type:'null'}]};
  const bool={type:'boolean'},pass={enum:['main','detail','micro']},policy={enum:['manual','objects','passes']};
  const op=(properties,required=Object.keys(properties))=>({type:'object',properties,required,additionalProperties:false});
  const PLAYBACK=op({microstrokes:{enum:['draw','reveal']}});
  const OPERATIONS={
    permute:op({ids}),
    createZone:op({as:string,name,ids}),renameZone:op({zone:ref,name}),
    assignZone:op({ids,zone:nullableRef}),setZoneMembers:op({zone:ref,ids}),
    addZoneMembers:op({zone:ref,ids}),removeZoneMembers:op({zone:ref,ids}),
    moveZone:op({zone:ref,before:nullableRef}),deleteZone:op({zone:ref,reassignTo:nullableRef}),
    createGroup:op({as:string,name,ids}),renameGroup:op({group:ref,name}),
    setGroupMembers:op({group:ref,ids}),addGroupMembers:op({group:ref,ids}),removeGroupMembers:op({group:ref,ids}),
    deleteGroup:op({group:ref}),setPass:op({ids,pass}),
    setPins:op({ids,zonePinned:bool,passPinned:bool},['ids']),
    reverseStrokes:op({ids}),setOrderPolicy:op({policy}),pruneEmpty:op({}),
  };
  const QUERY=op({ids,zones:ids,groups:ids,passes:{type:'array',items:pass,uniqueItems:true},unzoned:bool,pinned:bool,closed:bool,
    lengthMin:{type:'number',minimum:0},lengthMax:{type:'number',minimum:0},widthMin:{type:'number',minimum:0},widthMax:{type:'number',minimum:0},
    boundsWidthMin:{type:'number',minimum:0},boundsWidthMax:{type:'number',minimum:0},boundsHeightMin:{type:'number',minimum:0},boundsHeightMax:{type:'number',minimum:0}},[]);
  const EXPECTED=op({documentId:string,revision:{type:'integer',minimum:0},fingerprint:{type:'string',pattern:'^[a-f0-9]{64}$'}});
  const REQUEST=op({requestId:string,expected:EXPECTED,operations:{type:'array',minItems:1,maxItems:1000,items:{oneOf:Object.entries(OPERATIONS).map(([type,s])=>({...s,properties:{type:{const:type},...s.properties},required:['type',...s.required]}))}}});

  // The runtime and capability discovery use exactly the same schemas.
  function check(value,schema,path='$'){
    if(schema.anyOf){if(!schema.anyOf.some(s=>{try{check(value,s,path);return true;}catch{return false;}}))error('INVALID_INPUT',`${path}: tipo de referencia no válido.`);return;}
    if(schema.oneOf){if(schema.oneOf.filter(s=>{try{check(value,s,path);return true;}catch{return false;}}).length!==1)error('INVALID_INPUT',`${path}: operación desconocida o parámetros no válidos.`);return;}
    if(schema.const!==undefined&&value!==schema.const)error('INVALID_INPUT',`${path}: valor no admitido.`);
    if(schema.enum&&!schema.enum.includes(value))error('INVALID_INPUT',`${path}: valor no admitido.`);
    const type=value===null?'null':Array.isArray(value)?'array':typeof value;
    if(schema.type&&!(schema.type==='integer'?Number.isInteger(value):type===schema.type))error('INVALID_INPUT',`${path}: se requiere ${schema.type}.`);
    if(type==='number'&&(!Number.isFinite(value)||(schema.minimum!==undefined&&value<schema.minimum)))error('INVALID_INPUT',`${path}: número fuera de rango.`);
    if(type==='string'&&((schema.minLength&&value.trim().length<schema.minLength)||(schema.maxLength&&value.length>schema.maxLength)||(schema.pattern&&!new RegExp(schema.pattern).test(value))))error('INVALID_INPUT',`${path}: texto no válido.`);
    if(type==='array'){
      if((schema.minItems&&value.length<schema.minItems)||(schema.maxItems!==undefined&&value.length>schema.maxItems)||(schema.uniqueItems&&new Set(value.map(v=>JSON.stringify(v))).size!==value.length))error('INVALID_INPUT',`${path}: cardinalidad o unicidad no válida.`);
      if(schema.items)value.forEach((v,i)=>check(v,schema.items,`${path}[${i}]`));
    }
    if(type==='object'){
      for(const key of schema.required||[])if(!Object.hasOwn(value,key))error('INVALID_INPUT',`${path}: falta ${key}.`);
      for(const key of Object.keys(value)){
        if(schema.properties?.[key])check(value[key],schema.properties[key],`${path}.${key}`);
        else if(schema.additionalProperties===false)error('INVALID_INPUT',`${path}: parámetro no admitido ${key}.`);
      }
    }
  }
  function diagnosticSchema(){
    const D=typeof module==='object'&&module.exports?require('../herramientas/trazos-deterministas/src/diagnostics.js'):globalThis.TrazosDeterministas.diagnostics;
    const caps={maxSamples:1024,inkCells:65536,maxPairs:1000000,maxStrokes:50000,maxSegments:4096,maxWalkerPoints:32768,maxCandidateChecks:10000000};return op(Object.fromEntries(Object.keys(D.DEFAULTS).map(key=>[key,{type:key.startsWith('max')||key==='inkCells'?'integer':'number',minimum:key.startsWith('max')||key==='inkCells'?1:Number.MIN_VALUE,...(caps[key]?{maximum:caps[key]}:{})}])),[]);
  }
  function deletionSchema(){
    const D=typeof module==='object'&&module.exports?require('../herramientas/trazos-deterministas/src/deletion.js'):globalThis.TrazosDeterministas.deletion;
    return D.CONFIG_SCHEMA;
  }
  function deletionRequest(apply=false){return op({...(apply?{requestId:string}:{}),expected:EXPECTED,ids:{...ids,minItems:1},config:deletionSchema()},[...(apply?['requestId']:[]),'expected','ids']);}
  function mergeSchema(){
    const M=typeof module==='object'&&module.exports?require('../herramientas/trazos-deterministas/src/merge.js'):globalThis.TrazosDeterministas.merge;
    return M.CONFIG_SCHEMA;
  }
  function mergeRequest(apply=false){return op({...(apply?{requestId:string}:{}),expected:EXPECTED,ids:{...ids,minItems:2,maxItems:2},reverseIds:{...ids,maxItems:2},config:mergeSchema()},[...(apply?['requestId']:[]),'expected','ids']);}
  function capabilities(){
    return JSON.parse(JSON.stringify({name:'studio-organization',version:VERSION,contract:CONTRACT,transport:'local-javascript',
      entryPoint:'StudioEditor.organization',ready:'await StudioEditor.organization.ready',
      methods:{getPlaybackSettings:{effect:'read',input:op({}),result:'settings'},setPlaybackSettings:{effect:'configuration',input:PLAYBACK,result:'settings; no document/history mutation'},getCapabilities:{effect:'read',input:op({}),result:'capabilities'},getDocument:{effect:'read',input:op({}),result:'document, expected, order, history, selection'},
        diagnose:{effect:'read',input:diagnosticSchema(),options:{signal:'AbortSignal optional',maxMs:'positive execution time bound',onProgress:'callback optional'},result:'Promise of report; complete or partial'},diagnosticResults:{effect:'read',input:op({category:{enum:['A','B','C','D','E','F','G','H']},ids},[]),result:'current diagnostic findings/configuration'},diagnosticEvidence:{effect:'read',input:string,result:'current finding evidence'},compareGeometry:{effect:'read',input:op({a:string,b:string,config:diagnosticSchema()},['a','b']),result:'directional centerline/ink measurements'},inspect:{effect:'read',input:op({}),result:'inventory'},query:{effect:'read',input:QUERY,result:'ids in effective sequence order'},
        select:{effect:'selection',input:op({expected:EXPECTED,ids}),result:'selection; document and history unchanged'},
        simulateOrganization:{effect:'read',input:REQUEST,result:'validated proposal'},applyOrganization:{effect:'document',input:REQUEST,result:'transaction receipt'},
        simulateDeleteStrokes:{effect:'read',input:deletionRequest(),options:{signal:'AbortSignal optional',onProgress:'callback optional'},result:'Promise of simulated, expected, hypothetical, impact and integrity; no document/history mutation'},
        inspectDeletionImpact:{effect:'read',input:deletionRequest(),result:'same hypothetical impact as simulateDeleteStrokes'},
        deleteStrokes:{effect:'document',input:deletionRequest(true),options:{signal:'AbortSignal optional; honored before commit'},result:'Promise of atomic one-history-entry deletion receipt; explicit exact IDs only'},
        findMergeCandidates:{effect:'read',input:mergeSchema(),result:'current candidate report with exact/proximity, explicit orientation alternatives and compatibility warnings'},
        simulateMergeStrokes:{effect:'read',input:mergeRequest(),options:{signal:'AbortSignal optional',onProgress:'callback optional'},result:'Promise of simulated, expected, hypothetical, impact, mapping, orientations and integrity; no document/history mutation'},
        mergeStrokes:{effect:'document',input:mergeRequest(true),options:{signal:'AbortSignal optional; honored before commit'},result:'Promise of atomic one-history-entry exact or proximity merge receipt; explicit IDs, reversals and authorized config only'},
        undo:{effect:'document',input:op({expected:EXPECTED}),result:'real history undo; no new entry'},redo:{effect:'document',input:op({expected:EXPECTED}),result:'real history redo; no new entry'},
        getRequestStatus:{effect:'read',input:string,result:'cached receipt or unknown'},
        reconcile:{effect:'read',input:op({requestId:string,contentHash:string,afterFingerprint:string}),result:'matches_receipt or indeterminate; does not replay'}},
      operations:OPERATIONS,requestSchema:REQUEST,querySchema:QUERY,
      operationEffect:'document; explicit application through applyOrganization/deleteStrokes/mergeStrokes or guarded undo/redo; simulations are read-only',
      resultFields:{status:'enum statuses',requestId:'string or null',beforeFingerprint:'SHA-256 or null',afterFingerprint:'SHA-256 or null',
        operations:'submitted/planned operations',operationsApplied:'operations committed; empty on simulation, rejection and no_change',affectedIds:'stroke IDs changed or moved',
        created:'{zones: ID[], groups: ID[]}',deleted:'{zones: ID[], groups: ID[]}',inversions:'explicit trazos-inversiones log or null',
        integrity:'unmodified deterministic comparison or null; documentVerdict separated from project verdict',order:'policy, stale, manualOrder, sequence or null',
        warnings:'string[]',errors:'{code,message}[]',historyEntries:'number of confirmed transaction entries, normally 0 or 1',
        expected:'original documentId/revision/fingerprint',current:'observed state after commit/replay, when available',contentHash:'canonical SHA-256 of request',
        mapping:'merge only: stable resultId, sourceIds, removedIds, reverseIds and identity policy',orientations:'merge only: exact source IDs with explicit reversal decisions used by the shared core',capsJoinAssessment:'merge only: active junction policy, tangent assessment and caps/joins appearance limitations',
        mode:'merge only: actual exact or proximity geometry; coincident endpoints remain exact',connector:'merge only: null or exact added segment coordinates, length, angles and intersection evidence',config:'merge only: normalized authorized configuration',addedSegments:'merge only: number of added connector segments',addedLength:'merge only: connector length in pixels',intersectionAssessment:'merge only: available connector topology evidence; unresolved checks never authorize application',
        proposal:'original request on successful simulation; revalidated on apply'},
      statuses:['ok','selected','simulated','rejected','no_change','applied','applied_visualization_failed','indeterminate','unknown','matches_receipt'],
      preconditions:['Verified EditorDocument lock','Active extracted document','Expected documentId, revision and complete SHA-256 fingerprint must match','Organization integrity must PASS; deletion/merge require their purpose-specific integrity.ok; simulations never commit'],
      selectionSemantics:'AND across criteria; OR within each list. Inclusive numeric ranges. Exact stroke/zone/group IDs only. Bounds dimensions use centerline geometry in image pixels. No artistic thresholds.',
      references:'Existing entity: exact ID; new entity: {ref: alias}, declared by a unique as in an earlier create operation. Aliases shared across entity types and scoped to one batch. Removed entities invalidate their aliases and literal IDs, including pruneEmpty. IDs used in a transaction remain reserved until it ends.',
      requestRegistry:{scope:'one facade instance / browser page lifetime; shared across active document changes; records canonical JSON requests with a valid requestId, including rejections',capacity:MAX_REQUESTS,eviction:false,persistent:false,
        repeated:'Same request ID and canonical content returns original receipt with current-state annotation. Different content is rejected. After reload old expected.documentId is invalid; inspect and reconcile a saved receipt before constructing a new request.'},
      limitations:['No MCP, REST or CLI adapter','No project-level flatColor persistence certification','No persistent request registry','Undo history follows existing Studio lifetime and 60-entry limit','No arbitrary geometry replacement, appearance edits or Drawing Units; merge uses the shared exact/proximity service with explicit straight connectors only','Proximity application requires complete comparison evidence and a clear connector intersection assessment; partial simulation remains inspectable','Stroke deletion is explicit through deleteStrokes; diagnostics never authorize it','Stale non-manual order requires an explicit setOrderPolicy or final permute; no implicit optimization'],
    }));
  }
  const order=d=>({policy:d.orderPolicy,stale:d.orderStale,manualOrder:d.manualOrder,sequence:d.strokes.map(s=>s.id)});
  function filter(kit,inventory,query){
    check(query,QUERY);const known=(list,values)=>{if(values?.some(id=>!list.some(x=>x.id===id)))error('UNKNOWN_REFERENCE','La consulta contiene IDs desconocidos.');};
    known(inventory.strokes,query.ids);known(inventory.zones,query.zones);known(inventory.groups,query.groups);
    for(const prefix of ['length','width','boundsWidth','boundsHeight'])if(query[prefix+'Min']!==undefined&&query[prefix+'Max']!==undefined&&query[prefix+'Min']>query[prefix+'Max'])error('INVALID_INPUT',`Rango invertido: ${prefix}.`);
    const selected=new Set(kit.inspector.select(inventory,query));
    return inventory.strokes.filter(s=>{
      if(!selected.has(s.id))return false;
      if(query.closed!==undefined&&s.geometry?.closed!==query.closed)return false;
      const bounds=s.geometry?.bounds,values={length:s.geometry?.length,width:s.width,boundsWidth:bounds?bounds[2]-bounds[0]:null,boundsHeight:bounds?bounds[3]-bounds[1]:null};
      return Object.entries(values).every(([key,value])=>{const lo=query[key+'Min'],hi=query[key+'Max'];return (lo===undefined&&hi===undefined)||(value!==null&&Number.isFinite(value)&&(lo===undefined||value>=lo)&&(hi===undefined||value<=hi));});
    }).map(s=>s.id);
  }
  function prepare(E,kit,before,operations){
    let next=E.clone(before),explicit=null;const aliases=new Map(),declared=new Set(),created={zones:[],groups:[]},deleted={zones:[],groups:[]};
    // Transaction-local identity reservations; the persistent document is unchanged.
    const reserved=Object.fromEntries(['zones','groups'].map(kind=>[kind,new Set(before[kind].map(x=>x.id))]));
    const retired={zones:new Set(),groups:new Set()};
    const retire=(kind,id)=>{
      retired[kind].add(id);deleted[kind].push(id);
      for(const [alias,entry] of aliases)if(entry.kind===kind&&entry.id===id)aliases.delete(alias);
    };
    const shot=d=>kit.project.read(d,{type:'activo'}),inversions=kit.inversions.create(kit.canonical.fingerprint(before));
    const strokeIds=values=>{check(values,ids);const known=new Set(next.strokes.map(s=>s.id));if(values.some(id=>!known.has(id)))error('UNKNOWN_STROKE','ID de trazo desconocido.');return values;};
    const resolve=(value,kind,nullable=false)=>{
      if(value===null&&nullable)return null;
      let id=value;if(object(value)){const entry=aliases.get(value.ref);if(!entry||entry.kind!==kind)error('UNKNOWN_REFERENCE','Alias inexistente o de otro tipo.');id=entry.id;}
      if(retired[kind].has(id))error('UNKNOWN_REFERENCE',`La referencia de ${kind} fue eliminada en este lote.`);
      if(!next[kind].some(x=>x.id===id))error('UNKNOWN_REFERENCE',`ID de ${kind} desconocido.`);return id;
    };
    const stale=()=>{next.orderStale=next.orderPolicy!=='manual';};
    for(const operation of operations){
      const {type}=operation,schema=OPERATIONS[type];if(!schema)error('UNKNOWN_OPERATION','Operación desconocida.');
      check(operation,{...schema,properties:{type:{const:type},...schema.properties},required:['type',...schema.required]});
      const chosen=operation.ids===undefined?null:strokeIds(operation.ids);
      switch(type){
        case 'permute':next=E.permute(next,chosen);explicit=[...chosen];break;
        case 'createZone':case 'createGroup':{
          if(declared.has(operation.as))error('DUPLICATE_ALIAS','Alias repetido dentro del lote.');
          const kind=type==='createZone'?'zones':'groups',prior=new Set(next[kind].map(x=>x.id));
          const prefix=kind==='zones'?'zone-user-':'group-';let number=1;while(reserved[kind].has(prefix+number))number++;
          const freshId=prefix+number;reserved[kind].add(freshId);
          if(chosen.length)next=kind==='zones'?E.createZone(next,chosen,operation.name):E.group(next,chosen,operation.name);
          else next[kind].push({id:freshId,name:operation.name.trim(),...(kind==='zones'?{manual:true}:{members:[]})});
          const entity=next[kind].find(x=>!prior.has(x.id)),temporaryId=entity.id;entity.id=freshId;
          if(kind==='zones'&&temporaryId!==freshId)for(const stroke of next.strokes)if(stroke.zone===temporaryId)stroke.zone=freshId;
          declared.add(operation.as);aliases.set(operation.as,{kind,id:freshId});created[kind].push(freshId);break;
        }
        case 'renameZone':case 'renameGroup':{
          const kind=type==='renameZone'?'zones':'groups',id=resolve(operation[kind==='zones'?'zone':'group'],kind);next[kind].find(x=>x.id===id).name=operation.name.trim();break;
        }
        case 'assignZone':case 'addZoneMembers':next=E.assignZone(next,chosen,resolve(operation.zone,'zones',type==='assignZone'));break;
        case 'setZoneMembers':case 'removeZoneMembers':{
          const id=resolve(operation.zone,'zones'),wanted=new Set(chosen),remove=next.strokes.filter(s=>s.zone===id&&(type==='setZoneMembers'?!wanted.has(s.id):wanted.has(s.id))).map(s=>s.id);
          next=E.assignZone(next,remove,null);if(type==='setZoneMembers')next=E.assignZone(next,chosen,id);break;
        }
        case 'moveZone':next=E.moveZone(next,resolve(operation.zone,'zones'),resolve(operation.before,'zones',true));break;
        case 'deleteZone':{
          const id=resolve(operation.zone,'zones'),target=resolve(operation.reassignTo,'zones',true);if(id===target)error('INVALID_REFERENCE','Una zona eliminada no puede ser el destino.');
          next=E.assignZone(next,next.strokes.filter(s=>s.zone===id).map(s=>s.id),target);next.zones=next.zones.filter(z=>z.id!==id);retire('zones',id);break;
        }
        case 'setGroupMembers':case 'addGroupMembers':case 'removeGroupMembers':{
          const id=resolve(operation.group,'groups'),group=next.groups.find(g=>g.id===id),wanted=new Set(chosen);
          group.members=type==='setGroupMembers'?[...chosen]:type==='addGroupMembers'?[...new Set([...group.members,...chosen])]:group.members.filter(id=>!wanted.has(id));break;
        }
        case 'deleteGroup':{const id=resolve(operation.group,'groups');next.groups=next.groups.filter(g=>g.id!==id);retire('groups',id);break;}
        case 'setPass':next=E.setPass(next,chosen,operation.pass);break;
        case 'setPins':{
          if(operation.zonePinned===undefined&&operation.passPinned===undefined)error('INVALID_INPUT','Indica al menos una fijación.');
          const wanted=new Set(chosen);for(const s of next.strokes)if(wanted.has(s.id))for(const key of ['zonePinned','passPinned'])if(operation[key]!==undefined)s[key]=operation[key];break;
        }
        case 'reverseStrokes':{
          if(!chosen.length)error('INVALID_INPUT','La inversión necesita al menos un ID.');
          const prior=E.clone(next),wanted=new Set(chosen);for(const s of next.strokes)if(wanted.has(s.id))s.d=E.reversePath(s.d);
          kit.inversions.record(inversions,'invertir',chosen,prior,next);stale();break;
        }
        case 'setOrderPolicy':
          if(explicit&&operation.policy!=='manual')error('PERMUTATION_CONFLICT','Una política posterior no puede sobrescribir la permutación explícita.');
          next=E.setOrderPolicy(next,operation.policy);break;
        case 'pruneEmpty':{
          const prior=next;next=E.pruneEmpty(next);for(const kind of ['zones','groups'])for(const entity of prior[kind])if(!next[kind].some(y=>y.id===entity.id))retire(kind,entity.id);break;
        }
      }
      next=E.validate(next);
    }
    if(explicit&&!kit.canonical.equal(explicit,next.strokes.map(s=>s.id)))error('PERMUTATION_CONFLICT','La secuencia final no coincide con la permutación explícita.');
    const integrity=kit.integrity.compare(shot(before),shot(next),{inversions});
    if(integrity.documentVerdict!=='PASS')throw Object.assign(new Error(`El lote no supera la integridad documental: ${integrity.rules.filter(r=>r.scope!=='proyecto'&&r.status!=='PASS').map(r=>r.id).join(', ')}.`),{code:'INTEGRITY_FAILED',integrity});
    const inventory=kit.inspector.inspect(shot(next)),beforeById=new Map(before.strokes.map((s,i)=>[s.id,{stroke:s,index:i}]));
    const affectedIds=next.strokes.filter((s,i)=>beforeById.get(s.id).index!==i||!kit.canonical.equal(beforeById.get(s.id).stroke,s)||
      !kit.canonical.equal(before.groups.filter(g=>g.members.includes(s.id)),next.groups.filter(g=>g.members.includes(s.id)))||
      !kit.canonical.equal(before.zones.find(z=>z.id===s.zone)||null,next.zones.find(z=>z.id===s.zone)||null)).map(s=>s.id);
    const entitiesAffected=Object.fromEntries(['zones','groups'].map(kind=>[kind,[...new Set([...before[kind],...next[kind]].map(x=>x.id))].filter(id=>!kit.canonical.equal(before[kind].find(x=>x.id===id)||null,next[kind].find(x=>x.id===id)||null))]));
    return {next,summary:{operations:E.clone(operations),affectedIds,created,deleted,entitiesAffected,aliases:Object.fromEntries(aliases),inversions,
      passChanges:next.strokes.filter(s=>beforeById.get(s.id).stroke.pass!==s.pass||beforeById.get(s.id).stroke.passPinned!==s.passPinned).map(s=>({id:s.id,before:beforeById.get(s.id).stroke.pass,after:s.pass,pinned:s.passPinned})),
      permutation:next.strokes.map(s=>s.id),emptyEntities:{zones:inventory.zones.filter(z=>!z.count).map(z=>z.id),groups:inventory.groups.filter(g=>!g.count).map(g=>g.id)},
      validation:{ok:true,scope:'document'},integrity,order:order(next),warnings:inventory.issues.map(x=>x.message)}};
  }

  // Adapter contract: read, scope (changes on history replacement), revision,
  // available, commit (only E.commit), afterCommit (dirty/render), selection/select.
  function create(E,kit,adapter,sessionId){
    if(!kit?.editorDocument?.matches)error('DEPENDENCY_MISMATCH','EditorDocument no está verificado contra el lock.');
    if(typeof sessionId!=='string'||!sessionId)error('INVALID_SESSION','Se necesita una identidad nueva de sesión.');
    const records=new Map(),scopes=new WeakMap();let serial=0;
    const fingerprint=d=>kit.canonical.fingerprint(d).value,copy=E.clone;
    const expected=()=>{const scope=adapter.scope();if(!scopes.has(scope))scopes.set(scope,`${sessionId}:${++serial}`);return {documentId:scopes.get(scope),revision:adapter.revision(),fingerprint:fingerprint(adapter.read())};};
    const base=(requestId=null)=>({status:'rejected',requestId,beforeFingerprint:null,afterFingerprint:null,operations:[],operationsApplied:[],affectedIds:[],created:{zones:[],groups:[]},deleted:{zones:[],groups:[]},
      inversions:null,integrity:null,order:null,warnings:[],errors:[],historyEntries:0});
    const failed=(result,e)=>({...result,status:'rejected',operationsApplied:[],validation:{ok:false},integrity:e.integrity||result.integrity,errors:[{code:e.code||'OPERATION_FAILED',message:e.message||String(e)}]});
    function guard(value){check(value,EXPECTED);if(!adapter.available())error('NOT_AVAILABLE','El Studio no tiene un documento activo disponible para organizar.');if(!kit.canonical.equal(value,expected()))error('STALE_DOCUMENT','El documento, la revisión o la sesión han cambiado. Consulta de nuevo.');}
    function getDocument(){let result=base();try{if(!adapter.available())error('NOT_AVAILABLE','No hay documento activo disponible.');const document=copy(adapter.read()),stamp=expected();return {...result,status:'ok',beforeFingerprint:stamp.fingerprint,afterFingerprint:stamp.fingerprint,expected:stamp,document,order:order(document),history:adapter.historyInfo?.()||null,selection:adapter.selection()};}catch(e){return failed(result,e);}}
    function inspect(){const result=getDocument();if(result.status!=='ok')return result;try{return {...result,inventory:kit.inspector.inspect(kit.project.read(result.document,{type:'activo'}))};}catch(e){return failed(result,e);}}
    function query(criteria={}){const result=inspect();if(result.status!=='ok')return result;try{return {...result,ids:filter(kit,result.inventory,criteria)};}catch(e){return failed(result,e);}}
    function select(request){let result=base();try{check(request,op({expected:EXPECTED,ids}));guard(request.expected);const before=adapter.read();filter(kit,kit.inspector.inspect(kit.project.read(before)),{ids:request.ids});adapter.select([...request.ids]);const current=expected();if(!kit.canonical.equal(current,request.expected))error('SELECTION_MUTATED_DOCUMENT','La selección modificó el documento.');return {...result,status:'selected',beforeFingerprint:current.fingerprint,afterFingerprint:current.fingerprint,ids:adapter.selection(),order:order(before)};}catch(e){return failed(result,e);}}
    function transaction(raw,simulate){
      let result=base(),request=null,hash=null,before=null,next=null,committed=false,stamp=null;
      try{
        // Canonicalization rejects functions, undefined and non-JSON values before copying.
        kit.canonical.canonicalize(raw);request=copy(raw);result.requestId=typeof request?.requestId==='string'?request.requestId:null;
        check(request?.requestId,string);result.expected=request.expected||null;hash=kit.canonical.sha256(kit.canonical.canonicalize(request));result.contentHash=hash;
        if(!simulate&&records.has(request.requestId)){
          const entry=records.get(request.requestId);if(entry.hash!==hash)error('REQUEST_CONFLICT','Esta identidad de petición ya tiene otro contenido.');
          if(entry.pending)error('REQUEST_IN_PROGRESS','La petición con ese ID sigue en curso; consulta su estado antes de reintentar.');
          const receipt=copy(entry.receipt),current=expected();return {...receipt,replayed:true,current, currentMatchesReceipt:current.documentId===receipt.expected?.documentId&&current.fingerprint===receipt.afterFingerprint,
            warnings:[...receipt.warnings,'Recibo original; no se ha repetido el commit. Comprueba current antes de continuar.']};
        }
        check(request,REQUEST);guard(request.expected);stamp=expected();before=copy(adapter.read());result.beforeFingerprint=stamp.fingerprint;result.afterFingerprint=stamp.fingerprint;result.expected=stamp;
        if(!simulate&&records.size>=MAX_REQUESTS)error('REGISTRY_FULL','Registro de sesión completo; no se expulsan recibos. Guarda y reconcilia antes de iniciar otra sesión.');
        const prepared=prepare(E,kit,before,request.operations);next=prepared.next;Object.assign(result,prepared.summary);
        result.afterFingerprint=fingerprint(next);const changed=result.afterFingerprint!==result.beforeFingerprint;
        if(simulate)return {...result,status:'simulated',changed,proposal:copy(request)};
        guard(stamp); // Revalidate at the actual commit boundary.
        if(!changed){result.status='no_change';records.set(request.requestId,{hash,receipt:copy(result)});return result;}
        const accepted=adapter.commit(copy(next),'Organización estructurada');
        const current=expected();committed=current.documentId===stamp.documentId&&current.fingerprint===result.afterFingerprint;
        if(!accepted||!committed)error('COMMIT_NOT_CONFIRMED','El resultado observado no confirma el commit solicitado.');
        result.status='applied';result.historyEntries=1;result.operationsApplied=copy(request.operations);
        try{adapter.afterCommit();}catch(e){result.status='applied_visualization_failed';result.errors.push({code:'POST_COMMIT_FAILED',message:e.message||String(e)});result.warnings.push('El commit ya ocurrió; no se afirma rollback.');}
        result.current=expected();
        if(result.current.documentId!==stamp.documentId||result.current.fingerprint!==result.afterFingerprint){result.status='indeterminate';result.errors.push({code:'POST_COMMIT_STATE_CHANGED',message:'El estado cambió después del commit; reconciliar antes de repetir.'});}
        records.set(request.requestId,{hash,receipt:copy(result)});return copy(result);
      }catch(e){
        if(before&&next&&!simulate){
          try{const current=expected(),actual=copy(adapter.read()),fp=current.fingerprint;
            if(current.documentId===stamp.documentId&&fp===fingerprint(next)&&fp!==fingerprint(before)){
              result={...result,status:'applied_visualization_failed',operationsApplied:copy(request.operations),historyEntries:1,current,errors:[{code:e.code||'COMMIT_ACK_FAILED',message:e.message||String(e)}],warnings:[...result.warnings,'El documento final está aplicado. No se afirma rollback; reconciliar antes de repetir.']};
            }else if(committed||!kit.canonical.equal(current,stamp)||!kit.canonical.equal(actual,before))result={...result,status:'indeterminate',current,errors:[{code:'COMMIT_INDETERMINATE',message:e.message||String(e)}]};
            else result=failed({...result,afterFingerprint:result.beforeFingerprint},e);
          }catch(observationError){result={...result,status:'indeterminate',errors:[{code:'OBSERVATION_FAILED',message:observationError.message}]};}
          if(hash&&request?.requestId&&records.size<MAX_REQUESTS)records.set(request.requestId,{hash,receipt:copy(result)});
          return result;
        }
        result=failed(result,e);
        if(!simulate&&hash&&request?.requestId&&!records.has(request.requestId)&&records.size<MAX_REQUESTS)records.set(request.requestId,{hash,receipt:copy(result)});
        return result;
      }
    }
    function strokeMutation(kind){
      const merge=kind==='mergeStrokes';
      if(!merge&&kind!=='deleteStrokes')error('UNKNOWN_OPERATION','Operación documental desconocida.');
      return {schema:merge?mergeRequest:deletionRequest,label:merge?'Fusionar recorridos':'Eliminar recorridos',integrityCode:merge?'MERGE_INTEGRITY_FAILED':'DELETION_INTEGRITY_FAILED',
        prepare:(document,request)=>merge?kit.merge.prepare(document,request.ids,request.reverseIds||[],request.config||{}):kit.deletion.prepare(document,request.ids),
        simulate:(document,request,options)=>merge?kit.merge.simulate(document,request.ids,request.reverseIds||[],request.config||{},options):kit.deletion.simulate(document,request.ids,request.config||{},options),
        operation:(request,evidence={})=>({type:kind,ids:[...request.ids],...(merge?{reverseIds:[...(request.reverseIds||[])],...copy(evidence)}:{})}),
        evidence:(prepared,simulated)=>{
          if(!merge)return {};
          const geometry=prepared.geometry,impact=simulated.impact;
          return {mapping:copy(impact?.mapping||prepared.mapping),orientations:copy(impact?.orientations||prepared.orientations),capsJoinAssessment:copy(impact?.capsJoinAssessment||prepared.capsJoinAssessment||null),mode:geometry.mode,connector:copy(geometry.connector),addedSegments:geometry.addedSegments,addedLength:geometry.addedLength,config:copy(prepared.config||impact.config),intersectionAssessment:copy(geometry.connector?.intersectionAssessment||prepared.candidate?.intersectionAssessment||null)};
        },
        validate:(prepared,simulated,apply=false)=>{
          if(!merge||prepared.geometry.mode!=='proximity')return;
          for(const assessment of [prepared.geometry.connector?.intersectionAssessment,simulated.impact?.geometry?.connector?.intersectionAssessment])if(assessment?.status!=='clear')error('MERGE_TOPOLOGY_UNRESOLVED','La conexión no tiene una comprobación de intersecciones completa y libre de conflictos.');
          if(apply&&(simulated.impact?.status!=='complete'||simulated.impact?.coverage?.status!=='complete'||simulated.impact?.connectorCoverage?.status!=='complete'))error('MERGE_COMPARISON_INCOMPLETE','La comparación por proximidad es parcial; inspecciona la evidencia y vuelve a simular antes de aplicar.');
        },
      };
    }
    function findMergeCandidates(configuration={}){const shot=getDocument();if(shot.status!=='ok')return shot;try{check(configuration,mergeSchema());const report=kit.merge.candidates(shot.document,configuration);guard(shot.expected);return {...shot,report:copy(report),candidates:copy(report.candidates)};}catch(e){return failed(shot,e);}}
    async function simulateStrokeMutation(kind,raw,options={}){
      const spec=strokeMutation(kind);
      let result=base();
      try{
        kit.canonical.canonicalize(raw);const request=copy(raw);check(request,spec.schema(false));guard(request.expected);
        const stamp=expected(),before=copy(adapter.read()),prepared=spec.prepare(before,request);
        if(prepared.integrity?.ok!==true)error(spec.integrityCode,'La preparación no garantiza la conservación del documento restante.');
        const simulated=await spec.simulate(before,request,options);
        guard(stamp);
        if(simulated.integrity?.ok!==true||!kit.canonical.equal(prepared.next,simulated.next))error(spec.integrityCode,'El estado simulado no coincide con la modificación validada.');
        spec.validate(prepared,simulated);
        return {...result,status:'simulated',expected:copy(stamp),ids:[...request.ids],affectedIds:[...request.ids],beforeFingerprint:stamp.fingerprint,afterFingerprint:fingerprint(simulated.next),hypothetical:copy(simulated.next),impact:copy(simulated.impact),warnings:copy(simulated.impact?.warnings||[]),integrity:copy(simulated.integrity),...spec.evidence(prepared,simulated),historyEntries:0};
      }catch(e){return failed(result,e);}
    }
    async function mutateStrokes(kind,raw,options={}){
      const spec=strokeMutation(kind);
      let result=base(),request=null,hash=null,before=null,next=null,stamp=null,committed=false,reserved=false,commitAttempted=false;
      try{
        kit.canonical.canonicalize(raw);request=copy(raw);check(request?.requestId,string);result.requestId=request.requestId;result.expected=request.expected||null;
        // Share the registry with organization requests, with a distinct operation domain.
        hash=kit.canonical.sha256(kit.canonical.canonicalize({kind,request}));result.contentHash=hash;
        if(records.has(request.requestId)){
          const entry=records.get(request.requestId);if(entry.hash!==hash)error('REQUEST_CONFLICT','Esta identidad de petición ya tiene otro contenido.');
          if(entry.pending)error('REQUEST_IN_PROGRESS','La modificación con ese ID sigue en curso.');
          const receipt=copy(entry.receipt),current=expected();return {...receipt,replayed:true,current,currentMatchesReceipt:current.documentId===receipt.expected?.documentId&&current.fingerprint===receipt.afterFingerprint,warnings:[...receipt.warnings,'Recibo original; no se ha repetido la modificación.']};
        }
        check(request,spec.schema(true));guard(request.expected);stamp=expected();before=copy(adapter.read());
        result.beforeFingerprint=stamp.fingerprint;result.afterFingerprint=stamp.fingerprint;result.expected=copy(stamp);
        if(records.size>=MAX_REQUESTS)error('REGISTRY_FULL','Registro de sesión completo; no se expulsan recibos.');
        records.set(request.requestId,{hash,pending:true,receipt:{...base(request.requestId),errors:[{code:'REQUEST_IN_PROGRESS',message:'Modificación en curso; no se ha confirmado un commit.'}]}});reserved=true;
        const prepared=spec.prepare(before,request);
        if(prepared.integrity?.ok!==true)error(spec.integrityCode,'La preparación no garantiza la conservación del documento restante.');
        const simulated=await spec.simulate(before,request,options);next=simulated.next;
        if(options.signal?.aborted)error('CANCELLED','Operación cancelada antes de aplicar cambios.');
        if(simulated.integrity?.ok!==true||!kit.canonical.equal(next,prepared.next))error(spec.integrityCode,'El estado simulado no coincide con la modificación validada.');
        spec.validate(prepared,simulated,true);
        guard(stamp); // Async preview must never race a human edit or a reopened document.
        const evidence=spec.evidence(prepared,simulated);
        Object.assign(result,{afterFingerprint:fingerprint(next),affectedIds:[...request.ids],ids:[...request.ids],integrity:copy(simulated.integrity),impact:copy(simulated.impact),warnings:Array.isArray(simulated.impact?.warnings)?copy(simulated.impact.warnings):[],order:order(next),operations:[spec.operation(request,evidence)],...evidence});
        if(result.afterFingerprint===result.beforeFingerprint){result.status='no_change';records.set(request.requestId,{hash,receipt:copy(result)});return copy(result);}
        commitAttempted=true;const accepted=adapter.commit(copy(next),spec.label);const current=expected();
        committed=current.documentId===stamp.documentId&&current.fingerprint===result.afterFingerprint;
        if(!accepted||!committed)error('COMMIT_NOT_CONFIRMED','El resultado observado no confirma la modificación solicitada.');
        result.status='applied';result.historyEntries=1;result.operationsApplied=copy(result.operations);
        try{
          adapter.afterCommit();const remaining=new Set(next.strokes.map(s=>s.id));adapter.select(adapter.selection().filter(id=>remaining.has(id)));
        }catch(e){result.status='applied_visualization_failed';result.errors.push({code:'POST_COMMIT_FAILED',message:e.message||String(e)});result.warnings.push('La modificación ya está aplicada; no se afirma rollback. Usa historial o reconcilia el recibo.');}
        result.current=expected();if(result.current.documentId!==stamp.documentId||result.current.fingerprint!==result.afterFingerprint){result.status='indeterminate';result.errors.push({code:'POST_COMMIT_STATE_CHANGED',message:'El estado cambió después del commit; reconciliar antes de repetir.'});}
        records.set(request.requestId,{hash,receipt:copy(result)});return copy(result);
      }catch(e){
        if(before&&next&&commitAttempted){
          try{const current=expected(),actual=copy(adapter.read());
            if(current.documentId===stamp.documentId&&current.fingerprint===fingerprint(next)&&current.fingerprint!==fingerprint(before))result={...result,status:'applied_visualization_failed',afterFingerprint:current.fingerprint,current,operationsApplied:copy(result.operations),historyEntries:1,errors:[{code:e.code||'COMMIT_ACK_FAILED',message:e.message||String(e)}],warnings:[...result.warnings,'El documento final está aplicado. No se afirma rollback.']};
            else if(committed||!kit.canonical.equal(current,stamp)||!kit.canonical.equal(actual,before))result={...result,status:'indeterminate',current,errors:[{code:'COMMIT_INDETERMINATE',message:e.message||String(e)}]};
            else result=failed({...result,afterFingerprint:result.beforeFingerprint},e);
          }catch(observationError){result={...result,status:'indeterminate',errors:[{code:'OBSERVATION_FAILED',message:observationError.message}]};}
        }else result=failed(result,e);
        if(reserved||(hash&&request?.requestId&&!records.has(request.requestId)&&records.size<MAX_REQUESTS))records.set(request.requestId,{hash,receipt:copy(result)});
        return copy(result);
      }
    }
    const simulateDeleteStrokes=(request,options)=>simulateStrokeMutation('deleteStrokes',request,options);
    const deleteStrokes=(request,options)=>mutateStrokes('deleteStrokes',request,options);
    const simulateMergeStrokes=(request,options)=>simulateStrokeMutation('mergeStrokes',request,options);
    const mergeStrokes=(request,options)=>mutateStrokes('mergeStrokes',request,options);
    function historyTransition(kind,request){
      let result=base(),before=null,stamp=null;
      try{check(request,op({expected:EXPECTED}));guard(request.expected);stamp=expected();before=copy(adapter.read());
        if(typeof adapter[kind]!=='function')error('UNSUPPORTED_HISTORY','El adaptador no expone el historial real.');
        const accepted=adapter[kind]();let current=expected();
        result={...result,expected:copy(stamp),beforeFingerprint:stamp.fingerprint,afterFingerprint:current.fingerprint,current,operations:[{type:kind}],historyEntries:0};
        if(!accepted){if(!kit.canonical.equal(before,adapter.read())||current.documentId!==stamp.documentId)error('HISTORY_INDETERMINATE','La transición no confirmó su resultado.');return {...result,status:'no_change'};}
        result.status='applied';result.operationsApplied=[{type:kind}];
        try{adapter.afterCommit();const remaining=new Set(adapter.read().strokes.map(s=>s.id));adapter.select(adapter.selection().filter(id=>remaining.has(id)));}catch(e){result.status='applied_visualization_failed';result.errors.push({code:'POST_HISTORY_FAILED',message:e.message||String(e)});result.warnings.push('El historial ya cambió; no se afirma rollback.');}
        const observed=expected();if(observed.documentId!==stamp.documentId||observed.fingerprint!==current.fingerprint){result.status='indeterminate';result.errors.push({code:'POST_HISTORY_STATE_CHANGED',message:'El estado cambió tras restaurar historial.'});}result.current=observed;return copy(result);
      }catch(e){if(before){try{if(!kit.canonical.equal(before,adapter.read()))return {...result,status:'indeterminate',current:expected(),errors:[{code:'HISTORY_INDETERMINATE',message:e.message||String(e)}]};}catch{}}return failed(result,e);}
    }
    let diagnosticReport=null;
    function currentDiagnostic(){const now=getDocument();if(now.status!=='ok'||!diagnosticReport||!kit.canonical.equal(now.expected,diagnosticReport.expected))error('STALE_DIAGNOSTIC','Ejecuta un diagnóstico para el documento vigente.');return diagnosticReport;}
    async function diagnose(configuration={},options={}){const shot=inspect();if(shot.status!=='ok')return shot;try{check(configuration,diagnosticSchema());const report=await kit.diagnostics.runAsync(shot.inventory,configuration,options);const now=getDocument();if(now.status!=='ok'||!kit.canonical.equal(now.expected,shot.expected))error('STALE_DIAGNOSTIC','El documento cambió durante el análisis.');diagnosticReport={report,expected:shot.expected};return {status:'ok',expected:copy(shot.expected),report:copy(report)};}catch(e){return failed(base(),e);}}
    function diagnosticResults(criteria={}){try{check(criteria,capabilities().methods.diagnosticResults.input);const d=currentDiagnostic();return {status:'ok',expected:copy(d.expected),report:{...copy(d.report),findings:kit.diagnostics.query(d.report,criteria).map(copy)}};}catch(e){return failed(base(),e);}}
    function diagnosticEvidence(id){try{check(id,string);const d=currentDiagnostic();return {status:'ok',expected:copy(d.expected),evidence:kit.diagnostics.evidence(d.report,id)};}catch(e){return failed(base(),e);}}
    function compareGeometry(request){const shot=inspect();if(shot.status!=='ok')return shot;try{check(request,op({a:string,b:string,config:{type:'object'}},['a','b']));return {status:'ok',expected:shot.expected,config:kit.diagnostics.config(request.config),comparison:kit.diagnostics.compare(shot.inventory,request.a,request.b,request.config)};}catch(e){return failed(base(),e);}}
    function getPlaybackSettings(request={}){try{check(request,op({}));const settings=adapter.getPlaybackSettings?.()||{microstrokes:'draw'};check(settings,PLAYBACK);return {status:'ok',settings:copy(settings)};}catch(e){return failed(base(),e);}}
    function setPlaybackSettings(request){try{check(request,PLAYBACK);if(typeof adapter.setPlaybackSettings!=='function')error('PLAYBACK_UNAVAILABLE','El adaptador no expone la configuración de reproducción.');const settings=adapter.setPlaybackSettings(copy(request));check(settings,PLAYBACK);return {status:'ok',settings:copy(settings)};}catch(e){return failed(base(),e);}}
    return {getPlaybackSettings,setPlaybackSettings,getCapabilities:capabilities,getDocument,inspect,query,select,diagnose,diagnosticResults,diagnosticEvidence,compareGeometry,simulateDeleteStrokes,inspectDeletionImpact:simulateDeleteStrokes,deleteStrokes,findMergeCandidates,simulateMergeStrokes,mergeStrokes,undo:request=>historyTransition('undo',request),redo:request=>historyTransition('redo',request),
      simulateOrganization:request=>transaction(request,true),applyOrganization:request=>transaction(request,false),
      getRequestStatus(requestId){try{check(requestId,string);return records.has(requestId)?copy(records.get(requestId).receipt):{...base(requestId),status:'unknown',warnings:['No hay registro en esta sesión; inspecciona el estado y reconcilia un recibo antes de repetir.']};}catch(e){return failed(base(),e);}},
      reconcile(receipt){const result=base(receipt?.requestId);try{check(receipt,op({requestId:string,contentHash:string,afterFingerprint:string}));const current=expected();return {...result,status:adapter.available()&&current.fingerprint===receipt.afterFingerprint?'matches_receipt':'indeterminate',current,receipt:copy(receipt),warnings:['Coincidencia de contenido observado; no acredita el historial ni recupera el registro perdido. No ejecuta operaciones.']};}catch(e){return failed(result,e);}},
    };
  }
  function attach(E,adapter){
    let api=null,problem=null;const facade={getCapabilities:capabilities};
    facade.ready=Promise.all([
      fetch('/herramientas/trazos-deterministas/editor-document.lock.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw new Error('No se pudo leer el lock.');return r.json();}),
      fetch(document.querySelector('script[src*="/editor-document.js"]').src,{cache:'no-store'}).then(r=>{if(!r.ok)throw new Error('No se pudo verificar EditorDocument.');return r.text();}),
    ]).then(([lock,source])=>{
      const sha256Lf=globalThis.TrazosDeterministas.canonical.sha256(source.replace(/\r\n/g,'\n'));
      if(sha256Lf!==lock.sha256Lf)error('DEPENDENCY_MISMATCH','EditorDocument no coincide con el lock; recarga la distribución.');
      const kit=globalThis.TrazosDeterministas.create(E,{origin:'studio',path:lock.path,sha256Lf,pinned:lock.sha256Lf,matches:true});
      api=create(E,kit,adapter,crypto.randomUUID());return {status:'ready',contract:CONTRACT,version:VERSION};
    }).catch(e=>{problem={code:e.code||'INITIALIZATION_FAILED',message:e.message};return {status:'rejected',errors:[problem]};});
    for(const method of ['getPlaybackSettings','setPlaybackSettings','getDocument','inspect','query','select','diagnose','diagnosticResults','diagnosticEvidence','compareGeometry','simulateDeleteStrokes','inspectDeletionImpact','deleteStrokes','findMergeCandidates','simulateMergeStrokes','mergeStrokes','undo','redo','simulateOrganization','applyOrganization','getRequestStatus','reconcile'])facade[method]=(...args)=>api?api[method](...args):
      {status:'rejected',requestId:args[0]?.requestId||null,beforeFingerprint:null,afterFingerprint:null,operations:[],affectedIds:[],created:{zones:[],groups:[]},deleted:{zones:[],groups:[]},inversions:null,integrity:null,order:null,warnings:[],errors:[problem||{code:'NOT_READY',message:'Espera organization.ready.'}],historyEntries:0};
    return Object.freeze(facade);
  }
  return {capabilities,prepare,filter,create,attach};
});
