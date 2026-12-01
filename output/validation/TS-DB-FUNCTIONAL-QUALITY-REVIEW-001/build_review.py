"""Assemble proposed impact review and diagnostic gallery from existing evidence."""
from prepare_review import *
import csv,collections,copy,html,os,math
from PIL import Image,ImageDraw
index=load(O/'history-index.json');allegations=load(O/'historical-allegations.json');measure={x['id']:x for x in load(O/'existing-technical-measurements.json')}
reviews=[load(O/'reviews'/f'{s}.json') for s in ['lion','druid','dalmatian']]
images={x['id']:x for review in reviews for x in review['images']};judgments={x['defect_id']:x for review in reviews for x in review['defects']}
assert len(images)==22 and len(judgments)==43 and set(judgments)=={x['defect_id'] for x in allegations}
classes=['CRÍTICO','MAYOR','MENOR','NORMATIVO','INDETERMINADO'];axes=['artistic','extraction','svg_legibility','essential_features','colorable_regions','ink_protection','animation']
titles={'pupils':'Pupilas','nostrils':'Fosas nasales','eyebrows':'Cejas / línea o banda','line_width':'Grosor / jerarquía','coat_regions':'Manchas de pelaje','artistic_fidelity':'Fidelidad artística','mouth_cavity':'Cavidad / lengua','colorable_regions':'Superficies / cierre'}
axis_titles={'artistic':'Calidad artística','extraction':'Fidelidad de extracción','svg_legibility':'Legibilidad SVG','essential_features':'Rasgos esenciales','colorable_regions':'Regiones coloreables','ink_protection':'Protección de tinta','animation':'Animación (no probada)'}
def txt(v):return v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,indent=2)
def esc(v):return html.escape(txt(v))
def rel(p):return os.path.relpath(p,O).replace('\\','/')
def cropbox(box,w,h):
 assert len(box)==4 and all(isinstance(v,(int,float)) and math.isfinite(v) for v in box),box
 x0,y0,x1,y1=box;assert 0<=x0<x1<=1 and 0<=y0<y1<=1,box
 return (max(0,int(x0*w)-12),max(0,int(y0*h)-12),min(w,math.ceil(x1*w)+12),min(h,math.ceil(y1*h)+12))
inventory=[]
for source in allegations:
 item={**copy.deepcopy(source),**copy.deepcopy(judgments[source['defect_id']])}
 assert item['severity_static'] in classes and item['severity_color_if_region_required'] in classes
 assert set(axes)<=set(item['impacts']),item['defect_id']
 item['classification_status']='PROPUESTA; sin nueva aprobación ni cambio de dictamen histórico'
 item['physical_event_id']=item.get('same_physical_event_as',item['defect_id'])
 item['title']=titles.get(item['criterion_group'],item['criterion_group'])
 item['evidence_files']=[str(p).replace('\\','/') for p in item['evidence_files']]
 assert all((R/p).exists() for p in item['evidence_files']),item['defect_id']
 inventory.append(item)
assert len({x['physical_event_id'] for x in inventory})==42
dump(O/'inventory.json',{'scope':'43 historical allegation groups;42 physical events after preserving one duplicate cross-reference. Impact classifications proposed for static inspection, not approvals.','defects':inventory})
with (O/'inventory.csv').open('w',encoding='utf-8-sig',newline='') as stream:
 fields=['defect_id','physical_event_id','request_id','subject','variant','criterion_group','historical_C0','historical_C1','observed_status','severity_static','severity_color_if_region_required','location_label','reason','historical_reports']
 w=csv.DictWriter(stream,fields,extrasaction='ignore');w.writeheader()
 for x in inventory:w.writerow({**{k:txt(x[k]) if isinstance(x.get(k),(list,dict)) else x.get(k) for k in fields},'historical_C0':x['historical_final']['C0'],'historical_C1':x['historical_final']['C1']})
