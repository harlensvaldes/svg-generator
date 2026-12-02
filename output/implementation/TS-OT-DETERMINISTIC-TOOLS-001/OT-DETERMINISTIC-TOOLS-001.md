# OT-DETERMINISTIC-TOOLS-001 — Herramientas deterministas compartidas

**Mandato TS-OT-DETERMINISTIC-TOOLS-001 · 2 de diciembre de 2026 · versión candidata 0.1.0-rc.1, pendiente de evaluación del arquitecto y del Owner.**

## Resultado

El inspector, el validador de integridad y el visor auxiliar están implementados en un único módulo de solo lectura, `trazos-deterministas`, con su paquete distribuible. Los dos análisis técnicos, el backlog y el informe de experiencia están redactados. **No se modificó ningún archivo existente**: de los 10 273 archivos registrados antes de empezar, 0 cambiaron y 0 desaparecieron. No hay commits ni push.

El trabajo se detiene aquí. Nada de lo propuesto en los análisis ni en el backlog está implementado.

| Parte | Estado |
|---|---|
| **I. Implementado** — inspector, validador, visor, paquete, contratos y pruebas | Terminado y comprobado. 95 pruebas propias; 158 de Node y 35 de Python existentes sin cambios. |
| **II. Análisis técnicos** — entidades vacías y microtrazos | Terminados. Sin implementación. |
| **III. Propuestas pendientes de autorización** — backlog y decisiones | 29 entradas; 8 decisiones que se piden al final de este informe. |

## Entregables

| N.º | Entregable del mandato | Dónde está |
|---:|---|---|
| 1 | Inspector | [`studio/herramientas/trazos-deterministas/`](../../../studio/herramientas/trazos-deterministas/README.md): `src/project.js`, `geometry.js`, `inspector.js`, `capture.js` |
| 2 | Validador | Mismo módulo: `src/integrity.js`, `inversions.js` |
| 3 | Visor auxiliar | Mismo módulo: `viewer/` y `src/render.js` |
| 4 | Paquete distribuible | [paquete/](paquete): `trazos-deterministas-0.1.0-rc.1.zip` y su `.sha256` |
| 5 | Contratos y documentación | [CONTRACT.md](../../../studio/herramientas/trazos-deterministas/CONTRACT.md), [README.md](../../../studio/herramientas/trazos-deterministas/README.md), [INSTALLATION.md](../../../studio/herramientas/trazos-deterministas/INSTALLATION.md), `schemas/` |
| 6 | Resultados de pruebas | [pruebas/RESULTADOS.md](pruebas/RESULTADOS.md) |
| 7 | Ejemplos visuales e inventarios reales | [ejemplos/cabra](ejemplos/cabra) y [ejemplos/maniqui](ejemplos/maniqui) |
| 8 | Propuesta de limpieza de zonas y grupos vacíos | [analisis/limpieza-entidades-vacias.md](analisis/limpieza-entidades-vacias.md) |
| 9 | Propuesta de optimización de microtrazos | [analisis/optimizacion-microtrazos.md](analisis/optimizacion-microtrazos.md) |
| 10 | Backlog consolidado | [backlog/backlog-producto.md](backlog/backlog-producto.md) y su fuente `.json` |
| 11 | Informe de experiencia operativa | [experiencia-operativa.md](experiencia-operativa.md) |
| 12 | Inventario de modificaciones | [inventario-modificaciones.md](inventario-modificaciones.md) |
| 13 | ZIP de evidencias | `OT-DETERMINISTIC-TOOLS-001-evidencias.zip` y su `.sha256`, en esta carpeta |

---

# Parte I — Implementado

## El módulo

`trazos-deterministas` 0.1.0-rc.1 es JavaScript sin dependencias, en el mismo formato que `editor-document.js`. El mismo código se ejecuta en Node (línea de órdenes y pruebas) y en el navegador (visor y, cuando se autorice, la interfaz). Usa `EditorDocument` por inyección: no reimplementa su gramática de recorridos, su validación ni su inversión.

