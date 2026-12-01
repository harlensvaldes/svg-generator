# INK-PRIMITIVES-TEST-001

Operación TS-DB-INK-PRIMITIVES-001 · 1 de diciembre de 2026.

Evaluación determinista terminada: 160 casos, 320 conversiones, máscaras y SVG idénticos en 160/160 parejas. La forma original se conserva de manera desigual. Recomendación técnica experimental; evaluación del arquitecto y decisión del Owner pendientes. Contratos sin cambios.

## Diseño y alcance

La matriz quedó fijada en [MATRIX-BEFORE-EXECUTION.md](MATRIX-BEFORE-EXECUTION.md) y [matrix.json](matrix.json) antes de rasterizar. 10 primitivas × w=2,4 px × cuatro tamaños × aislada/dentro de círculo cerrado. SVG blanco y magenta exacto #FF00FF, lienzo 256×256. Punto d/w=0.25,0.5,1,2; resto d/w=2,4,8,16. Geometría exacta en cada original.svg y en experiment.py. Para sólidos, w es la referencia de escala y el grosor del contorno exterior; el sólido aislado no tiene stroke. Varias combinaciones repiten el mismo tamaño absoluto para separar tamaño de la referencia w.

Cada contexto es un archivo independiente. Exterior circular de radio 108 px, sin tocar el rasgo; no se investigaron solapamientos, contactos, múltiples rasgos, fondos coloreados ni traslaciones subpíxel. No hay generador, A/B ni cambios a producción.

## Ejecución y medición

Se llamó a convert_image con todos los parámetros de SKETCH-EXTRACTION-BASELINE-001, copiados y contrastados con TraceOptions. Las doce fuentes registradas por esa baseline se contrastan en baseline-source-comparison.json. La segmentación usa build_regions y RegionOptions() del árbol local existente (incluye cambios previos del usuario, fijados por hash). No se implementó ningún extractor ni segmentador.

Máscara real obtenida del callback _diagnostic, PNG negro=tinta y NPY booleano. raw-skeleton.png/raw-graph.json son replay del _graph existente, antes de poda/colapso. strokes.svg conserva la salida negra original; strokes.json conserva puntos, longitudes y anchos del motor. El navegador rasteriza SVG a canvas 256×256, blanco, escala 1 y antialias nativo. Por ello el SVG tiene magenta exacto y el PNG contiene también mezclas de borde, que se cuantifican en additional-metrics.json.

La copia strokes-magenta-diagnostic.svg sustituye únicamente #000000 por #FF00FF. Se verifica mecánicamente su igualdad salvo color. Se segmenta su PNG con el motor existente; esto mide disponibilidad geométrica posterior a extracción, no prueba que la interfaz admita colorear el SVG negro. Coloreado productivo parte del sketch original magenta.

IoU=intersección/unión de tinta; recall=intersección/tinta original, ambas en [56,56,200,200), recorte sin exterior. Se usa el detector magenta existente para las dos máscaras. Componentes 8, huecos con complemento 4. Los recuentos de regiones son los de build_regions con su cierre topológico existente: no se sustituyeron por flood-fill propio. Regiones disponibles=editable_area>0, tiny se conserva tal como lo marca el motor. Áreas, anchors, bbox y mapas completos están en *-regions.json, *-labels.npy y *-topology_labels.npy.

Clasificación después de observar: punto/cápsula casi puntual si longitud máxima≤1.5 px; línea si un path sin hueco; contorno si conserva hueco; línea dividida si hay varios perfiles. Es una convención descriptiva, no un criterio de aceptación. No se hallaron ramas en las superficies ensayadas. Múltiples paths y grafo ramificado son conceptos distintos.

## Resultado por primitiva

Los rangos incluyen ambos grosores y contextos; IoU no es una nota de aprobación.

|Primitiva|IoU mín.–máx.|Paths del rasgo mín.–máx.|Regiones original → extraído (aislado)|
|---|---:|---:|---|
|MP-001|0.062–0.992|1–1|0→0, 1→1|
|MP-002|0.611–0.995|1–1|0→0|
|MP-003|0.500–0.938|1–1|0→0|
|MP-004|0.762–0.871|1–1|0→0|
|MP-005|0.880–0.981|1–1|0→0|
|MP-006|0.600–0.917|1–10|0→0|
|MP-007|0.742–0.982|1–1|0→0, 1→1|
|MP-008|0.714–1.000|1–1|0→0|
|MP-009|0.792–0.981|1–1|1→1, 1→2|
|MP-010|0.808–1.000|1–1|0→0|

### MP-001

Círculo hueco: mantiene el anillo salvo w=2,d=4; ese caso llega a la máscara sin hueco y termina como punto diminuto. Para d/w≥4 las condiciones ensayadas de ambos grosores/contextos mantienen la cavidad. El grosor absoluto también importa: w=4,d/w=2 conserva el hueco.

