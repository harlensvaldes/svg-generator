# TS-ENGINE-GEOMETRIC-DIAGNOSTICS-001 — auditoría previa del inspector

Fecha: 2026-12-04. Alcance: mandato principal y addendum de reutilización. Estado: auditoría y propuesta de extensión; implementación diagnóstica pendiente. No se ha modificado código de producto.

## Resultado

Existe una base compartida suficiente para ampliar el inspector sin construir otro. El visor independiente y el inspector integrado usan `studio/herramientas/trazos-deterministas`. Su inventario, gramática, medidas, filtros, selección, renderizado y procedencia deben conservarse. Las categorías de redundancia, comparación entre recorridos, cobertura y detección contextual de microtrazos todavía no están implementadas en ese núcleo.

La pasada `micro` es una asignación organizativa, potencialmente manual. No es un diagnóstico de defecto. La conservación D0/Df tampoco acredita ausencia de redundancias dentro de D0.

## Estado y método

- Rama `main`, HEAD `15916f00753d58bb04bffc3d4724da741b3c1aa2`; `git status --short` inicial vacío. Los artefactos ignorados sí existen y se preservan.
- Se consultó primero el grafo MCP `trazostudio-main`. No devolvió definiciones del inspector JavaScript ni de la fachada. Algunos snippets Python presentaron desplazamientos respecto al archivo actual. Se completó la auditoría con las fuentes vigentes; no se atribuye al grafo cobertura que no ofrece.
- Se leyeron los módulos del inspector, render, geometría, lectura de proyectos, entrada UMD/Node, CLI, visor/boot, adaptador integrado, modelo, fachada estructurada, pruebas, documentación y empaquetado. Se examinó la cadena Python de extracción y los antecedentes identificados abajo.
- Verificación actual: **332 pruebas Python pasan**; **348 pruebas JavaScript pasan y 1 omitida**, de 349. Total: **680 aprobadas, cero fallos, una omitida**. Logs en `artifacts/evidence/TS-ENGINE-GEOMETRIC-DIAGNOSTICS-001/audit/`.
- La omisión busca la cabra en Downloads. Existe una copia de 166 trazos en el expediente de integración. Una ejecución suplementaria de `real-cases.test.cjs` con `TRAZOS_CABRA` apuntando a esa copia dio **2/2**, sin omisiones. No reemplaza ni reescribe el resultado de la base.

## Capacidades: existente, reutilizable y ampliación

