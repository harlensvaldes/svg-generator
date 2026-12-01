"""Package the candidate, verify a stdlib-only extracted copy, preserve prestate."""
from pathlib import Path
import json,hashlib,subprocess,sys,zipfile,tempfile,os,csv,re,importlib.metadata
from prepare import O,R,C,inventory,sha,dump
def write(p,t):p.write_text(t.strip()+'\n',encoding='utf-8')
def manifest(folder):
 files=sorted(p for p in folder.rglob('*') if p.is_file() and p!=folder/'manifest.sha256' and '__pycache__' not in p.parts)
 write(folder/'manifest.sha256','\n'.join(sha(p)+'  '+p.relative_to(folder).as_posix() for p in files))
 return files
def runverify(folder,pixels=False):
 args=[sys.executable,'-B']+([] if pixels else ['-S'])+[str(folder/'scripts/verify.py')]+(['--pixels'] if pixels else [])
 return json.loads(subprocess.check_output(args,cwd=folder,env={**os.environ,'PYTHONPATH':''}).decode('utf-8'))
engine=json.loads((O/'engine-results.json').read_text());repro=json.loads((O/'reproducibility.json').read_text());assert all(repro.values())
config=json.loads((O/'engine-configuration.json').read_text());assert all(e['equal'] for e in config['baseline_source_comparison'].values())
design=R/'output/validation/TS-DB-MAGENTA-CONTRACT-REVISION-001/MAGENTA-CONTRACT-REVISION-DESIGN-001.md'
blocks=re.findall('`'*3+'text\n(.*?)\n'+'`'*3,design.read_text(encoding='utf-8'),re.S)
assert len(blocks)==3
for name,b in zip(['common-prompt.md','basic-variant.md','advanced-variant.md'],blocks):assert (C/'references'/name).read_text(encoding='utf-8')==b+'\n'
visual={'positive':'Native 1024 and reduced 512 inspected; isolated marks readable, pupil surrounded by white, uniform strokes, no solid REGION. Six MARK are intentional; open mouth retains teeth/tongue white compartments.','diagnostics':'All three native PNG sheets inspected. Correct/violation columns legible, magenta-only vector labels, conditional basic-only MARK label, no crop observed. Never generative references.','extraction':'P11/P12/P13 black previews and region maps inspected. Features and compartment readability retained locally, with edge/connection differences; exact shape identity not claimed.','white_core':'11 exact-white 5x5 probes; enlarged new teeth each 1469 exact-white pixels, maximum inscribed white distance 16.6433 px on native raster. Not a universal threshold.','limitations':'No characters, image generation, E2E paint export or VideoScribe test. Independent review did not inspect images; visual review here is local.'}
dump(O/'visual-review.json',visual)
write(O/'independent-review.md','''# Revisión independiente de solo lectura

Revisor aislado review_c1_candidate, sin modificaciones ni generación. Confirmó igualdad exacta de módulos con diseño, reconstrucción en memoria idéntica de seis SVG, verificador estándar y --pixels sin hallazgos importantes. Comprobó permisos de variante, índice positivo y portabilidad documental. Casos de lectura: pupila básica coloreable→REGION; pupila avanzada sólida→contradicción material; puntos básicos usados como sombra→prohibidos. Son inferencias de instrucciones, no comportamiento generativo demostrado.

Hallazgo menor: el README inicial anunciaba seis exportaciones; el flujo implementa cuatro. El responsable corrigió el README para describir P13 y tres diagnósticos; su texto final se verifica después de la corrección. Los rasteres de maestros son recortes de evaluación externos al candidato. El revisor no inspeccionó visualmente las láminas ni repitió extracción. El manifiesto se agregó después de esta revisión y se verifica por separado al empaquetar. No implica aprobación del arquitecto ni funcional del candidato.
''')
assert 'seis positivos/diagnósticos' not in (C/'README.md').read_text(encoding='utf-8')
write(C/'references/verification-summary.md','''# Evidencia técnica local del candidato

Diez assets nuevos construidos determinísticamente: seis SVG y cuatro PNG. Dos assets avanzados históricos copiados por hash, sin reconstrucción. Seis SVG reconstruidos y cuatro PNG reexportados idénticos en el mismo entorno; no se promete identidad entre navegadores/plataformas.

Verificación local: referencias documentales resueltas; módulos COMMON/BASIC/ADVANCED idénticos al diseño aceptado; índice con dos PNG positivos por variante y cero diagnósticos. Anchura básica 8; separación mínima muestreada 28 en P11 y 24 en P12/P13 (objetivos de estos assets, no reglas universales). Paleta SVG magenta/blanco; cuatro PNG nuevos RGB opacos con antialias. Once sondas blancas 5×5 y seis núcleos MARK 5×5 comprobados.

Motor existente con perfil magenta de SKETCH-EXTRACTION-BASELINE-001, sin cambios: P11 12 paths y 1→1 región; P12 11 paths y 10→10; P13 23 paths y 11→11. Máscara y SVG repetibles en dos ejecuciones por entrada. Toda tinta de cada imagen queda protegida por su propio mapa. Coloreado E2E y animación no probados. La copia avanzada no se reevalúa; conserva la evidencia/reserva histórica.

Las formas de borde cambian después de extraer. En P13, 551 píxeles de la máscara original no están en la reconstrucción y 329 píxeles originalmente de tinta serían editables si esta se utilizara como nueva fuente. Se conserva el original como fuente de coloreado. Los centros MARK sobreviven como tinta protegida; ello no certifica anatomía, formas completas ni eficacia generativa.

Paquete comprobado tras extracción del ZIP en copia temporal con Python -S, sin librerías de TrazoStudio: reconstrucción SVG e índice y verificación documental/hash. El expediente externo conserva evidencia detallada, mientras este paquete permite interpretar instrucciones y utilizar PNG sin ese expediente.

Estado: experimental, no aprobado funcionalmente; arquitecto y Owner pendientes. Cero llamadas generativas. Futura viabilidad en operación independiente, máximo 24 llamadas iniciales; el paquete no activa esa batería.
''')
# Add one internal link so the standalone ZIP exposes the evidence limits.
readme=(C/'README.md').read_text(encoding='utf-8')
if '[resumen de verificación]' not in readme:
 write(C/'README.md',readme+'\n[Resumen de verificación](references/verification-summary.md).\n')