Está en `studio/herramientas/`, una carpeta nueva. La aplicación solo sirve `studio/static`, así que la interfaz del Studio no carga ni conoce el módulo.

Separa las cuatro capas que pide el mandato:

| Capa | Dónde | Qué no hace |
|---|---|---|
| Datos y operaciones | `canonical`, `project`, `geometry`, `inspector`, `integrity`, `inversions` | No conoce ninguna presentación |
| Representación | `render` produce texto SVG a partir del inventario; `viewer/` lo muestra | No calcula nada que no esté en el inventario |
| Interfaz programática | `bin/trazos.js` y `capture` | No escribe en el Studio ni en los archivos de entrada |
| Interpretación | Fuera del módulo | El código no nombra partes ni juzga el dibujo |

## Inspector (apartado 4)

Lee un proyecto `.trazo`, la sección de edición, un documento suelto o una captura del Studio activo, y entrega un inventario con cada trazo: identificador real, posición en la secuencia, texto `d`, grosor, color, zona y su fijación, pasada y su fijación, grupos, extremos, cierre, longitud, cajas del eje y de la tinta, y salto desde el trazo anterior. Añade resúmenes por zona, grupo y pasada, y la correspondencia con los trazos originales del motor cuando el proyecto los incluye.

Cada dato lleva su clase de procedencia: **exacta** (leída tal cual), **calculada** (determinista a partir del documento), **aproximada** (anclas de etiquetas) o **dependiente del renderizador** (medidas del navegador, solo en capturas vivas).

La longitud y las cajas no existían fuera del navegador. `geometry.js` las calcula evaluando los segmentos que entrega `EditorDocument.pathSegments`; es la única pieza geométrica nueva y no es un segundo analizador de recorridos. En los 304 trazos de los dos proyectos, la mayor diferencia frente a `getTotalLength` fue de 0,0011 px. Esa cifra se informa; no es una tolerancia.

No se usa la extracción por línea de órdenes del motor como sustituto del documento: la identidad es siempre la del documento leído.

## Coherencia del snapshot (apartado 6)

- **Huella reproducible:** SHA-256 del JSON canónico del documento tal como está, sin validar ni redondear. Cambia con el orden de un array o con el último decimal.
- **Tres fuentes que no se mezclan:** `activo` (lo que el Studio tenía en memoria), `offline-documento` (el documento de un archivo) y `contexto-proyecto` (el resto del `.trazo`). Una captura viva no acredita nada del contexto, y un archivo no acredita nada de la sesión abierta.
- **Snapshots obsoletos:** la captura lee el documento antes y después de medir; si cambió, reintenta y, si no logra un conjunto coherente, lo marca.
- **Datos incompletos:** se informan; no se rellenan en silencio. Los valores que `EditorDocument` aplica por defecto se listan aparte.
- **Snapshots inmutables:** son copias congeladas, y el validador recalcula su huella antes de comparar.

## Validador D0/Df (apartado 7)

Compara dos snapshots con 18 reglas. Cada una devuelve `PASS`, `FAIL` o `INDETERMINADO`, los identificadores afectados y la evidencia.

| Línea del mandato | Reglas |
|---|---|
| Mismo conjunto de IDs únicos · misma cardinalidad · sin pérdidas ni duplicaciones | `identidad.ids-unicos`, `identidad.conjunto`, `identidad.cardinalidad` |
| Conservación geométrica por ID | `geometria.por-id`, `inversiones.registro` |
| Grosores, colores y atributos gráficos | `apariencia.atributos` |
| Dimensiones y coordenadas | `lienzo.dimensiones` |
| Permutación completa de la secuencia | `secuencia.permutacion` |
| Referencias válidas de zonas y grupos | `referencias.zonas`, `referencias.grupos` |
| Pasadas y fijaciones válidas | `clasificacion.pasadas-fijaciones` |
| Estado final del orden | `orden.estado-final` |
| Contexto protegido del proyecto | `contexto.protegido`, `contexto.trazos-derivados`, `documento.campos-protegidos` |
| Reutilizar `EditorDocument.validate` | `estructura.documentos` |
| Evidencia fiable | `herramienta.editor-document`, `snapshot.vigencia` |

