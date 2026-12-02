# Informe de experiencia operativa

**TS-OT-DETERMINISTIC-TOOLS-001 · apartado 14 · 2 de diciembre de 2026.**

Registro compacto de cómo se hizo el trabajo, para comparar con iteraciones futuras. No contiene porcentajes de ahorro ni de determinismo: no hay una medida que los sostenga.

## Herramientas reutilizadas

| Herramienta existente | Para qué se usó |
|---|---|
| `EditorDocument.pathSegments` | Única lectura del texto `d`; toda la geometría del módulo parte de sus segmentos. |
| `EditorDocument.validate` | Regla de estructura del validador y valores por defecto del inventario. |
| `EditorDocument.normalizePath` | Comparación con el SVG incrustado y con los trazos del motor. |
| `EditorDocument.reversePath` | Reproducción del registro de inversiones. |
| `EditorDocument.history`, `commit`, `undo`, `redo` | Prueba de recuperación de estados. |
| `EditorDocument.move`, `setPass`, `assignZone`, `createZone`, `group`, `ungroup`, `moveZone`, `setOrderPolicy`, `applyAnalysis`, `removeStrokes` | Reorganizaciones legítimas de las pruebas y escenarios de los análisis. No se usan en el módulo. |
| `StudioEditor.serialize` y `StudioEditor.geometry` | Captura de solo lectura del documento activo. |
| Controles visibles del Studio | Abrir proyecto, selección en la lista, Invertir dirección, Deshacer, Rehacer, Zona principal, Quitar conjunto, Desagrupar: comprobaciones en una pestaña de pruebas. |
| `node:test` | Pruebas del módulo, igual que las del repositorio. |
| PyMuPDF | Imágenes PNG de algunas vistas, para revisarlas sin un visor de SVG. |
| Microsoft Edge sin interfaz, con perfil temporal | Comprobación final del visor con ratón y rueda reales, fuera del navegador del Owner. |
| Agente de revisión independiente (solo lectura) | Dos pasadas de revisión del módulo en busca de veredictos `PASS` falsos, fallos y regresiones. |
| Proyectos existentes | Cabra (166 trazos) y maniquí del tutorial (138 trazos), solo leídos. |
| Suites existentes | 158 pruebas de Node y 35 de Python, sin cambios respecto a la línea base de la auditoría. |

## Capacidades nuevas

- Huella reproducible del documento y lectura uniforme de proyecto, edición, captura y documento.
- Inventario por trazo con procedencia de cada dato, resúmenes de zonas y grupos y saltos de la secuencia.
- Geometría sin navegador: longitud, extremos, cajas y dirección.
- Correspondencia entre el documento y los trazos originales del motor guardados en el proyecto.
- Vistas SVG: completa, mapa de identificadores paginado, zona, grupo, pasada, trazo individual, recorte, aislamiento, inicio, final y sentido.
- Visor auxiliar con filtros, selección, zoom y desplazamiento.
- Captura del Studio activo que solo lee y detecta documentos que cambian.
- Validador D0/Df con 18 reglas y registro de inversiones con deshacer y rehacer.
- Línea de órdenes y paquete distribuible con manifiesto.

## Limitaciones observadas

