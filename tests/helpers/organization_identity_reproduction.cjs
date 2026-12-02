/* Reproduce the architect's exact case against either the current source or a
   preserved candidate. No active Studio or historical project is modified.
   node tests/helpers/organization_identity_reproduction.cjs --source <js> --output <json>
   Omit --source to exercise the current implementation. */
'use strict';
const fs=require('node:fs'),path=require('node:path');
const E=require('../../studio/static/editor-document.js');
const kit=require('../../studio/herramientas/trazos-deterministas/src/node.js').toolkit();
const args=Object.fromEntries(Array.from({length:(process.argv.length-2)/2},(_,i)=>process.argv.slice(2+2*i,4+2*i)));
const O=require(args['--source']?path.resolve(args['--source']):'../../studio/static/structured-organization.js');
const document=E.create(80,60);document.strokes=[{id:'a',d:'M 1 1 L 20 20',width:2,color:'#000000',outer:false}];
const history=E.history(document),before=E.clone(history.present);
const api=O.create(E,kit,{read:()=>history.present,scope:()=>history,revision:()=>0,available:()=>true,commit:(next,label)=>E.commit(history,label,next),afterCommit:()=>{},selection:()=>[],select:()=>{}},'reproduction');
const request={requestId:'architect-case',expected:api.getDocument().expected,operations:[
  {type:'createGroup',as:'old',name:'Old',ids:['a']},
  {type:'deleteGroup',group:{ref:'old'}},
  {type:'createGroup',as:'new',name:'New',ids:['a']},
  {type:'renameGroup',group:{ref:'old'},name:'Wrong target'},
]};
const result=api.applyOrganization(request),evidence={version:api.getCapabilities().version,request,result,before,after:history.present,documentUnchanged:kit.canonical.equal(before,history.present),history:{past:history.past.length,future:history.future.length}};
if(args['--output'])fs.writeFileSync(args['--output'],JSON.stringify(evidence,null,2)+'\n');
console.log(JSON.stringify({version:evidence.version,status:result.status,documentUnchanged:evidence.documentUnchanged,groups:history.present.groups,history:evidence.history},null,2));