with (O/'functional-impact-matrix.csv').open('w',encoding='utf-8-sig',newline='') as stream:
 fields=['defect_id','physical_event_id','request_id','severity_static','severity_color_if_region_required',*axes]
 w=csv.DictWriter(stream,fields,extrasaction='ignore');w.writeheader()
 for x in inventory:w.writerow({**{k:x[k] for k in fields if k not in axes},**{k:txt(x['impacts'][k]) for k in axes}})
canonical=[x for x in inventory if not x.get('same_physical_event_as')]
counts=collections.Counter(x['severity_static'] for x in canonical);color=collections.Counter(x['severity_color_if_region_required'] for x in canonical)
dump(O/'classification-summary.json',{'historical_images':22,'historical_FAIL_images':20,'allegation_records':43,'physical_events':42,'duplicate':['FP-07-D01','FP-07-D02'],'proposed_static':dict(counts),'conditional_color_readiness':dict(color),'observation_states':dict(collections.Counter(x['observed_status'] for x in canonical)),'interpretation':'No new PASS/FAIL decisions or acceptance rates. NORMATIVO is scoped to the static inspected use; disputed allegations remain disputed. Color severity is conditional and is not an E2E verdict. Animation not verified.'})
gallery=[]
for row in index:
 id=row['id'];analysis=images[id];original=Image.open(R/row['original']).convert('RGB');preview=Image.open(R/row['preview']).convert('RGB');w,h=original.size
 for key,im in [('original',original),('svg',preview)]:
  thumb=im.copy();thumb.thumbnail((640,640),Image.Resampling.LANCZOS);thumb.save(O/'gallery'/f'{id}-{key}-view.png')
 ds=[x for x in inventory if x['request_id']==id]
 for d in ds:
  box=cropbox(d['bbox_norm'],w,h);panel=Image.new('RGB',((box[2]-box[0])*2,box[3]-box[1]+24),'white');draw=ImageDraw.Draw(panel)
  for i,(im,label) in enumerate([(original,'Original'),(preview,'SVG archivado')]):
   panel.paste(im.crop(box),(i*(box[2]-box[0]),24));draw.text((i*(box[2]-box[0])+4,4),label,fill='black')
  name=d['defect_id']+'-crop.png';panel.save(O/'gallery'/name);d['gallery_crop']='gallery/'+name;d['crop_pixel_box']=box
 gallery.append({**row,'current_observations':analysis,'measurements':measure[id],'defects':ds,'original_thumb':f'gallery/{id}-original-view.png','svg_thumb':f'gallery/{id}-svg-view.png'})