[Tablero de 16 casos](MP-001-board.png).

### MP-002

Disco sólido: la salida es una cápsula casi puntual, no un contorno de disco. A d=64 px la longitud central es 1 px y el ancho 64 px. Visualmente se mantiene un disco aproximado, con buena superposición al crecer; no hay superficie vectorial de relleno ni cavidad coloreable.

[Tablero de 16 casos](MP-002-board.png).

### MP-003

Punto: sobrevive en todos los tamaños probados; d=0.5,1,2 px son señales muy pequeñas con IoU 0.5. El antialias y la posición entera forman parte del resultado: supervivencia no equivale a legibilidad facial garantizada. No crea una región interior.

[Tablero de 16 casos](MP-003-board.png).

### MP-004

Elipse sólida: se reconstruye como línea gruesa de extremos redondos. Se convierte en una cápsula con extremos/borde alterados, visible en tamaños grandes; no conserva exactamente la superficie elíptica. No aparece región interior coloreable.

[Tablero de 16 casos](MP-004-board.png).

### MP-005

Ceja de trazo uniforme: conserva la curva como un path; pequeñas variaciones de anchura y antialias. Sin cavidad interna. Dentro del exterior sigue habiendo una sola región envolvente.

[Tablero de 16 casos](MP-005-board.png).

### MP-006

Ceja de superficie: a tamaños pequeños se vuelve una línea; al crecer se divide en 2,7 o 10 paths con anchos diferentes. El grafo bruto tiene dos extremos y grados 2 intermedios: no se observó ramificación en esta ceja. La división de perfiles no demuestra un esqueleto ramificado. El borde adquiere escalones/irregularidades y los extremos cambian.

[Tablero de 16 casos](MP-006-board.png).

### MP-007

Fosa hueca: d/w=2 llega sin hueco a la máscara con ambos grosores y termina en punto/cápsula. d/w≥4 mantiene la cavidad en los contextos ensayados. La ausencia de hueco comienza en raster/selección de tinta; no se atribuye toda la pérdida a la extracción.

[Tablero de 16 casos](MP-007-board.png).

### MP-008

Fosa sólida: punto/cápsula corta o línea gruesa según tamaño. La elipse se redondea y cambia de borde; para d=64, longitud 21.97 px y grosor 37.91 px en el caso aislado. No debe interpretarse la etiqueta punto según longitud/grosor como un punto matemático.

[Tablero de 16 casos](MP-008-board.png).

### MP-009

Boca de cavidad hueca: mantiene la cavidad en general; w=2,d/w=2 aislada divide una cavidad en dos regiones de pocos píxeles. El mismo rasgo dentro del exterior conserva una cavidad. Este contraejemplo impide dar por válida una forma solo porque su SVG se serializa.

[Tablero de 16 casos](MP-009-board.png).

### MP-010

Boca de trazo: permanece como un path curvo, sin región interior de boca. Es adecuada si la intención es una boca cerrada o una marca; no reemplaza semánticamente una boca abierta con cavidad.

[Tablero de 16 casos](MP-010-board.png).

## Regiones, topología y protección

En las 80 entradas con contorno exterior queda una región envolvente disponible, también después de extracción. Los sólidos y trazos abiertos quedan como islas protegidas dentro de ella: no crean una cavidad adicional ni dividen por sí solos el interior. Los huecos legibles añaden una región interior independiente. El fondo exterior queda excluido. En solitario, los sólidos y trazos abiertos no ofrecen región encerrada coloreable.

El único cambio de número de huecos/regiones entre máscara original y salida fue MP-009-w2-s1-alone: 1→2. Los huecos de MP-001-w2-s1 y MP-007 en s1 ya faltan en la máscara real inicial. Hay diferencias de IoU entre rasgos aislados y encerrados aun sin contacto: por ejemplo la ceja sólida w2,s1 pasa de 0.600 a 0.917. No se aisló qué subetapa causa esa dependencia; no se presume neutralidad del contorno exterior.

Las comprobaciones de permisos muestran cero solapamiento protegido/editable y toda la tinta de cada imagen protegida por su propio mapa. Esto permite conservar el sólido original al colorear el sketch: la protección no depende de que se convierta en un fill SVG. Si se usa la imagen reconstruida como nueva fuente, su protección cubre la reconstrucción, no recupera los píxeles originales perdidos. additional-metrics.json registra pérdida de protección y píxeles originalmente de tinta que pasan a ser editables en ese escenario. No se ejecutó una exportación completa de pintura: son permisos reales del segmentador, no prueba E2E de coloreado.

## Animación y recomendación al arquitecto

