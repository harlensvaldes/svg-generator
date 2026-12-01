from pathlib import Path
from PIL import Image,ImageChops
from collections import Counter
import json,hashlib
r=Path.cwd();o=r/'results';m=json.loads((o/'metrics.json').read_text('utf-8'));log=json.loads((o/'inspection-log.json').read_text('utf-8'))
for case in ['K1','K2']:
 im=Image.open(r/'cases'/case/'original.png').convert('RGB');px=im.load();xs=[];ys=[];sat=Counter()
 for y in range(im.height):
  for x in range(im.width):
   red,g,b=px[x,y]
   if red>200 and b>180 and g<200 and min(red,b)-g>40:
    xs.append(x);ys.append(y)
   if g<30:sat[(red,g,b)]+=1
 bb=[min(xs),min(ys),max(xs)+1,max(ys)+1];left,top,right,bottom=bb
 margins=[left,top,im.width-right,im.height-bottom]
 data={'ink_bbox_diagnostic':bb,'ink_rule':'r>200 and b>180 and g<200 and min(r,b)-g>40; diagnostic segmentation, not approval tolerance','margins_ltrb_px':margins,'margins_ltrb_pct':[v/1254*100 for v in margins],'target_each_edge_px':63,'target_each_edge_pct':5,'target_binding':False,'saturated_top_colors':sat.most_common(10),'samples':{f'{x},{y}':px[x,y] for x,y in [(0,0),(50,50),(1253,1253),(627,627)]}}
 m['cases'][case]['original'].update(data)
 print(case,json.dumps(data,ensure_ascii=False))
for item in log:item['seen']=True;item['viewer']='tools.view_image; dimensions of derivative defined, physical screen zoom not calibrated'
for case in ['K1','K2']:
 p=r/'cases'/case/'original.png';log.append({'id':case+'_original_native','source':str(p.relative_to(r)).replace('\\','/'),'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'box_xywh':[0,0,1254,1254],'scale':1,'resampling':'none; source passed directly to view_image','seen':True,'viewer':'tools.view_image; physical screen zoom not calibrated'})
(o/'metrics.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),'utf-8');(o/'inspection-log.json').write_text(json.dumps(log,ensure_ascii=False,indent=2),'utf-8')
(o/'K2-initial-findings.md').write_text('''# K2 — registro individual antes de comparar casos
Vistos original/máscara/render a 600 px, original nativo y seis trípticos 2× NEAREST: rostro, mano/bastón, mano libre/puño, cenefa, remate del bastón y pies.
Druida anciano, barba larga, túnica, bastón de madera y signos celtas reconocibles; postura natural sencilla y expresión neutral. Interiores de ojos huecos; no se exige añadir pupilas ni detalles anatómicos no pedidos. Figura y bastón completos, margen vertical muy reducido pero sin corte observado. Cambios pequeños de microhuecos/cantos en ornamento y trazos finos en salida archivada; sin deterioro significativo de lectura a 600 px.
Magenta/blanco exactos incumplidos: NO CONFORME; utilidad estática original APTO, preview APTO CON OBSERVACIONES. CORREGIR paleta y revalidar; S completo NO VERIFICADO por límites de versión/reproducibilidad. C/A no solicitados ni ejecutados.
''','utf-8')
