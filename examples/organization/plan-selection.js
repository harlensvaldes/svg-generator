/* Executable in Node (module.exports) or in Studio (OrganizationExample).
   Names, selection criteria, reversals and desired order come from the caller. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.OrganizationExample=api;})(globalThis,()=>{
  'use strict';
  async function plan(api,{requestId,query,zoneName,groupName,pass,reverseIds=[],fullOrder}){
    await api.ready;
    const selected=api.query(query);if(selected.status!=='ok')return selected;
    const operations=[{type:'createZone',as:'zone',name:zoneName,ids:selected.ids},{type:'createGroup',as:'group',name:groupName,ids:selected.ids},
      {type:'setPass',ids:selected.ids,pass}];
    if(reverseIds.length)operations.push({type:'reverseStrokes',ids:reverseIds});
    operations.push({type:'permute',ids:fullOrder});
    return api.simulateOrganization({requestId,expected:selected.expected,operations});
  }
  function apply(api,simulation){
    if(simulation.status!=='simulated')return simulation;
    return api.applyOrganization(simulation.proposal);
  }
  return {plan,apply};
});