| Limitación | Efecto | Qué se hizo |
|---|---|---|
| La sesión organizada de Julio César ya no existía: la pestaña estaba en su estado inicial al empezar. | No hay captura viva de 390 trazos. | Se registró como no disponible. No se regeneró. |
| La pestaña abierta de la cabra no era la sesión organizada, sino una extracción sin zonas de otra sesión. | No sirve como D0 de esa organización. | El validador lo detectó por contenido: geometría e identidad coinciden, la referencia de revisión de color no. Se informa tal cual. |
| El contexto del proyecto no se puede leer de una sesión viva. | Las reglas de contexto quedan `INDETERMINADO` con capturas. | Veredicto de documento aparte. |
| La herramienta de navegador no pudo abrir pestañas nuevas por su vía normal ni escribir archivos. | Las pestañas de prueba se abrieron desde el contexto de una página existente; los resultados grandes llegaron como archivos de texto. | Tres scripts pequeños para extraer el JSON y la imagen. |
| La herramienta de navegador dejó de estar disponible antes de la comprobación final. | El visor, modificado tras la revisión, no se podía volver a comprobar por esa vía. | `verify_viewer.cjs`: un navegador sin interfaz propio, manejado por el protocolo de DevTools, sin paquetes. Las comprobaciones del Studio activo no se repitieron: su código de captura no cambió. |
| PowerShell altera los caracteres no ASCII al pasar texto a otro programa. | Tres archivos quedaron con «?» en lugar de tildes. | Se detectó al revisarlos y se reescribieron; el script de captura es ahora solo ASCII y tiene `--out`. |
| El navegador integrado tiene una ventana pequeña. | Las capturas del visor muestran una disposición estrecha. | El visor ajusta la vista al alto disponible. |
| `reversePath` no admite «M x y Z». | Ese recorrido no se puede invertir. | Documentado; no se modificó `EditorDocument`. |
| El renderizador de PyMuPDF ignora los recortes del SVG. | El dibujo invadía el pie de la vista. | El pie tiene fondo propio. |

## Scripts auxiliares que podrían evitarse

| Script | Por qué existió | Qué lo evitaría |
|---|---|---|
| `extract_tool_result.py`, `split_probe_capture.py`, `save_viewer_check.py` | La herramienta de navegador devuelve los resultados como texto y no escribe en disco. | Una acción del Studio que descargue la captura, o un controlador de navegador con acceso a archivos. |
| `verify_inversion.cjs` | Unir la captura de cuatro estados con el registro y el validador. | Una orden `trazos record` que añada un evento a partir de dos capturas. |
| `normalize_line_endings.py` | Los archivos se escribieron con finales de línea de Windows. | Escribirlos ya con LF. |
| `render_png.py` | Ver las vistas sin un visor de SVG. | Ninguno necesario: el visor y cualquier navegador las abren. |
| Láminas numeradas y extracción auxiliar del ejercicio de la cabra | No había forma de ver los identificadores sobre el dibujo. | **Ya evitados:** `trazos render --labels all --page all` y el visor. |

Los scripts de construcción de evidencias (`build_examples.cjs`, `escenarios.cjs`, `build_backlog.py`, `capture_state.py`, `verify_package.py`, `verify_viewer.cjs`) no son auxiliares de operación: reproducen los entregables.

## Revisión independiente

Un agente de revisión, con acceso de solo lectura, examinó el módulo dos veces buscando formas de obtener un `PASS` sin que se hubiera conservado el documento, fallos con entradas mal formadas y regresiones.

| Pasada | Hallazgos | Ejemplos | Resultado |
|---|---:|---|---|
| Primera | 15 | Una anchura de lienzo no válida permitía insertar marcado en una vista; un snapshot modificado después de leerlo daba `PASS`; un proyecto sin las secciones que debe acreditar daba `PASS`; un SVG incrustado con una transformación o un relleno daba `PASS`; radios de arco diminutos producían valores no finitos. | Los 15 corregidos, una prueba por hallazgo en `tests/hardening.test.cjs`. |
| Segunda | 3 | Un trazo sin atributo `stroke` en el SVG incrustado, o una raíz en otro espacio de nombres, daba `PASS`; un grupo sin identificador no hacía fallar su regla; el centro de un arco diminuto completo se perdía por desbordamiento. | Los 3 corregidos, con casos añadidos a las mismas pruebas. La segunda pasada confirmó cerrados los 15 anteriores. |

La relación completa está en `pruebas/revision-independiente.md`. No hubo una tercera pasada: los tres últimos arreglos están cubiertos por pruebas, no por otra revisión.

## Trabajo determinista

Todo lo que hace el módulo: huella, lectura, inventario, geometría, selección por criterios, vistas, comparación D0/Df, reproducción de inversiones, empaquetado. La misma entrada da la misma salida; el ZIP del paquete se construyó dos veces con el mismo SHA-256.

No es determinista por sí mismo, y el módulo lo marca: las medidas del navegador en una captura viva.

