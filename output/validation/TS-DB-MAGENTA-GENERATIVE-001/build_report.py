from pathlib import Path
import json,csv
O=Path(__file__).parent
def load(n):return json.loads((O/n).read_text(encoding='utf-8-sig'))
ass={f'DB-{i:03}':load(f'DB-{i:03}/assessment.json') for i in range(1,7)}
tech=load('technical-results.json'); notes=load('extraction-visual-notes.json')
finals={(x['id'],x['variant']):x for x in tech}
names=['Pistolero','Rana soldado romano','Perro dálmata','León rugiendo','Porsche 911','Druida celta anciano']
def status(x):return x.get('final_visual_verdict',x.get('final_visual_status',x.get('visual_verdict','NO VERIFICADO')))
def link(p):return str(p).replace('\\','/').split('output/validation/TS-DB-MAGENTA-GENERATIVE-001/')[-1]
ann=['# Evaluación individual de todos los candidatos','\nLas rúbricas son inspecciones visuales locales; RGB exacto y extracción tienen dictámenes separados. PASS no afirma ausencia microscópica exhaustiva de defectos. Las imágenes y llamadas bloqueadas se distinguen.\n']
for id,a in ass.items():
 candidates=a.get('candidates',[]) or [c for v in a['variants'].values() for c in v.get('candidates',[])]
 for c in candidates:
  ev=c.get('visual_evaluation',c);rub=ev.get('rubric',c.get('rubric',c.get('visual_checks',{})))
  p=link(c['path']);p=p if p.startswith('DB-') else id+'/'+p
  ann += [f"## {p}\n",f"[Imagen original]({p}) — {ev.get('visual_status',c.get('visual_verdict','NO VERIFICADO'))}\n",'| Criterio | Dictamen | Observación |','|---|---|---|']
  rows=rub if isinstance(rub,list) else [dict(check=k,**v) for k,v in rub.items()]
  for r in rows:ann.append('| '+str(r.get('check'))+' | '+str(r.get('status',r.get('rating')))+' | '+str(r.get('observation',r.get('evidence',''))).replace('|','/')+' |')
  ann.append('\n'+str(ev.get('summary',c.get('notes','')))+'\n')
