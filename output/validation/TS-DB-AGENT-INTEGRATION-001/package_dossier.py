"""Package the integration dossier; does not install or invoke an agent."""
from pathlib import Path
import hashlib
import json
import re
import zipfile

OUT=Path(__file__).resolve().parent
ARCHIVE=OUT/'AGENT-INTEGRATION-001.zip'
CHECKSUM=OUT/'AGENT-INTEGRATION-001.zip.sha256'
MANIFEST=OUT/'delivery-manifest.sha256'
RECEIPT=OUT/'archive-verification.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    verification=json.loads((OUT/'verification.json').read_text(encoding='utf-8'))
    assert verification['documentary_result']=='PASS'
    files=sorted(p for p in OUT.rglob('*') if p.is_file() and p not in [ARCHIVE,CHECKSUM,MANIFEST,RECEIPT])
    hashes={p.relative_to(OUT).as_posix():sha(p) for p in files}
    MANIFEST.write_text(''.join(f'{h}  {name}\n' for name,h in hashes.items()),encoding='utf-8')
    broken=[];links=0
    for doc in [OUT/'AGENT-INTEGRATION-001.md',OUT/'integrated-production-tests-proposal.md']:
        for link in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf-8')):
            links+=1
            if not (doc.parent/link).resolve().exists():broken.append([doc.name,link])
    assert not broken, broken
    with zipfile.ZipFile(ARCHIVE,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(files+[MANIFEST]):z.write(p,p.relative_to(OUT).as_posix())
    with zipfile.ZipFile(ARCHIVE) as z:
        assert z.testzip() is None
        assert set(z.namelist())==set(hashes)|{MANIFEST.name}
        assert all(hashlib.sha256(z.read(name)).hexdigest()==h for name,h in hashes.items())
        assert z.read(MANIFEST.name)==MANIFEST.read_bytes()
        members=len(z.namelist())
    digest=sha(ARCHIVE)
    CHECKSUM.write_text(digest+'  '+ARCHIVE.name+'\n',encoding='utf-8')
    receipt={'archive':ARCHIVE.name,'sha256':digest,'bytes':ARCHIVE.stat().st_size,
             'members':members,'crc':'PASS','all_manifest_member_hashes':'PASS',
             'report_links_checked':links,'broken_links':broken,
             'candidate_zip':'dibujante-bocetos-1.0.0-rc.1.zip',
             'candidate_zip_sha256':sha(OUT/'dibujante-bocetos-1.0.0-rc.1.zip'),
             'manifest_exclusions':[MANIFEST.name,ARCHIVE.name,CHECKSUM.name,RECEIPT.name],
             'native_invocation_or_integrated_production_tests':'NOT RUN',
             'functional_agent_approval':'NOT DECLARED'}
    RECEIPT.write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print(json.dumps(receipt))


if __name__=='__main__':
    main()
