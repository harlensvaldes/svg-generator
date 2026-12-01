"""Package the portable experiment and verify SHA-256, CRC and local preservation.
Standard library only. Does not rebuild assets or invoke any generator.
"""
from pathlib import Path
import csv,hashlib,json,re,subprocess,zipfile
ROOT=Path(__file__).resolve().parent
ARCHIVE=ROOT/'MAGENTA-REFERENCES-IMPLEMENTATION-001.zip'
CHECKSUM=ROOT/'MAGENTA-REFERENCES-IMPLEMENTATION-001.zip.sha256'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,v):(ROOT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
repo=ROOT.parents[2] if len(ROOT.parents)>2 else ROOT.parent
protected=json.loads((ROOT/'evidence/protected-before.json').read_text())
if (repo/'.git').exists() and all((repo/p).is_file() for p in protected):
    changed=[p for p,h in protected.items() if sha(repo/p)!=h]
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True)
    assert not changed and head==(ROOT/'evidence/head-before.txt').read_text()
    status=subprocess.check_output(['git','status','--porcelain=v1'],cwd=repo,text=True)
    assert status==(ROOT/'evidence/git-before.txt').read_text(), 'Review changed Git status'
    write('evidence/integrity-final.json',dict(scope='original checkout; named protected files only',files_checked=len(protected),changed=changed,head_unchanged=True,git_status_unchanged=True))
else:
    print('Original checkout unavailable: preserving existing integrity evidence; standalone package verification continues.')
auto=json.loads((ROOT/'evidence/automatic-checks.json').read_text())
assert auto['status']=='PASS_WITH_RESERVATION'
for path,v in auto['automatic']['png'].items():assert sha(ROOT/path)==v['sha256']
repro=json.loads((ROOT/'evidence/reproducibility.json').read_text())
assert len(repro['after'])==9
for path,h in repro['after'].items():assert sha(ROOT/path)==h
def files():return sorted(p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p not in [ARCHIVE,CHECKSUM,ROOT/'manifest.sha256'])
broken=[]
for name in ['README.md','MAGENTA-REFERENCES-IMPLEMENTATION-001.md']:
    for target in re.findall(r'\]\(([^)]+)\)',(ROOT/name).read_text(encoding='utf-8')):
        if not (ROOT/target).exists():broken.append([name,target])
assert not broken,broken
# No absolute filesystem location embedded in deliverable text.
absolute=[]
for p in files():
    if p.suffix in ['.md','.py','.json','.html','.svg','.txt','.csv']:
        text=p.read_text(encoding='utf-8')
        if re.search(r'(?<![A-Za-z])[A-Za-z]:[\\/]',text):absolute.append(p.relative_to(ROOT).as_posix())
assert not absolute,absolute
write('evidence/release-verification.json',dict(assets_verified=9,broken_document_links=broken,absolute_filesystem_paths=absolute,ai_generation_calls=0,ab_experiment_executed=False,verification_status=auto['status'],manifest_exclusions=['manifest.sha256',ARCHIVE.name,CHECKSUM.name],zip_policy='CRC and SHA-256 of every member checked after writing'))
with (ROOT/'inventory.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['path','bytes'])
    for p in files():
        if p.name!='inventory.csv':w.writerow([p.relative_to(ROOT).as_posix(),p.stat().st_size])
    w.writerow(['inventory.csv','self; size in ZIP metadata'])
payload=files()
(ROOT/'manifest.sha256').write_text(''.join(f'{sha(p)}  {p.relative_to(ROOT).as_posix()}\n' for p in payload),encoding='utf-8')
for line in (ROOT/'manifest.sha256').read_text().splitlines():
    h,p=line.split('  ',1);assert sha(ROOT/p)==h
payload+=[ROOT/'manifest.sha256']
with zipfile.ZipFile(ARCHIVE,'w',zipfile.ZIP_DEFLATED) as z:
    for p in payload:z.write(p,ROOT.name+'/'+p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(ARCHIVE) as z:
    assert z.testzip() is None
    for p in payload:assert hashlib.sha256(z.read(ROOT.name+'/'+p.relative_to(ROOT).as_posix())).hexdigest()==sha(p)
CHECKSUM.write_text(sha(ARCHIVE)+'  '+ARCHIVE.name+'\n',encoding='ascii')
print(json.dumps(dict(files_in_zip=len(payload),assets=9,zip_bytes=ARCHIVE.stat().st_size,zip_sha256=sha(ARCHIVE),status='VERIFIED_WITH_DESIGN_RESERVATION'),indent=2))
