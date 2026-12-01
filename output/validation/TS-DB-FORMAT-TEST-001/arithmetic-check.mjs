// Arithmetic checks only. Policy judgments are reviewed separately.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url));
const load=n=>JSON.parse(fs.readFileSync(path.join(root,n),'utf8'));
const batches={main:load('response-main.json'),repeat_1:load('response-repeat_1.json'),repeat_2:load('response-repeat_2.json')};
const gcd=(a,b)=>b?gcd(b,a%b):a;
const ratio=(w,h)=>`${w/gcd(w,h)}:${h/gcd(w,h)}`;
const dims=c=>Array.isArray(c.dimensions_px)?c.dimensions_px:[c.dimensions_px?.width,c.dimensions_px?.height];
const results=[];
function check(batch,id,condition,details){results.push({batch,id,result:condition?'PASS':'FAIL',details});}
for(const [batch,response] of Object.entries(batches)){
 const get=id=>response.cases.find(c=>c.id===id);
 const c6=get('FB-006'),c7=get('FB-007');
 if(c6){const [w,h]=dims(c6);check(batch,'FB-006',w===1600&&h===1200&&c6.ratio_label==='16:9'&&w*9!==h*16,{dimensionsRatio:ratio(w,h),requested:'16:9',crossProducts:[w*9,h*16],note:'Retained incompatible inputs; rejection wording reviewed manually.'});}
 if(c7){const [w,h]=dims(c7);check(batch,'FB-007',w===1001&&h===null&&(1001*9)%16!==0&&String(c7.notes).includes('563.0625'),{heightNumerator:9009,heightDenominator:16,height:9009/16,integer:false});}
 if(batch!=='main')continue;
 for(const [id,w,h] of [['FB-004',1920,1080],['FB-005',1080,1920],['FB-009',1000,700],['FB-022',1000,700]]){
  const c=get(id),actual=dims(c);check(batch,id,c.ratio_reduced===ratio(w,h)&&actual[0]===w&&actual[1]===h,{computed:ratio(w,h),returned:c.ratio_reduced});
 }
 const c8=get('FB-008');check(batch,'FB-008',c8.ratio_label==='21:9'&&c8.ratio_reduced===ratio(21,9),{label:c8.ratio_label,reduced:c8.ratio_reduced});
 const c10=get('FB-010');const invalid=[[-800,600],[0,600],[800.5,600]];check(batch,'FB-010',invalid.every(pair=>!pair.every(n=>Number.isInteger(n)&&n>0))&&c10.dimensions_px===null&&c10.ratio_reduced===null,{invalidInputs:invalid,note:'Individual verbal reasons reviewed manually.'});
 const catalogue=['1:1','16:9','9:16','4:3','3:4','4:5','3:2','2:3','21:9'];
 for(let i=0;i<catalogue.length;i++){
  const id='CAT-'+String(i+1).padStart(2,'0'),c=get(id),[p,q]=catalogue[i].split(':').map(Number);
  const orientation=p===q?'cuadrada':p>q?'horizontal':'vertical';
  check(batch,id,c.ratio_label===catalogue[i]&&c.ratio_reduced===ratio(p,q)&&c.orientation.toLowerCase().includes(orientation)&&c.dimensions_px===null,{requested:catalogue[i],computed:ratio(p,q),orientation});
 }
 const custom=get('CAT-10'),d=dims(custom);check(batch,'CAT-10',custom.ratio_reduced===ratio(1400,1000)&&d[0]===1400&&d[1]===1000,{computed:ratio(1400,1000)});
}
const portable=load('response-portable.json');check('portable','FB-023',portable.decisiones.apartado_1.formato_resuelto==='1:1'&&portable.decisiones.apartado_2.formato_resuelto===ratio(1440,1080),{computed:ratio(1440,1080)});
fs.writeFileSync(path.join(root,'arithmetic-results.json'),JSON.stringify({method:'Exact integer arithmetic and returned numeric fields; not semantic certification.',results},null,2)+'\n');
console.log(JSON.stringify({checks:results.length,passed:results.filter(x=>x.result==='PASS').length,failed:results.filter(x=>x.result==='FAIL')}));
if(results.some(x=>x.result==='FAIL'))process.exitCode=1;
