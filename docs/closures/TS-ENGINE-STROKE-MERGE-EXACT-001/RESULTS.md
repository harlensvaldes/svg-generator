# TS-ENGINE-STROKE-MERGE-EXACT-001 — entrega funcional local

2026-12-04. [Guía de uso y API](../../stroke-merge.md) · [auditoría, política y propiedad de archivos](../../superpowers/plans/2026-12-04-exact-stroke-merge.md).

## Resultado entregado

El inspector integrado incorpora **Fusión controlada** sobre la selección existente: candidatos, inversiones explícitas, simulación inmutable, anterior/posterior/diferencia, ampliación, comparación raster, aplicación explícita y recibo descargable. El núcleo `kit.merge` comparte geometría, parser, inversión, referencias y comparación con el toolkit. `findMergeCandidates`, `simulateMergeStrokes` y `mergeStrokes` se publican en la fachada con schemas. Eliminación y fusión utilizan un único transactor de mutación, registro idempotente, guardas de sesión/revisión/huella, commit e historial real. El independiente permanece de solo lectura.

La primera política admite exactamente dos recorridos abiertos, consecutivos en el orden manual coherente, con extremos numéricamente idénticos y atributos compatibles. Retiene el ID del primero en secuencia; la procedencia e inversiones quedan fuera del documento, en simulación/recibo. No añade ni retira segmentos, reconstruye curvas o desplaza terceros. Las guardas conservadoras rechazan estilos/referencias no soportados, transparencia, distintos atributos/pertenencias, marcas compactas, bifurcaciones de extremos y cierres. Se conservan exactamente todos los registros no participantes.

`tangent-continuous` exige continuidad tangente analítica exacta y mismo sentido. El bar no tiene elegibles con ese default. Se ofrece **opt-in** `round-opaque-explicit` para examinar giros con tinta opaca y caps/joins redondos, sin relajar extremos ni las otras guardas. La unión ideal de tinta redonda no demuestra igualdad de antialiasing; `rasterEquivalent` y `appearanceEquivalent` permanecen false. Esta distinción permitió conservar alternativas favorables y adversas sin aceptar una aproximación silenciosa.

## Evaluación real

El bar: **1813 recorridos, 1812 parejas adyacentes y 7248 orientaciones evaluadas**. Consulta completa, 469 orientaciones dentro de 1 px de proximidad; cero elegibles estrictos y cinco con la política redonda explícita. Mediciones locales finales: 220,1 ms para consulta estricta y 189,3 ms para explícita. Son una pasada en este equipo, no un límite universal. Maniquí (138) y cabra (166) completaron ambas consultas en 7,7–8,7 ms, sin elegibles; se preservan sus informes con causas de rechazo. No se fuerza ninguna fusión para obtener un resultado positivo.

Las cinco simulaciones del bar terminaron en **172–439 ms**, con configuración y presupuestos registrados. Dejaron idénticos documento, selección, revisión, dirty e historial. La comparación de cobertura es acumulada frente a todos los recorridos locales, sin sumar pares. Las cinco dieron pérdida/adición muestreadas cero; el raster revela diferencias que esa aproximación no detecta.

| IDs, con prefijo stroke- | Inversiones | Ángulo | Diferencias RGBA | Resolución local |
|---|---|---:|---:|---|
| 1739 / 1740 | Ninguna | 21,37° | 27 | 900 × 1001 |
| 0081 / 0082 | Ninguna | 43,56° | 0 | 900 × 857 |
| 0350 / 0349 | Ambas, explícitas | 1,48° | 4 | 900 × 806 |
| 1068 / 1067 | Ninguna | 146,30° | 12 | 900 × 923 |
| 0911 / 0912 | Ninguna | 146,30° | 3 | 900 × 877 |

Medición nativa Chrome 158 sobre las vistas existentes, con mismo encuadre antes/después en cada pareja. Las resoluciones/encuadres son distintos entre parejas; la tabla no es un ranking artístico. Informes completos, PNG y alternativas que no se aplicaron permanecen en la evidencia.

Se aplicó **solo 0081/0082 en una copia aislada**, mediante los botones reales del inspector. Las dos curvas C originales se conservan en el resultado 0081, sin conexión nueva; longitud antes/después **8,139002896114587 px**, delta medido cero. La copia pasa de **1813 a 1812** entidades y añade una sola entrada de historial. Registros no participantes y snapshot cromático idénticos. Undo y redo restituyen exactamente ambos documentos. El recibo fue descargado, el proyecto completo guardado como `B-merged-copy.trazo` y reabierto desde ese archivo; documento, `flatColor` y `colorEditor` conservaron sus datos. En este original `colorEditor` es null; el caso prueba esa persistencia, no todos los formatos cromáticos posibles.