| Capacidad | Visor independiente | Integración Studio / IA | Decisión |
|---|---|---|---|
| Apertura | `.trazo`, captura o documento JSON; `viewer/index.html`, lanzador `Abrir visor de trazos.cmd`; funciona desde disco | Documento activo mediante captura coherente de `createReader`; lectura pública `organization.getDocument/inspect` | Reutilizar `project.read` y el inventario; no nuevo formato ni lector |
| Gramática y modelo | `EditorDocument.pathSegments`, `validate`, `normalizePath`, `reversePath` | Mismo EditorDocument v2 fijado por lock | Reutilizar; ninguna modificación del modelo o parser |
| Identidad | IDs reales, posición separada, huella canónica, defaults y extras declarados | IDs exactos en fachada; `documentId/revision/fingerprint` para selección | Conservar; añadir identidad del análisis y de cada hallazgo |
| Geometría individual | Extremos, cierre sintáctico, comandos, longitud, bbox del eje y de tinta | Mismo inventario; el panel integrado muestra longitud, grosor, inicio y final de un seleccionado | Reutilizar medidas; ampliar comparación y detalle multitrazo |
| Selección | Clic, selección múltiple, añadir/quitar, lista, IDs/sufijos inequívocos, zonas/grupos/pasadas | Selección real del editor, selección estructurada con expected vigente | Reutilizar; seleccionar los IDs de un hallazgo es una acción visual |
| Filtros | `inspector.select`: IDs, zona/grupo por ID o nombre inequívoco, pasada, sin zona, fijación | UI: ID/zona/grupo/pasada; `StructuredOrganization.filter/query`: IDs exactos, cierre y rangos de longitud/grosor/ancho/alto de bbox | Reutilizar sus semánticas; añadir filtro de categoría sin duplicar filtros geométricos |
| Navegación | Lienzo completo, encuadrar selección, rueda, +/−, arrastre y teclado | Inspector: encuadre/full; navegación propia del lienzo editor | Conservar; llevar el hallazgo al encuadre ya existente |
| Aislamiento y contexto | Resto normal/atenuado/oculto; imagen original con opacidad | Ocultar/atenuar resto; capas de referencia ocultas al acotar inspección | Reutilizar, preservando la elección previa del usuario |
| IDs y dirección | Etiquetas paginadas, inicio/final, triángulos de sentido, eje fino, colores por pasada/zona | IDs paginados; marcas de extremos del editor; adaptación de escala en `paint` | Reutilizar render/overlays; añadir colores estables por participante y leyenda |
| Comparación visual | Puede seleccionar y dibujar varios recorridos juntos o uno aislado | Puede seleccionar varios; detalle agregado y un solo detalle individual | Falta una comparación coordinada A/B/superpuesta y diferencias visibles; ampliar estos consumidores |
| Comparación matemática | `integrity` compara conservación D0/Df y correspondencia con sourceStrokes por ID | No hay análisis A–H ni consulta de evidencia de hallazgos | Nuevo servicio puro dentro del toolkit existente, no un segundo inspector |
| Cobertura | `inkBounds` es una expansión rectangular del bbox del eje; no un área de tinta ni una intersección | Sin medición de cobertura compartida | Añadir medida explícita con resolución/método; no reinterpretar inkBounds como cobertura |
| Microtrazos | Colección `pass === micro`; medidas individuales y filtros | Consultas por longitud y grosor; clasificación de zonas separada | Diagnóstico contextual G/H nuevo; no inferir defecto de pasada o longitud |
| Exportación | SVG de la vista, inventario JSON, copia IDs; CLI inspect JSON/CSV, render, fingerprint, validate, capture-script/import-capture | Captura estructurada y fachada JS local, sin transporte externo | Añadir informe diagnóstico y consultas a las entradas actuales |
| Determinismo/no mutación | Lectura congelada, funciones sin DOM, render como texto SVG | Caché por huella, reintento acotado y rechazo de captura incoherente; selección sin commit | Conservar; caché diagnóstica por huella/configuración, resultados fuera del documento |
| Distribución | UMD sin dependencias; boot carga EditorDocument del repositorio o copia vendor; paquete con manifiesto y pin | Verificación SHA-256 LF antes de habilitar inspector y fachada | Ampliar entradas/cargas y pruebas del paquete; no reescribir ZIP históricos |

La consulta estructurada ofrece más filtros numéricos que la UI independiente. `inspector.select` no valida ni ejecuta por sí solo esos rangos: los aplica `StructuredOrganization.filter`. Reutilizar esa operación, sin prometer filtros que una entrada no ejecuta.

## Motor existente y límites de reutilización

| Área | Implementación actual | Consecuencia para el diagnóstico |
|---|---|---|
| Representación | `svg_generator/models.py:Stroke`: puntos, width/color/closed/identifier/circle/outer/source_width; longitud de polilínea o circunferencia | Diagnosticar el `d` que realmente está guardado, no confundir longitud previa a simplificación con longitud de salida |
| Línea central | `tracing._graph`: skeletonize, vecindad de ocho y control de diagonales; chains/continuaciones; `extract_strokes` | Antecedente causal; no volver a vectorizar para inspeccionar ni modificar extracción |
| Puntos compactos | Un componente de un punto se representa con un segmento de **0,05 px** y ancho detectado | Los segmentos casi puntuales son una representación deliberada del motor; no un defecto automático |
| Ramas cortas | `_prune_spurs` retira ramas terminales contenidas en radio de unión, hasta tres pasadas; umbral `min(3.5, radio + 0.75)` | Operación de extracción destructiva, no reutilizar como acción diagnóstica |
| Simplificación | `geometry._reduced_indices`, `path_data`: reducción y cúbicas verificadas contra polilínea y límites | Auditar y preservar; comparar geometría aunque su parametrización difiera |
| Duplicados | `engine._remove_duplicate_paths`: caminos abiertos, no circle, candidato por extremos serializados/width/color/outer, geometría serializada directa/inversa | Lógica limitada y destructiva dentro de conversión; no llamarla sobre el documento ni trasladarla como detector universal |
| Longitud mínima | `TraceOptions.min_path_length`, opcional 0–50 px, filtra antes de ordenar | No invocar; el hito no autoriza descartar nada |
| Grosor | `_widths`: distancias, normales muestreadas a 0,25 px, filtrado y ajuste por cavidades; segmentación ante variaciones sostenidas | Un rasgo puede quedar repartido entre varios anchos y aportar cobertura solapada sin ejes coincidentes |
| Clasificación/orden | `grouping`: micro si L < max(2, 0.006D) y width < 0.65 mediana; orden por anchura/proximidad/zonas/pasadas; asignaciones fijables | No reutilizar como juicio artístico, defecto o política nueva; no cambiar orden ni dirección |
| Persistencia | `.trazo` JSON contiene fuente/opciones/result/editor/colorEditor/flatColor; `EditorDocument` v2 contiene recorridos, zonas, grupos, máscara y política | Diagnósticos efímeros o informes externos; ninguna sección persistida ni entrada de historial nueva |

