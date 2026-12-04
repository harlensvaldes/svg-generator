"""Download pinned Windows development tools; do not redistribute these binaries."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import zipfile

if sys.platform != 'win32': raise SystemExit('Este instalador de desarrollo solo cubre Windows; configure TRAZO_FFMPEG y TRAZO_FFPROBE en otros sistemas.')
root=Path(__file__).resolve().parent.parent
downloads=root/'.work/ffmpeg-download';target=root/'.work/ffmpeg-local'
downloads.mkdir(parents=True,exist_ok=True);target.mkdir(parents=True,exist_ok=True)
subprocess.run([sys.executable,'-m','pip','download','--only-binary=:all:','--dest',str(downloads),'imageio-ffmpeg==0.6.0'],check=True)
subprocess.run(['npm.cmd','pack','@ffprobe-installer/win32-x64@4.0.0','--pack-destination',str(downloads)],check=True)
wheel=downloads/'imageio_ffmpeg-0.6.0-py3-none-win_amd64.whl';package=downloads/'ffprobe-installer-win32-x64-4.0.0.tgz'
for file,expected in [(wheel,'02fa47c83703c37df6bfe4896aab339013f62bf02c5ebf2dce6da56af04ffc0a'),(package,'d979c4fdfd5eb3a0295c37d55de12e88820602bf4d026a801c0e62997f8ce08a')]:
    actual=hashlib.sha256(file.read_bytes()).hexdigest()
    if actual!=expected: raise SystemExit(f'Hash incorrecto: {file.name}')
with zipfile.ZipFile(wheel) as archive:
    entries=[name for name in archive.namelist() if name.endswith('.exe')]
    if len(entries)!=1: raise SystemExit('Paquete FFmpeg inesperado')
    with archive.open(entries[0]) as source,(target/'ffmpeg.exe').open('wb') as dest: shutil.copyfileobj(source,dest)
with tarfile.open(package) as archive:
    source=archive.extractfile('package/ffprobe.exe')
    if source is None: raise SystemExit('Falta ffprobe.exe')
    with source,(target/'ffprobe.exe').open('wb') as dest: shutil.copyfileobj(source,dest)
for name,expected in [('ffmpeg.exe','2ce797a0f88d7f067180338fb227f7b1928ea727bd9a4d7a1d022f7c52af71a3'),('ffprobe.exe','4df54de600275ecc74e1b0905ed1e89462851ac201d3d02bed421a853a3eeadb')]:
    actual=hashlib.sha256((target/name).read_bytes()).hexdigest()
    if actual!=expected: raise SystemExit(f'Hash incorrecto del ejecutable {name}')
    print(name,actual)
