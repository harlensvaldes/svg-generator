"""Descriptive factorial contrasts; preserve independent reviews and adjudication."""
from prepare import *
import copy,collections,html
matrix=json.loads((O/'frozen/matrix.json').read_text(encoding='utf-8'));keys=json.loads((O/'blinding-key-private.json').read_text())
private={x['blind_id']:x for x in keys};blind_by_request={x['request_id']:x['blind_id'] for x in keys}
def load_review(name):return {x['id']:x for x in json.loads((O/'reviews'/name).read_text(encoding='utf-8'))['images']}
A=load_review('reviewer-a.json');B=load_review('reviewer-b.json');C={x['id']:x for x in json.loads((O/'reviews/adjudication.json').read_text(encoding='utf-8'))['entries']}
assert len(A)==len(B)==22 and set(A)==set(B)==set(private)
fields=['c0_graphic','c1_graphic','functional_graphic','marks_admissible','marks_inadmissible','marks_indeterminate']
final={};agreement={}
for id in A:
 agreement[id]={f:A[id].get(f)==B[id].get(f) for f in fields}
 d={f:A[id].get(f) for f in fields};d.update(id=id,request_id=private[id]['request_id'])
 if id in C:
  d.update({f:C[id][f] for f in fields});d['resolution']='blind adjudication C';d['reason']=C[id]['reason']
 else:
  assert all(agreement[id].values()),id
  d['resolution']='A/B agreement on aggregate fields; detailed reviews preserved'
 final[id]=d
dump(O/'reviews/adjudicated-results.json',{'images':list(final.values()),'aggregate_agreement_before_adjudication':{f:sum(v[f] for v in agreement.values()) for f in fields},'adjudicated_cases':list(C),'scope':'Visual graphic and original functional results; technical reconstruction assessed separately. No historical review overwritten.'})
technical={x['id']:x for x in json.loads((O/'technical-summary.json').read_text())}
techblind={x['id']:x for x in json.loads((O/'reviews/technical-review.json').read_text(encoding='utf-8'))['entries']}
rows=[]
for r in matrix:
 d=copy.deepcopy(r);id=r['id'];bid=blind_by_request.get(id)
 receipt=json.loads((O/'calls'/id/'receipt.json').read_text(encoding='utf-8-sig'));d['call_count']=receipt.get('call_count',receipt.get('count'));d['errors']=receipt.get('errors',[])
 if bid:d.update(blind_id=bid,evaluation=final[bid],technical=technical[id],technical_visual=techblind[bid]['status'])
 else:d.update(blind_id=None,evaluation=None,technical=None,technical_visual='NO IMAGE',availability='BLOCKED')
 rows.append(d)
dump(O/'results-by-request.json',rows)
conditions=['C0-R0','C0-R1','C1-R0','C1-R1']
sets={'A':A,'B':B,'adjudicated':final};comparisons={}
for label,ratings in sets.items():
 cells={}
 for condition in conditions:
  subset=[x for x in rows if x['condition']==condition];available=[ratings[x['blind_id']] for x in subset if x['blind_id']]
  cells[condition]={'planned':6,'submitted':len(subset),'available':len(available),'blocked':6-len(available),'c0_pass':sum(x['c0_graphic']=='PASS' for x in available),'c1_pass':sum(x['c1_graphic']=='PASS' for x in available),'functional_pass':sum(x['functional_graphic']=='PASS' for x in available),'marks_admissible':sum(x['marks_admissible'] or 0 for x in available),'marks_inadmissible':sum(x['marks_inadmissible'] or 0 for x in available),'marks_indeterminate':sum(x['marks_indeterminate'] or 0 for x in available),'images_with_admissible_mark':sum((x['marks_admissible'] or 0)>0 for x in available)}
 lookup={(r['subject'],r['variant'],r['condition']):ratings[r['blind_id']] for r in rows if r['blind_id']}
 strata=list(dict.fromkeys((r['subject'],r['variant']) for r in rows));contrasts={}
 def score(s,c):
  d=lookup.get((*s,c));return None if d is None or d['c1_graphic'] not in ['PASS','FAIL'] else int(d['c1_graphic']=='PASS')
 for name,left,right in [('contract_R0','C1-R0','C0-R0'),('contract_R1','C1-R1','C0-R1'),('reference_C0','C0-R1','C0-R0'),('reference_C1','C1-R1','C1-R0')]:
  pairs=[(s,score(s,left),score(s,right)) for s in strata if score(s,left) is not None and score(s,right) is not None]
  contrasts[name]={'paired_strata':len(pairs),'mean_difference_percentage_points':100*sum(a-b for _,a,b in pairs)/len(pairs) if pairs else None,'paired_results':[{'subject':s[0],'variant':s[1],'left':a,'right':b} for s,a,b in pairs]}
 complete=[s for s in strata if all(score(s,c) is not None for c in conditions)]
 contrasts['interaction']={'complete_strata':len(complete),'difference_of_differences_percentage_points':100*sum((score(s,'C1-R1')-score(s,'C1-R0'))-(score(s,'C0-R1')-score(s,'C0-R0')) for s in complete)/len(complete) if complete else None}
 comparisons[label]={'cells':cells,'contrasts_on_fixed_C1_graphic_rubric':contrasts}
