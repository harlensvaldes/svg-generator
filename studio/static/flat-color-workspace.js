(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.FlatColorWorkspace=api;})(globalThis,()=>{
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
  return {createSession};
});
