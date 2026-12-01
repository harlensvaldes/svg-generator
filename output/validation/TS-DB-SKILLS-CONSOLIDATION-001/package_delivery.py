"""Package documentation and proposals, not a skill installer."""
from pathlib import Path
import hashlib
import json
import re
import zipfile

OUT=Path(__file__).resolve().parent
ARCHIVE=OUT/'SKILLS-CONSOLIDATION-001.zip'
CHECKSUM=OUT/'SKILLS-CONSOLIDATION-001.zip.sha256'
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
    broken=[]
    links=0
    for doc in [OUT/'SKILLS-CONSOLIDATION-001.md',OUT/'evidence-map.md']:
        for link in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf-8')):
            links+=1
            if not (doc.parent/link).resolve().exists():broken.append([doc.name,link])
    assert not broken, broken
    with zipfile.ZipFile(ARCHIVE,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(files+[MANIFEST]):z.write(path,path.relative_to(OUT).as_posix())
    with zipfile.ZipFile(ARCHIVE) as z:
        assert z.testzip() is None
        assert set(z.namelist())==set(hashes)|{MANIFEST.name}
        assert all(hashlib.sha256(z.read(name)).hexdigest()==h for name,h in hashes.items())
        assert z.read(MANIFEST.name)==MANIFEST.read_bytes()
        members=len(z.namelist())
    digest=sha(ARCHIVE)
    CHECKSUM.write_text(digest+'  '+ARCHIVE.name+'\n',encoding='utf-8')
    receipt={'archive':ARCHIVE.name,'sha256':digest,'bytes':ARCHIVE.stat().st_size,
             'members':members,'crc':'PASS','member_hashes':'PASS',
             'report_source_links_checked_in_checkout':links,'broken_links':broken,
             'external_source_documents':'referenced, not duplicated in archive',
             'manifest_exclusions':[MANIFEST.name,ARCHIVE.name,CHECKSUM.name,RECEIPT.name],
             'material_changes_installed':False,'agent_integration':'NOT PERFORMED',
             'functional_acceptance':'NOT DECLARED'}
    RECEIPT.write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print(json.dumps(receipt))


if __name__=='__main__':
    main()