dump(O/'factorial-comparisons.json',comparisons)
markfreq={label:{v:{f:sum((ratings[r['blind_id']].get(f) or 0) for r in rows if r['blind_id'] and r['variant']==v) for f in ['marks_admissible','marks_inadmissible','marks_indeterminate']} for v in ['basic','advanced']} for label,ratings in sets.items()}
dump(O/'mark-frequencies.json',{'by_reviewer_and_variant':markfreq,'by_condition_adjudicated':{c:{k:v for k,v in comparisons['adjudicated']['cells'][c].items() if k.startswith('marks_') or k=='images_with_admissible_mark'} for c in conditions},'count_scope':'Semantic pupil/nostril/point accents; filled REGION recorded separately in original reviews. Images/calls, not individual marks, are inferential units.'})
with (O/'results.csv').open('w',encoding='utf-8',newline='') as stream:
 names=['id','subject','variant','condition','available','c0_graphic','c1_graphic','functional_graphic','marks_admissible','marks_inadmissible','marks_indeterminate','technical_visual']
 w=csv.DictWriter(stream,names);w.writeheader()
 for r in rows:w.writerow({**{k:r[k] for k in ['id','subject','variant','condition','technical_visual']},'available':bool(r['blind_id']),**{f:r['evaluation'].get(f) if r['evaluation'] else 'NO IMAGE' for f in fields}})
viability={'verdict':'INCONCLUSO','frozen_rule':'24 evaluable first images required for VIABLE; NO VIABLE requires demonstrated incompatibility or grave effect preventing continuation.','submitted_calls':24,'images':22,'blocked':['FP-17','FP-19'],'reason':'Two planned C0 advanced-Dalmatian positions have no image after output moderation; complete six-stratum factorial unavailable. MARK classification and local reconstruction also carry uncertainty.','execution_compatibility':'Reference conditioning produced requested characters in observed outputs; no dominant reference sheet replacement confirmed. This is not a permanent guarantee or efficacy proof.','MARK_findings':'Admissible and indeterminate compact accents observed in basic figures; some survive, some become hooks/fuse or lose white detail. Synthetic success does not certify complete characters.','recommendation':'Keep pilot closed. Do not launch the72 additional calls, new-reference comparison or skill adoption. Architect/Owner should assess losses, semantic disagreements and technical limits before any separately authorized continuation.'}
dump(O/'viability.json',viability)
page=['<!doctype html><meta charset="utf-8"><title>MAGENTA FACTORIAL PILOT 001</title><style>body{font:16px system-ui;margin:32px;background:#fafafa;color:#222}a{color:#743277}img{max-width:100%;height:auto}section{background:white;border:1px solid #ddd;padding:16px;margin:20px 0}select{font:inherit}</style><h1>MAGENTA FACTORIAL PILOT 001</h1><p>INCONCLUSO ·24 calls ·22 images ·2 output blocks. No replacement. Experimental skill not approved.</p><p><a href="MAGENTA-FACTORIAL-PILOT-001.md">Report</a> · <a href="frozen/protocol.md">Frozen protocol</a> · <a href="factorial-comparisons.json">Comparisons</a> · <a href="results.csv">Results CSV</a></p><label>Subject <select onchange="document.querySelectorAll(\'section\').forEach(e=>e.hidden=this.value && e.dataset.s!==this.value)"><option value="">All</option><option>DRUID</option><option>DALMATIAN</option><option>LION</option></select></label>']
for subject in ['DRUID','DALMATIAN','LION']:
 for variant in ['basic','advanced']:page.append(f'<section data-s="{subject}"><h2>{subject} / {variant}</h2><img loading="lazy" src="comparison-{subject}-{variant}.png"></section>')
for r in rows:
 page.append(f'<section data-s="{r["subject"]}"><h2>{r["id"]} · {r["subject"]} / {r["variant"]} · {r["condition"]}</h2><p><a href="{r["prompt"]}">Frozen exact prompt</a> · <a href="calls/{r["id"]}/receipt.json">Receipt</a></p>')
 if r['blind_id']:
  original=json.loads((O/'calls'/r['id']/'preservation.json').read_text())['original'];ev=r['evaluation']
  page.append(f'<p>C0 {ev["c0_graphic"]} · C1 {ev["c1_graphic"]} · original functional {ev["functional_graphic"]} · reconstruction {r["technical_visual"]}</p><p><a href="calls/{r["id"]}/{original}">Original untouched</a> · <a href="processing/{r["id"]}/strokes.svg">Extracted SVG</a> · <a href="processing/{r["id"]}/metrics.json">Technical metrics</a></p><img loading="lazy" src="processing/{r["id"]}/comparison.png">')
 else:page.append('<p>Provider output moderation block. No image; one call consumed; no replacement.</p>')
 page.append('</section>')
(O/'index.html').write_text('\n'.join(page),encoding='utf-8')
print(json.dumps({'cells':comparisons['adjudicated']['cells'],'contrasts':{k:{kk:vv for kk,vv in v.items() if kk!='paired_results'} for k,v in comparisons['adjudicated']['contrasts_on_fixed_C1_graphic_rubric'].items()},'mark_frequencies':markfreq,'verdict':viability['verdict']}))
