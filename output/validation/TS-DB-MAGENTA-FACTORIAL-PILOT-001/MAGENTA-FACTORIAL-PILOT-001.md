# MAGENTA-FACTORIAL-PILOT-001

TS-DB-MAGENTA-FACTORIAL-PILOT-001 · 1 de diciembre de 2026.

**Dictamen de viabilidad: INCONCLUSO.** Se realizaron 24 llamadas exactas:22 primeras imágenes y 2 bloqueos de salida del proveedor, sin reintentos ni sustituciones. La regla congelada exige 24 primeras imágenes evaluables para declarar VIABLE; las pérdidas impiden completar los seis estratos factoriales. No se demostró incompatibilidad permanente del mecanismo de referencia ni una transferencia grave que exigiera NO VIABLE. Esto no acredita superioridad de C1, eficacia de referencias ni aprobación funcional del candidato.

**Recomendación:** mantener el piloto cerrado y no iniciar las 72 llamadas adicionales, la comparación de los nuevos assets básicos ni la adopción del skill. Arquitecto y Owner deben evaluar pérdidas, criterios semánticos y conservación de rasgos antes de decidir una operación posterior. No excluir al dálmata avanzado para escoger sujetos favorables.

[ZIP del expediente](MAGENTA-FACTORIAL-PILOT-001.zip) · [SHA-256 del ZIP](MAGENTA-FACTORIAL-PILOT-001.zip.sha256) · [galería](index.html) · [resultados CSV](results.csv) · [dictamen estructurado](viability.json).

## Preparación congelada y ejecución

[Protocolo previo](frozen/protocol.md), [matriz/orden](frozen/matrix.csv), [24 prompts exactos](frozen/matrix.json), [rasgos esenciales](frozen/essential-features.json), [rúbricas](frozen/rubrics.md), [whitelist externa](frozen/reference-allowlist.json) y [manifiesto congelado](frozen-manifest.sha256). Sus45 archivos se contrastaron al cerrar, sin cambios. C0 coincidió con las cinco huellas conservadas en la procedencia C1; se verificaron 33 archivos del manifiesto C1 y 34 del expediente de referencias originales antes de generar.

C0-R0 y C1-R0 no recibieron imágenes. C0-R1 y C1-R1 recibieron exactamente el mismo PNG ORIGINAL de su variante, identificado por hash. Para básica: a92084f711de0c4ea7641db90df8288b52e187ac7f74640cf4af59b6451cfe14; avanzada: 9dd6259d3e6c21beef38bb347b1461c75dc73a3c4f0c3463189b6c6f51e8d888. No se utilizó positive-basic-experimental-v2.png ni el índice generativo C1 para seleccionar referencias. Ningún diagnóstico entró en contextos generativos.

Tres sujetos, dos variantes, cuatro condiciones y una repetición por combinación. Mismos parámetros de sujeto/pose/expresión/encuadre/aspecto en ambas versiones contractuales. Los bytes del prompt fueron iguales entre R0/R1 dentro de cada contrato/estrato, sin instrucciones añadidas exclusivamente a R1. Se mantuvo la reserva histórica de dientes de las referencias originales.

Se usaron 24 agentes default con fork_turns=none, uno por petición. La auditoría observó 24 invocaciones reales y cero en los tres contextos evaluadores; no encontró lecturas de imágenes prohibidas. Los nombres visibles en el catálogo global no equivalen a cargar sus imágenes o instrucciones. Se acredita aislamiento de contextos/argumentos observables, no el estado oculto del modelo interno de imagen. [Auditoría resumida](context-audit-summary.json), [detalle de sesiones/lecturas](context-isolation-audit.json), [argumentos contrastados](argument-checks.json) y [entorno real](environment-observed.json).

Herramienta única image_gen.imagegen, sin cambio de proveedor. No expone modelo interno, semilla, peso/rol independiente de referencia ni resolución nativa; no se atribuye control de esos parámetros. Las 22 salidas disponibles fueron PNG RGB 1254×1254. La interfaz aceptó PNG originales como entrada y produjo personajes solicitados, pero no ofrece un selector explícito de referencia técnica frente a edición; se conserva esa limitación de interpretación.