`geometry.describe` reutiliza segmentos M/L/C/A/Z, extremos analíticos y cuadratura adaptativa para longitudes curvas. `LENGTH_TOLERANCE = 1e-7` px por segmento es criterio de parada, no cota probada. `geometry.walker(d, step)` produce polilínea para vistas: curvas con 4–512 muestras por segmento, rectas con sus extremos. **No garantiza** un error máximo de distancia y no convierte una igualdad muestreada en igualdad exacta. La ampliación debe declarar su error/resolución y cuándo se alcanza un límite.

No se localizó índice espacial general de pares reutilizable en el toolkit/fachada. Hay bbox ya calculados y `zoneGrid` de clasificación; este último no es un índice exhaustivo de proximidad entre recorridos. Hace falta filtrado espacial diagnóstico sobre los bbox existentes. El peor caso denso debe declararse y medirse, sin afirmar complejidad subcuadrática universal.

El flag `closed` actual significa terminación Z. Un recorrido puede volver geométricamente al inicio sin Z, como los contornos nasales de V21-03. El diagnóstico debe separar ambas nociones sin alterar el contrato existente.

## Pruebas reales de esta auditoría

| Fuente | Trazos | Pasadas main/detail/micro | Lectura+inventario puntual | Estado |
|---|---:|---|---:|---|
| `experiments/mosquitos-test/El-bar-del-zumbido.trazo` | 1813 | 245 / 598 / 970 | 154 ms | Válido, 7 zonas y 5 grupos; todos con zona y pasada fijadas |
| `docs/assets/tutorial-trazos/maniqui-ejemplo.trazo` | 138 | 37 / 87 / 14 | 57 ms | Válido; 1 zona vacía reportada, no retirada |
| `output/implementation/TS-OT-STUDIO-INTEGRATION-001/casos/cabra.trazo` | 166 | 68 / 62 / 36 | 20 ms | Válido; copia histórica disponible |

Son tiempos de una lectura local, no un benchmark del futuro detector. Los tres archivos conservan sus bytes después del inventario. Huellas, hashes, tiempos y medidas completas en `real-inventories.json`.

En el bar, la consulta estructurada existente `{lengthMax: 0.051}` devuelve `stroke-1633`, `stroke-0935`, `stroke-1028`, todos de aproximadamente 0,05 px y ancho 1. La consulta de dos IDs devuelve el orden documental, no el orden del argumento. `existing-tool-probes.json` registra consultas, render y conservación de inventario/fuente.

**Comprobación visual actual:** Chrome abrió `viewer/index.html` desde disco y cargó el bar mediante su selector. Se observó el dibujo completo y la huella `2803573b4d97a554…`; se seleccionó `stroke-1633`, se encuadró y se consultaron sus extremos, longitud y grosor. Después se seleccionaron `stroke-1632` y `stroke-1633` y se encuadraron juntos. Se verificaron el resaltado, contexto atenuado y marcas de inicio/final; el panel detalla el último recorrido, no diferencias de pares. La pestaña queda disponible. Las capturas observadas están en la conversación; no se atribuye a ellas un PNG guardado en el expediente.