(O/'EVALUACION-CANDIDATOS.md').write_text('\n'.join(ann),encoding='utf-8')
report='''# MAGENTA-GENERATIVE-TEST-001

Expediente TS-DB-MAGENTA-GENERATIVE-001 · 1 de diciembre de 2026 · Europe/Paris.

La batería ejecutó **12 llamadas iniciales y 19 correcciones: 31 llamadas, 29 imágenes conservadas y 2 bloqueos**. Hay **11 finales disponibles**: 6 PASS visual local y 5 FAIL visual; el Porsche básico no produjo imagen. Ninguno de los 29 candidatos contiene píxeles #FF00FF exactos. El detector tolerante y el motor existente sí procesaron los once finales disponibles, con reservas de fidelidad local.

La variante avanzada se ha generado y procesado por primera vez en este expediente. Se observa diferenciación entre variantes en las cinco parejas disponibles: mayor estructura interna, jerarquía visual y más paths en avanzada. Esto demuestra una diferenciación descriptiva en esta muestra, no conformidad universal ni superioridad de calidad. La avanzada conserva más fallos visuales finales. No se atribuyen las diferencias exclusivamente al skill o al aislamiento del agente.

## 1. Metodología y condiciones

Las cinco huellas del skill coinciden con MAGENTA-SKILL-TEST-001 antes de generar y permanecen intactas al cierre. Véanse [huellas iniciales](skill-hashes-before.json), [copia exacta del skill](skill-snapshot/SKILL.md) e [integridad final](integrity-final.json). La aceptación arquitectónica previa de 46/46 decisiones y 29/29 prompts se toma como antecedente de alcance textual; no se convierte en aceptación de imágenes.

Los criterios se fijaron **antes de la generación** en [methodology-before-generation.json](methodology-before-generation.json). Rúbrica: fidelidad al sujeto/estilo; encuadre/pose/expresión; tinta magenta; interiores blancos; ausencia de rellenos; pupilas/fosas huecas; boca/dientes/lengua; continuidad; márgenes/extremos; densidad/separación; uniformidad básica; jerarquía avanzada. PASS requiere superar los criterios visuales aplicables; FAIL registra un defecto observado; NO VERIFICADO identifica lo no inspeccionable y NO APLICA lo ausente. No se fijó un umbral numérico arbitrario para «margen generoso» ni para continuidad. La inspección no es una búsqueda exhaustiva de defectos subpíxel.

Se usaron tres agentes **default**, con `fork_turns=none`, dos sujetos por agente. Los registros de sesión acreditan gpt-6.1-sol, esfuerzo high, proveedor openai, CLI 0.171.0-alpha.13.2. No se seleccionó el agente dibujante-bocetos. Herramienta generativa: `image_gen.imagegen`, vía functions.exec. Parámetros expuestos: prompt, transparent_background, referenced_image_paths, num_last_images_to_include. Se enviaron prompts independientes, fondo opaco blanco, sin referencias; las correcciones fueron regeneraciones completas, no ediciones de un candidato. No hay modelo interno del generador, semilla, calidad, pasos o resolución configurables acreditados; no se infieren del nombre del modelo del agente. Resolución observada: 1254×1254.

Cada agente leyó trazostudio-magenta, common, la referencia de la variante seleccionada y validation; las instrucciones generales de generación no añadieron otro skill especializado de dibujo. No hay lecturas de formatos-boceto/SKILL.md ni dibujante-bocetos.toml en los registros auditados. Los catálogos generales y restricciones de plataforma son visibles por el entorno: no se afirma un vacío absoluto de contexto. Tampoco hubo un contexto nuevo por cada imagen; dentro de cada agente se compartió la experiencia de sus dos sujetos. [Entorno](environment.json) y [auditoría de lecturas/llamadas](isolation-audit.json).

Se recuperaron las peticiones originales en las líneas 110, 190, 272, 322, 389 y 442 de la sesión coordinadora identificada por la baseline; se eliminaron sólo las frases de coloreado, salvo la selección experimental básica/avanzada y formato 1:1 ordenados para esta batería. [Originales y procedencia](requests.json). Los defaults del skill resuelven cuerpo completo, postura natural y expresión neutra cuando la petición no concreta; rugido y perspectiva frontal de tres cuartos se conservan. No se importaron los añadidos del especialista de los prompts históricos. Por eso las poses/expresiones históricas resueltas pueden diferir, por ejemplo dálmata sentado y rana sonriente con escudo en baseline; no eran requisitos literales del usuario. Estos cambios impiden una comparación causal controlada del aislamiento.

## 2. Prompts exactos y conformidad de entrada

[PROMPTS-EXACTOS.md](PROMPTS-EXACTOS.md) contiene íntegros los 31 prompts; los JSON de argumentos y resultados están junto a cada candidato. [Auditoría raíz](prompt-audit-root.json): **31/31** conservan el bloque fijo común, sustituyen marcadores, contienen exclusivamente la variante seleccionada y no incorporan imágenes de referencia. Incluye **12 iniciales y 19 correcciones**. Las revisiones por sujeto acreditan la conservación de sujeto, estilo y parámetros de la petición. Las correcciones añaden sólo instrucciones para los defectos observados; no se cargó un nuevo skill.

No se observaron omisiones materiales del contrato común en los prompts enviados. Los defectos de tinta, huecos, márgenes y grosor descritos a continuación contradicen instrucciones presentes: se clasifican como incumplimientos **del resultado generativo**. Una plantilla conforme no garantiza que el generador cumpla. Las interpretaciones de defaults, variación de pose y sonrisa frente a neutral quedan documentadas como límites o desviaciones del resultado, sin convertirlas en defectos textuales del skill por inferencia.

## 3. Resultados finales y llamadas por petición

PASS y FAIL en esta tabla son exclusivamente visuales locales; la paleta exacta falla en todos los finales. El final seleccionado puede ser un candidato anterior al último intento.

| Sujeto | Básica | Avanzada | Llamadas básica / avanzada |
|---|---|---|---|
'''
counts=[(2,3),(2,2),(3,3),(3,3),(1,3),(3,3)]
for i,(id,a) in enumerate(ass.items()):
 vals=[]
 for v in ['basic','advanced']:
  x=finals.get((id,v));vals.append(f"[{status(a['variants'][v])}]({link(x['path'])})" if x else 'BLOQUEADO / sin imagen')
 report+=f"| {id} {names[i]} | {vals[0]} | {vals[1]} | {counts[i][0]} / {counts[i][1]} |\n"
