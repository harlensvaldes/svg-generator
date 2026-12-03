from pathlib import Path
import json, math, html
from PIL import Image,ImageDraw
OUT=Path(__file__).resolve().parent
data=json.loads((OUT/'animation-analysis.json').read_text(encoding='utf-8'))
choices={'V21-01':[71,62],'V21-02':[40,84],'V21-03':[57,58],'V21-04':[70,181],'V21-05':[60,61],'V21-06':[58,72]}
records=[]
for cid,inds in choices.items():
 inv=json.loads((OUT/cid/'animation-natural.json').read_text(encoding='utf-8'))['meta']['inventory']
 sheet=Image.new('RGB',(960,440),'white');draw=ImageDraw.Draw(sheet)
 for row,index in enumerate(inds):
  p=inv[index];x0,y0,x1,y1=p['bounds'];pad=max(p['width']/2+14,22)
  cx=(x0+x1)/2;cy=(y0+y1)/2;half=max((x1-x0)/2+pad,(y1-y0)/2+pad)
  scale=768/1254
  box=tuple(round(v*scale) for v in [cx-half,cy-half,cx+half,cy+half])
  for col,fraction in enumerate([-.01,.5,1.01]):
   filename=f'seek-{index}-{str(fraction).replace(".","_")}.png'
   im=Image.open(OUT/cid/filename).convert('RGB')
   crop=im.crop(box);crop.thumbnail((300,174))
   # Enlarge only evidence screenshot; no changes to source raster or SVG.
   crop=im.crop(box).resize((174,174),Image.Resampling.NEAREST)
   x=col*320; y=row*220
   draw.text((x+5,y+5),f'{p["id"]} | '+['BEFORE','MID','AFTER'][col],fill='black')
   draw.text((x+5,y+22),f'{p["durationMs"]:.4f} ms total; hand off',fill='black')
   sheet.paste(crop,(x+65,y+42))
  records.append({'case':cid,'index':index,'id':p['id'],'crop_css_pixels':box,'source_stage_css':768,'source_viewbox':1254,'resize':'NEAREST 174 square','purpose':'seek diagnostic only; not natural frame rate'})
 sheet.save(OUT/cid/'animation-seek-comparison.png')