Los trazos uniformes MP-005/010 son los candidatos más claros para marcas lineales básicas: un path, forma legible y sin cavidades accidentales en esta matriz. MP-001/007/009 son candidatos para cavidades coloreables con separación suficiente; d/w≥4 funcionó aquí con w=2 y 4, pero no es un umbral general para toda resolución. Las cavidades mínimas requieren revisión, por pérdida o subdivisión.

Podría estudiarse admitir discos compactos y puntos (MP-002/003) como marcas de tinta deliberadamente no coloreables. El disco mantiene una aproximación visual buena al crecer, aunque se transforma en un path casi puntual de gran ancho. Puntos de 0.5–2 px son frágiles visualmente y no bastan como evidencia para rasgos esenciales. La admisión debería referirse a su intención de marca, tamaño final legible y ausencia de necesidad de cavidad; no a que su SVG sea válido.

No recomiendo una autorización general de superficies sólidas en básica. MP-004/008 cambian a cápsulas gruesas y MP-006 a perfiles múltiples con borde irregular. No se observó ramificación en estos casos, por lo que tampoco se afirma que toda superficie se ramifique. Para cejas, preferir el trazo uniforme; para una boca abierta, mantener un contorno con cavidad. Un trazo simple no representa esa misma topología.

Para animación, una línea central de longitud ≈1 px y ancho 64 px puede aparecer como toque/mancha; una superficie segmentada en hasta diez paths puede dibujarse por fragmentos, mientras el orden por proximidad puede separar contorno y detalle. Son consecuencias inferidas de geometría/orden, no resultados observados en un reproductor. No se probó importación, tiempos, relleno progresivo ni animación en VideoScribe.

Se propone evaluar una excepción acotada para puntos/discos compactos y conservar preferencia por trazos y huecos definidos. No se modifica ninguna regla de variante. La decisión corresponde al Owner tras la evaluación del arquitecto.

## Artefactos, verificación y reproducción

[Galería de casos](index.html), [métricas CSV](metrics.csv), [resultados completos](results.json), [métricas de permisos](additional-metrics.json), [observaciones visuales](visual-observations.json). Cada carpeta conserva original.svg/png, ink-mask.png/npy, raw-skeleton.png, strokes.svg, previews negro/magenta, comparación de cinco paneles y mapas de segmentación/protección/editabilidad. Los tableros muestran recortes sin escalado; comparison.png muestra el lienzo completo. Gris sería resultado ausente; no hay resultados ausentes.

Reproducción en una carpeta nueva: copiar scripts, ejecutar experiment.py prepare con el Python .venv existente; iniciar render_server.py; invocar render(page,"input") de render.js con Playwright existente; experiment.py extract; render(page,"output"); experiment.py analyze; deliver.py. prepare rehúsa sobreescribir una matriz fijada. No instalar dependencias ni ejecutar sobre el expediente entregado.

Incidencias previas a procesar: require no disponible e import dinámico no soportado en la herramienta Playwright; import playwright en node_repl falló; un intento de extracción se detuvo al faltar el primer PNG. Se resolvió con servidor HTTP limitado a 127.0.0.1 y exportación canvas. No afectó parámetros ni produjo resultados parciales mezclados. No hubo errores del motor en la ejecución final.

verification.json valida XML, PNG, 160 parejas, igualdad cromática diagnóstica y permisos; integrity-final.json contrasta fuentes, skills, activos y evidencias preexistentes contra protected-before.json. manifest.sha256 cubre todos los archivos del expediente salvo sí mismo; ZIP y SHA-256 externo permiten entrega autocontenida. Sin commits. Operación detenida al entregar; arquitectura y Owner pendientes.

## Tabla completa

