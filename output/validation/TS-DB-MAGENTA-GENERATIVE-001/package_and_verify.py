from pathlib import Path
import json,hashlib,zipfile,re
O=Path(__file__).parent.resolve();R=Path.cwd()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
before=json.loads((O/'protected-before.json').read_text())
assert all((R/p).is_file() and sha(R/p)==h for p,h in before.items())
assert (O/'git-before.txt').read_text()==(O/'git-after.txt').read_text(), 'Git status changed; review'
inputs=json.loads((O/'final-inputs.json').read_text())
assert len(inputs)==11 and len({(e['id'],e['variant']) for e in inputs})==11
for e in inputs:
 f=O/'technical'/e['id']/e['variant']
 assert all((f/p).exists() for p in ['run-1/ink-mask.png','run-1/ink-mask.npy','run-1/strokes.svg','svg-preview.png','rgb-distribution.csv','results.json'])
metrics=json.loads((O/'technical-results.json').read_text())
assert all(x['metrics']['mask_pixels']>0 and x['metrics']['svg_paths']>0 for x in metrics)
ann=(O/'EVALUACION-CANDIDATOS.md').read_text(encoding='utf-8')
assert ann.count('\n## ')==29
assert ann.count('| Criterio |')==29
broken=[]
for p in [O/'MAGENTA-GENERATIVE-TEST-001.md',O/'EVALUACION-CANDIDATOS.md']:
 for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
  if not (p.parent/target).exists():broken.append((p.name,target))
assert not broken,broken
files=sorted(p for p in O.rglob('*') if p.is_file() and 'renderer-profiles' not in p.relative_to(O).parts and p.name!='manifest.sha256')
manifest=O/'manifest.sha256'
manifest.write_text(''.join(f'{sha(p)}  {p.relative_to(O).as_posix()}\n' for p in files),encoding='utf-8')
for line in manifest.read_text().splitlines():
 h,name=line.split('  ',1);assert sha(O/name)==h
archive=O.with_suffix('.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in files+[manifest]:z.write(p,arcname=O.name+'/'+p.relative_to(O).as_posix())
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for p in files+[manifest]:assert hashlib.sha256(z.read(O.name+'/'+p.relative_to(O).as_posix())).hexdigest()==sha(p)
archive.with_suffix('.zip.sha256').write_text(sha(archive)+'  '+archive.name+'\n',encoding='utf-8')
print(json.dumps({'files_manifest':len(files),'protected_files_unchanged':len(before),'candidate_rubrics':29,'finals_with_complete_extraction':11,'broken_report_links':0,'zip_bytes':archive.stat().st_size,'zip_sha256':sha(archive),'git_status_unchanged':True},indent=2))
