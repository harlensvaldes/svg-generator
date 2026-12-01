"""Preserve completed agents' packets/results and verify frozen input integrity."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import html
import json
import shutil
import sys

OUT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    frozen=json.loads((OUT/'frozen.json').read_text(encoding='utf-8'))
    receipts_path=OUT/'result-receipts.json'
    receipts=json.loads(receipts_path.read_text(encoding='utf-8')) if receipts_path.exists() else {}
    for group in sys.argv[1:]:
        assert group in frozen['groups'] and group not in receipts
        packet=Path(frozen['groups'][group]['packet'])
        assert (packet/'results/result.md').is_file() and (packet/'results/result.json').is_file()
        manifest=json.loads((packet/'input-manifest.json').read_text(encoding='utf-8'))
        changed=[p for p,h in manifest.items() if not (packet/p).is_file() or sha(packet/p)!=h]
        assert not changed, changed
        assert sha(packet/'input-manifest.json')==frozen['groups'][group]['input_manifest_sha256']
        dest=OUT/'runs'/group
        assert not dest.exists()
        shutil.copytree(packet,dest)
        hashes={p.relative_to(dest).as_posix():sha(p) for p in sorted(dest.rglob('*')) if p.is_file()}
        receipts[group]={'collected_utc':datetime.now(timezone.utc).isoformat(),'input_unchanged':True,
                         'files':hashes,'result_json_sha256':sha(dest/'results/result.json'),
                         'result_md_sha256':sha(dest/'results/result.md')}
    receipts_path.write_text(json.dumps(receipts,indent=2),encoding='utf-8')
    sections=[]
    for group in sorted(receipts):
        dest=OUT/'runs'/group
        images=sorted((dest/'results').rglob('*.png'))
        figures=[]
        for path in images:
            rel=path.relative_to(OUT).as_posix()
            figures.append(f'<figure><a href="{html.escape(rel)}"><img loading="lazy" src="{html.escape(rel)}"></a><figcaption>{html.escape(path.name)}</figcaption></figure>')
        sections.append(f'<section><h2>{group}</h2><p><a href="runs/{group}/results/result.md">Informe original</a> · <a href="runs/{group}/results/result.json">JSON original</a> · <a href="execution-traces/{group}.json">Traza observable</a></p><div class="grid">'+''.join(figures)+'</div></section>')
    page='''<!doctype html><html lang="es"><meta charset="utf-8"><title>Inspecciones · VALIDACION-BOCETO-TEST-001</title><style>body{font:16px system-ui;margin:2rem;color:#222}a{color:#284b9c}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1rem}figure{margin:0;border:1px solid #ddd;padding:.7rem}img{width:100%;height:280px;object-fit:contain}figcaption{overflow-wrap:anywhere}section{margin:2rem 0}</style><h1>Evidencias de inspección</h1><p>Vistas y recortes deterministas conservados sin editar. Su existencia no prueba inspección visual: las aperturas realizadas se acreditan separadamente en las trazas. Los informes individuales no son una aprobación del Owner.</p>'''+''.join(sections)+'</html>'
    (OUT/'gallery.html').write_text(page,encoding='utf-8')
    print(json.dumps({'collected_groups':sorted(receipts),'result_files':sum(len(v['files']) for v in receipts.values())}))


if __name__=='__main__':
    main()