En la sesión Studio ya abierta en `127.0.0.1:8765`, sobre **otro documento de 755 trazos**, se comprobó el inspector integrado: filtro ID `1` redujo visibles a 1 y al vaciarlo volvieron a 755, con 0 seleccionados. Se restauró el filtro vacío; no se abrió el bar encima ni se guardó esa sesión. No se afirma identidad de código servido/disco ni conservación byte a byte del estado vivo a partir de la sola interfaz. La no mutación documental del adaptador está cubierta por pruebas actuales; esta comprobación UI acredita filtro/restauración visibles.

Playwright no pudo usar su perfil porque estaba ocupado; no se cerró ni se intervino ese navegador. Se utilizó Computer Use nativo. Las vistas SVG duraderas `bar-overview.svg`, `bar-1633.svg`, `bar-pair.svg` se generaron con **el render existente**; no son una nueva herramienta ni diagnósticos de redundancia. El render usa grosor mínimo de presentación y etiquetas; no permite deducir cobertura al píxel de esas vistas.

## Antecedentes recuperados, sin reescribir dictámenes

- **Cabra y maniquí:** inventarios actuales arriba. `output/implementation/TS-OT-DETERMINISTIC-TOOLS-001/analisis/optimizacion-microtrazos.md` y `datos-microtrazos.json` separan coste organizativo de tinta: 36/166 y 14/138 microdetalles históricos; muchos fijados por operador. Su propuesta de Drawing Units/fusión/retirada no entra en este hito.
- **Conejo:** `docs/closures/TS-OT-RELEASE-1.0.0-001/redundancia-geometrica.json` conserva `stroke-0334/0335`: ejes inversos y grosores 1/1,031 px; punto correcto 604.833 476.167. Las tres rutas originales que cita no están presentes actualmente, incluida `output/conejo-cocinero.trazo`. Se conserva como evidencia histórica, no reproducción actual sobre original ni original reconstruido.
- **Doodle V2.1:** expediente `output/validation/TS-DB-DOODLE-V21-FUNCTIONAL-VALIDATION-001/` disponible, incluidos SVG, máscaras, informes e inventario; la evaluación artística original está en `output/experiments/doodle-direction-20261203/v2.1/evaluation-01/`. No se repitió generación ni extracción.
- **Pupila V21-05:** se releyó el SVG original disponible con `project.svgPaths` y `geometry.describe`. `stroke-0061/0062`: longitudes 6,32845/8,59740 px, grosores 13,91/2,037 px, continuidad exacta en (565.409,243.909). La medición histórica de cobertura 4x/umbral gris <128 da 93,67% de la tinta de 0062 cubierta por 0061 y 1,25 px² únicos. **Esa cobertura no se ha recalculado aquí**: no prueba identidad de centros ni intercambiabilidad temporal.
- **V21-03:** relectura actual de `0058/0059/0060/0061` confirma longitudes y extremos. Los dos contornos retornan al inicio sin Z; microtrazos 0059/0061 miden 0,05/1 px y grosor 1. El informe histórico acredita tinta única dentro de cavidades y tintes previos del raster, no redundancia con sus contornos. El diagnóstico geométrico no debe atribuir por sí solo causa cromática ni intención artística.
- `historical-recheck.json` registra hashes de los SVG actuales y las medidas reobtenidas. Las superficies, animaciones, contactos y causas raster anteriores se citan como antecedentes, sin certificar nuevamente sus campañas.

## Extensión propuesta para revisión

La única vía compatible con el addendum es ampliar el toolkit y sus consumidores actuales. Un inspector nuevo, un motor paralelo Python o un servicio API/MCP adicional violarían el encargo. Añadir solo botones sobre el inventario tampoco cubriría las categorías A–H ni la cobertura.