candidate_files=manifest(C)
verification=runverify(C,True);dump(O/'verification.json',verification)
dump(O/'environment.json',{'python':sys.version,'packages':{p:importlib.metadata.version(p) for p in ['Pillow','numpy','scipy','scikit-image']},'renderer':json.loads((O/'rasterizer.json').read_text())})
z=O/'trazostudio-magenta-c1-experimental.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as out:
 for p in [*candidate_files,C/'manifest.sha256']:out.write(p,C.name+'/'+p.relative_to(C).as_posix())
with zipfile.ZipFile(z) as archive:
 assert archive.testzip() is None
 for p in candidate_files:assert hashlib.sha256(archive.read(C.name+'/'+p.relative_to(C).as_posix())).hexdigest()==sha(p)
 # Extract only this known package, into a contained temporary workspace.
 with tempfile.TemporaryDirectory(prefix='portable-smoke-',dir=O) as tmp:
  base=Path(tmp).resolve();assert O in base.parents
  for name in archive.namelist():
   target=(base/name).resolve();assert base in target.parents
  archive.extractall(base);copy=base/C.name
  check1=runverify(copy)
  subprocess.check_output([sys.executable,'-S','-B',str(copy/'scripts/build.py')],cwd=copy,env={**os.environ,'PYTHONPATH':''})
  check2=runverify(copy)
  assert check2['documentary']['manifest_files_checked']==len(candidate_files)
  dump(O/'portable-smoke.json',{'status':'PASS','python_flags':['-S','-B'],'third_party_packages_required':False,'TrazoStudio_imported':False,'archive_member_sha256_equal':len(candidate_files),'before':check1['documentary'],'after_stdlib_rebuild':check2['documentary'],'png_rerender_in_smoke':False,'raster_repeat_evidence':'reproducibility.json'})
write(O/'trazostudio-magenta-c1-experimental.zip.sha256',sha(z)+'  '+z.name)
catalog=json.loads((C/'asset-catalog.json').read_text())
with (O/'inventory.csv').open('w',encoding='utf-8',newline='') as stream:
 w=csv.writer(stream);w.writerow(['path','role','variant','dimensions','sha256']);w.writerows([e['path'],e['role'],e['variant'],'x'.join(map(str,e['dimensions'])),e['sha256']] for e in catalog['assets'])
