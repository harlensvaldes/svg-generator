from pathlib import Path
import json, statistics
OUT=Path(__file__).resolve().parent
features=json.loads((OUT/'primitive-measurements.json').read_text())
cases=[]; marks=[]
for i in range(1,7):
 cid=f'V21-{i:02}'; data=json.loads((OUT/cid/'animation-natural.json').read_text(encoding='utf-8'))
 inv=data['meta']['inventory'];logs=data['logs']
 gaps=[b['elapsed']-a['elapsed'] for a,b in zip(logs,logs[1:]) if b['elapsed']>a['elapsed']]
 case={'case':cid,'complete':data['naturalDone'],'mapping_verified':data['meta']['mappingVerified'],'path_count':len(inv),'recorded_updates':len(logs),'elapsed_final':logs[-1]['elapsed'],'median_frame_gap_ms':statistics.median(gaps),'max_frame_gap_ms':max(gaps),'zero_or_tiny_paths':sum(p['length']<.01 for p in inv),'final_visible_count':len(logs[-1]['visible'])}
 cases.append(case)
 for f in [f for f in features if f['case']==cid]:
  x0,y0,x1,y1=f['mask']['bbox']
  paths=[p for p in inv if p['bounds'][0]>=x0-1 and p['bounds'][1]>=y0-1 and p['bounds'][2]<=x1+1 and p['bounds'][3]<=y1+1]
  rec={'case':cid,'feature':f['feature'],'contact':f['original_contact'],'association':'centerline bounds confined to mask component bbox; contact components include outer contour','paths':[]}
  for p in paths:
   active=[r for r in logs if r['active']==p['index']]
   first=next((r for r in logs if p['index'] in r['visible']),None)
   rec['paths'].append({**p,'natural_active_updates':len(active),'natural_hand_visible_updates':sum(not r['hand']['hidden'] for r in active),'first_visible_elapsed':first['elapsed'] if first else None})
  marks.append(rec)
(OUT/'animation-analysis.json').write_text(json.dumps({'method':'Existing renderer/timeline, natural requestAnimationFrame at 20s, rate1, hand enabled size100. Source SVG unchanged. Exact seek probes separate.','cases':cases,'features':marks},indent=2),encoding='utf-8')
print(json.dumps(cases,indent=2))
for m in marks:print(m['case'],m['feature'],[(p['index'],p['id'],round(p['length'],3),round(p['durationMs'],5),p['natural_active_updates']) for p in m['paths']])