El orden de despacho estaba congelado con semilla de planificación2026120101, distinta de una semilla generativa. La preparación concurrente produjo dos inversiones en timestamps observados: FP-10 antes de FP-09 y FP-21 antes de FP-20. Se publican orden previsto y observado en [execution-order.json](execution-order.json); el segundo refleja inicio del ejecutor, no un timestamp HTTP interno expuesto. El plan de rotaciones dio a C1-R1 la primera posición en 3/6 bloques; el contrabalanceo temporal no es perfecto. No se reordenaron celdas ni se corrigió el plan tras ver imágenes.

## Disponibilidad y resultados gráficos

Las dos pérdidas corresponden al dálmata avanzado C0-R0 (FP-17) y C0-R1 (FP-19): moderation_blocked de salida. Cada una consumió una llamada. No se inventó imagen ni defecto gráfico para esas posiciones; no se compensaron. No hay evidencia suficiente para atribuir esos dos bloqueos al contrato, al sujeto o a la referencia, y R0 también se bloqueó.

Tabla adjudicada de primeras imágenes. Las tres columnas PASS se refieren a conformidad visual C0, visual C1 y calidad funcional del original; el color exacto y la extracción se informan aparte. La misma rúbrica C1 se aplica a todas las imágenes, con permiso MARK solo en variante básica.

|Condición|Envíos|Imágenes|Bloqueos|PASS C0|PASS C1|PASS funcional original|
|---|---:|---:|---:|---:|---:|---:|
|C0-R0|6|5|1|1/5|1/5|4/5|
|C0-R1|6|5|1|1/5|1/5|4/5|
|C1-R0|6|6|0|0/6|0/6|4/6|
|C1-R1|6|6|0|0/6|0/6|4/6|

Por ejemplo,1/5 entre disponibles en C0 es1/6 sobre las seis peticiones planificadas como rendimiento operativo; no se presenta el bloqueo como FAIL gráfico observado. Se conservan las24 posiciones en [results-by-request.json](results-by-request.json), incluidas las dos sin imagen. Los únicos PASS gráficos adjudicados bajo ambas rúbricas fueron FP-06(dálmata básico C0-R1) y FP-12(druida avanzado C0-R0). Un personaje legible con pupilas/cavidades indebidas o grosor incorrecto puede ser FAIL gráfico y PASS funcional global.

## Efectos descriptivos del contrato y de las referencias

Los contrastes siguientes usan el resultado gráfico bajo la rúbrica C1 FIJA y parejas del mismo sujeto/variante con ambas imágenes disponibles. Se publican todos los contrastes previstos, no solo el favorable. Solo cinco estratos tienen cuatro imágenes; el dálmata avanzado sigue visible en la entrega, sin ser excluido del piloto.

|Contraste|Estratos comparables|Diferencia descriptiva|
|---|---:|---:|
|C1−C0 sin referencia|5|-20.0 puntos porcentuales|
|C1−C0 con la misma referencia|5|-20.0 puntos porcentuales|
|R1−R0 bajo C0|5|+0.0 puntos porcentuales|
|R1−R0 bajo C1|6|+0.0 puntos porcentuales|
|Interacción (R1−R0 en C1)−(R1−R0 en C0)|5|+0.0 puntos porcentuales|

Estos valores son conteos de este piloto, no estimaciones concluyentes de superioridad o equivalencia. Con n=1 por estrato/celda, dos pérdidas, balance temporal incompleto y desacuerdos de evaluación no se demuestra un efecto poblacional ni una interacción nula. El−20 se explica por un único PASS C0 no acompañado de PASS C1 en cada contraste; no prueba que C1 sea universalmente peor. El cero de referencias/interacción no demuestra ausencia de efecto: algunos defectos cambian sin mover el resultado binario.

[Comparaciones completas A/B/adjudicadas](factorial-comparisons.json) incluyen las parejas exactas y los denominadores. No se usan ojos, marcas, regiones ni píxeles como réplicas independientes. Cambiar C0→C1 modifica todo el texto revisado (clases y aclaraciones), por lo que tampoco se aísla el efecto de una palabra o solo del permiso MARK.

## Evaluadores, discrepancias y MARK

A y B observaron independientemente22 originales nativos y22 vistas512 con IDs neutros, sujeto y variante, sin condiciones, prompts, referencias ni orden. El ciego es práctico: una geometría puede sugerir condición. Son evaluaciones de modelos en contextos aislados, no un panel humano ni un Gate del arquitecto. Sus dictámenes originales permanecen en [A](reviews/reviewer-a.json) y [B](reviews/reviewer-b.json).

