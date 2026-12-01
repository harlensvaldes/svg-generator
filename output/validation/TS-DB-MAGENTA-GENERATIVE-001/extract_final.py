"""Experiment-only observer reusing baseline observation functions and production engine."""
from pathlib import Path
import json, hashlib, sys, traceback
R=Path.cwd(); O=Path(__file__).resolve().parent
B=R/'output/validation/TS-DB-EXTRACTION-001'
source=B/'evaluate_extraction.py'
ns={'__file__':str(source)}
exec(compile(source.read_text(encoding='utf-8').split('\nall_results = []')[0],str(source),'exec'),ns)
config=json.loads((B/'configuration.json').read_text())
hashes={p:hashlib.sha256((R/p).read_bytes()).hexdigest() for p in config['pipeline_sources']}
assert hashes==config['pipeline_sources'], 'Pipeline drift from baseline'
(O/'technical-configuration.json').write_text(json.dumps({'options':config['options'],'pipeline_sources':hashes,'observer_source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'reuse':'baseline rgb_distribution + process unchanged; one extraction per final'},indent=2))
entries=json.loads((O/'final-inputs.json').read_text())
results=[]
for e in entries:
 f=O/'technical'/e['id']/e['variant']; f.mkdir(parents=True,exist_ok=True)
 if (f/'results.json').exists():
  results.append(json.loads((f/'results.json').read_text())); continue
 raw=Path(e['path']).read_bytes()
 try:
  rgb=ns['rgb_distribution'](raw,f)
  m,report=ns['process'](raw,f/'run-1')
  row={**e,'input_sha256':hashlib.sha256(raw).hexdigest(),'original':rgb,'metrics':m}
 except Exception as ex:
  row={**e,'error':str(ex),'traceback':traceback.format_exc()}
 (f/'results.json').write_text(json.dumps(row,indent=2))
 results.append(row)
 print(e['id'],e['variant'],row.get('metrics',{}).get('svg_paths'),flush=True)
(O/'technical-results.json').write_text(json.dumps(results,indent=2))