dump(O/'gallery-data.json',gallery)
css='''*{box-sizing:border-box}body{margin:0;background:#f3f5f7;color:#182632;font:15px/1.5 system-ui,sans-serif}main{max-width:1320px;margin:auto;padding:28px}h1{font-size:30px;line-height:1.15;max-width:950px}h2{font-size:21px;margin:0}h3{font-size:17px}p{margin:10px 0}a{color:#21566e}header,.toolbar,.legend{background:white;border:1px solid #dce1e6;padding:20px;margin-bottom:16px;border-radius:8px}.eyebrow{letter-spacing:.1em;color:#527080;font-size:12px;font-weight:700}.toolbar{position:sticky;top:0;z-index:5;display:flex;flex-wrap:wrap;gap:12px;align-items:center;padding:12px}select,button{font:inherit;padding:6px;border:1px solid #b9c6cf;background:white;border-radius:4px}button{cursor:pointer}article{background:white;border:1px solid #d3dce3;padding:18px;border-radius:8px;margin:18px 0}.casehead{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}.history{font-size:13px;color:#425969}.overview{display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px;margin:16px 0}.frame{position:relative;display:block}.frame img{width:100%;height:auto;display:block}.frame svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;display:none}.annotated .frame svg{display:block}.caption{font-size:12px;color:#516575;margin-bottom:6px}details{border-top:1px solid #dbe2e8;padding:12px 0}summary{cursor:pointer;font-weight:650}summary small{font-weight:400}.pill{display:inline-block;font-size:12px;padding:2px 7px;border-radius:4px;border:1px solid #c1ccd5;background:#f1f4f6;margin:2px}.NORMATIVO{background:#e8f0f8;color:#284f72}.MENOR{background:#fff1d2;color:#6b5014}.MAYOR{background:#fce5d8;color:#8b3b0c}.CRÍTICO{background:#f8d7dc;color:#812639}.INDETERMINADO{background:#eee9f5;color:#57416b}.crop{max-width:100%;height:auto;border:1px solid #dae1e6}.impact{display:grid;grid-template-columns:180px 1fr;gap:6px 12px}.impact dt{font-weight:650}.impact dd{margin:0}.notes{font-size:13px;color:#405462}.quote{border-left:3px solid #d1dce4;padding-left:12px;font-size:13px;white-space:pre-wrap}pre{white-space:pre-wrap;word-break:break-word;font-size:12px}.legend ul{margin:6px 0}#empty{padding:24px;background:white}footer{margin:28px 0;color:#526675;font-size:13px}body:not(.showcase) .hiddencase{display:none}@media(max-width:850px){.overview{grid-template-columns:1fr 1fr}.context{grid-column:1/-1}.impact{grid-template-columns:1fr}.toolbar{position:static}main{padding:14px}}'''
page=['<!doctype html><html lang="es"><head><meta charset="utf-8"><link rel="icon" href="data:,"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Revisión funcional de los SVG</title><style>'+css+'</style></head><body><main>',
'<header><div class="eyebrow">FUNCTIONAL QUALITY REVIEW 001 · PROPUESTA PARA EL OWNER</div><h1>Conformidad del boceto y utilidad del SVG terminado</h1><p>22 pares existentes. Los dictámenes históricos C0/C1 y el INCONCLUSO del piloto se conservan. Las etiquetas siguientes describen impacto propuesto para lectura estática; no son nuevas aprobaciones.</p><p><a href="FUNCTIONAL-QUALITY-REVIEW-001.md">Informe</a> · <a href="inventory.csv">Inventario</a> · <a href="functional-impact-matrix.csv">Matriz de impactos</a> · <a href="PRODUCT-ACCEPTANCE-RUBRIC-PROPOSAL-001.md">Rúbrica propuesta</a> · <a href="restrictions-evidence.md">Necesidad de restricciones</a></p></header>',
f'<div class="legend"><strong>42 incidencias físicas, 43 registros de motivos históricos.</strong> Propuesta estática: {counts.get("NORMATIVO",0)} NORMATIVO · {counts.get("MENOR",0)} MENOR · {counts.get("INDETERMINADO",0)} INDETERMINADO; {counts.get("MAYOR",0)} MAYOR y {counts.get("CRÍTICO",0)} CRÍTICO. Un motivo disputado no queda confirmado por esta etiqueta. <p>Coloreado: clasificaciones condicionales si la región se exige editable. Animación: NO VERIFICADA. Los recortes son derivados diagnósticos; ningún original ni SVG se ha modificado.</p></div>',
'<div class="toolbar"><label>Sujeto <select id="subject"><option value="">Todos</option><option>LION</option><option>DRUID</option><option>DALMATIAN</option></select></label><label>Impacto estático <select id="severity"><option value="">Todos</option>'+''.join('<option>'+s+'</option>' for s in classes)+'</select></label><label>Histórico <select id="history"><option value="">Todos</option><option value="FAIL">FAIL C0/C1</option><option value="PASS">Controles PASS C0/C1</option></select></label><label><input id="boxes" type="checkbox"> Mostrar ubicaciones aproximadas</label><span id="count"></span></div><p id="empty" hidden>No hay casos para esta combinación de filtros.</p>']
for case in gallery:
 id=case['id'];ds=case['defects'];h=case['historical'];obs=case['current_observations'];m=case['measurements'];svgs=[]
 for d in ds:
  x0,y0,x1,y1=d['bbox_norm'];svgs.append(f'<rect x="{100*x0}" y="{100*y0}" width="{100*(x1-x0)}" height="{100*(y1-y0)}" fill="none" stroke="#d88313" stroke-width="0.35" vector-effect="non-scaling-stroke"/>')
 overlay='<svg viewBox="0 0 100 100" preserveAspectRatio="none">'+''.join(svgs)+'</svg>'
 page.append(f'<article data-subject="{case["subject"]}" data-severities="{"|".join(sorted(set(d["severity_static"] for d in ds)))}" data-history="{h["c1_graphic"]}" id="{id}"><div class="casehead"><h2>{id} · {case["subject"]} / {case["variant"]}</h2><span class="history">Histórico: C0 {h["c0_graphic"]} · C1 {h["c1_graphic"]} · sin revisión de dictamen</span></div><div class="overview">')
 for key,label in [('original_thumb','Original existente · magenta'),('svg_thumb','SVG renderizado existente · negro')]:page.append(f'<div><div class="caption">{label}</div><div class="frame"><img loading="lazy" src="{case[key]}" alt="{id} {label}">{overlay}</div></div>')
 page.append('<div class="context"><strong>Observación del producto</strong><p>'+esc(obs['artistic_observation'])+'</p><p>'+esc(obs['svg_legibility'])+'</p><div class="notes">'+str(m['paths'])+' paths · IoU archivado '+f'{m["iou"]:.3f}'+' · máscara original protegida: 0 píxeles fuera · solapamiento editable/protegido: 0.<p>Estas métricas no determinan por sí solas la calidad artística ni la utilidad de cada región.</p></div><p class="notes"><a href="'+rel(R/case['original'])+'">Original nativo</a> · <a href="'+rel(R/case['preview'])+'">Preview nativo</a> · <a href="'+rel(R/case['svg'])+'">SVG intacto</a> (requieren el piloto adyacente).</p></div></div>')
 if not ds:page.append('<p class="notes">Control con PASS histórico. Sin motivo de FAIL que reclasificar; las observaciones locales posteriores a máscara siguen separadas.</p>')
 for d in ds:
  page.append(f'<details id="{d["defect_id"]}"><summary>{d["defect_id"]} · {esc(d["title"])} <span class="pill {d["severity_static"]}">{d["severity_static"]} para estático</span> <small>Hecho: {esc({'confirmed':'confirmado','disputed':'disputado','indeterminate':'indeterminado'}.get(d['observed_status'],d['observed_status']))}</small></summary>')
  if d.get('same_physical_event_as'):page.append('<p class="notes">Mismo evento físico que <a href="#'+d['same_physical_event_as']+'">'+d['same_physical_event_as']+'</a>; no se suma de nuevo en el resumen.</p>')
  page.append('<p>'+esc(d['location_label'])+' · localización aproximada.</p><img loading="lazy" class="crop" src="'+d['gallery_crop']+'" alt="Recorte original y SVG de '+d['defect_id']+'"><p>'+esc(d['reason'])+'</p><p><strong>Si se exige esta superficie para color:</strong> '+esc(d['severity_color_if_region_required'])+' (condicional, sin E2E).</p><dl class="impact">')
  for ax in axes:page.append('<dt>'+axis_titles[ax]+'</dt><dd>'+esc(d['impacts'][ax])+'</dd>')
  page.append('</dl><details><summary>Motivos históricos preservados y evidencia técnica</summary>')
  for hr in d['historical_reports']:page.append('<div class="quote"><strong>'+esc(hr['reviewer'])+' · '+esc(hr['criterion'])+'</strong> · '+esc({k:v for k,v in hr.items() if k.startswith('status')})+'<br>'+esc(hr['note'])+'</div>')
  page.append('<pre>'+esc(d['technical_evidence'])+'</pre><p class="notes">Incertidumbres: '+esc(d['uncertainties'])+'</p></details></details>')
 if obs.get('additional_post_mask_defects'):page.append('<details><summary>Observaciones locales posteriores a máscara (separadas del FAIL de entrada)</summary><pre>'+esc(obs['additional_post_mask_defects'])+'</pre></details>')
 if obs.get('technical_observations'):page.append('<details><summary>Observaciones adicionales / bordes</summary><pre>'+esc(obs['technical_observations'])+'</pre></details>')
 page.append('</article>')