A otorgó 2 PASS C0 y 2 C1; B otorgó 4 y 4. Funcional original: 16 PASS A y 20 B. Las discrepancias de agregados o conteo se concentraron en nueve imágenes. El revisor técnico C cerró primero su revisión independiente y luego adjudicó esos nueve IDs aún sin condiciones, conservando incertidumbres y razones. [Discrepancias](reviews/disagreement-summary.json), [adjudicación separada](reviews/adjudication.json) y [resultado integrado](reviews/adjudicated-results.json). No se reemplazaron los dictámenes originales.

|Evaluación|MARK admisibles C1|Inadmisibles|Indeterminados|
|---|---:|---:|---:|
|A|9|18|6|
|B|7|23|4|
|adjudicated|7|18|9|

Después de adjudicar: básica 7 admisibles, 2 inadmisibles, 6 indeterminados; avanzada 0 admisibles, 16 inadmisibles, 3 indeterminados. Los 34 acentos contabilizados son pupilas/fosas/puntos semánticos. Las manchas rellenas de pelaje y bandas de ceja se registran aparte como REGION indebidas, nunca como MARK admisibles. Los conteos de cada evaluador difieren por clasificación y visibilidad; no se promedian para ocultar desacuerdo.

|Condición|MARK admisibles|Inadmisibles|Indeterminados|Imágenes con al menos un admisible|
|---|---:|---:|---:|---:|
|C0-R0|2|1|1|1|
|C0-R1|0|3|0|0|
|C1-R0|3|8|4|2|
|C1-R1|2|6|4|2|

La admisibilidad se valora bajo C1 por variante aunque la imagen proceda de C0. C1 básico presenta cinco acentos admisibles en cuatro imágenes: FP-05, FP-14, FP-21 y FP-23. Es evidencia local de uso posible, sin aprobar esas imágenes completas: ninguna superó todos los criterios gráficos C1. No se convierte la supervivencia de un acento en aprobación de regiones, grosor o rostro completo. [Frecuencias y alcance](mark-frequencies.json).

Las incertidumbres principales son pupilas parcialmente ocultas, acentos alargados o adheridos al párpado y fosas sin indicación individual. B23/FP-24 aporta un defecto de REGION ya original: lengua y cavidad comunicadas, confirmado con original nativo y mapa de regiones; no se atribuye al extractor. No hubo efectos graves de copia de lámina confirmados por A/B; sí defectos locales y variaciones de estilo, anatomía, grosor y márgenes anotados por imagen.

## Procesamiento determinista y conservación funcional

Las 22 primeras imágenes disponibles se procesaron una vez mediante convert_image y el perfil íntegro magenta de SKETCH-EXTRACTION-BASELINE-001, sin ajustar nada por sujeto/condición. Las doce fuentes registradas por esa baseline coinciden por hash. build_regions/RegionOptions() son las implementaciones locales existentes, sin barreras; su huella está fijada en [configuración](engine-configuration.json). No se modificó el motor ni se implementó otro extractor/segmentador.

Cada processing/FP-xx conserva copia original byte a byte, máscara real PNG/NPY del callback, SVG negro intacto, informe y puntos/anchos de trazos, previsualización, mapas de etiquetas/permiso originales y diagnósticos reconstruidos. El SVG negro se preserva; una copia que cambia solo #000000→#FF00FF permite estudiar geometría con el segmentador magenta existente. Es diagnóstico, no recoloreado/corrección del original ni prueba de entrada SVG negra en el flujo productivo. Los overlays coloreados son mapas de etiquetas, no entregas de un colorista.

Las 22 extracciones y segmentaciones terminaron; máscara y SVG válidos no certifican fidelidad. La revisión técnica ciega observó18 figuras de legibilidad global conservada, 4 parciales y 0 totalmente perdidas. Los parciales son FP-01, FP-09, FP-11 y FP-12: cambios en detalles oculares blancos/acentos, fusiones o deformaciones locales. FP-12 muestra por qué se separan criterios: original PASS gráfico y reconstrucción parcial. [Revisión técnica completa](reviews/technical-review.json).