Decisiones de diseño que conviene que el arquitecto revise:

- **Lista cerrada de campos organizativos.** Una reorganización solo puede escribir el orden de `strokes`, `groups`, `zones`, `manualOrder`, `orderPolicy`, `orderStale`, `zoneGrid` y, por trazo, `zone`, `zonePinned`, `pass`, `passPinned` y `exterior`. Todo lo demás está protegido, incluidos los campos que el módulo no conoce.
- **El `PASS` integral exige evidencia.** Sin proyecto guardado, las reglas de contexto son `INDETERMINADO` y se ofrece aparte un veredicto limitado al documento. Con un snapshot no vigente, ninguna regla se acredita.
- **Comparación por contenido.** Los veredictos se obtienen comparando valores campo a campo; las huellas identifican documentos, no sustituyen la comparación.
- **Inversión sin registro: `INDETERMINADO`**, como establece OT-PROFESSIONAL-CONTRACT-001. Cualquier otro cambio de `d`, incluida una reescritura que dibuja la misma curva, es `FAIL`.
- **El SVG de trazos del proyecto es un dato derivado.** El Studio lo reescribe al editar, así que no se compara con D0 sino con el documento final: debe ser exactamente lo que el Studio escribe para él.

## Inversiones (apartado 8)

Un registro de eventos (`invertir`, `deshacer`, `rehacer`) se reproduce sobre D0 con `EditorDocument.reversePath` y el modelo de historial del Studio. El resultado debe coincidir exactamente con el texto `d` de Df. No se reduce a paridad: invertir dos veces un recorrido cerrado no devuelve el texto original.

Las pruebas de `reversePath` no se apoyan en la propia función: usan textos invertidos escritos a mano y un evaluador de curvas local a la prueba. Cubren líneas, cúbicas, arcos, abiertos, cerrados, inversiones repetidas, degenerados y recuperación con deshacer y rehacer; esto último también desde la interfaz real.

**No se encontró ningún defecto geométrico.** Una limitación: `reversePath('M x y Z')` lanza una excepción. Queda documentada y en el backlog (BL-26); `EditorDocument` no se modificó.

## Visor auxiliar (apartado 5)

Una página estática que carga los mismos módulos y un archivo elegido por el usuario. Es la primera presentación del inspector, no otra aplicación: todo lo que muestra sale del inventario.

| Requisito | Cómo se resuelve |
|---|---|
| Visualización completa | Vista del lienzo, con color del trazo, por zona o por pasada |
| Mapa de identificadores reales | Etiquetas con el sufijo del identificador o el identificador completo |
| Un trazo · conjuntos | Selección por clic, por identificadores o por criterios |
| Filtro por zona, grupo y pasada | Casillas combinables |
| Recortes ampliados · encuadre de una selección | Zoom con rueda, arrastre, teclado y «Encuadrar selección» |
| Aislar o atenuar el resto | Atenuado, oculto o normal |
| Inicio y final · recorrido | Punto de inicio, flecha de final y marcas de sentido |
| Legibilidad | Paginación de etiquetas, etiquetas solo de la selección, e informe de las que se solapan |

No modifica el archivo ni se comunica con el Studio. Solo dibuja documentos que `EditorDocument` acepta. La línea de órdenes genera las mismas vistas como SVG, para agentes.

Ejemplos: [cabra por zonas](ejemplos/cabra/01-completa-por-zonas.png), [mapa de identificadores](ejemplos/cabra/02-mapa-de-identificadores-p1.png), [zona ampliada](ejemplos/cabra/03-zona-ampliada.png), [un trazo con su recorrido](ejemplos/cabra/05-trazo-individual-recorrido.png), [grupo del maniquí](ejemplos/maniqui/09-grupo.png), y [el visor en uso](pruebas/visor/visor-final-cabra-zona.png).

