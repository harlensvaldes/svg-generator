(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.FlatColorState=api;})(globalThis,()=>{
  'use strict';
  const clone=value=>JSON.parse(JSON.stringify(value));
  const validHash=value=>typeof value==='string'&&/^[a-f0-9]{64}$/.test(value);
  const validColor=value=>typeof value==='string'&&/^#[a-fA-F0-9]{6}$/.test(value);
  function proposalDecisions(state,proposal){
    if(!proposal||!validHash(proposal.proposal_hash)||proposal.source_sha256!==state.sketchHash||proposal.reference_sha256!==state.referenceHash||!Array.isArray(proposal.regions)||!Array.isArray(proposal.assignments)||proposal.regions.length>65535||proposal.regions.length!==proposal.assignments.length)throw new Error('La propuesta no coincide con las imagenes.');
    const decisions={};
    for(let i=0;i<proposal.regions.length;i++){
      const region=proposal.regions[i],a=proposal.assignments[i];if(!region||typeof region.id!=='string'||!/^r\d{6}$/.test(region.id)||Object.hasOwn(decisions,region.id)||!a||a.region_id!==region.id||!['proposed','review'].includes(a.status)||(a.color!==null&&!validColor(a.color)))throw new Error('La propuesta no es valida.');
      decisions[region.id]={region_id:region.id,color:a.color,status:a.color===null?'locked':'confirmed'};
    }
    return decisions;
  }
  function validDecision(decision){return Boolean(decision&&typeof decision==='object'&&!Array.isArray(decision)&&['confirmed','locked','review','proposed'].includes(decision.status)&&(decision.status==='locked'?decision.color===null:decision.status==='confirmed'?validColor(decision.color):decision.color===null||validColor(decision.color)));}
  function create(){return {version:1,sketchHash:null,referenceHash:null,proposal:null,decisions:{},barriers:[],revision:0,pending:false};}
  function setInputs(state,hashes){
    const next=clone(state);if(!hashes||!validHash(hashes.sketch)||!validHash(hashes.reference))throw new Error('Las imagenes no son validas.');
    if(next.sketchHash!==hashes.sketch){next.barriers=[];next.proposal=null;next.decisions={};}
    if(next.referenceHash!==hashes.reference){next.proposal=null;next.decisions={};}
    next.sketchHash=hashes.sketch;next.referenceHash=hashes.reference;next.revision++;next.pending=false;return next;
  }
  function acceptProposal(state,proposal,revision=state.revision){
    if(revision!==state.revision)return state;
    const decisions=proposalDecisions(state,proposal);
    const next=clone(state);next.proposal=clone(proposal);next.decisions=decisions;next.pending=false;return next;
  }
  function setDecision(state,decision){
    if(!state.proposal||!decision||!Object.hasOwn(state.decisions,decision.region_id)||!['confirmed','locked'].includes(decision.status)||!validDecision(decision))throw new Error('La decision no es valida.');
    const next=clone(state);next.decisions[decision.region_id]=clone(decision);next.revision++;return next;
  }
  function setBarriers(state,barriers){if(!Array.isArray(barriers)||barriers.length>4096||barriers.some(line=>!Array.isArray(line)||line.length<2||line.length>2048||line.some(p=>!Array.isArray(p)||p.length!==2||p.some(v=>typeof v!=='number'||!Number.isFinite(v)||v<0)))||barriers.reduce((sum,line)=>sum+line.length,0)>100000)throw new Error('Las barreras no son validas.');const next=clone(state);next.barriers=clone(barriers);next.proposal=null;next.decisions={};next.pending=false;next.revision++;return next;}
  function canApply(state){return Boolean(state.proposal&&!state.pending&&state.proposal.regions.every(region=>{const decision=state.decisions[region.id];return Boolean(decision&&['confirmed','locked','review','proposed'].includes(decision.status)&&(decision.status==='locked'?decision.color===null:decision.color===null||validColor(decision.color)));}));}
  function serialize(state){return clone(state);}
  function validate(saved){
    if(!saved||saved.version!==1||!Number.isSafeInteger(saved.revision)||saved.revision<0||typeof saved.pending!=='boolean'||!Array.isArray(saved.barriers)||!saved.decisions||typeof saved.decisions!=='object'||Array.isArray(saved.decisions))throw new Error('El estado de color no es valido.');
    if(saved.sketchHash!==null&&!validHash(saved.sketchHash)||saved.referenceHash!==null&&!validHash(saved.referenceHash))throw new Error('Las imagenes no son validas.');
    setBarriers(create(),saved.barriers);
    if(!saved.proposal&&Object.keys(saved.decisions).length)throw new Error('Las decisiones requieren una propuesta.');
    if(saved.proposal){const expected=proposalDecisions(saved,saved.proposal);for(const [id,d] of Object.entries(saved.decisions))if(!Object.hasOwn(expected,id)||!validDecision(d)||d.region_id!==id)throw new Error('La decision no es valida.');if(Object.keys(saved.decisions).length!==saved.proposal.regions.length)throw new Error('Faltan decisiones.');}
    return true;
  }
  return {create,setInputs,acceptProposal,setDecision,setBarriers,canApply,serialize,validate};
});
