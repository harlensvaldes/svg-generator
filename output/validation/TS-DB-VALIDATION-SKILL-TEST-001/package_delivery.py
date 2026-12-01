"""Package the immutable test evidence, with non-circular manifest and receipts."""
from pathlib import Path
import hashlib
import json
import re
import zipfile

OUT=Path(__file__).resolve().parent
ARCHIVE=OUT/'VALIDACION-BOCETO-TEST-001.zip'
CHECKSUM=OUT/'VALIDACION-BOCETO-TEST-001.zip.sha256'
RECEIPT=OUT/'archive-verification.json'
MANIFEST=OUT/'delivery-manifest.sha256'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    verified=json.loads((OUT/'verification.json').read_text(encoding='utf-8'))
    assert verified['integrity_result']=='PASS'
    assert len(verified['groups'])==8
    images=sum(g['image_views'] for g in verified['groups'].values())
    pngs=sum(g['generated_png_files'] for g in verified['groups'].values())
    assert images==165 and pngs==132, (images,pngs)
    files=sorted(p for p in OUT.rglob('*') if p.is_file() and p not in [ARCHIVE,CHECKSUM,RECEIPT,MANIFEST])
    hashes={p.relative_to(OUT).as_posix():sha(p) for p in files}
    MANIFEST.write_text(''.join(f'{h}  {name}\n' for name,h in hashes.items()),encoding='utf-8')
    report=OUT/'VALIDACION-BOCETO-TEST-001.md'
    links=re.findall(r'\]\(([^)]+)\)',report.read_text(encoding='utf-8'))
    broken=[link for link in links if not (report.parent/link).resolve().exists()]
    assert not broken, broken
    with zipfile.ZipFile(ARCHIVE,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(files+[MANIFEST]):
            z.write(path,path.relative_to(OUT).as_posix())
    with zipfile.ZipFile(ARCHIVE) as z:
        assert z.testzip() is None
        assert set(z.namelist())==set(hashes)|{MANIFEST.name}
        assert all(hashlib.sha256(z.read(name)).hexdigest()==h for name,h in hashes.items())
        assert z.read(MANIFEST.name)==MANIFEST.read_bytes()
        members=len(z.namelist())
    archive_hash=sha(ARCHIVE)
    CHECKSUM.write_text(archive_hash+'  '+ARCHIVE.name+'\n',encoding='utf-8')
    receipt={'archive':ARCHIVE.name,'sha256':archive_hash,'bytes':ARCHIVE.stat().st_size,
             'members':members,'crc':'PASS','all_manifest_members_sha256':'PASS',
             'report_links_checked':len(links),'broken_links':broken,
             'manifest_exclusions':[MANIFEST.name,ARCHIVE.name,CHECKSUM.name,RECEIPT.name],
             'image_view_events':images,'diagnostic_png_files':pngs,
             'functional_owner_acceptance':'NOT DECLARED'}
    RECEIPT.write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print(json.dumps(receipt))


if __name__=='__main__':
    main()
