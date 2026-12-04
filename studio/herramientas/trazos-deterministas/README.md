# trazos-deterministas 0.1.0-rc.4

TS-ENGINE-STROKE-MERGE-PROXIMITY-001 amplía `kit.merge` con una modalidad
explícita de una recta entre extremos próximos, conservando el default exacto.
Comparación, fachada e historial compartidos; sin optimización automática.
Véase [uso y límites de proximidad](../../../docs/stroke-merge-proximity.md).

TS-ENGINE-STROKE-MERGE-EXACT-001 añade `kit.merge` para candidatos,
preparación y simulación exactas, usando el comparador documental compartido.
Studio publica la aplicación explícita y reversible; el independiente sigue de
solo lectura. Véase [fusión controlada](../../../docs/stroke-merge.md).

Extensión de trabajo TS-ENGINE-GEOMETRIC-DIAGNOSTICS-001: el inspector independiente,
Studio y la CLI comparten `src/diagnostics.js`. Consulte
[uso, categorías, cobertura, cancelación y límites](../../../docs/geometric-diagnostics.md).
Los paquetes históricos rc.4 no se han regenerado ni promovido.

TS-ENGINE-STROKE-DELETION-001 incorpora `kit.deletion` para preparar y simular
retiradas separadas del original. Studio aplica las decisiones explícitas con
su fachada e historial existentes; el visor independiente sigue de solo lectura.
Consulte [eliminación controlada y reversible](../../../docs/stroke-deletion.md).

Candidata de TS-OT-STRUCTURED-OPERATIONS-001: el lock incorpora la función pura
`EditorDocument.permute`. La gramática, la inversión y el validador mantienen
contrato 1. La interfaz de organización del Studio se documenta en
`docs/organization-api.md` del repositorio; no es un servidor ni parte de esta CLI.
Los paquetes publicados rc.1–rc.3 permanecen inmutables.

Herramientas deterministas de solo lectura para documentos de trazos de TrazoStudio: **inspector**, **validador de integridad** y **visor auxiliar**. Versión candidata, pendiente de evaluación del arquitecto y del Owner.

El módulo lee un proyecto `.trazo` guardado o una captura del Studio en ejecución y responde tres preguntas sin interpretar el dibujo:

- **Qué hay**: cada trazo con su identificador real, geometría, apariencia, zona, grupos, pasada y posición.
- **Dónde está**: vistas con identificadores reales, filtros, recortes y sentido del recorrido.
- **Qué cambió**: comparación entre un documento inicial (D0) y uno final (Df), regla por regla.

No modifica archivos de entrada, no escribe en la sesión del Studio y no decide qué es una cabeza o un detalle: eso sigue siendo trabajo de quien organiza.

## Uso rápido

Requiere Node.js 20 o posterior. No tiene dependencias.

```powershell
cd studio\herramientas\trazos-deterministas

# Identidad del documento
node bin\trazos.js fingerprint proyecto.trazo

# Inventario completo (JSON) y tabla (CSV)
node bin\trazos.js inspect proyecto.trazo --out inventario.json --csv inventario.csv

# Mapa de identificadores reales, una página por cada 40 etiquetas
node bin\trazos.js render proyecto.trazo --out mapa.svg --labels all --per-page 40 --page all

# Una zona ampliada, con el resto atenuado
node bin\trazos.js render proyecto.trazo --out cabeza.svg --zone "Cabeza y cara" --frame focus --labels focus

# Un trazo con inicio, final y sentido
node bin\trazos.js render proyecto.trazo --out trazo.svg --ids 0053 --frame focus --route --label-text id

# Comparación D0/Df
node bin\trazos.js validate --d0 original.trazo --df organizado.trazo --inversions inversiones.json --out resultado.json
```

`node bin\trazos.js help` muestra todas las opciones. Los ejemplos de [examples/](examples/README.md) se pueden ejecutar tal cual.

`validate` termina con código 0 (`PASS`), 1 (`FAIL`) o 2 (`INDETERMINADO`).

## Visor auxiliar

[viewer/index.html](viewer/index.html) es una página estática que usa los mismos módulos. Se abre en el navegador, se elige un `.trazo` o una captura, y permite filtrar por zona, grupo y pasada, buscar identificadores, encuadrar la selección, aislar o atenuar el resto, paginar etiquetas, ver inicio, final y sentido, y superponer la imagen original. Descarga la vista como SVG y el inventario como JSON.

