from pathlib import Path
import json, hashlib

P=Path(__file__).resolve().parent
def read(name): return json.loads((P/name).read_text(encoding='utf-8'))
brief={
 'id':'P05-brief-v1','request':'Dibújame un dragón épico de fantasía en ambas variantes.',
 'campaign':'TS-DB-INTEGRATED-PRODUCTION-TEST-001','variants':['basic','advanced'],
 'format_requested':'1:1 por defecto; no dimensiones explícitas',
 'native_size_capability':'Desconocida; imagegen no expone parámetro de tamaño en esta interfaz. 1:1 solicitado mediante prompt.',
 'framing':'Cuerpo completo, extremos de cuernos, alas, garras y cola protegidos; ningún corte intencional.',
 'pose':'De pie en tres cuartos, cabeza a izquierda, pecho levantado, dos alas elevadas y desplegadas, cola a derecha, cuatro patas legibles.',
 'expression':'Solemne y orgulloso; boca cerrada.',
 'graphic_plan':{'preserve':'Dragón cuadrúpedo, dos alas membranosas, cuernos, cola, expresión y encuadre comunes.','basic':'Silueta, placas grandes y pocas espinas; grosor común; sin trama de escamas.','advanced':'Jerarquía de contornos y estructura, escamas seleccionadas, articulaciones y placas.','inspect':['Ojo y fosa nasal','Membranas y raíces de alas','Patas y garras','Cuernos y punta de cola','RGB y encuadre']},
 'contracts':{'formatos-boceto':'0.1.0, README verificado','trazostudio-magenta':'1.0.0-rc.1','validacion-boceto':'0.1.1'},
 'budget':{'initial_authorized':2,'initial_consumed':2,'correction_available':0,'correction_consumed':0,'total_generation_calls':2},
 'technical_authorization':'Motor existente, capa strokes y tinta magenta; sin cambios de motor, skills, perfil, baselines ni coloreado/animación.',
}
(P/'brief.json').write_text(json.dumps(brief,ensure_ascii=False,indent=2),encoding='utf-8')
tools=[
 {'tool':'exec_command','purpose':'Lectura de skills obligatorias y referencias, versión de formato, imagegen, memoria contextual y planificación; ninguna modificación de contratos.','result':'read'},
 {'tool':'codebase-memory-mcp.search_graph','purpose':'Descubrir convert_image/TraceOptions','project':'trazoStudio','result':'error: project not found or not indexed'},
 {'tool':'codebase-memory-mcp.search_graph/get_code_snippet','purpose':'Descubrir y leer convert_image/TraceOptions','project':'trazostudio-main','result':'success; interfaz posteriormente corroborada con runtime local'},
 {'tool':'exec_command','purpose':'Comprobar entorno y configuración','result':'pyproject.toml no existe; no afecta generación/extracción. requirements.txt y runtime inspeccionados.'},
 {'tool':'image_gen.imagegen','purpose':'Inicial básica','result':'generated','detail':'generations.json contiene petición exacta, horas y output_hint'},
 {'tool':'image_gen.imagegen','purpose':'Inicial avanzada','result':'generated','detail':'generations.json contiene petición exacta, horas y output_hint'},
 {'tool':'exec_command/Copy-Item','purpose':'Conservar ambos originales y copias candidatas por separado','result':'success; hashes idénticos; originales de proveedor intactos'},
 {'tool':'exec_command/Python','purpose':'Píxeles, recortes deterministas, hashes, dependencias y extracción existente','result':'success','script':'inspect_extract.py','details':'environment.json y *-technical.json, *-pixels.json, *-engine-report.json'},
 {'tool':'playwright.browser_run_code_unsafe','purpose':'Render SVG con acceso fs mediante require','result':'error: require is not defined; ningún render producido'},
 {'tool':'playwright.browser_run_code_unsafe','purpose':'Render SVG con import dinámico node:fs','result':'error: ERR_VM_DYNAMIC_IMPORT_CALLBACK_MISSING; ningún render producido'},
 {'tool':'playwright.browser_run_code_unsafe','purpose':'Render de SVG no alterado por file URI, pestaña temporal separada cerrada al terminar','result':'success; Chromium 158.0.8127.89, viewport 1254x1254, devicePixelRatio 1.0000000298023224','details':'renderer.json'},
 {'tool':'view_image','purpose':'Visión global de ambas imágenes, máscara real y render, y comparativas localizadas de cabeza, garras y raíz alar','result':'inspected','views':['basic-comparison-global.png','advanced-comparison-global.png','basic-comparison-head.png','advanced-comparison-head.png','basic-comparison-feet.png','advanced-comparison-feet.png','basic-comparison-wing-root.png','advanced-comparison-wing-root.png']},
 {'tool':'exec_command/Python','purpose':'Repetición determinista de extracción con mismas entradas/opciones; comparación definida previamente de SVG y máscara','result':'equal for both','details':'determinism.json; tiempos excluidos de igualdad, informes íntegros conservados'},
]
(P/'tools.json').write_text(json.dumps(tools,ensure_ascii=False,indent=2),encoding='utf-8')
results=[]
for v in ['basic','advanced']:
 pixel=read(f'{v}-pixels.json'); technical=read(f'{v}-technical.json'); samples=read(f'{v}-pixel-samples.json')
 findings=[
  {'id':f'P05-{v}-F01','location':'Fosa nasal; cabeza, xywh (260,190,360,245)','fact':'CONFIRMADO: fosa sólida sin centro blanco; presente en original, máscara y render.','origin':'ORIGINAL','class':'NORMATIVO','requirement':'Cavidades huecas e interiores blancos, obligatorio.','functional_effect':'Pérdida del hueco exigido; la identidad y lectura estática general se conservan. No se demuestra daño estático significativo a 627 px. No se eleva a MAYOR por obligatoriedad.','evidence':[f'{v}-comparison-head.png',f'{v}-pixel-samples.json'],'blocks_conforming_delivery':True},
  {'id':f'P05-{v}-F02','location':'Tinta y fondo del raster','fact':'CONFIRMADO: cero píxeles RGB #FF00FF; tinta central y fondo difieren de los valores exactos exigidos.','origin':'ORIGINAL','class':'NORMATIVO','requirement':'#FF00FF y #FFFFFF obligatorios.','functional_effect':'Selección magenta y extracción funcionan en esta prueba; no hay perjuicio funcional significativo demostrado por esta desviación. La variación en núcleos de tinta y fondo excede la mera existencia de píxeles de borde antialias.','evidence':[f'{v}-pixels.json',f'{v}-pixel-samples.json'],'blocks_conforming_delivery':True},
  {'id':f'P05-{v}-F03','location':'Uniones de cabeza, vértices y garras en SVG renderizado','fact':'CONFIRMADO: ligeros cambios de grosor y rugosidad de uniones respecto a la máscara.','origin':'EXTRACCIÓN, etapa máscara → SVG renderizado','class':'MENOR','functional_effect':'No se observa pérdida esencial de silueta, cuatro patas, alas, cola o expresión a 627 px.','evidence':[f'{v}-comparison-global.png',f'{v}-comparison-head.png',f'{v}-comparison-feet.png'],'blocks_conforming_delivery':False},
 ]
 entry={
  'id':f'P05-{v}','variant':v,'subject':'Dragón épico de fantasía',
  'source':f'dragon-{v}-original.png','candidate':f'dragon-{v}-candidate.png','source_sha256':technical['source_sha256'],
  'format':{'requested':'1:1','obtained':[1254,1254],'candidate_delivery':[1254,1254],'modified_canvas':False,'margins_goal_px':63,'margins_measured_px':pixel['margins_px'],'note':'Objetivo de margen exterior 5% experimental; márgenes estrechos sin corte observado. No se usa como umbral universal.'},
  'graphic_conformity':'NO CONFORME','static_original_quality':'APTO CON OBSERVACIONES','static_extraction_quality':'APTO CON OBSERVACIONES','static_scope':'Original, máscara real y SVG renderizado comparados globalmente a 627x627 y localmente a 1x/2x/3x. Aptitud de lectura estática, sin afirmar conformidad gráfica. Uso final no especificado por el usuario.',
  'recommendation':'RECHAZAR CANDIDATO PARA ENTREGA CONFORME; SOLICITAR DECISIÓN HUMANA PARA CORREGIR O CAMBIAR ALCANCE',
  'correction':'Restituir la fosa como contorno cerrado con centro blanco; corregir paleta exacta manteniendo geometría y volver a validar. No ejecutado: cero correcciones disponibles.',
  'engine_elapsed_ms':technical['engine_elapsed_ms'],'extraction_wall_seconds':technical['wall_elapsed_seconds'],
  'svg':f'{v}-extraction.svg','mask':f'{v}-actual-mask.png','mask_array':f'{v}-actual-mask.npy','render':f'{v}-svg-render.png','comparison':f'{v}-comparison-global.png',
  'crop_metadata':[{'region':'head','xywh':[260,190,360,245],'comparison_scale':2,'additional_original_mask_scale':3,'resampling':'NEAREST'},{'region':'feet','xywh':[65,1020,870,190],'scale':1,'resampling':'NEAREST','note':'Contexto diagnóstico limitado; extremos completos revisados en global.'},{'region':'wing-root','xywh':[470,480,260,230],'scale':2,'resampling':'NEAREST'}],
  'inspection_note':'Vistas comparativas en columnas original / máscara / render. Cabeza ampliada confirma ojo blanco y fosa sólida. Garras legibles; raíces alares y membranas conservadas, sin atribuir líneas anatómicas abiertas a pérdidas de extracción. Vista global retomada antes del dictamen.',
  'matrix':[{'requirement':'Fantasía épica, cuerpo completo y cuatro patas, dos alas, cuernos y cola','status':'CUMPLE','evidence':f'{v}-comparison-global.png'},{'requirement':'1:1 sin cortes intencionales','status':'CUMPLE','evidence':f'{v}-pixels.json'},{'requirement':'Técnica básica uniforme / avanzada jerarquizada, según variante','status':'CUMPLE visualmente en alcance inspeccionado','evidence':f'dragon-{v}-original.png'},{'requirement':'Cavidades huecas','status':'INCUMPLE fosa nasal; ojo conserva interior blanco','evidence':f'{v}-comparison-head.png'},{'requirement':'RGB exacto','status':'INCUMPLE','evidence':f'{v}-pixel-samples.json'},{'requirement':'Extracción estática original/máscara/render','status':'COMPROBADA con observaciones','evidence':f'{v}-comparison-global.png'},{'requirement':'Repetibilidad determinista de extracción','status':'CUMPLE en dos ejecuciones, SVG y máscara iguales','evidence':'determinism.json'}],
  'findings':findings,'coloring':'NO SOLICITADO / NO VERIFICADO','animation':'NO SOLICITADA / NO VERIFICADA','videoscribe':'NO CERTIFICADO',
 }
 results.append(entry)