(OUT/'animation-crops.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
rows=[]
for c in data['cases']:
 cid=c['case'];iso=[m for m in data['features'] if m['case']==cid and not m['contact']]
 ps=[p for m in iso for p in m['paths']]
 rows.append(f'| {cid} | {c["recorded_updates"]} | {c["median_frame_gap_ms"]:.1f} / {c["max_frame_gap_ms"]:.1f} | {sum(p["natural_active_updates"]>0 for p in ps)}/{len(ps)} | {c["final_visible_count"]}/{c["path_count"]} |')
text='''# Observación de animación — Doodle V2.1

Se reprodujeron los seis SVG completos con los componentes **existentes** `AnimationRenderer` y `AnimationTimeline`, sin cambiar geometría, orden ni tiempos por path. Configuración de prueba: 20 segundos por dibujo, velocidad 1, mano activada, tamaño 100, sin color. El banco es independiente del editor; esta es evidencia funcional de los componentes, no una importación/guardado/exportación E2E de Studio.

La primera pasada sufrió limitación del navegador en segundo plano: 22 actualizaciones por caso, aproximadamente 1 Hz. Se conservan los seis `animation-natural-throttled.json`; no se usan para juzgar fluidez. Se repitió llevando la pestaña al primer plano, sin modificar el motor o reloj. Chromium 158.0.0.0 (user agent), `document.visibilityState=visible`. Los seis recorridos finalizaron a 20.000 ms. Los índices fueron vinculados a IDs del SVG mediante comparación completa de los seis atributos copiados y del orden; el renderer no conserva IDs. Las capturas `natural-1/2/3.png` corresponden aproximadamente a 5/10/15 s; incluyen el tiempo de captura y no se presentan como instantes exactos.

| Caso | Actualizaciones naturales | Mediana / máximo intervalo (ms) | Paths de marcas aisladas con al menos un frame activo | Paths visibles al final |
|---|---:|---:|---:|---:|
'''+ '\n'.join(rows)+'''

La ausencia de un frame **activo** de la mano no significa desaparición de tinta. El path pasa de oculto a terminado entre fotogramas y queda visible. En cada caso todos los paths terminan visibles, con capturas finales conservadas. Los datos se encuentran en [animation-analysis.json](animation-analysis.json) y `animation-natural.json` por caso.

## Qué ocurre con cada clase

- **Ojos puntuales y fosas circulares aisladas (02,04,06):** los discos se representan mediante líneas de aproximadamente 0,05–1,42 px con extremos redondos y un grosor próximo al diámetro. Son puntos visuales, pero el reproductor los trata como recorridos. Sus intervalos son de aproximadamente 0,10–3,93 ms; algunos atraviesan un fotograma y otros aparecen ya terminados en el siguiente. No hay un gesto de punteo o pausa dedicado. El distinto muestreo entre ojos no es una decisión expresiva.
- **Fosas alargadas (05,06):** cápsulas/recorridos de 4,47–7,72 px, con 9,10–16,92 ms. En esta pasada se registra un frame activo para cada una salvo la fosa casi circular derecha06. El rasgo conserva tinta, aunque se altera su forma o área.
- **Pupila izquierda05:** `stroke-0061` (6,33 px; 13,87 ms) seguido por `stroke-0062` (8,60 px; 18,84 ms). Se observó un frame activo de mano en cada tramo. Hay una segunda trayectoria que aporta muy poca tinta nueva, documentada en el inventario; no es una pupila que desaparezca ni dos puntos separados. La muestra por seek permite verla sin la mano que la tapa. La pupila derecha05 tiene un único recorrido de 1,42 px y 3,10 ms, sin frame activo de mano en esta pasada.
- **Pupilas en contacto01:** los grupos de 8/7 paths incluyen contornos oculares, no 8/7 fragmentos de pupila. Los cuerpos principales `stroke-0072`/`stroke-0063` duran 17,95/18,93 ms y registran un frame activo cada uno. Hay segmentos de transición con cobertura muy redundante; algunos reciben un frame de mano, otros se saltan entre fotogramas. El contacto con el ojo existe ya en el raster.
- **Regiones oculares y fosas huecas03:** se reproducen sus contornos por tramos. La ausencia original de un tercer compartimento iris/pupila no se corrige ni se origina durante la reproducción. Se conserva el interior hueco final. Los minúsculos componentes dentro de las fosas se documentan aparte en el inventario: no se reclasifican como marcas intencionales del artista.

No se observaron pérdidas finales de los 16 MARK aislados examinados. La fragmentación relevante es la representación de una marca por más de un tramo, particularmente05; no se ha demostrado una fragmentación perceptiva en puntos separados. Los saltos entre paths cambian instantáneamente la posición de la mano: no son trazos de unión dibujados. La segunda trayectoria de05 y transiciones01 mayormente cubiertas añaden actividad sin un aporte proporcional de tinta. Su necesidad artística no está justificada por el raster. No se eliminó ni corrigió ninguna.

## Muestras deterministas separadas

Cada caso conserva `animation-seek.json`, capturas antes/mitad/después de dos paths y una hoja `animation-seek-comparison.png`. Los tiempos se calculan con `getTotalLength()` del mismo navegador y la distribución de longitud del renderer. Las vistas sin mano usan la opción pública `enabled:false`; las capturas `*-hand.png` conservan la mano para verificar su posición. No se cambian los paths. Estas muestras hacen visible un intervalo submilisegundo, pero **no prueban que el usuario lo perciba a velocidad natural**.

[Banco reproducible](playback-evidence.html). Servir la raíz del repositorio con `python -m http.server 8871 --bind 127.0.0.1` y abrir `/output/validation/TS-DB-DOODLE-V21-FUNCTIONAL-VALIDATION-001/playback-evidence.html`. Requiere los componentes originales del checkout. No usar `file://` para reproducción por sus restricciones de fetch. No se certifican exportadores GIF/MP4, VideoScribe, otras velocidades, frecuencias de pantalla o hardware. No se hicieron cambios para paliar los comportamientos.
'''
(OUT/'animation-observations.md').write_text(text,encoding='utf-8')
sections=[]
for i in range(1,7):
 cid=f'V21-{i:02}'
 links=' | '.join(f'<a href="{cid}/{file}">{label}</a>' for file,label in [('engine-mask.png','Máscara'),('engine-mask.npy','Máscara NPY'),('strokes.svg','SVG intacto'),('svg-render.png','Render'),('engine-report.json','Motor'),('original-regions.json','Regiones originales'),('render-regions.json','Regiones reconstruidas'),('animation-natural.json','Reproducción natural'),('animation-seek.json','Seek'),('animation-final.png','Final reproductor')])
 sections.append(f'<section><h2>{cid}</h2><p>{links}</p><img src="{cid}/overview.png" alt="Original máscara render"><h3>Rostro: original / máscara / SVG</h3><a href="{cid}/face-comparison-2x.png"><img src="{cid}/face-comparison-2x.png"></a><h3>Muestras exactas de reproducción (sin mano)</h3><img src="{cid}/animation-seek-comparison.png"><p>Reproducción natural, aproximadamente 5, 10 y 15 segundos:</p><div class="frames">'+''.join(f'<a href="{cid}/natural-{j}.png"><img src="{cid}/natural-{j}.png"></a>' for j in [1,2,3])+'</div></section>')
gallery='''<!doctype html><meta charset="utf-8"><title>Doodle V2.1 — evidencia funcional</title><style>body{font:16px/1.5 system-ui;max-width:1250px;margin:32px auto;padding:0 20px;color:#19212a;background:#f6f7fa}section{padding:24px;background:white;border:1px solid #ccd3de;margin:24px 0}img{max-width:100%;height:auto}.frames{display:flex}.frames a{width:33%}a{color:#254ac0}h1{font-size:28px}</style><h1>Doodle V2.1 — evidencia funcional</h1><p>Seis originales existentes. Sin generación ni correcciones. El SVG negro es la salida del motor; el raster original es magenta. Las comparaciones y renders son derivados diagnósticos.</p><p><a href="report.md">Informe funcional</a> · <a href="history.md">Antecedentes</a> · <a href="regions-analysis.md">Regiones</a> · <a href="stroke-inventory.md">Recorridos</a> · <a href="animation-observations.md">Animación</a> · <a href="prompt-architecture-proposal.md">Arquitectura de prompts</a> · <a href="prompt-analysis.md">Condensación V2.1</a></p><p><strong>Conclusión:</strong> supervivencia favorable de marcas, con deformaciones y recorridos redundantes. No recomendar aún integración técnica global. El detalle del alcance y las limitaciones consta en el informe.</p>'''+''.join(sections)
(OUT/'gallery.html').write_text(gallery,encoding='utf-8')
print('Created six seek comparison sheets, animation observations and gallery.')
