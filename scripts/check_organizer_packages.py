"""Independently check CRC, payload manifests, sums and exact skill reuse."""
import argparse,hashlib,json,re,tomllib,zipfile
from pathlib import Path

def digest(data):return hashlib.sha256(data).hexdigest()
def inspect(package):
    with zipfile.ZipFile(package) as z:
        assert z.testzip() is None
        assert len(z.namelist())==len(set(z.namelist()))
        files={name:z.read(name) for name in z.namelist() if not name.endswith('/')}
    if len({p.split('/')[0] for p in files})==1:
        prefix=next(iter(files)).split('/')[0]+'/'
        files={p[len(prefix):]:d for p,d in files.items()}
    for name in files:
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
    manifest=json.loads(files['MANIFEST.json']);checksums=0
    for entry in manifest['files']:
        data=files[entry['path']];assert len(data)==entry['bytes'] and digest(data)==entry['sha256'];checksums+=1
    sums=files['SHA256SUMS.txt'].decode('utf8').splitlines()
    seen=set()
    for line in sums:
        sha,name=line.split('  ',1);assert digest(files[name])==sha;seen.add(name)
    assert seen==set(files)-{'SHA256SUMS.txt'}
    assert {e['path'] for e in manifest['files']}==set(files)-{'SHA256SUMS.txt','MANIFEST.json'}
    inventory={}
    for line in files['INVENTORY.txt'].decode('utf8').splitlines():
        size,name=line.strip().split('  ',1);assert len(files[name])==int(size);inventory[name]=int(size)
    assert set(inventory)==set(files)-{'SHA256SUMS.txt','MANIFEST.json','INVENTORY.txt'}
    return files,{'name':manifest['name'],'version':manifest['version'],'crc':'PASS','files':len(files),'manifestEntries':checksums,'shaEntries':len(sums),'inventoryEntries':len(inventory)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--generated',type=Path,required=True);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    reports=[];payloads={}
    for item in json.loads((args.generated/'packages.json').read_text(encoding='utf8')):
        path=Path(item['path']);assert digest(path.read_bytes())==item['sha256']
        external=path.with_suffix(path.suffix+'.sha256').read_text(encoding='utf8').split()[0];assert external==item['sha256']
        files,report=inspect(path);payloads[report['name']]=files;reports.append(dict(report,archiveSha256=item['sha256']))
        # Reject accidental machine paths in portable textual payloads.
        for name,data in files.items():
            if name.endswith(('.md','.json','.toml','.py','.yaml','.txt')):
                assert not re.search(rb'[A-Za-z]:[\\/](?:Users|0\.-REPOSITORIOS)',data),(path,name)
    complete=payloads['organizador-trazos']
    for name,files in payloads.items():
        if name=='organizador-trazos':continue
        extracted={p[len('.agents/skills/'+name+'/'):]:d for p,d in complete.items() if p.startswith('.agents/skills/'+name+'/')}
        assert extracted==files,name
    dependencies=json.loads(complete['dependencies.json'])
    for entry in dependencies['skills']:
        own=next(r for r in reports if r['name']==entry['name'])
        assert entry['individualArchiveSha256']==own['archiveSha256'] and entry['payloadFiles']==own['files']
    profile=tomllib.loads(complete['.codex/agents/organizador-trazos.toml'].decode('utf8'))
    assert complete['agents/organizador-trazos/CORE.md'].decode('utf8') in profile['developer_instructions']
    installed=json.loads(complete['installed-payload.json'])
    for entry in installed['files']:assert digest(complete[entry['path']])==entry['sha256']
    report={'status':'PASS','packages':reports,'exactSkillReuse':'PASS; three full independent payloads reused byte-for-byte','installedPayloadEntries':len(installed['files']),'privateMachinePaths':'none matched in portable textual payloads; local evidence reviewed separately','nativeRecognition':'separate proof required'}
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'status':'PASS','archives':len(reports),'manifestEntries':sum(r['manifestEntries'] for r in reports),'shaEntries':sum(r['shaEntries'] for r in reports),'installedFiles':len(installed['files'])}))

if __name__=='__main__':main()