record={'campaign':brief['campaign'],'task':'P05','brief':'brief.json','results':results,'generations':'generations.json','tools':'tools.json','consumption':brief['budget'],'release_state':'RC sin promoción ni aprobación funcional por esta ejecución','human_decision':'Presupuesto agotado: autorizar corrección o resolver alcance/excepción. La aceptación de riesgo no modifica estos dictámenes.'}
(P/'result.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# P05 · Dragón épico en ambas variantes','',brief['request'],'','Se generaron dos candidatos independientes, básica y avanzada, con igual pose y encuadre. Ambos son 1254 × 1254, 1:1, opacos, sin adaptación de lienzo. Los originales del proveedor permanecen intactos y las copias candidatas conservan sus hashes.','',
'**Decisión: ambos candidatos NO CONFORMES y rechazados para entrega conforme.** La fosa nasal aparece sólida y la tinta/fondo no cumplen RGB exacto. Son incumplimientos normativos confirmados; la utilidad de lectura estática se conserva. No se infiere gravedad MAYOR de la sola obligación.','',
'| Variante | Original estático | Extracción estática | Tiempo motor | Márgenes I/S/D/Inf |','| --- | --- | --- | --- | --- |']
for r in results:
 m=r['format']['margins_measured_px'];lines.append(f"| {r['variant']} | APTO CON OBSERVACIONES | APTO CON OBSERVACIONES | {r['engine_elapsed_ms']/1000:.3f} s | {m['left']}/{m['top']}/{m['right']}/{m['bottom']} px |")