## Captura del Studio activo

`trazos capture-script` produce una expresión que se evalúa en la página del Studio y devuelve JSON. Llama solo a `StudioEditor.serialize()` y `StudioEditor.geometry()`. Se comprobó que no altera la sesión: 0 campos cambiados de 21 en una pestaña de pruebas y de 19 en la pestaña de la cabra del Owner.

## Distribución (apartado 15)

| Requisito | Estado |
|---|---|
| Identidad y versión | `trazos-deterministas` 0.1.0-rc.1 |
| Dependencias explícitas | Ninguna de terceros; Node.js 20 o posterior; `EditorDocument` fijado por SHA-256 |
| Contrato estructurado | `CONTRACT.md` y cuatro esquemas JSON; una prueba comprueba que las reglas documentadas son las implementadas |
| Instalación y uso | `INSTALLATION.md` y `README.md` |
| Ejemplos compactos | `examples/`: cuatro proyectos pequeños y un registro de inversiones |
| Pruebas propias | 95 |
| Manifiesto SHA-256 | `MANIFEST.json`, `SHA256SUMS.txt` e `INVENTORY.txt` dentro del paquete |
| Paquete | 126 166 bytes, 49 entradas, reproducible: dos construcciones dan el mismo SHA-256 |

El paquete se extrajo fuera del repositorio y se verificó: archivos conformes al manifiesto, pruebas correctas y ejemplos con el resultado documentado.

**Integración futura en la interfaz sin duplicar algoritmos:** basta cargar los archivos de `src/` como scripts y llamar a `TrazosDeterministas.create(EditorDocument)`. El visor es el ejemplo completo.

## Pruebas (apartados 12 y 13)

Detalle en [pruebas/RESULTADOS.md](pruebas/RESULTADOS.md).

- **Aceptación:** 6 reorganizaciones legítimas, con fixtures y sobre los dos proyectos reales.
- **Detección:** las 11 líneas del mandato y varias comprobaciones más, con fixtures; y 17 alteraciones aplicadas en memoria a cada proyecto real (14 correspondientes a las líneas del mandato y 3 añadidas). Las 17 se detectaron en ambos.
- **No mutación:** objetos, archivos y Studio activo.
- **Suites existentes:** 158 de Node y 35 de Python, igual que la línea base.
- **Revisión independiente:** otro agente revisó el módulo dos veces buscando veredictos `PASS` falsos. Encontró 18 defectos; los 18 están corregidos y cubiertos por pruebas. Los tres últimos no han tenido una revisión posterior. Detalle en [pruebas/revision-independiente.md](pruebas/revision-independiente.md).

Casos usados: la cabra (166 trazos) y el maniquí (138), solo leídos; sus SHA-256 no cambiaron. Julio César no se usó: no hay proyecto guardado y su pestaña estaba en la pantalla inicial.

---

# Parte II — Análisis técnicos

Ninguno de los dos se ha implementado.

## Limpieza de zonas y grupos vacíos (apartado 9)

[Documento completo](analisis/limpieza-entidades-vacias.md).

- **Hoy sí persisten.** El proyecto de ejemplo del tutorial se distribuye con una zona vacía. Basta reasignar todos los trazos de una zona; una zona automática vacía no tiene botón para quitarla y reaparece al reanalizar. `removeStrokes` deja grupos vacíos; `ungroup` no.
- **Propuesta:** una acción explícita que elimina de una vez las zonas sin trazos y los grupos sin miembros, como una sola entrada del historial. No se ejecuta al guardar, al abrir, al cambiar de política ni al reanalizar.
- **No hace falta un concepto de reserva.** `createZone` ya exige al menos un trazo, y una acción explícita no puede adelantarse a quien está preparando una zona.
- **Invariantes comprobados** en memoria sobre los dos proyectos y un fixture, con el validador: identidad, geometría, apariencia, secuencia, estado del orden y orden relativo de las zonas restantes se conservan; la operación es idempotente y se deshace.