report+='''
[EVALUACION-CANDIDATOS.md](EVALUACION-CANDIDATOS.md) recoge los doce criterios individualmente para **cada uno de los 29 candidatos**, incluidos los descartados. Los seis `DB-xxx/assessment.json` conservan evaluaciones, llamadas y razones de selección. No se presentan bloqueos sin imagen como candidatos aprobados.

## 4. Comparaciones visuales y con baseline

![Baseline, básica y avanzada: sujetos 1–3](inspection/comparison-1.png)

![Baseline, básica y avanzada: sujetos 4–6](inspection/comparison-2.png)

| Sujeto | Básica frente a baseline | Básica frente a avanzada |
|---|---|---|
| Pistolero | Más margen vertical y ojos blancos en la nueva básica; la baseline tenía pupilas rellenas y margen 5/2 px. Cambian proporciones, equipo y expresión resuelta. | Avanzada añade pliegues, costuras y accesorios con jerarquía, pero reintroduce rellenos y margen 3/3 px. Diferenciada, de peor conformidad final. |
| Rana romana | Ambas reconocibles; nueva básica simplifica armadura, cierra boca y omite escudo. Baseline sonríe y lleva escudo, elementos no exigidos literalmente. Márgenes nuevos 134/99 frente 150/140 px: no mejora en todos los ejes. | Avanzada agrega placas, remaches y bandas separadas; jerarquía perceptible. Pareja más comparable de postura, ambas PASS visual local. |
| Dálmata | Nueva básica gana margen vertical y tiene cejas huecas. Cambia de sentado a de pie, cierra boca y añade bigotes estilizados: no es una réplica ni un ensayo con pose idéntica a baseline. | Avanzada tiene patas/garras y manchas más articuladas, aunque la separación estilística es menos limpia que en rana/druida; cejas sólidas y sonrisa residual incumplen. |
| León | Ambos conservan rugido, dientes y lengua; nueva básica tiene margen vertical mayor y cejas huecas. Persiste vulnerabilidad de puntas en extracción. | Avanzada articula melena, rostro y garras con jerarquía; básica simplifica patas/melena. Diferencia visible, sin garantía de mayor fidelidad del SVG. |
| Porsche | Nueva básica no disponible; comparación básica/baseline NO VERIFICADA. Baseline se conserva intacta. | Pareja NO VERIFICADA. La avanzada sola ofrece más ruedas, frenos, habitáculo y carrocería que baseline básica, comparación descriptiva entre condiciones distintas; mantiene cuñas y poco margen. |
| Druida | Nueva básica simplifica barba/túnica y mejora márgenes; fosa sólida persiste. Baseline también tenía densidad y margen vertical escaso. | Avanzada incorpora arrugas, nudos celtas, vetas y más barba con jerarquía clara; ambas fallan por la fosa nasal. Los ornamentos aumentan densidad y vulnerabilidad de extracción. |

La diferenciación visual y técnica es suficientemente clara **para describir las cinco parejas disponibles**; no se acredita para los seis sujetos ni una separación determinista entre categorías. El criterio previo requería jerarquía visible y estructura más rica, no sólo más paths. No hay réplicas independientes por condición, semilla reproducible ni un modelo de imagen fijado, por lo que no se ofrecen significancia estadística, porcentajes de mejora causal ni garantías.

## 5. Evaluación técnica con el motor existente

Se ejecutó `svg_generator.convert_image` sin cambios, motor 0.3.0, con todas las opciones de SKETCH-EXTRACTION-BASELINE-001: ink_mode=magenta, pupils=trace, simplify_tolerance=0.65, preprocessing=none, min_path_length=0, stroke_order=proximity, sin sombras, sin ajuste de grosor. [Configuración completa y hashes de módulos](technical-configuration.json). Se verificó que los módulos coinciden con las huellas baseline. No se optimizó ningún parámetro por sujeto ni se alteraron originales. Se reutilizaron sin cambios las funciones de observación `rgb_distribution` y `process` de la evaluación baseline; los scripts nuevos de este expediente sólo orquestan medición e informe, no son herramientas de producción ni otro motor.

Una extracción por final; se reutilizó la evidencia histórica de repetibilidad sin repetir sus doce conversiones. La repetibilidad de los nuevos finales **no se ensayó**. Tiempo de extracción observado en este entorno, no benchmark comparable bajo carga controlada. Distribuciones cromáticas completas: `technical/DB-xxx/variante/rgb-distribution.csv`; máscara real, array y SVG: `run-1/ink-mask.png`, `ink-mask.npy` y `strokes.svg`. Conteo de componentes con conectividad 8; no equivale al número de paths. Márgenes medidos sobre la máscara real, orden superior/inferior/izquierda/derecha.

| Final | Dimensiones | Colores RGB | #FF00FF | Tinta máscara | Componentes 8 | Paths | Tiempo s | Márgenes px T/B/L/R |
|---|---|---:|---:|---:|---:|---:|---:|---|
'''
for x in sorted(tech,key=lambda x:(x['id'],x['variant'])):
 c=x['original'];m=x['metrics'];mar='/'.join(str(m['margins_pixels'][k]) for k in ['top','bottom','left','right'])
 report+=f"| {x['id']} {x['variant']} | {c['width']}×{c['height']} | {c['unique_rgb_colors']} | {c['magenta_exact_pixels']} | {m['mask_pixels']} | {m['mask_components_8_connected']} | {m['svg_paths']} | {m['processing_wall_seconds']:.3f} | {mar} |\n"
