import json,hashlib,zipfile
from pathlib import Path
R=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def included(p):
    parents=p.relative_to(R).parts[:-1]
    return not any('profile' in v.lower() or v=='__pycache__' for v in parents)
manifest={'scope':'Campaign evidence; browser runtime profile/cache directories excluded from ZIP, retained on disk. All originals/candidates included. No private reasoning exported.','files':[]}
files=sorted(p for p in R.rglob('*') if p.is_file() and included(p) and p.name!='artifact-manifest.json')
for p in files:manifest['files'].append({'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)})
(R/'artifact-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
files.append(R/'artifact-manifest.json')
archive=R.parent/'INTEGRATED-PRODUCTION-TEST-001.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,p.relative_to(R).as_posix())
with zipfile.ZipFile(archive) as z:
    bad=z.testzip()
    mismatches=[p.relative_to(R).as_posix() for p in files if hashlib.sha256(z.read(p.relative_to(R).as_posix())).hexdigest()!=digest(p)]
check={'archive':archive.name,'sha256':digest(archive),'bytes':archive.stat().st_size,'entries':len(files),'crc_bad_entry':bad,'source_byte_mismatches':mismatches,'result':'PASS' if not bad and not mismatches else 'FAIL','scope':'Archive byte/CRC integrity only; not graphic/functional approval'}
(R.parent/'INTEGRATED-PRODUCTION-TEST-001.archive-verification.json').write_text(json.dumps(check,indent=2),encoding='utf-8')
(R.parent/'INTEGRATED-PRODUCTION-TEST-001.zip.sha256').write_text(check['sha256']+'  '+archive.name+'\n',encoding='utf-8')
print(json.dumps(check))
assert check['result']=='PASS'