## Decisiones que requirieron razonamiento

- Qué campos son organizativos y cuáles protegidos, y proteger por defecto lo desconocido.
- Tratar una inversión sin registro como `INDETERMINADO` y no como `FAIL`, siguiendo el contrato, y un cambio de escritura con la misma curva como `FAIL`.
- Tratar el SVG incrustado como dato derivado y comprobarlo contra el documento, tras confirmar en el código y en los dos proyectos que el Studio lo regenera al editar.
- Fijar `EditorDocument` por la huella de su forma con LF, al ver que Git lo entrega con otros finales de línea.
- No guardar una copia de `EditorDocument` en el repositorio y generarla solo en el paquete.
- Interpretar que la pestaña de la cabra era otra sesión y no presentarla como origen del proyecto guardado.
- Las conclusiones de los dos análisis: que la limpieza no necesita reserva, que el coste de los microtrazos es organizativo y que la representación con subrecorridos no conviene.
- Clasificar cada entrada del backlog como defecto, mejora, hipótesis o funcionalidad nueva, y proponer prioridades.
- La disposición de etiquetas: cuántas por página y cuándo atenuar el resto.
- Qué hacer con cada hallazgo de la revisión: en todos los casos se optó por la lectura más estricta (lo que no se puede acreditar es `INDETERMINADO`, lo que el Studio no habría escrito es `FAIL`).

## Fricción operativa restante

- Capturar el documento activo exige automatización del navegador; una persona no tiene un botón para ello.
- Editar sigue haciéndose control a control en la interfaz. El módulo no aplica cambios, por mandato.
- El visor es una página aparte: hay que guardar o capturar y abrir el archivo.
- No existe un D0 guardado de la organización de la cabra; los trazos del motor incluidos en el proyecto permiten comprobar geometría, no el resto.
- En zonas densas el mapa completo sigue siendo apretado: hay que ampliar o filtrar.
- El registro de inversiones lo construye quien opera, acción por acción.
- El validador no reproduce las políticas de orden.

## Medidas para comparar iteraciones

Valores de esta iteración, en este equipo. Sirven de referencia, no de objetivo.

| Medida | Valor |
|---|---|
| Scripts auxiliares de operación fuera del módulo | 6, de ellos 3 por límites de la herramienta de navegador |
| Scripts de comprobación añadidos por falta de herramienta de navegador | 1 (`verify_viewer.cjs`) |
| Órdenes para obtener el mapa completo de identificadores de un proyecto | 1 |
| Páginas del mapa de la cabra, 42 etiquetas por página a 1 200 px | 4, con 0 etiquetas solapadas |
| Tiempo de `inspect` · mapa completo · `validate`, cabra | 119 · 165 · 136 ms (mediana de 5) |
| Tiempo de `inspect` · mapa completo · `validate`, maniquí | 159 · 192 · 238 ms (mediana de 5) |
| Reglas del validador | 18 |
| Reglas `INDETERMINADO` al comparar un proyecto guardado consigo mismo | 0 |
| Reglas `INDETERMINADO` con una captura viva como documento final | 2, las de contexto |
| Alteraciones introducidas en documentos reales y detectadas | 17 de 17 en cada proyecto |
| Reorganizaciones legítimas aceptadas en documentos reales | 6 de 6 en cada proyecto |
| Pruebas del módulo | 95, todas correctas |
| Hallazgos de la revisión independiente corregidos | 18 de 18 (15 en la primera pasada y 3 en la segunda) |
| Pruebas existentes del repositorio | 158 de Node y 35 de Python, sin cambios |
| Diferencia máxima de longitud frente al navegador | 0,0011 px en 304 trazos |
| Campos del Studio que cambiaron tras capturar | 0 de 21 sondeados en la pestaña de pruebas y 0 de 19 en la de la cabra |
| Líneas de `src/` · de `tests/` | 1 234 · 1 382 |

Para una iteración futura convendría añadir: número de acciones de interfaz por trazo reasignado, tiempo hasta localizar un identificador dado y número de capturas descartadas por obsoletas. Ninguna se midió ahora.