También se comprobaron consulta de candidatos en la UI, ampliación de las tres vistas e inversiones de 0350/0349 como simulación sin aplicación. El navegador aislado no registró errores de página. El independiente cargó los 1813 recorridos con diagnóstico y sin paneles de eliminación/fusión.

El AnimationRenderer existente se capturó antes/después a igual avance normalizado 25/50/75/100 %, a 1024 × 683. La comparación RGBA de esas capturas dio **0 / 0 / 1 / 0 píxeles distintos**. La diferencia al 75 % muestra que cero en el encuadre local final no prueba igualdad en toda reproducción. Se retira un límite entre entidades en la unión; no se ha medido ahorro de tiempo/viaje ni se acredita equivalencia temporal o mejora artística. No es una película cronometrada de reproducción natural.

## Pruebas y revisión

Regresión final: **434 JavaScript aprobadas, cero fallos y una omisión histórica**, de 435; **332 Python aprobadas**, exit 0. Total **766 aprobadas**, frente a las 734 del hito anterior. La omisión conserva el fixture de cabra de una antigua ruta; no se transforma en PASS.

Los oráculos sintéticos cubren rectas/cúbicas, inversiones explícitas, giro con política estricta y opt-in, atributos/grosor/color/opacidad/pertenencias incompatibles, extremos próximos, cierres, bifurcaciones, cruce independiente preservado sin prueba topológica, marcas compactas, referencias, orden no consecutivo/incoherente, límites y cancelación. Las suites de fachada/UI cubren simulación inmutable, recibos desacoplados, una sola aplicación, replay tras undo, conflicto entre operaciones, ediciones concurrentes, sesión obsoleta, fallos posteriores al commit y vigencia/bloqueo de aplicación.

La revisión independiente no implementó archivos. Identificó tres problemas corregidos: orden manual guardado incoherente, adiciones ocultas bajo los paths posteriores y conectividad/interrupciones descritas con semántica de retirada. Su revisión final pasó 62 pruebas focalizadas sin bloqueos obligatorios identificados. Una revisión incremental posterior del comparador genérico pasó otras 51 pruebas focalizadas: `selectedInkArea` queda separado del campo histórico `removedInkArea`, la leyenda explica pérdida/adición y los avisos genéricos no afirman eliminación ni equivalencia visual/temporal. Estas ejecuciones no se suman al total de regresión.

Los intentos intermedios del guion se conservan: recibo dentro de details cerrado; cancelación solicitada después de terminar la simulación, cuando correctamente está deshabilitada; selector de captura que coincidía con diálogos cerrados. Se corrigieron los guiones y selectores. `browser-results.json` y `browser-final-run.log` acreditan la pasada final completa; los intentos fallidos no se normalizan como pruebas de producto aprobadas.

## Límites, conservación y entrega

Cobertura binaria muestreada, sin cota certificada ni composición/tiempo; parcial devuelve áreas null. Complete califica el cálculo bajo sus límites. La diferencia raster depende de las proyecciones, navegador y resolución. Tangentes de arco no demostradas, estilos extra y referencias desconocidas se rechazan. La comprobación de bifurcación usa extremos; la conectividad no demuestra topología completa. La duración y desplazamientos de vecinos pueden cambiar con inversiones. Reducir paths no demuestra una mejora visual o narrativa.

Original del Owner intacto: SHA-256 `dc8ea0c407110946362ae7afd22364ea15b2031c7a348004b8abbae67f31b25e`. Se comprueban también los originales auxiliares y fuentes protegidas. EditorDocument/lock, diagnóstico anterior, vectorización, detectores magenta, agentes permanentes y skills no se modifican. Se conserva el trabajo local anterior y sus expedientes; sin staging, commits ni push. No hay fusión masiva, conexiones entre extremos separados, solapamientos parciales, Drawing Units ni optimización autónoma.

Evidencia, copias, manifiesto SHA-256, preservación, logs y revisión: `artifacts/evidence/TS-ENGINE-STROKE-MERGE-EXACT-001/`. Script reproducible: `scripts/stroke_merge_browser_evidence.cjs`. La implementación queda disponible para utilización humana/programática y evaluación del arquitecto y Owner; estas verificaciones técnicas no sustituyen su aceptación.