## Optimización de microtrazos (apartado 10)

[Documento completo](analisis/optimizacion-microtrazos.md).

- **Muchas filas, muy poca tinta.** En la cabra son el 21,7 % de los trazos y el 1,36 % de la longitud dibujada; en el maniquí, el 10,1 % y el 0,30 %. La animación reparte el tiempo por longitud: eliminarlos casi no ahorra tiempo y sí quita tinta. Su coste es organizativo.
- **A, conservar:** es lo que hay; no reduce el coste.
- **B, agrupación lógica:** es la que ataca el coste sin tocar la geometría, pero los grupos actuales son selecciones con nombre y las políticas de orden los ignoran. Haría falta una **unidad ordenada**, que cabe en el formato actual como campo opcional.
- **C, unión geométrica:** viable solo en un caso estrecho y sin tolerancias: extremos que coinciden exactamente, mismo grosor y color, y continuación única. El extremo más próximo no suele ser un buen candidato.
- **D, eliminación:** ya existe y es explícita y reversible. Le falta evidencia visual antes de confirmar y un registro de lo retirado.
- **Subrecorridos discontinuos: no viable hoy.** `EditorDocument` rechaza un segundo `M`, y la técnica de animación actual dibujaría mal un recorrido compuesto: el patrón de guiones se reinicia en cada subrecorrido. Comprobado en el navegador con un recorrido de prueba, fuera del Studio.
- **Desplazamiento sin tinta:** la animación no lo representa; la mano salta de un trazo al siguiente.

Dos proyectos no bastan para fijar umbrales, y el análisis no propone ninguno.

---

# Parte III — Propuestas pendientes de autorización

## Backlog (apartado 11)

[backlog/backlog-producto.md](backlog/backlog-producto.md): 29 entradas sin duplicados, cada una con los diez campos del mandato.

| Naturaleza | Entradas |
|---|---:|
| Mejora | 18 |
| Defecto | 4 |
| Hipótesis | 4 |
| Nueva funcionalidad | 3 |

Prioridad propuesta: 2 en P0, 16 en P1 y 11 en P2.

Los cuatro defectos:

| Entrada | Defecto | Estado de la evidencia |
|---|---|---|
| BL-08 | Se puede exportar con el orden pendiente de actualizar | Observado en la interfaz y en el código. No se exportó un archivo en ese estado. |
| BL-09 | El botón del diálogo de renombrar dice «Crear grupo» | Reproducido |
| BL-10 | El selector de referencia queda bloqueado tras generar | Reproducido en dos sesiones; causa sin demostrar |
| BL-26 | `reversePath` falla con un recorrido cerrado sin segmentos | Reproducido en prueba unitaria |

Las auditorías de origen son inspecciones hechas por un agente, no estudios con personas. Las entradas clasificadas como hipótesis lo son por eso.

Tres entradas tienen ya la capacidad base fuera de la interfaz (BL-01 identificación visual, BL-02 búsqueda y filtros, BL-03 encuadre y aislamiento). Su integración en el Studio sigue pendiente de autorización.

## Decisiones que se piden

1. **Aceptar o corregir el módulo 0.1.0-rc.1**, en particular la lista de campos organizativos y el tratamiento del SVG de trazos como dato derivado.
2. **Limpieza de entidades vacías:** autorizar la acción explícita y una función `pruneEmpty` en `EditorDocument`; decidir si el reanálisis deja de recrear zonas automáticas vacías y si `removeStrokes` debe eliminar los grupos que vacía.
3. **Microtrazos:** autorizar el diseño detallado de la unidad ordenada; confirmar que la representación con subrecorridos queda descartada por ahora.
4. **Registro de retiradas:** decidir si las eliminaciones de microtrazos deben quedar registradas y cómo las trata el validador. Hoy una retirada es una pérdida y da `FAIL`.
5. **Integración del inspector en la interfaz del Studio** (BL-01 a BL-03).
6. **Orden de corrección de los defectos** BL-08, BL-09, BL-10 y BL-26.
7. **Trasladar a `EditorDocument`** la conversión de SVG a registros, que hoy es privada de `studio-editor.js` y que el módulo reproduce solo para comparar (BL-27).
8. **Siguiente mandato:** los tres skills y el agente siguen sin implementar, como ordena este.

