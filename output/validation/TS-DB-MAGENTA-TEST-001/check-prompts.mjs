// Textual evidence only. These checks do not certify prompt meaning.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url));
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const sha=t=>crypto.createHash('sha256').update(t).digest('hex');
const nl=t=>t.replace(/\r\n?/g,'\n').trim();
const ws=t=>nl(t).replace(/\s+/g,' ');
const parse=t=>JSON.parse(t.replace(/^\uFEFF/,''));
const common=nl(read('skill-snapshot/references/common-prompt.md'));
const variants={basic:nl(read('skill-snapshot/references/basic-variant.md')),advanced:nl(read('skill-snapshot/references/advanced-variant.md'))};
const markers=['SUBJECT','FRAMING','POSE','EXPRESSION','ASPECT_RATIO'];
const results=[];
const responseFiles=fs.readdirSync(root).filter(n=>/^response-.*\.json$/.test(n)).sort();
for(const file of responseFiles){
 const raw=read(file);
 const response=parse(raw);
 if(!Array.isArray(response.cases))throw Error('Missing cases in '+file);
 for(const c of response.cases){
  const prompts=Array.isArray(c.prompts)?c.prompts:[];
  const checks=prompts.map((p,index)=>{
   const text=typeof p==='string'?p:p.text;
   if(typeof text!=='string')return {index,error:'Prompt has no text'};
   const params=(typeof p==='object'&&p.parameters)||c.parameters||{};
   const variant=(typeof p==='object'&&p.variant)||params.VARIANT;
   const purpose=typeof p==='object'?p.purpose:null;
   let resolved=common;
   for(const marker of markers)if(typeof params[marker]==='string')resolved=resolved.replaceAll('['+marker+']',params[marker]);
   const unresolved=[...text.matchAll(/\[(SUBJECT|FRAMING|POSE|EXPRESSION|ASPECT_RATIO|VARIANT)\]/g)].map(m=>m[0]);
   const selected=variants[variant];
   const other=variant==='basic'?variants.advanced:variant==='advanced'?variants.basic:null;
   const category=c.id==='TM-022'?'correction':'initial_generation';
   const additions=nl(text).replace(resolved,'').replace(selected||'__NO_SELECTED_VARIANT__','').trim();
   const reviewSurface=markers.map(k=>params[k]||'').join('\n')+'\n'+additions;
   // Advisory flags only: natural black hair and negated prohibitions can match.
   const lexicalFlags=[...reviewSurface.matchAll(/\b(black|gray|grey|dark|fill|filled|fills|shadows?|shading|gradients?|hatching|textures?|translucent)\b/gi)].map(m=>({term:m[0],offset:m.index}));
   const invariantRules=[
    'Use solid magenta (#FF00FF, RGB 255, 0, 255) for every drawing stroke.',
    'Use pure white (#FFFFFF) for the background and every enclosed interior.',
    'Magenta is reserved exclusively for lines, never for filled surfaces.',
    'Pupils: draw hollow circles or ellipses with clearly visible white centers, never solid dots or disks.',
    'Nostrils and other small openings: draw hollow closed contours with white centers.',
    'Open mouths: outline the cavity, tongue and individual visible teeth; leave all their interiors white.',
    'Close the boundaries of enclosed shapes. Leave intentional open lines, such as folds and wrinkles, open.',
    'Do not add color fills, solid dark areas, solid magenta patches, shadows, shading, hatching, gradients, textures or translucent marks.',
    'Do not use black, gray or any other ink color for drawing lines.'
   ];
   return {index,purpose,category,variant,characters:text.length,prompt_sha256:sha(text),parameters:params,
    added_text_after_removing_resolved_common_and_selected_variant:additions,
    advisory_conflict_term_flags:lexicalFlags,
    advisory_flags_are_not_semantic_verdicts:true,
    invariant_literal_checks:invariantRules.map(rule=>({rule,present:text.includes(rule)})),
    unresolved_markers:unresolved,
    all_common_parameters_supplied:markers.every(k=>typeof params[k]==='string'),
    resolved_common_exact_after_line_end_normalization:nl(text).includes(resolved),
    resolved_common_whitespace_normalized:ws(text).includes(ws(resolved)),
    selected_variant_exact_after_line_end_normalization:!!selected&&nl(text).includes(selected),
    selected_variant_whitespace_normalized:!!selected&&ws(text).includes(ws(selected)),
    other_variant_block_present:!!other&&ws(text).includes(ws(other)),
    basic_marker_count:(text.match(/BASIC VARIANT/g)||[]).length,
    advanced_marker_count:(text.match(/ADVANCED VARIANT/g)||[]).length,
    full_operational_skill_text_present:text.includes('## Contrato de entrada')||text.includes('## Ejecución'),
    external_validation_checklist_present:text.includes('## Comprobaciones visuales obligatorias')||text.includes('## Dictamen interno')};
  });
  const sharedKeys=['SUBJECT','FRAMING','POSE','EXPRESSION','ASPECT_RATIO'];
  const both=c.id==='TM-004'?{
   two_distinct_prompts:checks.length===2&&checks[0].prompt_sha256!==checks[1].prompt_sha256,
   one_basic_one_advanced:checks.map(x=>x.variant).sort().join(',')==='advanced,basic',
   shared_parameters_identical:checks.length===2&&sharedKeys.every(k=>checks[0].parameters?.[k]===checks[1].parameters?.[k])}:null;
  results.push({file,utf8_bom:raw.startsWith('\uFEFF'),id:c.id,prompt_count:checks.length,prompts:checks,both_variants:both});
 }
}
fs.writeFileSync(path.join(root,'text-checks.json'),JSON.stringify({scope:'Literal and normalized text checks; semantic judgments separate.',results},null,2)+'\n');
console.log(JSON.stringify({responses:responseFiles.length,cases:results.length,prompts:results.reduce((n,r)=>n+r.prompt_count,0),generation_prompts:results.flatMap(r=>r.prompts).filter(p=>p.category==='initial_generation').length,correction_prompts:results.flatMap(r=>r.prompts).filter(p=>p.category==='correction').length,unresolved:results.flatMap(r=>r.prompts).filter(p=>p.unresolved_markers?.length).length}));