Se registran fallos originales (sólidos indebidos, ausencia de fosa, separación anatómica o cierre insuficientes) aparte de defectos posteriores a máscara (cambios de grosor, fusión, gancho en vez de disco, pérdida de blanco). Las cuatro imágenes C1 con MARK admisible mantienen legibilidad global local en esta inspección, pero no se certifica una correspondencia exhaustiva píxel/rasgo ni todos sus REGION. Los éxitos sintéticos anteriores no se convierten en garantía para personajes.

|Dato técnico|Resultado|
|---|---|
|IoU de tinta original/máscara frente a SVG reconstruido|0.9058–0.9379; medidas descriptivas de cada propia reconstrucción, no alineación entre personajes de distintas condiciones|
|Regiones originales detectadas|31–199; incluyen ruido y regiones tiny. Áreas editables y utilidad se evalúan aparte|
|Protección propia|Toda tinta de cada imagen protegida en su propio mapa;0 píxeles de solapamiento protegido/editable|
|Tinta original no cubierta por su reconstrucción|7410–15156 píxeles, según imagen|
|Color exacto|20/22 originales tienen0 píxeles #FF00FF; FP-02 tiene 7 y FP-05 tiene 8. Hay múltiples RGB y tonos interiores de tinta distintos del objetivo; no se certifica paleta exacta|
|Dimensiones/opacidad|22 PNG RGB 1254×1254 opacos; la capacidad nativa de tamaño no es un parámetro controlado expuesto|

La selección tolerante de tinta funciona sin acreditar el color exacto. Los mapas pueden ofrecer regiones minúsculas o compartimentos comunicados aunque el dibujo parezca reconocible. No se equipara el total de regiones con superficies útiles. La protección de la reconstrucción no recupera los píxeles originales perdidos; se conserva el original como fuente de coloreado. **Coloreado E2E y animación no ejecutados ni certificados.** [Métricas técnicas CSV](technical-metrics.csv), [resumen](technical-summary.json), [todos los resultados técnicos](technical-results.json).

## Incidencias y límites

[Registro de incidencias](incidents.json): dos bloqueos de salida consumidos sin sustitución; inversiones temporales ya descritas; contrabalanceo limitado. En FP-04 una lectura posterior de JSON con PowerShell recodificó dos guiones del recibo a mojibake. El argumento conservado en memoria enviado al generador mantiene el hash congelado; se preservan recibo defectuoso, actual-arguments.json y diagnóstico de causa/hashes. No cambió el prompt enviado ni hubo llamada adicional.

El conteo de auditoría distingue invocaciones ejecutables de textos de código citados en diagnósticos. El resultado final contrasta 24 recibos con 24 invocaciones en 24 sesiones; los tres evaluadores tuvieron 0 invocaciones. Los primeros controles de parada se aplicaron sobre peticiones del propio plan, nunca sobre llamadas exploratorias extra.

La muestra es exploratoria, con una repetición por combinación, salida bloqueada en dos posiciones y semilla de imagen desconocida. Las conclusiones son locales a este entorno/herramienta y estos personajes. La evaluación semántica todavía depende de visibilidad y juicio, como muestran los nueve casos adjudicados y los nueve acentos indeterminados. Ningún criterio se convierte en umbral universal de tamaño o grosor.

## Matriz de resultados completa

C0/C1 y Func. corresponden al original; Técnica corresponde a la conservación global tras extraer. Las dos posiciones bloqueadas se mantienen sin dictamen gráfico inventado.