|Caso|d/w|d px|Representación|IoU|Recall|Paths|Regiones antes→después|
|---|---:|---:|---|---:|---:|---:|---|
|[MP-001-w2-s1-alone](MP-001-w2-s1-alone/comparison.png)|2|4|punto/capsula casi puntual|0.062|0.062|1|0→0|
|[MP-001-w2-s1-inside](MP-001-w2-s1-inside/comparison.png)|2|4|punto/capsula casi puntual|0.062|0.062|1|1→1|
|[MP-001-w2-s2-alone](MP-001-w2-s2-alone/comparison.png)|4|8|contorno|0.924|0.953|1|1→1|
|[MP-001-w2-s2-inside](MP-001-w2-s2-inside/comparison.png)|4|8|contorno|0.875|0.875|1|2→2|
|[MP-001-w2-s3-alone](MP-001-w2-s3-alone/comparison.png)|8|16|contorno|0.905|0.912|1|1→1|
|[MP-001-w2-s3-inside](MP-001-w2-s3-inside/comparison.png)|8|16|contorno|0.832|0.838|1|2→2|
|[MP-001-w2-s4-alone](MP-001-w2-s4-alone/comparison.png)|16|32|contorno|0.949|0.956|1|1→1|
|[MP-001-w2-s4-inside](MP-001-w2-s4-inside/comparison.png)|16|32|contorno|0.941|0.941|1|2→2|
|[MP-001-w4-s1-alone](MP-001-w4-s1-alone/comparison.png)|2|8|contorno|0.947|0.964|1|1→1|
|[MP-001-w4-s1-inside](MP-001-w4-s1-inside/comparison.png)|2|8|contorno|0.911|0.911|1|2→2|
|[MP-001-w4-s2-alone](MP-001-w4-s2-alone/comparison.png)|4|16|contorno|0.992|0.992|1|1→1|
|[MP-001-w4-s2-inside](MP-001-w4-s2-inside/comparison.png)|4|16|contorno|0.936|0.936|1|2→2|
|[MP-001-w4-s3-alone](MP-001-w4-s3-alone/comparison.png)|8|32|contorno|0.968|0.968|1|1→1|
|[MP-001-w4-s3-inside](MP-001-w4-s3-inside/comparison.png)|8|32|contorno|0.941|0.941|1|2→2|
|[MP-001-w4-s4-alone](MP-001-w4-s4-alone/comparison.png)|16|64|contorno|0.963|0.967|1|1→1|
|[MP-001-w4-s4-inside](MP-001-w4-s4-inside/comparison.png)|16|64|contorno|0.953|0.953|1|2→2|
|[MP-002-w2-s1-alone](MP-002-w2-s1-alone/comparison.png)|2|4|linea|0.640|1.000|1|0→0|
|[MP-002-w2-s1-inside](MP-002-w2-s1-inside/comparison.png)|2|4|linea|0.611|0.688|1|1→1|
|[MP-002-w2-s2-alone](MP-002-w2-s2-alone/comparison.png)|4|8|punto/capsula casi puntual|0.882|1.000|1|0→0|
|[MP-002-w2-s2-inside](MP-002-w2-s2-inside/comparison.png)|4|8|punto/capsula casi puntual|0.938|1.000|1|1→1|
|[MP-002-w2-s3-alone](MP-002-w2-s3-alone/comparison.png)|8|16|punto/capsula casi puntual|0.900|1.000|1|0→0|
|[MP-002-w2-s3-inside](MP-002-w2-s3-inside/comparison.png)|8|16|punto/capsula casi puntual|0.981|0.981|1|1→1|
|[MP-002-w2-s4-alone](MP-002-w2-s4-alone/comparison.png)|16|32|punto/capsula casi puntual|0.955|1.000|1|0→0|
|[MP-002-w2-s4-inside](MP-002-w2-s4-inside/comparison.png)|16|32|punto/capsula casi puntual|0.981|0.986|1|1→1|
|[MP-002-w4-s1-alone](MP-002-w4-s1-alone/comparison.png)|2|8|punto/capsula casi puntual|0.882|1.000|1|0→0|
|[MP-002-w4-s1-inside](MP-002-w4-s1-inside/comparison.png)|2|8|punto/capsula casi puntual|0.938|1.000|1|1→1|
|[MP-002-w4-s2-alone](MP-002-w4-s2-alone/comparison.png)|4|16|punto/capsula casi puntual|0.900|1.000|1|0→0|
|[MP-002-w4-s2-inside](MP-002-w4-s2-inside/comparison.png)|4|16|punto/capsula casi puntual|0.981|0.981|1|1→1|
|[MP-002-w4-s3-alone](MP-002-w4-s3-alone/comparison.png)|8|32|punto/capsula casi puntual|0.955|1.000|1|0→0|
|[MP-002-w4-s3-inside](MP-002-w4-s3-inside/comparison.png)|8|32|punto/capsula casi puntual|0.981|0.986|1|1→1|
|[MP-002-w4-s4-alone](MP-002-w4-s4-alone/comparison.png)|16|64|punto/capsula casi puntual|0.974|1.000|1|0→0|
|[MP-002-w4-s4-inside](MP-002-w4-s4-inside/comparison.png)|16|64|punto/capsula casi puntual|0.995|0.995|1|1→1|
|[MP-003-w2-s1-alone](MP-003-w2-s1-alone/comparison.png)|0.25|0.5|punto/capsula casi puntual|0.500|1.000|1|0→0|
|[MP-003-w2-s1-inside](MP-003-w2-s1-inside/comparison.png)|0.25|0.5|punto/capsula casi puntual|0.500|0.500|1|1→1|
|[MP-003-w2-s2-alone](MP-003-w2-s2-alone/comparison.png)|0.5|1.0|punto/capsula casi puntual|0.500|1.000|1|0→0|
|[MP-003-w2-s2-inside](MP-003-w2-s2-inside/comparison.png)|0.5|1.0|punto/capsula casi puntual|0.500|0.500|1|1→1|
|[MP-003-w2-s3-alone](MP-003-w2-s3-alone/comparison.png)|1|2|punto/capsula casi puntual|0.500|1.000|1|0→0|
|[MP-003-w2-s3-inside](MP-003-w2-s3-inside/comparison.png)|1|2|punto/capsula casi puntual|0.500|1.000|1|1→1|
|[MP-003-w2-s4-alone](MP-003-w2-s4-alone/comparison.png)|2|4|linea|0.640|1.000|1|0→0|
|[MP-003-w2-s4-inside](MP-003-w2-s4-inside/comparison.png)|2|4|linea|0.611|0.688|1|1→1|
|[MP-003-w4-s1-alone](MP-003-w4-s1-alone/comparison.png)|0.25|1.0|punto/capsula casi puntual|0.500|1.000|1|0→0|
|[MP-003-w4-s1-inside](MP-003-w4-s1-inside/comparison.png)|0.25|1.0|punto/capsula casi puntual|0.500|0.500|1|1→1|
|[MP-003-w4-s2-alone](MP-003-w4-s2-alone/comparison.png)|0.5|2.0|punto/capsula casi puntual|0.500|1.000|1|0→0|
|[MP-003-w4-s2-inside](MP-003-w4-s2-inside/comparison.png)|0.5|2.0|punto/capsula casi puntual|0.500|1.000|1|1→1|
|[MP-003-w4-s3-alone](MP-003-w4-s3-alone/comparison.png)|1|4|linea|0.640|1.000|1|0→0|
|[MP-003-w4-s3-inside](MP-003-w4-s3-inside/comparison.png)|1|4|linea|0.611|0.688|1|1→1|
|[MP-003-w4-s4-alone](MP-003-w4-s4-alone/comparison.png)|2|8|punto/capsula casi puntual|0.882|1.000|1|0→0|
|[MP-003-w4-s4-inside](MP-003-w4-s4-inside/comparison.png)|2|8|punto/capsula casi puntual|0.938|1.000|1|1→1|
|[MP-004-w2-s1-alone](MP-004-w2-s1-alone/comparison.png)|2|4|linea|0.833|0.938|1|0→0|
|[MP-004-w2-s1-inside](MP-004-w2-s1-inside/comparison.png)|2|4|linea|0.844|0.844|1|1→1|
|[MP-004-w2-s2-alone](MP-004-w2-s2-alone/comparison.png)|4|8|linea|0.762|1.000|1|0→0|
|[MP-004-w2-s2-inside](MP-004-w2-s2-inside/comparison.png)|4|8|linea|0.855|0.893|1|1→1|
|[MP-004-w2-s3-alone](MP-004-w2-s3-alone/comparison.png)|8|16|linea|0.843|1.000|1|0→0|
|[MP-004-w2-s3-inside](MP-004-w2-s3-inside/comparison.png)|8|16|linea|0.856|0.914|1|1→1|
|[MP-004-w2-s4-alone](MP-004-w2-s4-alone/comparison.png)|16|32|linea|0.817|0.974|1|0→0|
|[MP-004-w2-s4-inside](MP-004-w2-s4-inside/comparison.png)|16|32|linea|0.871|0.934|1|1→1|
|[MP-004-w4-s1-alone](MP-004-w4-s1-alone/comparison.png)|2|8|linea|0.762|1.000|1|0→0|
|[MP-004-w4-s1-inside](MP-004-w4-s1-inside/comparison.png)|2|8|linea|0.855|0.893|1|1→1|
|[MP-004-w4-s2-alone](MP-004-w4-s2-alone/comparison.png)|4|16|linea|0.843|1.000|1|0→0|
|[MP-004-w4-s2-inside](MP-004-w4-s2-inside/comparison.png)|4|16|linea|0.856|0.914|1|1→1|
|[MP-004-w4-s3-alone](MP-004-w4-s3-alone/comparison.png)|8|32|linea|0.817|0.974|1|0→0|
|[MP-004-w4-s3-inside](MP-004-w4-s3-inside/comparison.png)|8|32|linea|0.871|0.934|1|1→1|
|[MP-004-w4-s4-alone](MP-004-w4-s4-alone/comparison.png)|16|64|linea|0.792|0.977|1|0→0|
|[MP-004-w4-s4-inside](MP-004-w4-s4-inside/comparison.png)|16|64|linea|0.837|0.921|1|1→1|
|[MP-005-w2-s1-alone](MP-005-w2-s1-alone/comparison.png)|2|4|linea|0.889|0.923|1|0→0|
|[MP-005-w2-s1-inside](MP-005-w2-s1-inside/comparison.png)|2|4|linea|0.923|0.923|1|1→1|
|[MP-005-w2-s2-alone](MP-005-w2-s2-alone/comparison.png)|4|8|linea|0.981|0.981|1|0→0|
|[MP-005-w2-s2-inside](MP-005-w2-s2-inside/comparison.png)|4|8|linea|0.981|0.981|1|1→1|
|[MP-005-w2-s3-alone](MP-005-w2-s3-alone/comparison.png)|8|16|linea|0.887|0.896|1|0→0|
|[MP-005-w2-s3-inside](MP-005-w2-s3-inside/comparison.png)|8|16|linea|0.887|0.896|1|1→1|
|[MP-005-w2-s4-alone](MP-005-w2-s4-alone/comparison.png)|16|32|linea|0.957|0.963|1|0→0|
|[MP-005-w2-s4-inside](MP-005-w2-s4-inside/comparison.png)|16|32|linea|0.952|0.957|1|1→1|
|[MP-005-w4-s1-alone](MP-005-w4-s1-alone/comparison.png)|2|8|linea|0.902|0.958|1|0→0|
|[MP-005-w4-s1-inside](MP-005-w4-s1-inside/comparison.png)|2|8|linea|0.918|0.938|1|1→1|
|[MP-005-w4-s2-alone](MP-005-w4-s2-alone/comparison.png)|4|16|linea|0.880|0.931|1|0→0|
|[MP-005-w4-s2-inside](MP-005-w4-s2-inside/comparison.png)|4|16|linea|0.909|0.920|1|1→1|
|[MP-005-w4-s3-alone](MP-005-w4-s3-alone/comparison.png)|8|32|linea|0.964|0.979|1|0→0|
|[MP-005-w4-s3-inside](MP-005-w4-s3-inside/comparison.png)|8|32|linea|0.919|0.924|1|1→1|
|[MP-005-w4-s4-alone](MP-005-w4-s4-alone/comparison.png)|16|64|linea|0.953|0.977|1|0→0|
|[MP-005-w4-s4-inside](MP-005-w4-s4-inside/comparison.png)|16|64|linea|0.928|0.935|1|1→1|
|[MP-006-w2-s1-alone](MP-006-w2-s1-alone/comparison.png)|2|4|linea|0.600|1.000|1|0→0|
|[MP-006-w2-s1-inside](MP-006-w2-s1-inside/comparison.png)|2|4|linea|0.917|0.917|1|1→1|
|[MP-006-w2-s2-alone](MP-006-w2-s2-alone/comparison.png)|4|8|linea|0.702|1.000|1|0→0|
|[MP-006-w2-s2-inside](MP-006-w2-s2-inside/comparison.png)|4|8|linea|0.703|0.788|1|1→1|
|[MP-006-w2-s3-alone](MP-006-w2-s3-alone/comparison.png)|8|16|linea dividida en perfiles|0.810|0.927|2|0→0|
|[MP-006-w2-s3-inside](MP-006-w2-s3-inside/comparison.png)|8|16|linea dividida en perfiles|0.779|0.864|2|1→1|
|[MP-006-w2-s4-alone](MP-006-w2-s4-alone/comparison.png)|16|32|linea dividida en perfiles|0.901|0.969|7|0→0|
|[MP-006-w2-s4-inside](MP-006-w2-s4-inside/comparison.png)|16|32|linea dividida en perfiles|0.909|0.951|7|1→1|
|[MP-006-w4-s1-alone](MP-006-w4-s1-alone/comparison.png)|2|8|linea|0.702|1.000|1|0→0|
|[MP-006-w4-s1-inside](MP-006-w4-s1-inside/comparison.png)|2|8|linea|0.703|0.788|1|1→1|
|[MP-006-w4-s2-alone](MP-006-w4-s2-alone/comparison.png)|4|16|linea dividida en perfiles|0.810|0.927|2|0→0|
|[MP-006-w4-s2-inside](MP-006-w4-s2-inside/comparison.png)|4|16|linea dividida en perfiles|0.779|0.864|2|1→1|
|[MP-006-w4-s3-alone](MP-006-w4-s3-alone/comparison.png)|8|32|linea dividida en perfiles|0.901|0.969|7|0→0|
|[MP-006-w4-s3-inside](MP-006-w4-s3-inside/comparison.png)|8|32|linea dividida en perfiles|0.909|0.951|7|1→1|
|[MP-006-w4-s4-alone](MP-006-w4-s4-alone/comparison.png)|16|64|linea dividida en perfiles|0.907|0.982|10|0→0|
|[MP-006-w4-s4-inside](MP-006-w4-s4-inside/comparison.png)|16|64|linea dividida en perfiles|0.901|0.930|10|1→1|
|[MP-007-w2-s1-alone](MP-007-w2-s1-alone/comparison.png)|2|4|linea|0.742|0.958|1|0→0|
|[MP-007-w2-s1-inside](MP-007-w2-s1-inside/comparison.png)|2|4|linea|0.840|0.875|1|1→1|
|[MP-007-w2-s2-alone](MP-007-w2-s2-alone/comparison.png)|4|8|contorno|0.982|1.000|1|1→1|
|[MP-007-w2-s2-inside](MP-007-w2-s2-inside/comparison.png)|4|8|contorno|0.965|0.982|1|2→2|
|[MP-007-w2-s3-alone](MP-007-w2-s3-alone/comparison.png)|8|16|contorno|0.982|0.982|1|1→1|
|[MP-007-w2-s3-inside](MP-007-w2-s3-inside/comparison.png)|8|16|contorno|0.982|0.982|1|2→2|
|[MP-007-w2-s4-alone](MP-007-w2-s4-alone/comparison.png)|16|32|contorno|0.969|0.973|1|1→1|
|[MP-007-w2-s4-inside](MP-007-w2-s4-inside/comparison.png)|16|32|contorno|0.969|0.973|1|2→2|
|[MP-007-w4-s1-alone](MP-007-w4-s1-alone/comparison.png)|2|8|linea|0.903|0.913|1|0→0|
|[MP-007-w4-s1-inside](MP-007-w4-s1-inside/comparison.png)|2|8|linea|0.826|0.826|1|1→1|
|[MP-007-w4-s2-alone](MP-007-w4-s2-alone/comparison.png)|4|16|contorno|0.970|0.974|1|1→1|
|[MP-007-w4-s2-inside](MP-007-w4-s2-inside/comparison.png)|4|16|contorno|0.970|0.974|1|2→2|
|[MP-007-w4-s3-alone](MP-007-w4-s3-alone/comparison.png)|8|32|contorno|0.977|0.982|1|1→1|
|[MP-007-w4-s3-inside](MP-007-w4-s3-inside/comparison.png)|8|32|contorno|0.953|0.958|1|2→2|
|[MP-007-w4-s4-alone](MP-007-w4-s4-alone/comparison.png)|16|64|contorno|0.975|0.992|1|1→1|
|[MP-007-w4-s4-inside](MP-007-w4-s4-inside/comparison.png)|16|64|contorno|0.955|0.957|1|2→2|
|[MP-008-w2-s1-alone](MP-008-w2-s1-alone/comparison.png)|2|4|punto/capsula casi puntual|1.000|1.000|1|0→0|
|[MP-008-w2-s1-inside](MP-008-w2-s1-inside/comparison.png)|2|4|punto/capsula casi puntual|1.000|1.000|1|1→1|
|[MP-008-w2-s2-alone](MP-008-w2-s2-alone/comparison.png)|4|8|linea|0.800|1.000|1|0→0|
|[MP-008-w2-s2-inside](MP-008-w2-s2-inside/comparison.png)|4|8|linea|0.714|0.750|1|1→1|
|[MP-008-w2-s3-alone](MP-008-w2-s3-alone/comparison.png)|8|16|linea|0.895|0.970|1|0→0|
|[MP-008-w2-s3-inside](MP-008-w2-s3-inside/comparison.png)|8|16|linea|0.873|0.886|1|1→1|
|[MP-008-w2-s4-alone](MP-008-w2-s4-alone/comparison.png)|16|32|linea|0.896|0.979|1|0→0|
|[MP-008-w2-s4-inside](MP-008-w2-s4-inside/comparison.png)|16|32|linea|0.907|0.937|1|1→1|
|[MP-008-w4-s1-alone](MP-008-w4-s1-alone/comparison.png)|2|8|linea|0.800|1.000|1|0→0|
|[MP-008-w4-s1-inside](MP-008-w4-s1-inside/comparison.png)|2|8|linea|0.714|0.750|1|1→1|
|[MP-008-w4-s2-alone](MP-008-w4-s2-alone/comparison.png)|4|16|linea|0.895|0.970|1|0→0|
|[MP-008-w4-s2-inside](MP-008-w4-s2-inside/comparison.png)|4|16|linea|0.873|0.886|1|1→1|
|[MP-008-w4-s3-alone](MP-008-w4-s3-alone/comparison.png)|8|32|linea|0.896|0.979|1|0→0|
|[MP-008-w4-s3-inside](MP-008-w4-s3-inside/comparison.png)|8|32|linea|0.907|0.937|1|1→1|
|[MP-008-w4-s4-alone](MP-008-w4-s4-alone/comparison.png)|16|64|linea|0.915|0.954|1|0→0|
|[MP-008-w4-s4-inside](MP-008-w4-s4-inside/comparison.png)|16|64|linea|0.893|0.908|1|1→1|
|[MP-009-w2-s1-alone](MP-009-w2-s1-alone/comparison.png)|2|4|contorno|0.880|0.917|1|1→2|
|[MP-009-w2-s1-inside](MP-009-w2-s1-inside/comparison.png)|2|4|contorno|0.792|0.792|1|2→2|
|[MP-009-w2-s2-alone](MP-009-w2-s2-alone/comparison.png)|4|8|contorno|0.944|0.971|1|1→1|
|[MP-009-w2-s2-inside](MP-009-w2-s2-inside/comparison.png)|4|8|contorno|0.953|0.971|1|2→2|
|[MP-009-w2-s3-alone](MP-009-w2-s3-alone/comparison.png)|8|16|contorno|0.966|0.976|1|1→1|
|[MP-009-w2-s3-inside](MP-009-w2-s3-inside/comparison.png)|8|16|contorno|0.957|0.966|1|2→2|
|[MP-009-w2-s4-alone](MP-009-w2-s4-alone/comparison.png)|16|32|contorno|0.955|0.983|1|1→1|
|[MP-009-w2-s4-inside](MP-009-w2-s4-inside/comparison.png)|16|32|contorno|0.964|0.981|1|2→2|
|[MP-009-w4-s1-alone](MP-009-w4-s1-alone/comparison.png)|2|8|contorno|0.966|0.972|1|1→1|
|[MP-009-w4-s1-inside](MP-009-w4-s1-inside/comparison.png)|2|8|contorno|0.910|0.910|1|2→2|
|[MP-009-w4-s2-alone](MP-009-w4-s2-alone/comparison.png)|4|16|contorno|0.962|0.986|1|1→1|
|[MP-009-w4-s2-inside](MP-009-w4-s2-inside/comparison.png)|4|16|contorno|0.933|0.933|1|2→2|
|[MP-009-w4-s3-alone](MP-009-w4-s3-alone/comparison.png)|8|32|contorno|0.966|0.982|1|1→1|
|[MP-009-w4-s3-inside](MP-009-w4-s3-inside/comparison.png)|8|32|contorno|0.949|0.951|1|2→2|
|[MP-009-w4-s4-alone](MP-009-w4-s4-alone/comparison.png)|16|64|contorno|0.981|0.993|1|1→1|
|[MP-009-w4-s4-inside](MP-009-w4-s4-inside/comparison.png)|16|64|contorno|0.954|0.956|1|2→2|
|[MP-010-w2-s1-alone](MP-010-w2-s1-alone/comparison.png)|2|4|linea|0.897|1.000|1|0→0|
|[MP-010-w2-s1-inside](MP-010-w2-s1-inside/comparison.png)|2|4|linea|0.808|0.808|1|1→1|
|[MP-010-w2-s2-alone](MP-010-w2-s2-alone/comparison.png)|4|8|linea|1.000|1.000|1|0→0|
|[MP-010-w2-s2-inside](MP-010-w2-s2-inside/comparison.png)|4|8|linea|1.000|1.000|1|1→1|
|[MP-010-w2-s3-alone](MP-010-w2-s3-alone/comparison.png)|8|16|linea|0.968|0.968|1|0→0|
|[MP-010-w2-s3-inside](MP-010-w2-s3-inside/comparison.png)|8|16|linea|0.968|0.968|1|1→1|
|[MP-010-w2-s4-alone](MP-010-w2-s4-alone/comparison.png)|16|32|linea|0.932|0.947|1|0→0|
|[MP-010-w2-s4-inside](MP-010-w2-s4-inside/comparison.png)|16|32|linea|0.932|0.947|1|1→1|
|[MP-010-w4-s1-alone](MP-010-w4-s1-alone/comparison.png)|2|8|linea|0.913|0.990|1|0→0|
|[MP-010-w4-s1-inside](MP-010-w4-s1-inside/comparison.png)|2|8|linea|0.902|0.958|1|1→1|
|[MP-010-w4-s2-alone](MP-010-w4-s2-alone/comparison.png)|4|16|linea|0.928|0.977|1|0→0|
|[MP-010-w4-s2-inside](MP-010-w4-s2-inside/comparison.png)|4|16|linea|0.904|0.936|1|1→1|
|[MP-010-w4-s3-alone](MP-010-w4-s3-alone/comparison.png)|8|32|linea|0.939|0.973|1|0→0|
|[MP-010-w4-s3-inside](MP-010-w4-s3-inside/comparison.png)|8|32|linea|0.923|0.943|1|1→1|
|[MP-010-w4-s4-alone](MP-010-w4-s4-alone/comparison.png)|16|64|linea|0.953|0.980|1|0→0|
|[MP-010-w4-s4-inside](MP-010-w4-s4-inside/comparison.png)|16|64|linea|0.922|0.936|1|1→1|