1. Añadir un módulo UMD `src/diagnostics.js` al toolkit, inyectando EditorDocument y la geometría existente mediante `src/index.js`. Entrada: inventario válido y configuración explícita. Salida: informe estructurado separado del documento. Reutilizar parser, medidas, huellas y bbox. Algoritmos exactos únicamente donde demostrables; aproximaciones con método, tolerancias, resolución, saturación y limitaciones.
2. Separar coincidencia del eje, sentido, cobertura de longitud y cobertura de tinta. Guardar grosor, color y atributos adicionales/temporales disponibles; no declarar equivalencia visual por igualdad del eje. Calcular pares candidatos por bbox expandido y orden estable. Analizar autosolapamientos separando contacto/cruce puntual de longitud solapada positiva.
3. Emitir A–H como candidatos de revisión. Para G/H combinar L absoluta/relativa, L/grosor, cercanía/conectividad y aportación de cobertura. Marcas compactas o intención desconocida deben permanecer protegidas frente a una interpretación automática de defecto. No hay eliminación autorizada, ni siquiera en hallazgos geométricamente exactos.
4. Ampliar el inspector existente con resumen, filtro de categoría, lista paginada y detalle del hallazgo. Seleccionar un hallazgo lleva sus IDs a la selección actual y permite encuadrar. Reutilizar `render.view` para mostrar A, B y superposición sobre un mismo encuadre, con colores/leyenda y eje/grosor real diferenciados; añadir intervalos/diferencias medidos por el núcleo, no calculados por cada UI. Toda modificación de colores es de vista. Ambos consumidores conservan todos sus controles actuales.
5. Ampliar `StudioEditor.organization` con consultas de diagnóstico/evidencia/comparación/configuración, descritas por discovery y protegidas frente a resultados obsoletos. Reutilizar `inspect/query/select` y expected, sin invocar applyOrganization. Extender la CLI existente con acceso al mismo núcleo. No nuevos transportes, agente ni skills.
6. Mantener resultados/cache fuera de `.trazo`, EditorDocument, historial, maskEdits, grupos, zonas, orden y apariencia. Invalidar al cambiar huella/configuración/instancia; no servir un resultado antiguo como vigente. Selección y encuadre son acciones visuales explícitas y deben poder volver al contexto previo.

Contrato mínimo de informe: versión del algoritmo, fuente y huella, configuración completa, unidades px/px²/ratios, límites activos, estado completo/parcial, contadores y hallazgos. Cada hallazgo: ID estable, categoría, IDs exactos, localización, medidas direccionales A→B/B→A, evidencia, certeza geométrica y límites interpretativos. Campos no calculables se declaran ausentes/no disponibles, no cero.

## Verificación de la futura implementación

Pruebas con oráculos conocidos para A–H: directos/inversos, subdivisiones/parametrizaciones distintas, contención, solapamiento parcial, curvas/arcos, cierres sin Z, autosolapamientos, paralelos legítimos y cruces puntuales. Grosor/color/opacidad/extras distintos no deben producir equivalencia automática. Incluir longitudes casi cero y marcas compactas intencionales; casos conectados y próximos; configuraciones inválidas; límites de muestreo y entrada no válida.

Verificar identidad/reproducibilidad, lectura inmutable, UI/CLI/fachada con el mismo informe, invalidación tras cambio/undo/apertura, conservación de selección/historial/revisión/dirty, guardado/reapertura sin persistir diagnóstico y funcionamiento del visor desde disco y paquete. Medir ilustraciones dispersas y densas con número de candidatos, memoria, tiempos y resultados parciales explícitos. El bar de 1813 trazos es un caso real de carga, no una prueba del límite de 50000. Ejecutar regresión completa, conservar skip y resultados históricos por separado.

No usar disminución del número de recorridos como indicador de calidad. No modificar vectorización, detectores magenta, dibujante, agentes/skills, originales o ZIP históricos. No generar imágenes IA, implementar Drawing Units, eliminar/fusionar/invertir/reordenar, crear commits ni push. La evaluación del arquitecto y Owner sigue separada de pruebas técnicas.

## Estado de entrega

Auditoría previa y propuesta documentadas; inventarios, consultas existentes, vistas y regresión disponibles localmente. **Núcleo A–H, comparación de cobertura, nueva vista de hallazgos y consultas diagnósticas todavía pendientes de implementación.** Este documento no es el informe de cierre funcional del hito.

Verificación final: HEAD y rama conservados, ningún archivo versionado modificado ni contenido preparado en el índice. `git status --short` muestra este informe nuevo y `experiments/mosquitos-test/` sin seguimiento; el proyecto aportado por el Owner se conserva en su ubicación y con el SHA-256 comprobado. No se preparó ni publicó. Los tres proyectos inspeccionados mantienen sus hashes; `preservation-final.json` y `manifest.json` recogen la comprobación y el inventario de evidencia local. `git diff --check` satisfactorio. No se hizo commit ni push.
