"""Verify the standalone ZIP in a temporary extraction, without image generation."""
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile,zipfile
ROOT=Path(__file__).resolve().parent
archive=ROOT/'MAGENTA-REFERENCES-IMPLEMENTATION-001.zip'
logs=[]
with tempfile.TemporaryDirectory(prefix='.portable-smoke-',dir=ROOT) as folder:
    target=Path(folder).resolve()
    assert target.is_relative_to(ROOT) and target!=ROOT
    with zipfile.ZipFile(archive) as z:
        for item in z.infolist():
            assert (target/item.filename).resolve().is_relative_to(target)
        z.extractall(target)
    package=target/ROOT.name
    for cmd in [['build.py'],['verify.py'],['release.py']]:
        run=subprocess.run([sys.executable,str(package/cmd[0]),*cmd[1:]],cwd=package,capture_output=True,text=True,timeout=50)
        logs.append(dict(command=['python',*cmd],returncode=run.returncode,stdout=run.stdout))
        assert run.returncode==0,(cmd,run.stdout,run.stderr)
    relative=list((ROOT/'positive').glob('*.svg'))+list((ROOT/'positive').glob('*.png'))+list((ROOT/'diagnostic').glob('*'))
    equality={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()==hashlib.sha256((package/p.relative_to(ROOT)).read_bytes()).hexdigest() for p in relative}
    assert len(equality)==9 and all(equality.values())
(ROOT/'evidence/portable-smoke.json').write_text(json.dumps(dict(scope='temporary ZIP extraction; build without repository, full artifact verification, standalone repackage; PNG re-export not repeated in this smoke',steps=logs,asset_hashes_equal=equality,temporary_tree_removed=True),indent=2)+'\n')
print('Standalone ZIP: SVG rebuild, artifact verification, standalone repackage and 9 asset hashes verified.')