page+=['<footer>La nueva rúbrica requiere aprobación del Owner antes de utilizarse en futuras evaluaciones. Esta galería no modifica C0/C1 ni convierte el piloto en concluyente. No se ha ejecutado coloreado E2E ni VideoScribe. Sin llamadas generativas ni reextracción.</footer></main>', '''<script>
const $=id=>document.getElementById(id);function filter(){let n=0;document.querySelectorAll('article').forEach(e=>{const show=(!$('subject').value||e.dataset.subject===$('subject').value)&&(!$('severity').value||e.dataset.severities.split('|').includes($('severity').value))&&(!$('history').value||e.dataset.history===$('history').value);e.hidden=!show;if(show)n++;});$('count').textContent=n+' / 22 casos';$('empty').hidden=n!==0;}['subject','severity','history'].forEach(id=>$(id).addEventListener('change',filter));$('boxes').addEventListener('change',()=>document.body.classList.toggle('annotated',$('boxes').checked));filter();document.querySelectorAll('a[href^="#FP-"]').forEach(a=>a.addEventListener('click',()=>{const d=document.querySelector(a.getAttribute('href'));if(d)d.open=true;}));</script></body></html>''']
(O/'gallery.html').write_text('\n'.join(page),encoding='utf-8')
with (O/'owner-case-index.csv').open('w',encoding='utf-8-sig',newline='') as stream:
 w=csv.writer(stream);w.writerow(['id','subject','variant','historical_C0','historical_C1','reported_groups','proposed_static_classes','new_approval'])
 for c in gallery:w.writerow([c['id'],c['subject'],c['variant'],c['historical']['c0_graphic'],c['historical']['c1_graphic'],len(c['defects']),', '.join(sorted(set(d['severity_static'] for d in c['defects']))),'NONE'])
