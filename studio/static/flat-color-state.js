(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.FlatColorState=api;})(globalThis,()=>{
  'use strict';
  const clone=value=>JSON.parse(JSON.stringify(value));
  const validHash=value=>typeof value==='string'&&/^[a-f0-9]{64}$/.test(value);
  function create(){return {version:1,sketchHash:null,referenceHash:null,proposal:null,decisions:{},barriers:[],revision:0,pending:false};}
  function setInputs(state,hashes){
    const next=clone(state);if(!hashes||!validHash(hashes.sketch)||!validHash(hashes.reference))throw new Error('Las imagenes no son validas.');
    if(next.sketchHash!==hashes.sketch){next.barriers=[];next.proposal=null;next.decisions={};}
    if(next.referenceHash!==hashes.reference){next.proposal=null;next.decisions={};}
    next.sketchHash=hashes.sketch;next.referenceHash=hashes.reference;next.revision++;next.pending=false;return next;
  }
  function acceptProposal(state,proposal,revision=state.revision){
    if(revision!==state.revision)return state;
    if(!proposal||!validHash(proposal.proposal_hash)||proposal.source_sha256!==state.sketchHash||proposal.reference_sha256!==state.referenceHash||!Array.isArray(proposal.regions)||!Array.isArray(proposal.assignments)||proposal.regions.length!==proposal.assignments.length)throw new Error('La propuesta no coincide con las imagenes.');
    const ids=new Set(),decisions={};
    for(let i=0;i<proposal.regions.length;i++){
      const region=proposal.regions[i],a=proposal.assignments[i];if(!region||!/^r\d{6}$/.test(region.id)||ids.has(region.id)||!a||a.region_id!==region.id||!['proposed','review'].includes(a.status)||(a.color!==null&&!/^#[a-fA-F0-9]{6}$/.test(a.color)))throw new Error('La propuesta no es valida.');
      ids.add(region.id);decisions[region.id]={region_id:region.id,color:a.color,status:a.status};
    }
    const next=clone(state);next.proposal=clone(proposal);next.decisions=decisions;next.pending=false;return next;
  }
  function setDecision(state,decision){
    if(!state.proposal||!decision||!Object.hasOwn(state.decisions,decision.region_id)||!['confirmed','locked'].includes(decision.status)||(decision.status==='confirmed'&&!/^#[a-fA-F0-9]{6}$/.test(decision.color))||(decision.status==='locked'&&decision.color!==null))throw new Error('La decision no es valida.');
    const next=clone(state);next.decisions[decision.region_id]=clone(decision);next.revision++;return next;
  }
  function setBarriers(state,barriers){if(!Array.isArray(barriers)||barriers.length>4096||barriers.some(line=>!Array.isArray(line)||line.length<2||line.length>2048||line.some(p=>!Array.isArray(p)||p.length!==2||p.some(v=>typeof v!=='number'||!Number.isFinite(v)||v<0)))||barriers.reduce((sum,line)=>sum+line.length,0)>100000)throw new Error('Las barreras no son validas.');const next=clone(state);next.barriers=clone(barriers);next.proposal=null;next.decisions={};next.pending=false;next.revision++;return next;}
  function canApply(state){return Boolean(state.proposal&&!state.pending&&state.proposal.regions.every(region=>['confirmed','locked'].includes(state.decisions[region.id]?.status)));}
  function serialize(state){return clone(state);}
  function validate(saved){
    if(!saved||saved.version!==1||!Number.isSafeInteger(saved.revision)||saved.revision<0||typeof saved.pending!=='boolean'||!Array.isArray(saved.barriers)||!saved.decisions||typeof saved.decisions!=='object')throw new Error('El estado de color no es valido.');
    if(saved.sketchHash!==null&&!validHash(saved.sketchHash)||saved.referenceHash!==null&&!validHash(saved.referenceHash))throw new Error('Las imagenes no son validas.');
    setBarriers(create(),saved.barriers);
    if(!saved.proposal&&Object.keys(saved.decisions).length)throw new Error('Las decisiones requieren una propuesta.');
    if(saved.proposal){const clean=acceptProposal({...create(),sketchHash:saved.sketchHash,referenceHash:saved.referenceHash},saved.proposal);for(const [id,d] of Object.entries(saved.decisions)){if(!Object.hasOwn(clean.decisions,id)||d.region_id!==id||!['confirmed','locked','review','proposed'].includes(d.status))throw new Error('La decision no es valida.');if(['confirmed','locked'].includes(d.status))setDecision(clean,d);else if(d.color!==null&&(typeof d.color!=='string'||!/^#[a-fA-F0-9]{6}$/.test(d.color)))throw new Error('El color no es valido.');}if(Object.keys(saved.decisions).length!==saved.proposal.regions.length)throw new Error('Faltan decisiones.');}
    return true;
  }
  return {create,setInputs,acceptProposal,setDecision,setBarriers,canApply,serialize,validate};
});
