"""Freeze protocol and 24 exact requests. Never invokes a generator."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,random,itertools,csv,subprocess
O=Path(__file__).resolve().parent;R=O.parents[2]
C0=R/'.agents/skills/trazostudio-magenta'
C1=R/'output/validation/TS-DB-MAGENTA-CONTRACT-IMPLEMENTATION-001/trazostudio-magenta-c1-experimental'
REF=R/'output/validation/TS-DB-MAGENTA-REFERENCES-IMPLEMENTATION-001'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def snapshot():
 out={}
 for name in ['svg_generator','studio','tests','.agents','.codex','output/baselines','output/imagegen','output/validation']:
  for p in (R/name).rglob('*'):
   if p.is_file() and O not in p.parents and '__pycache__' not in p.parts:out[p.relative_to(R).as_posix()]=sha(p)
 return out
def verify_manifest(folder):
 n=0
 for line in (folder/'manifest.sha256').read_text(encoding='utf-8').splitlines():
  h,p=line.split('  ',1);assert sha(folder/p)==h,(folder,p);n+=1
 return n
if __name__=='__main__':
 assert not (O/'frozen-manifest.sha256').exists(),'Frozen experiment cannot be overwritten'
 for d in ['frozen/prompts','frozen/contracts/C0','frozen/contracts/C1','frozen/original-references','calls','blind','reviews','processing']:(O/d).mkdir(parents=True,exist_ok=True)
 dump(O/'protected-before.json',snapshot());(O/'head-before.txt').write_text(subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True))
 manifest_checks={'C1_files':verify_manifest(C1),'original_reference_library_files':verify_manifest(REF)}
 provenance=json.loads((C1/'references/provenance.json').read_text())
 for name,h in provenance['production_c0'].items():assert sha(C0/('' if name=='SKILL.md' else 'references')/name)==h,('C0 drift',name)
 for label,folder in [('C0',C0),('C1',C1)]:
  for name in ['common-prompt.md','basic-variant.md','advanced-variant.md','validation.md']:(O/'frozen/contracts'/label/name).write_bytes((folder/'references'/name).read_bytes())
  (O/'frozen/contracts'/label/'SKILL.md').write_bytes((folder/'SKILL.md').read_bytes())
 whitelist=[]
 for v in ['basic','advanced']:
  source=REF/f'positive/positive-{v}.png';dest=O/f'frozen/original-references/positive-{v}.png';dest.write_bytes(source.read_bytes())
  whitelist.append({'variant':v,'path':dest.relative_to(O).as_posix(),'sha256':sha(dest),'source':source.relative_to(R).as_posix(),'function':'original experimental-1 positive technical reference; same bytes in C0-R1 and C1-R1','legacy_reservation':'Original teeth white-core size reservation preserved; no modification.'})
 dump(O/'frozen/reference-allowlist.json',{'selection':'EXTERNAL explicit whitelist; candidate C1 index NOT used','references':whitelist,'forbidden':['positive-basic-experimental-v2.png','all diagnostic images','all new C1 basic assets']})
 manifest_checks['C0_matches_accepted_provenance']=True;dump(O/'frozen/source-verification.json',manifest_checks)
 subjects=[{'id':'DRUID','subject':'an elderly Celtic druid with a long beard, a tunic and a wooden staff, in Disney style','framing':'full body','pose':'natural and simple standing pose, holding the wooden staff','expression':'neutral'}, {'id':'DALMATIAN','subject':'a Dalmatian dog in Disney animation style','framing':'full body','pose':'natural and simple posture','expression':'neutral'}, {'id':'LION','subject':'a roaring lion in Disney animation style','framing':'full body','pose':'natural and simple posture','expression':'roaring, with an open mouth'}]
 dump(O/'frozen/subjects.json',subjects)
 features={'common':['One recognizable full-body requested character, requested style/pose/expression; no unintentional crop of required extrema','Visible eyes/pupils, nose/nostril indication and brows/eye expression appropriate to the subject; record visibility and uncertainty, never presume an unseen hollow interior','An essential missing feature is FAIL; genuine occlusion may be NO APLICA only with reason, not a way to excuse omission'], 'DRUID':['Elderly Celtic druid, long beard, tunic, wooden staff held, neutral expression','Visible face, nose, readable eye expression; tunic, beard and staff bounded surfaces remain white; no dark hair/beard mass','Full figure including staff extrema; closed mouth may be a line; no invented mouth opening required'], 'DALMATIAN':['Recognizable Dalmatian dog with outlined coat spots, ears, muzzle/nose, tail and anatomically coherent visible legs/paws','Coat spots are REGION, never MARK even if small; visible pupil and nostril indications assessed separately','Neutral expression; no open mouth or teeth required unless visible; count any unrequested open mouth as fidelity deviation'], 'LION':['Recognizable full-body lion, mane, visible body/limbs/paws/tail and roaring expression','Open mouth cavity, visible teeth and tongue required and separately delineated with white interiors','Do not substitute closed-mouth line for roar; pupils/nostrils assessed wherever visible; mane is not a solid ink mass']}
 dump(O/'frozen/essential-features.json',features)
 rubric='''# Rúbricas congeladas

Estados por criterio: PASS / FAIL / NO APLICA / NO VERIFICADO. Clase semántica dudosa: INDETERMINADO, no éxito. Dos evaluadores independientes, condiciones ocultas; conservan desacuerdos. Se evalúa cada primera imagen, no la mejor. Rasgo exigido ausente=FAIL, no NO APLICA. Ciego práctico, la geometría puede sugerir condición. Revisar resolución nativa y vista común 512×512 proporcional (sin modificar original).

## C0 histórico

Pupilas y aperturas de fosas huecas, con centro blanco visible. Cavidad abierta, dientes y lengua blancos y delimitados cuando requeridos/visibles. Toda superficie representada delimitada queda blanca: manchas/pelo/ropa/accesorios incluidos. Ningún punto/disco sólido semántico permitido. Una línea intencional (ceja simple, pliegue o boca realmente cerrada) no es por sí sola una superficie rellena ni obliga a inventar una cavidad; una ceja de banda delineada necesita blanco y una cuña sólida falla. Básica: anchura uniforme de líneas y fronteras. Avanzada: jerarquía legible exterior/estructura/detalle donde existan esas funciones. Sin sombras, hachurado, degradados ni texturas densas. Sin fusiones/roturas que borren huecos o rasgos requeridos.

## C1 experimental (misma rúbrica para TODAS las imágenes)

STROKE: recorrido y grosor; básica uniforme, avanzada jerárquica. REGION: superficie/cavidad potencialmente coloreable, frontera cerrada e interior blanco, compartimentos requeridos. MARK: acento compacto deliberadamente no coloreable, solo básica, opcional: punto/disco simple local, incluida pupila/fosa icónica. No elipses alargadas, blobs, cuñas, grandes superficies ni acumulaciones tonales; blanco legible alrededor de pupila dentro de ojo delineado. No reclasificar manchas de dálmata, melena, barba, cavidades, dientes, lengua, ropa o iris coloreable como MARK por ser pequeños. Ceja lineal preferida, boca cerrada lineal permitida; boca requerida abierta sigue hueca. Avanzada mantiene pupilas/fosas huecas y no admite MARK sólidos. No hay umbrales universales de compactación/tamaño/d-w. Clasificar por función/contexto, no por número de paths. Marcas observadas se cuentan individualmente como admisible/inadmisible/indeterminada; si no se pueden contar, registrar rango y razón, sin falsa precisión.

## Calidad funcional común

Fidelidad de sujeto/estilo/anatomía/pose/expresión, rasgos esenciales y márgenes/extremos; legibilidad a tamaño nativo y vista 512. Registrar grosor por segmentos, densidad y fusiones. Ausencia de composición de lámina, filas, viñetas, motivos flotantes o un personaje extra arrastrados por referencias. Gravedad: ausente, menor (local, no impide reconocer petición), grave (cambia identificación/anatomía esencial/encuadre o copia lámina de forma dominante). Apariencia de similitud no prueba causalidad. Registrar ubicación y explicación, no solo una nota global. Los puntos de antialias no son MARK semánticos.

RGB exacto, blanco, opacidad y dimensiones se miden por separado de la conformidad visual. No confundir PASS visual con exactitud cromática. Original→máscara→SVG se evalúa en fase técnica posterior con perfil fijo: supervivencia/forma/posición de MARK y conservación de REGION, defectos originales vs posteriores a máscara. SVG válido, número de paths o regiones minúsculas no acreditan fidelidad. Toda tinta original debe protegerse en su propio mapa. No certificar coloreado E2E ni animación no ejecutados.

## Síntesis por imagen

c0_graphic y c1_graphic requieren PASS en todos los criterios gráficos aplicables, incluidas reglas de variante y ausencia de roturas/fusiones relevantes; NO VERIFICADO o INDETERMINADO impide PASS. functional_graphic es separado (fidelidad, legibilidad, regiones requeridas y efectos adversos); color técnico no se absorbe en esas notas. Una mejora solo al pasar de rúbrica C0 a C1 se llama admisibilidad, no mejora demostrada de forma. La unidad analítica es la imagen/llamada; ojos, regiones y píxeles no son repeticiones independientes.
'''
 (O/'frozen/rubrics.md').write_text(rubric,encoding='utf-8')
 protocol='''# MAGENTA-FACTORIAL-PILOT-001 — protocolo congelado

24 peticiones máximas = 3 sujetos × 2 variantes × 4 condiciones × 1 repetición. C0-R0 original sin imagen; C0-R1 original con PNG positivo ORIGINAL; C1-R0 revisado sin imagen; C1-R1 revisado con el MISMO PNG original que C0-R1 para esa variante. Selección externa por reference-allowlist.json; jamás usar el índice C1 ni la básica nueva. Los textos son common+dos saltos+variante, mismos parámetros de sujeto y bytes idénticos entre R0/R1 de cada contrato/estrato. Sin sufijos específicos de referencia ni correcciones.

La capacidad declarada es image_gen.imagegen: prompt, transparent_background, referenced_image_paths, num_last_images_to_include. Se usará el mismo proveedor/herramienta, fondo no transparente, rutas explícitas solo en R1 y omisión de ambos selectores en R0. Modelo interno, semilla, calidad, resolución nativa, peso/rol de referencia y temperatura no expuestos: DESCONOCIDOS/no controlados. La interfaz permite entrada de imagen, pero no un selector separado de referencia técnica frente a edición. Se estudia como condicionamiento visual experimental; su compatibilidad se juzga con las primeras peticiones planificadas, sin llamada exploratoria. Si solo edita la lámina o la reproduce de forma dominante impidiendo el sujeto, se detiene por incompatibilidad/efecto grave. No se afirma control independiente de rol.

Un contexto de agente nuevo fork_turns=none por petición, genérico default y sin heredar este hilo. Solo puede leer el prompt congelado, metadatos de esa petición, instrucciones generales de imagen y el único PNG ORIGINAL si R1 (inspección requerida por herramienta). R0 no ve imágenes de referencia ni otras salidas. Ningún contexto generativo lee diagnósticos, assets nuevos, C1 index ni instrucciones de especialistas. La visibilidad de nombres en el catálogo global no equivale a carga de contenido; se auditan lecturas y argumentos reales. No se modifica ningún skill ni agente.

Orden reproducible con semilla de planificación 2026120101, seis bloques sujeto/variante barajados y órdenes de celdas balanceados por rotaciones. El primer bloque comienza con R1 para evaluar pronto compatibilidad utilizando una de las 24 peticiones, no una extra. Tras esa primera salida y control de parada podrán coexistir como máximo tres llamadas planificadas. El orden de lanzamiento se respeta; los tiempos de finalización pueden variar. Los prompts/orden/rúbricas se sellan antes de cualquier envío y no cambian tras observar imágenes.

## Presupuesto y parada

Una única llamada por petición, cero autocorrecciones, sustituciones, recoloreados o llamadas exploratorias. Se reservan IDs antes de lanzar; como máximo 24 reservas y 24 envíos. Error/bloqueo enviado o envío de estado ambiguo consume una llamada; se conserva y no se reemplaza. Fallo inequívoco anterior a envío se registra, no se reintenta automáticamente. Si devuelve varias imágenes se conservan todas y se evalúa la primera en orden de respuesta.

Parar nuevos lanzamientos al detectar mecanismo de referencia incompatible, copia dominante de lámina que suplante al sujeto, otra transferencia grave que haga imposible continuar la intervención, falta de acceso/control que invalide el presupuesto/aislamiento o petición del Owner. No cambiar proveedor, adaptar prompts o rescatar celdas. Capturar las respuestas de llamadas ya enviadas al constatar parada, sin lanzar otras; registrar su estado como en vuelo al decidir. Defectos gráficos ordinarios (pupilas rellenas, grosor, margen local) son resultados a evaluar, no razón para seleccionar sujetos favorables ni regenerar.

## Dictamen de viabilidad predefinido

NO VIABLE si se demuestra incompatibilidad o efecto adverso grave que impide continuar bajo el protocolo. VIABLE si las 24 peticiones producen primeras imágenes evaluables, las cuatro condiciones son ejecutables en los seis estratos sin parada grave, el procesamiento fijo es ejecutable y al menos una imagen C1 básica ofrece un MARK admisible conservado funcionalmente sin destruir REGION requerida. Es un criterio operativo de este piloto, no umbral universal ni demostración de eficacia. INCONCLUSO si falta evidencia para decidir (pérdidas, ausencia de MARK C1 básico, desacuerdos materiales o límites técnicos no resueltos), salvo incompatibilidad grave ya acreditada. Se informa también la viabilidad de ejecución y la de MARK por separado.

Se publican 24 posiciones, incluidos no enviados/fallos; disponibilidad por condición, éxitos/6 planificadas y éxitos/imágenes evaluables, sin ocultar pérdidas. Comparaciones C1−C0 con R fijo, R1−R0 con contrato fijo e interacción; desagregación por sujeto/variante. n=1 por estrato/celda es descriptivo: no demuestra superioridad, generalización ni causalidad de un motivo aislado. No iniciar 72 llamadas adicionales ni prueba con nuevas referencias.

## Evaluación y motor

Dos evaluadores nuevos independientes reciben IDs neutrales, sujeto/variante, rasgos esenciales y las tres rúbricas, no prompts, condiciones, imágenes de referencia ni orden generativo. Cada uno registra dictámenes y MARK; discrepancias se conservan y se adjudican sin nuevas generaciones. La evaluación técnica se hace sobre todas las primeras imágenes disponibles: motor actual, perfil íntegro SKETCH-EXTRACTION-BASELINE-001, sin ajustes por sujeto/condición. Guardar original byte a byte, máscara real, SVG intacto, preview, segmentación original, permisos y diagnóstico geométrico extraído mediante copia magenta de color únicamente. Anotar errores en vez de desarrollar otro extractor. Coloreado E2E y animación permanecen no verificados si no se ejecutan.

El propietario evalúa el expediente antes de autorizar otra etapa. La aprobación técnica anterior del candidato no es aceptación funcional ni resultado generativo.
'''
 (O/'frozen/protocol.md').write_text(protocol,encoding='utf-8')
 rng=random.Random(2026120101);strata=list(itertools.product(subjects,['basic','advanced']));rng.shuffle(strata)
 cells=['C0-R1','C1-R0','C0-R0','C1-R1'];orders=[cells[i:]+cells[:i] for i in [0,1,2,3,1,3]];rng.shuffle(orders)
 # Pin the first planned call to a reference condition, before any outcomes exist.
 first=orders[0];k=next(i for i,x in enumerate(first) if x.endswith('R1'));orders[0]=first[k:]+first[:k]
 rows=[]
 for block,((s,v),order) in enumerate(zip(strata,orders),1):
  for condition in order:
   n=len(rows)+1;id=f'FP-{n:02d}';contract=condition[:2];ref=condition.endswith('R1')
   base=O/'frozen/contracts'/contract
   text=(base/'common-prompt.md').read_text(encoding='utf-8').strip()+'\n\n'+(base/(v+'-variant.md')).read_text(encoding='utf-8').strip()+'\n'
   for k,val in {'SUBJECT':s['subject'],'FRAMING':s['framing'],'POSE':s['pose'],'EXPRESSION':s['expression'],'ASPECT_RATIO':'1:1'}.items():text=text.replace('['+k+']',val)
   assert not any('['+k+']' in text for k in ['SUBJECT','FRAMING','POSE','EXPRESSION','ASPECT_RATIO'])
   p=O/f'frozen/prompts/{id}.txt';p.write_text(text,encoding='utf-8')
   row={'id':id,'order':n,'block':block,'subject':s['id'],'variant':v,'condition':condition,'prompt':p.relative_to(O).as_posix(),'prompt_sha256':sha(p),'reference':f'frozen/original-references/positive-{v}.png' if ref else None,'reference_sha256':sha(O/f'frozen/original-references/positive-{v}.png') if ref else None,'transparent_background':False,'repetition':1}
   (O/'calls'/id).mkdir();dump(O/'calls'/id/'request.json',row);rows.append(row)
 for s,v in strata:
  for contract in ['C0','C1']:
   pair=[r for r in rows if r['subject']==s['id'] and r['variant']==v and r['condition'].startswith(contract)]
   assert len(pair)==2 and pair[0]['prompt_sha256']==pair[1]['prompt_sha256']
 dump(O/'frozen/matrix.json',rows)
 with (O/'frozen/matrix.csv').open('w',encoding='utf-8',newline='') as stream:
  w=csv.DictWriter(stream,rows[0].keys());w.writeheader();w.writerows(rows)
 dump(O/'frozen/capabilities.json',{'tool':'image_gen.imagegen','declared_parameters':['prompt','transparent_background','referenced_image_paths','num_last_images_to_include'],'provider_switching':False,'internal_model':'not exposed','seed':'not exposed','native_size':'not exposed','reference_role_control':'not exposed; empirical compatibility pending','context_isolation':'fresh default agent per request, fork_turns=none','declared_interface_only':'No generative probe made','frozen_at_utc':datetime.now(timezone.utc).isoformat()})
 files=sorted(p for p in (O/'frozen').rglob('*') if p.is_file())
 (O/'frozen-manifest.sha256').write_text(''.join(sha(p)+'  '+p.relative_to(O).as_posix()+'\n' for p in files),encoding='utf-8')
 dump(O/'call-ledger.json',{'max_absolute':24,'reserved':[],'completed':[],'stop':None})
 print(json.dumps({'frozen_files':len(files),'requests':len(rows),'first_request':rows[0],'source_checks':manifest_checks,'frozen_manifest_sha256':sha(O/'frozen-manifest.sha256')},ensure_ascii=False))
