"""Rebuild the six SVG and three PNG twice-identically in this renderer environment."""
from pathlib import Path
import hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parent
def hashes():
    return {p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
            for folder in ['positive','diagnostic'] for p in sorted((ROOT/folder).iterdir()) if p.suffix in ['.svg','.png']}
before=hashes()
subprocess.run([sys.executable,str(ROOT/'build.py'),'--export',*sys.argv[1:]],check=True)
after=hashes()
assert before==after, 'Asset bytes differ; see hashes before/after'
(ROOT/'evidence/reproducibility.json').write_text(json.dumps({'scope':'one rebuild in the same recorded browser environment; not cross-platform PNG identity','before':before,'after':after,'all_nine_asset_hashes_equal':before==after},indent=2)+'\n')
print('9/9 SVG and PNG assets byte-identical after rebuild.')
