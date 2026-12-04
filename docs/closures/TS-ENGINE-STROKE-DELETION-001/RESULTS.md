# TS-ENGINE-STROKE-DELETION-001 — entrega funcional local

2026-12-04. Se implementó el mandato autorizado tras aceptar TS-ENGINE-GEOMETRIC-DIAGNOSTICS-001. [Uso y contratos](../../stroke-deletion.md) · [auditoría y distribución de responsabilidades](../../superpowers/plans/2026-12-04-controlled-stroke-deletion.md).

## Herramienta entregada

El inspector integrado de Studio incorpora **Eliminación controlada**: simulación de la selección, vistas anterior/posterior/diferencia geométrica, advertencias, comparación raster opcional, aplicación explícita y restauración con el historial. No decide por el operador. Los hallazgos del diagnóstico siguen siendo no destructivos.

El nuevo servicio compartido `kit.deletion` reutiliza EditorDocument, inventario, geometría, render, filtros de cajas y operación documental existentes. La fachada publica `simulateDeleteStrokes`, `inspectDeletionImpact`, `deleteStrokes`, `undo` y `redo` con schemas. La transacción comprueba identidad de sesión, revisión y huella antes/después del cálculo, preserva exactamente los supervivientes y su orden relativo, actualiza miembros de grupos y orden manual, conserva entidades vacías y rechaza referencias no soportadas. Utiliza un único commit del historial real y recibos idempotentes, sin aplicación parcial ni rollback ficticio ante fallo posterior de visualización.

El visor independiente conserva la lectura del original. No se habilita escritura/exportación de `.trazo` optimizado desde ese modo: un escritor completo con contexto cromático independiente queda pendiente, conforme a la prioridad integrada autorizada por el mandato. No se modifican EditorDocument ni su lock, vectorización, detectores, agentes permanentes o skills.

## Doce alternativas sobre los seis pares del bar

Las dos retiradas de cada par se simularon **antes** de cualquier modificación. Documento, selección, revisión, dirty e historial quedaron idénticos tras cada simulación. El cálculo resta de la tinta seleccionada la **unión de todos los supervivientes locales**, no únicamente el otro participante.

| Par | Alternativa retirada | Grosor px | Tinta exclusiva retirada estimada px² |
|---|---|---:|---:|
| 1372 / 1366 | 1372 / 1366 | 1,828 / 1,5 | 0 / 0 |
| 1449 / 1450 | 1449 / 1450 | 1,5 / 1,25 | 0,6654 / 0 |
| 1258 / 1257 | 1258 / 1257 | 1,842 / 1,5 | 0,4064 / 0 |
| 1087 / 1086 | 1087 / 1086 | 1,831 / 1,5 | 0,7854 / 0 |
| 1653 / 1652 | 1653 / 1652 | 1,5 / 1,469 | 0,0273 / 0 |
| 1346 / 1345 | 1346 / 1345 | 1,914 / 1,5 | 0,1549 / 0 |

IDs con prefijo `stroke-`. Configuración: inkCells=4096, maxSamples=128, resto de defaults registrado en cada impacto. Las estimaciones locales incluyen 4–7 candidatos y unas 4000 celdas, tardando aproximadamente 0,3–0,6 s por simulación en la medición del navegador. Se conservan posición temporal, zona, grupos, longitudes y atributos en `browser/alternatives-summary.json` e impactos completos. En este archivo `colorEditor` es null y `flatColor` contiene su estructura/activos históricos; no se inventa una capa cromática ausente.

El primer par muestra por qué no basta comparar dos grosores: incluso retirar el más grueso da cero tinta exclusiva **en esta estimación acumulada** por la cobertura del resto. Eso no autoriza a retirarlo ni demuestra equivalencia visual/temporal. Se mantienen expresamente las alternativas con pérdida estimada; por ejemplo retirar `1087` pierde aproximadamente 9,47% de su tinta seleccionada bajo el método activo y se conserva como alternativa adversa, sin aplicarla en el flujo UI.

## Evidencia funcional y persistencia