print(json.dumps({'cases':len(gallery),'historical_records':len(inventory),'physical_events':len(canonical),'proposed_static':dict(counts),'gallery':'gallery.html','new_approvals':0}))
synopsis=['# Síntesis individual de los 22 casos','',
 'Propuestas para inspección estática, sin nueva aprobación. El color es condicional a requerir la superficie y la animación no está verificada. Las opiniones históricas literales están en el inventario y la galería. FP-07-D01/D02 son un mismo evento, conservado con dos motivos.','',
 '| Caso | Sujeto / variante | C0 / C1 históricos | Registros de motivos |','|---|---|---|---|']
for c in gallery:
 synopsis.append(f'| [{c["id"]}](gallery.html#{c["id"]}) | {c["subject"]} / {c["variant"]} | {c["historical"]["c0_graphic"]} / {c["historical"]["c1_graphic"]} | {len(c["defects"])} |')
for c in gallery:
 synopsis += ['',f'## {c["id"]} — {c["subject"]} / {c["variant"]}','',c['current_observations']['artistic_observation'],'',c['current_observations']['svg_legibility'],'']
 if not c['defects']:synopsis += ['Control con PASS histórico: no se inventan motivos de FAIL. Las observaciones técnicas posteriores a máscara siguen separadas.','']
 for d in c['defects']:
  synopsis += [f'**[{d["defect_id"]}](gallery.html#{d["defect_id"]}) · {d["title"]} · {d["severity_static"]} estático.** Hecho: {d["observed_status"]}. Color si se requiere la superficie: {d["severity_color_if_region_required"]}.','',d['reason'],'']
(O/'case-synopsis.md').write_text('\n'.join(synopsis)+'\n',encoding='utf-8')