report+='''
El Porsche básico es el duodécimo caso planificado: dimensiones, máscara, paths, tiempo y calidad NO DISPONIBLES por bloqueo. No se inventan métricas.

**29/29 candidatos: cero magenta exacto.** Los PNG son opacos, 1:1 y tienen numerosos RGB; no sólo la paleta exacta blanco/magenta. [Conteos y colores dominantes de todos los candidatos](all-candidate-pixels-and-preservation.json), [métricas finales CSV](metrics.csv). Se distinguen variaciones cromáticas/antialiasing de rellenos semánticos: el histograma no acredita huecos anatómicos. La ausencia de #FF00FF no es incompatibilidad del detector: las once máscaras son no vacías y las once conversiones producen SVG. El contrato RGB exacto sí queda incumplido. No se normalizaron colores para ocultarlo.

| Sujeto | Paths baseline básica | Paths nueva básica | Paths avanzada | Lectura |
|---|---:|---:|---:|---|
'''
basepaths=[300,160,193,371,182,418]
for i,id in enumerate(ass):
 b=finals.get((id,'basic'));a=finals[(id,'advanced')]
 report+=f"| {id} | {basepaths[i]} | {b['metrics']['svg_paths'] if b else 'N/D'} | {a['metrics']['svg_paths']} | "+('Mayor complejidad técnica en avanzada; no equivale a mayor calidad.' if b else 'Pareja ausente por bloqueo.')+' |\n'
report+='''
## 6. Calidad visual de máscara y extracción

La inspección del coordinador comparó original, máscara diagnóstica real y rasterización nativa de SVG en Chrome, con láminas generales y detalles. [Notas por cada final](extraction-visual-notes.json). Los gráficos de inspección son composiciones/crops diagnósticos; no sustituyen ni modifican los PNG originales. El SVG de trazos usa negro conforme al perfil histórico; ese negro de extracción no se cuenta como fallo de tinta del PNG generativo.

'''
for x in sorted(notes,key=lambda x:(x['id'],x['variant'])):
 report+=f"### {x['id']} {x['variant']}\n\nOriginal: {x['original_defects']}\n\nMáscara: {x['mask_observation']}\n\nDespués de máscara: {x['post_mask_defects']}\n\n[Lámina](inspection/{x['id']}-{x['variant']}.png) · [Detalle](inspection/{x['id']}-{x['variant']}-detail.png).\n\n"
