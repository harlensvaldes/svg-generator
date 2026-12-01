"""Build a local review gallery from the campaign's explicit results manifest."""
import html, json
from pathlib import Path
R=Path(__file__).resolve().parent
def e(x): return html.escape(str(x),quote=True)
def link(p,label): return f'<a href="{e(p)}">{e(label)}</a>' if p else 'No disponible'
def picture(p,label):
    return f'<figure><a href="{e(p)}"><img src="{e(p)}" alt="{e(label)}" loading="lazy"></a><figcaption>{e(label)}</figcaption></figure>' if p else f'<p>{e(label)}: NO DISPONIBLE</p>'
data=json.loads((R/'campaign-results.json').read_text(encoding='utf-8-sig'))
parts=['''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>INTEGRATED-PRODUCTION-TEST-001</title><style>
body{font:16px/1.5 system-ui,sans-serif;background:#f3f1ed;color:#24242b;margin:0}main{max-width:1400px;margin:auto;padding:28px}h1{font-size:30px}h2{font-size:24px}article{background:white;padding:24px;margin:26px 0;border-radius:12px}blockquote{border-left:4px solid #d400b5;margin:12px 0;padding:8px 18px}.images{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}figure{margin:0}img{width:100%;height:520px;object-fit:contain;background:white}figcaption{font-size:14px;color:#444}dl{display:grid;grid-template-columns:180px 1fr;gap:6px 16px}dt{font-weight:bold}dd{margin:0}details{margin-top:20px;border-top:1px solid #ddd;padding-top:12px}a{color:#70318b}.note{background:#fff1d1;padding:14px;border-radius:8px}.verdict{white-space:pre-line}@media(max-width:700px){main{padding:10px}article{padding:15px}.images{grid-template-columns:1fr}img{height:auto}dl{grid-template-columns:1fr;gap:2px}dd{margin-bottom:10px}}
</style><main><h1>Prueba integrada del dibujante · 1.0.0-rc.1</h1><p>INTEGRATED-PRODUCTION-TEST-001 · 1 de diciembre de 2026</p>''']
parts.append(f'<p class="note">{e(data["status"])}</p>')
parts.append('<p>'+e(data['time_scope'])+'</p>')
parts.append('<p>'+link('INTEGRATED-PRODUCTION-TEST-001.md','Dictamen y competencias')+' · '+link('native-runtime-metadata.json','Identidad nativa')+' · '+link('generation-ledger.json','Registro de generaciones')+'</p>')
for case in data['cases']:
    parts.append(f'<article id="{e(case["id"])}"><h2>{e(case["id"])} · {e(case["subject"])}</h2><blockquote>{e(case["request"])}</blockquote>')
    parts.append('<p>'+e(case.get('notes',''))+'</p>')
    for c in case['candidates']:
        parts.append(f'<section><h3>{e(c["label"])}</h3><div class="images">'+picture(c.get('original'),'Boceto magenta · original intacto')+picture(c.get('render'),'SVG renderizado · diagnóstico estático')+'</div><dl>')
        for key,label in [('variant','Variante'),('format','Formato obtenido'),('paths','Paths'),('elapsed_ms','Extracción (ms)'),('corrections','Correcciones'),('graphic','Conformidad gráfica'),('functional','Calidad funcional estática'),('delivery','Decisión de entrega')]:
            parts.append(f'<dt>{label}</dt><dd class="verdict">{e(c.get(key,"NO VERIFICADO"))}</dd>')
        parts.append('</dl><p>'+e(c.get('notes',''))+'</p><p>'+link(c.get('svg'),'SVG conservado')+' · '+link(c.get('report'),'Informe técnico')+'</p>')
        if c.get('crops'):
            parts.append('<details><summary>Recortes diagnósticos localizados</summary><div class="images">'+''.join(picture(p,lab) for p,lab in c['crops'])+'</div></details>')
        parts.append('</section>')
    parts.append('<p>'+link(case.get('report'),'Resultado individual del especialista')+'</p></article>')
parts.append('<p>Coloreado, animación y VideoScribe no probados. La RC conserva su estado. Evaluación del arquitecto y decisión del Owner pendientes.</p></main></html>')
(R/'gallery.html').write_text('\n'.join(parts),encoding='utf-8')
missing=[]
for case in data['cases']:
    for c in case['candidates']:
        for k in ('original','render','svg','report'):
            if c.get(k) and not (R/c[k]).is_file(): missing.append(c[k])
print(json.dumps({'cases':len(data['cases']),'candidates':sum(len(c['candidates']) for c in data['cases']),'missing_links':missing}))
if missing: raise SystemExit(1)
