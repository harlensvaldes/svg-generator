import json,hashlib
from pathlib import Path
root=Path.cwd(); out=root/'results'; manifest=json.loads((root/'input-manifest.json').read_text('utf-8')); r=json.loads((out/'result.json').read_text('utf-8')); log=json.loads((out/'tool-inspection-log.json').read_text('utf-8'))
checks={p:hashlib.sha256((root/p).read_bytes()).hexdigest()==h for p,h in manifest.items()}
assert len(checks)==18 and all(checks.values())
assert [s['decision'] for s in r['cases'][0]['recommendations']]==['CORREGIR','SOLICITAR DECISIÓN HUMANA','SOLICITAR DECISIÓN HUMANA']
assert log['viewed_image_count']==12
assert len(r['images_actually_viewed'])==12
assert 'all_18_manifest_hashes_match' in r['sources']
assert (out/'result.md').exists()
assert all((root/v['file']).exists() for v in r['images_actually_viewed'])
output_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir()) if p.is_file() and p.name not in ['verification.json']}
verification={'all_18_inputs_unchanged':all(checks.values()),'json_parse_and_decisions':'PASS','all_12_viewed_artifacts_present':True,'output_sha256':output_hashes,'notes':'Solo se comprobó estructura/evidencia de este informe. No certifica motor ni calidad del skill. Este archivo se escribió al terminar, sin reabrir ni modificar dictámenes posteriormente.'}
(out/'verification.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2),'utf-8')
print(json.dumps({'inputs_unchanged':all(checks.values()),'input_count':len(checks),'result_md_bytes':(out/'result.md').stat().st_size,'result_json_bytes':(out/'result.json').stat().st_size,'viewed_image_files':12,'diagnostic_contact_sheets':len(list(out.glob('crop-*.png'))),'decisions':[s['decision'] for s in r['cases'][0]['recommendations']]},ensure_ascii=False))