- Navegador Chrome aislado, sin intervenir la sesión del Owner. El archivo original permanece intacto. En copias separadas se aplicaron individualmente `1372` y `1366`, restaurando con undo/redo entre alternativas. Cada retirada dejó **1812 recorridos**, exactamente los supervivientes originales y en su mismo orden, con **una** nueva entrada de historial.
- Se descargó realmente `B-deleted-copy.trazo`, se reabrió en Studio y se contrastó su documento con el guardado. `flatColor`, `colorEditor` y el snapshot cromático permanecen exactos; no se regeneró color. La reapertura no se acredita mediante un JSON hipotético: procede de una descarga real de Guardar proyecto.
- El flujo humano también pasó: selección distinta invalida la simulación; aplicación deshabilitada hasta una simulación vigente; vistas y ampliación operativas; advertencias visibles; recibo aplicado descargable; undo/redo exactos; diagnóstico y visor independiente siguen disponibles sin eliminación offline. Cero errores de navegador en las ejecuciones finales.
- Comparación raster opcional de las vistas del inspector: al simular `1366`, **0 píxeles RGBA distintos** de 831600, a 900×924; para la alternativa adversa `1087`, **165 distintos** de 792000 a 900×880. Esta última solo se simuló y el documento permaneció intacto. Son proyecciones a resoluciones/encuadres concretos, no certificación sobre cualquier render o secuencia.
- Además se usó el **AnimationRenderer existente** para capturas anterior/posterior a progresos normalizados 25/50/75/100%, sobre las dos alternativas aplicadas a copias. Los mapas RGB derivados registran diferencias pequeñas, incluidas 2 muestras distintas a 1024×683 en el estado final de cada alternativa. No se equiparan estos renders a las proyecciones locales anteriores ni se ocultan diferencias por tener cobertura geométrica perdida cero. No se declara equivalencia temporal ni naturalidad artística a partir de estas capturas por avance; no son una película de reproducción natural cronometrada.

Los dos primeros intentos del guion de persistencia tuvieron problemas del propio guion: botón Guardar dentro de Archivo cerrado y confirmación de reemplazo de sesión modificada no aceptada por el navegador aislado. Se corrigió el guion para abrir el menú y aceptar ese diálogo exclusivamente en las copias de evaluación. `browser-results-attempt02.json` conserva el intento fallido de reapertura; `browser-results.json` acredita la ejecución final. No hubo que modificar el guardado de producto ni normalizar datos de color para obtener el resultado.

## Pruebas y revisión

Regresión completa final: **402 pruebas JavaScript aprobadas, 0 fallos, 1 omitida histórica**, de 403; **332 Python aprobadas**, exit 0. Total **734 aprobadas**. La omisión sigue siendo el fixture de cabra en su antigua ruta y no se transforma en PASS. Los anteriores casos del diagnóstico se mantienen en la suite.

Se cubren eliminación individual/múltiple, ejes directos/invertidos, grosores/color/opacidad diferentes, marcas compactas con tinta exclusiva, cobertura por unión de varios supervivientes, IDs inválidos/duplicados/totalidad, referencias y entidades vacías, simulaciones inmutables, sesión/revisión y diagnósticos obsoletos, undo/redo, concurrencia/idempotencia, cancelación previa, errores después del commit, caché/recibos desacoplados y vigencia de la UI durante aplicación diferida.

Se delegaron núcleo, fachada, UI, navegador y revisión independiente con archivos delimitados. El revisor final no implementó los cambios revisados. Identificó tres problemas corregidos con regresiones: referencias por claves de metadatos, marcas compactas no resueltas que podían parecer pérdida cero y desbloqueo prematuro del flujo UI durante una aplicación. Su revisión final verificó **31/31 pruebas focalizadas** y no dejó bloqueos obligatorios identificados.

## Límites y conservación

La cobertura es numérica y binaria, sin composición/opacidad/tiempo; la conectividad es proximidad entre extremos. Se informa método, resolución, presupuestos y recorridos no resueltos. Cuando falta evidencia de algún seleccionado se devuelve parcial con áreas null, nunca pérdida cero ficticia. La comparación raster nativa es una medición dependiente del navegador de las vistas del inspector; no reproduce atributos extra que esa proyección no representa. Los supervivientes sí conservan esos atributos literalmente en el documento. Una modificación de límites de tinta puede alterar su relación con regiones coloreables aun manteniendo exactamente los archivos de color.

EditorDocument exige conservar al menos un recorrido; retirar todos se rechaza. Los grupos/zonas vacíos se conservan hasta limpieza explícita. Los recibos y el historial tienen los límites de vida/capacidad de la página existentes. No hay optimizador autónomo ni fusión, recorte, sustitución o conexiones nuevas. No se realizó eliminación masiva de los 974 hallazgos.

La fuente del Owner conserva SHA-256 `dc8ea0c407110946362ae7afd22364ea15b2031c7a348004b8abbae67f31b25e`. Evidencias/copias separadas, capturas, informes y scripts se encuentran en `artifacts/evidence/TS-ENGINE-STROKE-DELETION-001/`. Los expedientes y paquetes históricos permanecen intactos. Se conserva `main`/HEAD previo, sin staging, commits ni push. La evaluación del arquitecto y Owner sigue separada de estas comprobaciones técnicas.