El visor auxiliar permanece independiente y no se comunica con el Studio. En la candidata rc.3, el espacio Trazos del Studio utiliza directamente los mismos servicios para inspeccionar su documento activo. Para usar el visor auxiliar con una sesión abierta, se toma antes una captura (apartado siguiente) y se abre ese archivo.

## Capturar el documento activo del Studio

```powershell
node bin\trazos.js capture-script --out captura.js
```

La expresión resultante se evalúa en la página del Studio, por ejemplo con la herramienta de automatización del navegador, y devuelve un objeto JSON. Llama únicamente a `StudioEditor.serialize()` y `StudioEditor.geometry()`: no selecciona, no cambia de modo, no analiza y no inserta nodos. Lee el documento antes y después de medir; si cambió entre ambas lecturas, reintenta y, si no logra un conjunto coherente, lo marca como obsoleto.

El JSON devuelto se guarda en un archivo y se usa como cualquier otra entrada. `trazos import-capture captura.json` resume su estado.

## Tres fuentes que no se mezclan

| Fuente | Qué acredita |
|---|---|
| `activo` | El documento que el Studio tenía en memoria al capturar, y las medidas de su navegador. |
| `offline-documento` | El documento de trazos contenido en un archivo guardado. |
| `contexto-proyecto` | El resto del `.trazo`: imagen fuente, opciones, capas, color, máscara aplicada y trazos originales del motor. Solo existe con un proyecto guardado. |

Una captura viva no demuestra nada sobre el contexto del proyecto, y un archivo guardado no demuestra nada sobre la sesión abierta. El validador devuelve `INDETERMINADO` en las reglas de contexto cuando falta el proyecto guardado y ofrece aparte `documentVerdict`, limitado al documento.

## Procedencia de cada dato

| Clase | Ejemplos |
|---|---|
| **exacta** | id, posición, `d`, grosor, color, `outer`, zona, pasada, fijaciones, pertenencias, dimensiones |
| **calculada** | extremos, cierre, longitud, cajas, saltos de la secuencia, huella |
| **aproximada** | anclas de etiquetas y marcas de sentido de las vistas |
| **dependiente del renderizador** | longitud y puntos medidos por el navegador; solo en capturas vivas |

La longitud de rectas y arcos circulares es una suma exacta; la de curvas cúbicas y arcos elípticos usa cuadratura adaptativa. En los dos proyectos reales comprobados, la mayor diferencia frente a `getTotalLength` del navegador fue de 0,0011 px. Esa diferencia se informa; no es una tolerancia de aceptación.

## Arquitectura

```
src/canonical.js    JSON canónico, SHA-256, diferencias estructurales
src/project.js      lectura de proyectos, ediciones, capturas y documentos
src/geometry.js     geometría derivada de EditorDocument.pathSegments
src/inspector.js    inventario, resúmenes, selección por criterios, CSV
src/inversions.js   registro y reproducción de inversiones
src/integrity.js    comparación D0/Df
src/render.js       vistas SVG a partir del inventario
src/capture.js      captura de solo lectura del Studio activo
src/index.js        punto de entrada; recibe EditorDocument
src/node.js         carga de EditorDocument y lectura de archivos (solo Node)
bin/trazos.js       línea de órdenes
viewer/             visor auxiliar
```

Las capas están separadas: los datos y las operaciones no conocen la presentación, las vistas se generan solo a partir del inventario y la interpretación queda fuera.

### Decisiones tecnológicas

- **JavaScript sin dependencias, en formato UMD.** `EditorDocument` ya está escrito así. Con el mismo formato, un único código se ejecuta en Node (órdenes y pruebas) y en el navegador (visor e interfaz del Studio), y usa `EditorDocument` directamente en lugar de reimplementar su gramática, su validación o su inversión.
- **`EditorDocument` se recibe por inyección.** Dentro del repositorio se carga `studio/static/editor-document.js`. El paquete distribuible lleva una copia literal en `vendor/`. En ambos casos se comprueba su SHA-256 contra `editor-document.lock.json`; si no coincide, el validador no emite `PASS`.
- **Scripts clásicos, no módulos ES.** El visor funciona abierto desde el disco, sin servidor.
- **Vistas como texto SVG.** Sin DOM ni estado, la misma función sirve a la línea de órdenes, al visor y al lienzo del Studio.
- **Una implementación propia de SHA-256.** Es síncrona y da el mismo resultado en Node y en el navegador; las pruebas la contrastan con `node:crypto`.