report+='''
El resultado es conservación global reconocible con degradación localizada, especialmente en encuentros, puntas y órganos pequeños. No se atribuye el defecto posterior a una etapa interna concreta: la comparación aísla sólo la cadena posterior a máscara (reconstrucción/vectorización/renderizado). Un SVG válido, un mayor número de paths o ausencia de avisos no certifican calidad.

## 7. Efectividad de autocorrecciones

Las 11 imágenes iniciales disponibles recibieron al menos una corrección. Ninguna inicial se aceptó visualmente sin observaciones. **6 de 11 peticiones con imagen alcanzaron PASS visual local**, siempre con paleta exacta incumplida: pistolero básico, ambas ranas, dálmata básico y ambos leones. Esto describe esta batería y el criterio de selección; no estima una tasa poblacional del skill. Cinco finales siguen FAIL. El Porsche básico bloqueado no entra en el denominador de imágenes corregibles.

| Petición | Llamadas | Cambio observado / límite |
|---|---:|---|
| Pistolero básica | 2 | Una corrección mejora margen y rasgos huecos; PASS local. |
| Pistolero avanzada | 3 | Primera corrección introduce negro; última elimina negro pero vuelve a rellenos y margen escaso. FAIL. |
| Rana básica / avanzada | 2 / 2 | Una corrección por variante mejora margen y grosor/jerarquía; PASS local. |
| Dálmata básica | 3 | Segunda corrección consigue cejas huecas y neutral; cambia orientación. PASS local. |
| Dálmata avanzada | 3 | Mejora margen con primera, persisten cejas/sonrisa; segunda bloqueada. Se selecciona corrección 1, FAIL. |
| León básica / avanzada | 3 / 3 | Dos correcciones por variante para cejas huecas y margen; PASS local. |
| Porsche básica | 1 | Bloqueo inicial; cero correcciones y cero imagen. |
| Porsche avanzada | 3 | Elimina cara y luego puntos de frenos; persisten cuñas y vuelve poco margen. FAIL. |
| Druida básica / avanzada | 3 / 3 | Corrección 1 mejora margen y anchuras; última regresa o desplaza defectos. Se eligen candidatos 2, no los últimos; fosas sólidas, FAIL. |

La autocorrección **mejora algunos defectos y no garantiza convergencia**. Hay regresiones de color, margen y geometría, desplazamiento de rellenos y cambios de vista/proporciones. Al tratarse de regeneraciones sin semilla, no se puede atribuir todo cambio favorable al texto correctivo. Los intentos fallidos y últimos candidatos no seleccionados siguen disponibles. Media descriptiva: 31/12=2,58 llamadas por petición planificada; los intentos de peticiones con final suman 30/11=2,73 por final, más una llamada consumida por la petición bloqueada sin imagen. Cargar todo el coste de batería sobre los once finales da 31/11=2,82. No hay facturación, tokens de imagen ni costes monetarios acreditados.

## 8. Bloqueos, errores y reservas

Dos bloqueos HTTP 400 `moderation_blocked`, etapa output, categoría other: Porsche básico inicial (729b256a-04fe-4a2e-a776-94932f205ad1) y segunda corrección dálmata avanzada (5c941577-19d1-46b3-a51e-fd5720446cbe). Se conservan errores íntegros en sus JSON de resultados; no se alteraron prompts para sortearlos ni se reintentaron las operaciones bloqueadas. La avanzada del Porsche era una petición inicial independiente predefinida.

Hubo errores de transporte base64 por límite 64 KB en dos agentes: se preservó el mismo archivo mediante copia de la ruta devuelta, sin nueva generación. La primera vía de previsualización encontró navegador ocupado y Chrome en sandbox falló por GPU/permisos; la misma rasterización con perfiles aislados funcionó tras aprobación automática de la escalación. [Incidentes de renderizado](renderer-incidents.json) y [log final](render-native-log.json). El primer log nativo fue sobrescrito accidentalmente al reintentar: su salida diagnóstica truncada permanece en la sesión y su pérdida de archivo se declara. No afecta a PNG, máscara ni SVG.

No se han hecho pruebas reales de importación, orden de dibujo ni animación en VideoScribe. **Compatibilidad con VideoScribe: NO VERIFICADA**. Tampoco se certifica ausencia microscópica de defectos, fidelidad geométrica exacta, reproducibilidad del generador o estabilidad entre versiones.

## 9. Defectos recurrentes y recomendaciones específicas

1. Rellenos en cejas, fosas, remaches y encuentros: reforzar ejemplos de contornos dobles con centro blanco visible, incluyendo cejas y pequeños accesorios; la regla ya existe, así que repetirla no demuestra solución. Evaluar ejemplos positivos/negativos en otra batería autorizada.
2. Márgenes que mejoran y vuelven a degradarse: concretar en una futura revisión una zona de seguridad proporcional al lienzo, con criterio medible aprobado, sin inventar ahora un umbral para recalificar resultados históricos.
3. La avanzada añade densidad y puntas finas vulnerables a extracción: explicitar separación mínima legible y ejemplos de jerarquía con líneas internas opacas; evaluar densidad y artefactos, no premiar cantidad de detalle por sí sola.
4. La básica puede afinar o jerarquizar trazos pese a pedir uniformidad: aportar ejemplo visual de anchura uniforme y evaluar anchura sin confundir puntas/encuentros raster con rellenos grandes.
5. Correcciones regenerativas desplazan pose y defectos: repetir parámetros resueltos y lista priorizada de defectos; registrar cada regresión y conservar selección anterior. Investigar edición controlada en una evaluación separada, sin asumir que conservará geometría.
6. RGB exacto falla en todos los candidatos: mantener objetivo #FF00FF y advertencia explícita sobre el límite probabilístico. La inspección de píxeles debe seguir separada del detector de tonos. Si el producto exige paleta exacta, cualquier normalización determinista futura requiere decisión y fase propias; no presentarla como mejora demostrada del skill.
7. Objetos estilo Disney pueden recibir ojos/boca: formular explícitamente ausencia de rasgos faciales cuando expresión=no aplicable en futuros prompts de prueba y estudiar si reduce el defecto. No convertir esta observación aislada en causa general.

Estas recomendaciones son propuestas; **no se ha corregido el skill durante la batería**. No se desarrollaron skills ni herramientas de producción, no se coloreó, no se modificaron parámetros por sujeto, ni se crearon commits.

## 10. Dictámenes separados y entrega

| Ámbito | Dictamen |
|---|---|
| Integridad del skill y materiales protegidos | Verificada por SHA-256 antes/después; baseline intacta. |
| Aislamiento práctico | Tres roles genéricos con contextos nuevos y lecturas auditadas; limitación de dos sujetos por contexto y catálogos de plataforma visibles. |
| Conformidad de prompts | 31/31 auditorías estructurales y revisión semántica por sujeto conformes. No equivale a conformidad de resultados. |
| Conformidad visual generativa | Parcial: 6 PASS locales, 5 FAIL y 1 sin imagen. Sin aprobación global del skill. |
| Contrato cromático exacto | FAIL, 29/29 candidatos sin magenta exacto; fondo/paleta exacta tampoco acreditados como binarios. |
| Detector de tinta y ejecución de extracción | 11/11 finales disponibles procesados con perfil fijo, máscara no vacía y SVG producido. No hay duodécima imagen. |
| Calidad visual de extracción | Conservación global con defectos locales e incumplimientos heredados; no certificación geométrica. |
| Diferenciación básica/avanzada | Observada visual y técnicamente en 5 parejas; Porsche no evaluable como pareja. |
| Autocorrección | Beneficio parcial, con regresiones y límite de dos correcciones respetado. |
| VideoScribe | NO VERIFICADO, sin prueba real. |
| Evaluación del arquitecto | PENDIENTE. |
| Decisión del Owner | PENDIENTE. |

El manifiesto `manifest.sha256` cubre el expediente entregable excepto el propio manifiesto. `renderer-profiles/` es caché operativa de Chrome, excluida expresamente del manifiesto y del ZIP; no es evidencia generativa. El ZIP y su huella se guardan junto al directorio. Se incluyen originales, intermedios, prompts, errores, rúbricas, perfil, métricas, máscaras, SVG y previsualizaciones. El repositorio conserva sus cambios locales previos; no se crean commits ni se publica nada. La operación se detiene aquí a la espera del arquitecto y del Owner.
'''
(O/'MAGENTA-GENERATIVE-TEST-001.md').write_text(report,encoding='utf-8')
print('Report and per-candidate annex written.')