lines += ['', 'Original → máscara real → SVG renderizado se compararon globalmente a 627 px por lado y con recortes deterministas de cabeza, patas/garras y raíz alar. La silueta, expresión, alas, cuatro patas, cola y cuernos permanecen legibles. Hay pequeñas irregularidades de uniones y grosor en el render. No se observaron pérdidas esenciales a la escala declarada. Las líneas anatómicas abiertas de la raíz del ala básica ya existen en el original; no se atribuyen al motor.', '',
'El objetivo experimental de margen exterior era 63 px. Hay márgenes laterales estrechos, pero no cortes observados; no se aplica un rechazo por umbral de margen. Las mediciones RGB muestran cero píxeles #FF00FF en ambos originales; la mediana diagnóstica de núcleos de tinta es [251,6,223] en básica y [251,9,220] en avanzada. El fondo es mayoritariamente casi blanco, con numerosos píxeles [254,254,254]. No se reduce esta desviación a antialiasing de bordes.', '',
'El motor existente se ejecutó con TraceOptions(layer="strokes", ink_mode="magenta") y el resto de opciones actuales sin ajustar por sujeto. Se conservan configuración completa, versiones y hashes en environment.json; máscaras reales, SVG intactos, informes y render Chromium 158.0.8127.89. Una segunda ejecución reprodujo exactamente SVG y máscara de cada variante. No se realizaron coloreado, animación ni pruebas de VideoScribe.', '',
'Consumo real: **2 iniciales, 0 correcciones, 2 llamadas totales**. Ambas generaciones terminaron correctamente, sin bloqueos del proveedor. Hubo dos errores de acceso a fs en el renderizador antes de usar file URI; tools.json los conserva. No se utilizaron como motivo para nuevas generaciones. Quedan **0 correcciones disponibles** según el mandato.', '',
'Corrección mínima pendiente: devolver blanco visible a la fosa nasal y corregir paleta exacta sin alterar la geometría; después revalidar. Requiere decisión del Owner sobre presupuesto o alcance. Los candidatos se conservan como evidencia y no se presentan como entregas conformes. La aceptación de riesgo no acredita conformidad ni cambia los dictámenes.', '',
'Artefactos principales: dragon-basic-original.png, dragon-advanced-original.png, copias *-candidate.png, prompts por variante y peticiones exactas en generations.json. Los resultados individuales, matriz breve, incidencias, cajas/escalas y rutas para galería están en result.json. environment.json, *-technical.json, *-engine-report.json, *-pixels.json, *-pixel-samples.json y determinism.json contienen la evidencia reutilizable. Comparativas: *-comparison-global.png y *-comparison-head/feet/wing-root.png.', '',
'Versiones verificadas: formatos-boceto 0.1.0; trazostudio-magenta 1.0.0-rc.1; validacion-boceto 0.1.1. Estado RC conservado, sin aprobación funcional autodeclarada.', '']
(P/'report.md').write_text('\n'.join(lines),encoding='utf-8')
# Final manifest excludes itself; every artifact is preserved independently.
manifest={str(f.relative_to(P)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(P.rglob('*')) if f.is_file() and f.name!='manifest.sha256.json'}
(P/'manifest.sha256.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps({'report':str(P/'report.md'),'result':str(P/'result.json'),'files':len(manifest),'generation_calls':2,'correction_calls':0},ensure_ascii=False))