---

# Cumplimiento de restricciones (apartado 17)

| Restricción | Cumplimiento |
|---|---|
| No modificar la UI, el motor, `EditorDocument` ni el exportador | 0 archivos existentes modificados; ver [inventario](inventario-modificaciones.md) |
| No implementar fusiones, divisiones ni limpieza automática | Solo analizadas. Los escenarios usan copias en memoria. |
| No crear una API de mutación | El módulo no expone ninguna operación de escritura sobre el Studio |
| No construir un servidor MCP | No hay ninguno |
| No implementar los skills ni registrar el agente; no modificar `dibujante-bocetos` | Sin cambios en `.agents/` ni `.codex/` |
| No ejecutar la campaña artística; no generar imágenes ni animaciones | Ninguna. Las imágenes entregadas son vistas del inspector sobre proyectos existentes. |
| No alterar proyectos originales ni baselines | SHA-256 sin cambios |
| No crear commits ni hacer push | Rama `main`, HEAD `b6336ee9…`, índice vacío, antes y después |

El repositorio ya tenía cambios sin confirmar ajenos a este trabajo antes de empezar; siguen exactamente igual.

# Límites y desviaciones

- **Julio César no está disponible.** No hay captura de 390 trazos; la legibilidad con muchos identificadores se comprobó con 166.
- **La pestaña de la cabra no era la sesión organizada.** No existe un D0 guardado de esa organización. Los trazos del motor incluidos en el proyecto permiten comprobar su geometría, no el resto.
- **Las comprobaciones en el Studio activo son anteriores a las correcciones de la revisión.** El código de captura no cambió después. El visor sí se volvió a comprobar.
- **Un solo equipo y dos navegadores de la misma familia.** Sin Firefox ni Safari.
- **Arcos solo con fixtures.** Los proyectos reales contienen rectas y cúbicas.
- **El validador no reproduce las políticas de orden.** Comprueba que el orden no está pendiente.
- **Desviación del plan:** el manifiesto y la copia fijada de `EditorDocument` existen solo dentro del paquete, no en la carpeta del módulo, para que el repositorio no tenga una segunda copia que pueda divergir.
- **Añadido no previsto:** un script que comprueba el visor con un navegador sin interfaz, porque la herramienta de navegador dejó de estar disponible antes de la comprobación final.

# Cómo reproducir

```powershell
# Pruebas del módulo
cd studio\herramientas\trazos-deterministas
node --test

# Inventarios, vistas y matriz del validador sobre los proyectos reales
node output\implementation\TS-OT-DETERMINISTIC-TOOLS-001\ejemplos\build_examples.cjs

# Escenarios de los dos análisis
node output\implementation\TS-OT-DETERMINISTIC-TOOLS-001\analisis\escenarios.cjs

# Comprobación del visor
node output\implementation\TS-OT-DETERMINISTIC-TOOLS-001\pruebas\visor\verify_viewer.cjs

# Paquete y su verificación fuera del repositorio
python studio\herramientas\trazos-deterministas\scripts\build_package.py <carpeta>
python output\implementation\TS-OT-DETERMINISTIC-TOOLS-001\paquete\verify_package.py
```

Estas órdenes escriben únicamente en la carpeta de entregables o en la carpeta que se les indica. El proyecto de la cabra se lee de la carpeta Descargas del Owner; sin él, sus comprobaciones se omiten y se indica.