old=json.loads((O/'protected-before.json').read_text());now=inventory();changed=[p for p,h in old.items() if now.get(p)!=h];new=[p for p in now if p not in old]
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert head==(O/'head-before.txt').read_text().strip();assert not changed,changed
dump(O/'integrity-final.json',{'protected_files':len(old),'changed_or_missing':changed,'new_in_protected_roots':new,'head_unchanged':True,'status':'PASS','scope':'Named source/skills/tests/baseline/imagegen/previous-validation roots; not every disk file. Current operation excluded.'})
report=['# MAGENTA-CONTRACT-IMPLEMENTATION-001','', 'TS-DB-MAGENTA-CONTRACT-IMPLEMENTATION-001 · 1 de diciembre de 2026.','',
'Candidato experimental construido y empaquetado. Verificación técnica local y portabilidad documental comprobadas; **no aprobado funcionalmente**, eficacia generativa no evaluada, evaluación del arquitecto y decisión del Owner pendientes. Cero llamadas generativas; factorial no ejecutado.','',
'## Candidato e inventario','',
'[ZIP independiente del candidato](trazostudio-magenta-c1-experimental.zip) · [SHA-256 del ZIP](trazostudio-magenta-c1-experimental.zip.sha256) · [SKILL.md](trazostudio-magenta-c1-experimental/SKILL.md) · [README](trazostudio-magenta-c1-experimental/README.md) · [galería](trazostudio-magenta-c1-experimental/previews.html) · [índice positivo](trazostudio-magenta-c1-experimental/generator-index.json) · [inventario CSV](inventory.csv).','',
'El ZIP incluye únicamente la carpeta independiente del candidato: instrucciones, tres módulos completos, clases, validación, comparación C0/C1, guía diagnóstica, procedencia, resumen de límites, assets, catálogo, índice, scripts reproducibles y manifiesto. No requiere checkout, motor, API ni rutas de este equipo para interpretar instrucciones o utilizar sus PNG. No se instaló en .agents ni sustituyó producción.','',
'Diez assets nuevos: P11/P12 maestros básicos, P13 composición SVG/PNG y D11/D12/D13 diagnósticos SVG/PNG. Dos copias avanzadas históricas SVG/PNG se incluyen además para portabilidad, sin modificación ni nueva aprobación. La reserva histórica de dientes permanece en provenance.json; no se reescribe el expediente anterior.','',
'| Archivo | Función / variante | Dimensiones |','|---|---|---|']
for e in catalog['assets']:report.append(f"|[{e['path']}](trazostudio-magenta-c1-experimental/{e['path']})|{e['role']} / {e['variant']}|{' × '.join(map(str,e['dimensions']))}|")
report+=['','## Comparación documental C0/C1','',
'[Comparación portable completa](trazostudio-magenta-c1-experimental/references/comparison-c0-c1.md). C0 prohíbe rellenos en todos los rasgos. C1 mantiene REGION hueca y define MARK como acento deliberadamente no coloreable, opcional y limitado a básica; STROKE y fronteras básicas mantienen anchura uniforme. Avanzada conserva jerarquía, anatomía delimitada y ningún permiso de MARK sólido. El común define permisos condicionados en lugar de prohibir todo relleno y contradecirse después.','',
'COMMON, BASIC y ADVANCED son copias textuales exactas de los tres bloques del diseño aceptado, contrastadas mecánicamente al ensamblar y al cerrar. Las instrucciones operativas y la validación del candidato aplican la misma distinción por función; no hay umbrales universales derivados de d/w. Los diagnósticos solo se leen por humanos y el índice generativo enumera dos PNG positivos explícitos con variante, función, procedencia y SHA-256. No hay carga automática.','',
'La futura batería se limita por la instrucción vigente a otra operación independiente que comenzará con máximo 24 llamadas de viabilidad. El presupuesto 96/120 del diseño no se convierte en autorización activa. No se incluye un ejecutor generativo.','',
'## Verificación de los catorce requisitos','', '| Requisito | Resultado y alcance |','|---|---|',
'|1. Validez documental|quick_validate: Skill is valid; frontmatter y ensamblaje verificables. No prueba eficacia del skill.|',
'|2. Referencias relativas|Todos los enlaces Markdown internos resueltos y contenidos en el paquete; rutas del catálogo/índice existentes.|',
'|3. Común/variantes|Tres módulos idénticos al diseño; revisión humana e independiente sin contradicción material identificada.|',
'|4. Validación|REGION, MARK y grosor se evalúan por separado; criterios visual, cromático, extracción, coloreado y animación no se confunden.|',
'|5. Avanzada|Prohíbe MARK sólidos expresamente. Referencia avanzada exacta, hueca y fuera de la biblioteca positiva básica nueva.|',
'|6. Básica|Excepción limitada a puntos/discos compactos; no superficies, manchas, cuñas, blobs alargados ni sombreado por acumulación.|',
'|7. SVG|Seis SVG nuevos y copia avanzada: XML, dimensiones/viewBox, recursos autocontenidos, IDs y elementos del subconjunto comprobados.|',
'|8. Geometría|Básica de ancho 8; MARK discos sin stroke; separación mínima muestreada P11=28, P12/P13=24; tres límites compartidos verificados. Son objetivos de asset, no reglas universales.|',
'|9. Blanco|Once sondas de blanco exacto 5×5, compartimentos y áreas verificadas; once componentes blancos cerrados en P13.|',
'|10. MARK|Seis núcleos 5×5 magenta exacto y lectura local nativa/512; centros conservados en la extracción y protegidos.|',
'|11. PNG|Cuatro nuevos y uno histórico: RGB, dimensiones correctas, alpha efectivo 255, distribución RGB y antialias registrados.|',
'|12. Reproducción|Seis SVG reconstruidos y cuatro PNG reexportados idénticos; las dos copias históricas siguieron idénticas. Misma plataforma/renderer, no garantía interplataforma.|',
'|13. Diagnósticos|Ninguna de las tres láminas SVG/PNG está en el índice generativo.|',
'|14. Portabilidad|ZIP extraído y verificado con Python -S/-B, reconstrucción de SVG/catálogo/índice y hashes sin importar TrazoStudio ni paquetes externos. PNG canónicos reutilizados en ese smoke.|','',
'Evidencia: [verification.json](verification.json), [reproducibilidad](reproducibility.json), [smoke portable](portable-smoke.json), [rasterizador](rasterizer.json), [revisión visual](visual-review.json) y [lectura independiente](independent-review.md). La revisión independiente fue documental/de scripts/medidas, no generativa ni visual. El hallazgo menor del README se corrigió antes del empaquetado.','',
'## Procesamiento determinista existente','',
'Se procesaron tres entradas nuevas: P11, P12 y P13. Los PNG de P11/P12 son recortes superiores/inferiores a escala 1 de P13; los subárboles SVG de la composición se comprobaron idénticos a los maestros. No se presentan esos recortes como rasterizaciones independientes del SVG maestro. Se conservan original.svg/png, máscara real PNG/NPY, dos informes de extracción, SVG negro intacto, previsualizaciones, mapas y permisos de segmentación en processing/.','',
'Se utilizó convert_image con el perfil íntegro magenta de SKETCH-EXTRACTION-BASELINE-001; las doce fuentes que registró esa baseline coinciden por hash. build_regions/RegionOptions() son las implementaciones locales existentes, cuyos hashes se fijan en engine-configuration.json; se conservan sus cambios locales preexistentes. No se introdujo otro algoritmo. La avanzada histórica no se repitió: no es nueva y conserva su evidencia anterior.','',
'|Entrada|Tinta máscara|Paths|Regiones original → extraído|IoU|Recall|','|---|---:|---:|---|---:|---:|']
for e in engine:report.append(f"|[{e['id']}](processing/{e['id']}/comparison.png)|{e['mask_pixels']}|{e['runs'][0]['paths']}|{e['regions_original']} → {e['regions_extracted']}|{e['iou']:.4f}|{e['recall']:.4f}|")
report+=['',
'Seis extracciones, dos por entrada, produjeron máscara y SVG idénticos por pareja. Los componentes blancos crudos mantienen también 1/10/11 antes y después; los recuentos no dependen solamente de que el cierre topológico del segmentador repare un hueco. Los diez puntos de REGION de P12 y su traslación en P13 permanecen editables; los cinco MARK de P11 y el MARK interior de P12 se conservan como tinta protegida, no editable. El interior envolvente sigue disponible y los dientes, lengua y cavidad conservan regiones separadas.','',
'El SVG del motor es negro. Para segmentar geometría reconstruida se conserva además una copia que sustituye únicamente #000000 por #FF00FF, verificada por igualdad salvo color. Es diagnóstico, no prueba de una ruta productiva de coloreado del SVG negro. [Resultados completos](engine-results.json) y [configuración/hash](engine-configuration.json).','',
'## Desviaciones, incidencias y límites','',
'No se identifica una desviación geométrica material del diseño. Se concretaron determinísticamente posiciones y curvas abiertas dentro de las envolventes autorizadas; ojo 120×88, pupila 24, dientes 72×64 y grosor 8 conservados. Letras diagnósticas vectoriales autocontenidas y sin fuentes. La composición incrusta maestros sin escalado. El nuevo tamaño blanco de dientes se mide por separado: cada uno tiene 1469 píxeles blanco exacto y distancia inscrita máxima 16.6433 px; no cambia retroactivamente la reserva de dientes anteriores.','',
'La prueba inicial preflight falló por candidato todavía inexistente y luego pasó. Una sonda de MARK inicialmente usaba coordenadas de la celda equivocada; se corrigió el verificador sin modificar geometría y se repitió la comprobación completa. El README describía seis exportaciones; se corrigió a las cuatro implementadas. No hubo errores del motor en las seis conversiones finales.','',
'La reconstrucción no es píxel a píxel idéntica: se observan ligeras diferencias de borde y unión. P13 pierde 551 píxeles de tinta frente a la máscara original. Si se usa la reconstrucción como nueva fuente, 329 píxeles originalmente de tinta quedarían editables; la protección propia de cada imagen no recupera los píxeles perdidos de otra. Toda la tinta del original sí está protegida por su propio mapa. Se preserva y utiliza ese original para coloreado; no se certifica una sustitución automática por el raster del SVG.','',
'Las medidas de separación son muestreo vectorial denso con tolerancia numérica de 0,1 unidades, no prueba analítica por intervalos. Los cuatro PNG nuevos contienen bordes suavizados, no exclusivamente dos RGB. Sus núcleos de blanco/magenta y opacidad se verifican separadamente. No se prueba equivalencia de PNG entre renderizadores, contactos/fusiones arbitrarios, reducción interna de referencias por un proveedor ni personajes completos.','',
'No se ejecutó exportación de pintura E2E ni animación en VideoScribe. La lectura independiente de casos no es prueba de conducta real de un generador. La verificación técnica del paquete no acredita eficacia generativa, aceptación funcional ni seguridad anatómica universal de MARK.','',
'## Integridad y cierre','',
f'Se conservaron {len(old)} archivos preexistentes inventariados en fuentes, tests, skills, configuración local, baselines, imagegen y evidencias anteriores; HEAD permanece igual. [Integridad final](integrity-final.json). La operación solo escribe en el expediente autorizado; los avisos Git del ignore global no sustituyen esa comparación de bytes. No se afirma inventario de todo el disco.','',
f'El manifiesto del candidato cubre {len(candidate_files)} archivos, excluyéndose a sí mismo. El ZIP contiene esa carpeta con su manifiesto; CRC y SHA-256 de miembros contrastados. El manifiesto del expediente cubre además informe, scripts de evaluación y evidencias, excluyéndose a sí mismo. El checksum lateral identifica el ZIP independiente. Los servidores locales de rasterización se detuvieron al concluir las capturas.','',
'Estado final: construcción determinista y verificación técnica local completadas con límites documentados; candidato experimental no aprobado funcionalmente. Arquitecto y Owner pendientes. Generación y factorial no ejecutados. Detenerse aquí; la futura viabilidad requiere otra operación y máximo 24 llamadas iniciales.']
write(O/'MAGENTA-CONTRACT-IMPLEMENTATION-001.md','\n'.join(report))
files=manifest(O)
# Validate both final manifests, including the independent archive.
for folder in [C,O]:
 for line in (folder/'manifest.sha256').read_text().splitlines():
  h,rel=line.split('  ',1);assert sha(folder/rel)==h
print(json.dumps({'candidate_files':len(candidate_files)+1,'expedient_files':len(files)+1,'zip_bytes':z.stat().st_size,'zip_sha256':sha(z),'protected_unchanged':len(old),'portable_smoke':'PASS','technical_verification':'PASS','functional_approval':'PENDING'}))