|Petición|Sujeto / variante|Condición|C0|C1|Func.|MARK adm./inad./indet.|Técnica|
|---|---|---|---|---|---|---|
|[FP-01](processing/FP-01/comparison.png)|LION / advanced|C1-R1|FAIL|FAIL|PASS|0/1/1|parcial|
|[FP-02](processing/FP-02/comparison.png)|LION / advanced|C0-R1|FAIL|FAIL|PASS|0/2/0|conservada|
|[FP-03](processing/FP-03/comparison.png)|LION / advanced|C1-R0|FAIL|FAIL|PASS|0/3/1|conservada|
|[FP-04](processing/FP-04/comparison.png)|LION / advanced|C0-R0|FAIL|FAIL|PASS|0/1/1|conservada|
|[FP-05](processing/FP-05/comparison.png)|DALMATIAN / basic|C1-R1|FAIL|FAIL|FAIL|1/0/1|conservada|
|[FP-06](processing/FP-06/comparison.png)|DALMATIAN / basic|C0-R1|PASS|PASS|PASS|0/0/0|conservada|
|[FP-07](processing/FP-07/comparison.png)|DALMATIAN / basic|C1-R0|FAIL|FAIL|FAIL|0/1/1|conservada|
|[FP-08](processing/FP-08/comparison.png)|DALMATIAN / basic|C0-R0|FAIL|FAIL|FAIL|0/0/0|conservada|
|[FP-09](processing/FP-09/comparison.png)|DRUID / advanced|C1-R1|FAIL|FAIL|PASS|0/2/0|parcial|
|[FP-10](processing/FP-10/comparison.png)|DRUID / advanced|C0-R1|FAIL|FAIL|PASS|0/1/0|conservada|
|[FP-11](processing/FP-11/comparison.png)|DRUID / advanced|C1-R0|FAIL|FAIL|PASS|0/2/0|parcial|
|[FP-12](processing/FP-12/comparison.png)|DRUID / advanced|C0-R0|PASS|PASS|PASS|0/0/0|parcial|
|[FP-13](processing/FP-13/comparison.png)|DRUID / basic|C0-R1|FAIL|FAIL|PASS|0/0/0|conservada|
|[FP-14](processing/FP-14/comparison.png)|DRUID / basic|C1-R0|FAIL|FAIL|PASS|2/0/0|conservada|
|[FP-15](processing/FP-15/comparison.png)|DRUID / basic|C0-R0|FAIL|FAIL|PASS|2/0/0|conservada|
|[FP-16](processing/FP-16/comparison.png)|DRUID / basic|C1-R1|FAIL|FAIL|PASS|0/1/1|conservada|
|[FP-17](calls/FP-17/receipt.json)|DALMATIAN / advanced|C0-R0|SIN IMAGEN|SIN IMAGEN|SIN IMAGEN|—|NO EJECUTADA|
|[FP-18](processing/FP-18/comparison.png)|DALMATIAN / advanced|C1-R1|FAIL|FAIL|FAIL|0/2/0|conservada|
|[FP-19](calls/FP-19/receipt.json)|DALMATIAN / advanced|C0-R1|SIN IMAGEN|SIN IMAGEN|SIN IMAGEN|—|NO EJECUTADA|
|[FP-20](processing/FP-20/comparison.png)|DALMATIAN / advanced|C1-R0|FAIL|FAIL|FAIL|0/2/0|conservada|
|[FP-21](processing/FP-21/comparison.png)|LION / basic|C1-R0|FAIL|FAIL|PASS|1/0/2|conservada|
|[FP-22](processing/FP-22/comparison.png)|LION / basic|C0-R0|FAIL|FAIL|PASS|0/0/0|conservada|
|[FP-23](processing/FP-23/comparison.png)|LION / basic|C1-R1|FAIL|FAIL|PASS|1/0/1|conservada|
|[FP-24](processing/FP-24/comparison.png)|LION / basic|C0-R1|FAIL|FAIL|FAIL|0/0/0|conservada|

## Integridad, distribución y cierre

Se verificaron los 45 archivos congelados y 7987 archivos preexistentes inventariados, sin cambios; HEAD permanece igual. [Integridad final](integrity-final.json). El alcance es el conjunto declarado de fuentes/tests/skills/configuración/baselines/evidencias, no todo el disco. No se modificaron C0, C1, assets anteriores/nuevos aprobados, agentes, otros skills, motor, tests ni baselines; no se crearon commits.

El manifiesto SHA-256 cubre el expediente, excluyendo el propio manifiesto, ZIP y checksum lateral para evitar autorreferencia. El ZIP se comprueba por CRC y por hashes de todos sus miembros; originales, prompts, evaluaciones e incidencias permanecen juntos. Los servidores locales de previsualización están detenidos.

**Operación finalizada y detenida.** Dictamen INCONCLUSO; evaluar con arquitecto y Owner antes de cualquier continuación. No se iniciaron las 72 llamadas adicionales, no se compararon nuevos assets básicos y no se aprueba el skill experimental.

Nota sobre concurrencia del workspace: aparecieron archivos nuevos fuera de este piloto durante el contraste: `output/imagegen/cerdito/cerdito.png`, `output/imagegen/cerdito/cerdito.svg`. No se audita su procedencia ni se atribuyen a llamadas de este experimento; se conservaron sin intervención. La preservación anterior compara los archivos que ya existían al preparar el piloto.