### Lo que este módulo añade y no existía

`EditorDocument` no calcula longitudes ni cajas: la interfaz las mide con el navegador. `geometry.js` evalúa los segmentos que entrega `EditorDocument.pathSegments`; no analiza el texto `d` por su cuenta. Es la única pieza geométrica nueva.

`integrity.embeddedStrokes` reproduce, solo para comparar, la conversión de SVG a registros que hace la función privada `recordFromSvg` de `studio-editor.js`. Es una candidata a trasladarse a `EditorDocument` cuando se autorice modificarlo.

### Integración en la interfaz

El espacio Trazos carga los mismos archivos de `src/` como scripts y usa `project.read`, `inspector.inspect`, `inspector.select` y `render.view` con una captura coherente del documento activo. La búsqueda, filtros, encuadre, atenuación, aislamiento e identificadores son visuales; no alteran el documento ni crean historial. La selección explícita reutiliza la selección del editor. El visor auxiliar sigue disponible como consumidor independiente.

## Cambios de rc.3

La candidata de `TS-OT-STUDIO-INTEGRATION-001` integra la inspección en Studio y fija una nueva versión de `EditorDocument`, que incorpora la operación pura `pruneEmpty`. La acción explícita «Limpiar vacías» elimina exclusivamente zonas sin trazos y grupos sin miembros; conserva todos los recorridos y crea una única entrada de historial cuando hay cambios. Los documentos inválidos se rechazan antes de limpiar. La API y las órdenes del módulo siguen siendo de solo lectura; el contrato `1` y las invariantes del validador permanecen. Véase el apartado 12 de [CONTRACT.md](CONTRACT.md).

Esta versión sigue siendo candidata: las pruebas del módulo, las verificaciones de interfaz y la evaluación del arquitecto y del Owner son evidencias distintas. Los ZIP y expedientes históricos rc.2 se conservan sin cambios.

## Cambios de rc.2

La validación separa evidencia, conservación y coherencia derivada en 19 reglas. Versiones desconocidas y contenido insuficiente dejan de obtener PASS integral; se verifican el sobre del SVG, su sintaxis y sus metadatos desconocidos. Un PASS de transición no certifica validez completa ni reapertura en Studio. Véase el apartado 11 de [CONTRACT.md](CONTRACT.md).

## Límites

- Comprueba documentos de trazos **versión 2** con la gramática que acepta `EditorDocument` (M, L, C, A, Z). Otras versiones dan `INDETERMINADO`.
- Solo dibuja documentos que `EditorDocument` acepta. Un documento no válido se puede inventariar y comparar, pero no ver.
- Los arcos elípticos están probados con fixtures; los dos proyectos reales solo contienen rectas y curvas cúbicas.
- El lector de SVG incrustado acepta únicamente lo que escribe el Studio. Cualquier otra estructura se declara no legible.
- No detecta claves duplicadas en el JSON de entrada: el analizador de JSON conserva la última.
- No reproduce el orden que aplicaría una política: ese cálculo usa extremos medidos por el navegador.
- La legibilidad de las etiquetas depende del encuadre. El módulo informa cuántas quedaron solapadas, pero no garantiza un mapa legible con cualquier número de etiquetas por página.
- No certifica calidad artística ni compatibilidad con VideoScribe.

## Pruebas

```powershell
node --test
```

Fixtures controlados y un oráculo geométrico independiente para las inversiones. Las comprobaciones sobre los proyectos reales se omiten si los archivos no están disponibles.

## Contrato y distribución

- [CONTRACT.md](CONTRACT.md): formas de entrada y salida, reglas del validador y garantías.
- [INSTALLATION.md](INSTALLATION.md): instalación y verificación del paquete.
- `python scripts/build_package.py <carpeta>` construye el ZIP distribuible con manifiesto SHA-256.
