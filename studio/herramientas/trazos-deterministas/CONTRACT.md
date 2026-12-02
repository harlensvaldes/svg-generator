# Contrato de trazos-deterministas 0.1.0-rc.4

Revisión candidata compatible con el contrato 1. Se actualiza el lock de
EditorDocument porque añade `permute` para la organización local del Studio.
No se modifica ninguna regla del comparador, gramática ni algoritmo de inversión.

Contrato estructurado, versión `1`. Cada salida lleva `tool: {name, version, contract}`. Los esquemas JSON de [schemas/](schemas/) describen las cuatro formas con nombre propio.

## 1. Entradas

Todas son JSON. `project.read(valor, meta)` las reconoce por su contenido:

| Contenedor | Se reconoce por | Tipo de fuente |
|---|---|---|
| `proyecto` | `format: "trazo-studio"` | `offline-documento`, con `contexto-proyecto` |
| `editor` | `document` y `versions[]` (salida de `StudioEditor.serialize()`) | `offline-documento` |
| `captura` | `kind: "trazos-captura"` | `activo` |
| `documento` | `strokes[]`, `width`, `height` | `offline-documento` |

Un valor construido en memoria puede declararse con `meta.type = "memoria"`.

## 2. Snapshot

```
kind: "trazos-snapshot", schema: 1
source      { type, container, label, file: {name, bytes, sha256}?, capturedAt?, href?, userAgent?, attempts? }
document    copia congelada del documento tal como estaba almacenado, sin valores por defecto añadidos
fingerprint { algorithm: "sha256", canonicalization: "trazos-canonical-json/1", value }
editor      { version, title, mode, versions, sourceStrokes, maskApplied, appliedOptions } | null
context     { scope: "contexto-proyecto", sections: [{id, policy, required, present, value}] } | null
renderer    { userAgent, geometry: [{id, length, start, end, closed, width, pointCount}] } | null
status      { complete, stale, problems: [{code, level, message}] }
```

El snapshot es una **copia inmutable** de lo que se leyó: cambiar después el objeto de origen no altera la evidencia. El validador vuelve a calcular la huella de cada documento antes de comparar; si ya no coincide con la registrada, no acredita nada.

### Huella

`fingerprint.value` es el SHA-256 del JSON canónico del documento: claves ordenadas, listas en su orden, números en su forma más corta que conserva el valor. No redondea. Identifica el **valor** del documento, no los bytes del archivo; `source.file.sha256` identifica los bytes.

Dos documentos tienen la misma huella si y solo si coinciden campo por campo, incluido el orden de `strokes[]`. La huella sirve para saber de qué documento habla una salida; el validador nunca compara huellas en lugar de contenido.

### Estado

| Código | Nivel | Significado |
|---|---|---|
| `FORMATO_NO_RECONOCIDO`, `EDICION_AUSENTE`, `DOCUMENTO_AUSENTE`, `CAPTURA_FALLIDA` | bloqueante | No hay documento que leer. |
| `DATOS_INCOMPLETOS` | bloqueante | Falta un campo del documento o un trazo sin `id` o `d`. No se rellena. |
| `VERSION_NO_RECONOCIDA` | bloqueante | El documento no es versión 2. |
| `CAPTURA_OBSOLETA` | obsoleto | El documento cambió durante la captura. |
| `GEOMETRIA_INCOMPLETA` | obsoleto | La geometría del navegador no corresponde a los mismos identificadores. Se descarta. |
| `GEOMETRIA_NO_DISPONIBLE` | aviso | El navegador no entregó geometría; el documento sigue siendo válido. |

`complete` es falso con cualquier problema bloqueante; `stale` es verdadero con cualquier problema de nivel obsoleto.

### Secciones del contexto

| Política | Secciones | Tratamiento en el validador |
|---|---|---|
| `protegido` | `formato`, `fuente`, `opciones`, `resultado`, `colorEditor`, `flatColor`, `editor.version`, `editor.sourceStrokes`, `editor.maskApplied`, `editor.appliedOptions`, `editor.otros`, `otros` | Deben ser iguales. |
| `derivado` | `resultado.trazos-svg`, `resultado.paths` | Deben corresponder al documento final. |
| `vista` | `ui`, `reproduccion`, `editor.mode` | Pueden cambiar; se informa. |
| `entrega` | `editor.title` | Puede cambiar; se informa. |
| `historial` | `editor.versions` | Puede cambiar; se informa. |

Cualquier clave que el módulo no conozca cae en `otros` o `editor.otros` y queda protegida.

Un proyecto guardado debe contener (`required`): `fuente`, `opciones`, `resultado`, `resultado.trazos-svg`, `resultado.paths`, `editor.sourceStrokes`, `editor.maskApplied` y `editor.appliedOptions`. Una sección ausente o nula no cuenta como evidencia: dos ausencias son iguales, pero no demuestran que algo se conservó.

## 3. Captura (`trazos-captura`)

```
kind: "trazos-captura", schema: 1
capturedAt, href, userAgent, attempts
editor         { version, title, mode, sourceStrokes, maskApplied, appliedOptions, versionCount }
documentBefore documento leído antes de medir
documentAfter  documento leído después de medir
envelopeStable el resto de la edición no cambió entre ambas lecturas
geometry       [{id, length, start, end, closed, width, pointCount, points?}] | null
geometryError  texto | null
```

`capture.script(opciones)` devuelve la expresión que produce este objeto en la página del Studio. `capture.fromStudio(StudioEditor)` hace lo mismo con una referencia directa. Garantía: solo se invocan `serialize()` y `geometry()`.

## 4. Inventario (`trazos-inventario`)

```
kind: "trazos-inventario", schema: 1
snapshot    { fingerprint, validatedFingerprint, defaultsApplied, source, stale, problems }
validation  { ok, error }                      resultado de EditorDocument.validate
canvas      { width, height, diagonal }
order       { policy, stale, manualOrder }     manualOrder: ausente | igual a la secuencia | distinto de la secuencia
counts      { strokes, zones, groups, closed, unzoned, emptyZones, emptyGroups, pinnedZone, pinnedPass }
passes      { main, detail, micro }
zones[]     { id, name, manual, index, count, members[], passes, pinned, bounds, storedBounds, hasPath, firstPosition, lastPosition, contiguous }
unzoned[]   identificadores sin zona
groups[]    { id, name, index, count, members[], contiguous, zones[], bounds }
collections { exterior[], micro[] }            las mismas colecciones que muestra el Studio
sequence    { inkLength, travel, travelPerDiagonal, largestJumps[] }
extraction  correspondencia con los trazos originales del motor, si el snapshot los incluye
renderer    { userAgent, maxLengthDifference } | null
provenance  descripción de las cuatro clases de procedencia
issues[]    { code, ids[], message }           ZONAS_VACIAS, GRUPOS_VACIOS, GEOMETRIA_NO_VALIDA, DOCUMENTO_NO_VALIDO
strokes[]   véase abajo
```

Cada trazo:

```
id, index, position           identificador real; índice desde 0; posición desde 1
d, width, color, outer        exactos
zone, zoneName, zonePinned    exactos
pass, passPinned, exterior    exactos
groups[]                      identificadores de los grupos a los que pertenece
defaulted[]                   campos ausentes en el archivo que tomaron el valor por defecto de EditorDocument
extra{}                       campos que este módulo no conoce
geometry { start, end, closed, commands, segments, length, lengthMethod, bounds, inkBounds, jumpFromPrevious }
renderer { length, start, end, closed, points, lengthDifference }     solo en capturas vivas
```

`inkBounds` es la caja del eje ampliada medio grosor: exacta para trazo con extremos y uniones redondos, que es como dibuja el Studio.

`inspector.select(inventario, {ids, zones, groups, passes, unzoned})` devuelve identificadores en orden de secuencia que cumplen todos los criterios dados. Zonas y grupos se nombran por identificador o por nombre exacto; un identificador de trazo admite su sufijo numérico si no es ambiguo. Un criterio que no existe produce un error, no una selección vacía.

## 5. Vistas

`render.view(inventario, opciones)` devuelve `{svg, meta}`.

| Opción | Valores | Por defecto |
|---|---|---|
| `focus` | lista de identificadores | ninguno |
| `rest` | `dim`, `hide`, `normal` | `dim` si hay `focus` |
| `frame` | `canvas`, `focus`, `[x, y, ancho, alto]` en píxeles de la imagen | `canvas` |
| `colorBy` | `stroke`, `zone`, `pass` | `stroke` |
| `labels` | `none`, `focus`, `all` | `none` |
| `labelText` | `suffix`, `id`, `position` (posición en la secuencia seguida del sufijo) | `suffix` |
| `perPage`, `page` | enteros | 40, 1 |
| `markers` | `none`, `focus`, `all` | `focus` con 12 trazos o menos |
| `route`, `thin`, `interactive` | booleanos | falso |
| `background` | `{href, opacity}` | ninguno |
| `width` | píxeles de salida, entre 200 y 20 000 | 1200 |

Garantías:

- Solo se dibujan documentos que `EditorDocument.validate` acepta; con cualquier otro, `view` lanza un error. Esa validación es la que impide que identificadores, colores, tamaños o geometría lleven marcado al SVG. Los nombres de zonas y grupos, que son texto libre, se escapan.
- Las etiquetas contienen siempre el identificador real o su sufijo; el pie de la vista indica el prefijo omitido. Nunca se renumera.
- Con `labels: all`, cada trazo cuyo punto medio cae en el encuadre aparece en exactamente una página. `meta.labels` lista los etiquetados y los que quedaron solapados.
- El atributo `d` de cada trazo es el texto del documento. El encuadre solo cambia la transformación de la vista.
- `meta` y el elemento `<desc>` del SVG llevan la huella del snapshot, el encuadre y los recuentos.
- La misma entrada produce el mismo SVG.
- En rc.3, `<g data-trazos-labels="true">` contiene las etiquetas y sus líneas, anclas y fondos, en coordenadas del documento. El Studio puede reutilizar esa capa en su lienzo sin duplicar la colocación de etiquetas. No contiene los trazos, las marcas de dirección ni el pie de la vista; está vacío con `labels: none`.

## 6. Validación D0/Df (`trazos-validacion`)

`integrity.compare(d0, df, {inversions, expected})` recibe dos snapshots.

```
kind: "trazos-validacion", schema: 1
d0, df            { fingerprint, source }
verdict           PASS | FAIL | INDETERMINADO      todas las reglas
documentVerdict   PASS | FAIL | INDETERMINADO      sin las reglas de ámbito «proyecto»
summary           { PASS, FAIL, INDETERMINADO }
rules[]           { id, scope, title, status, detail, affected[], cause?, evidence? }
observations[]    { id, note, evidence? }          no afectan al veredicto
```

Un veredicto es `FAIL` si alguna regla falla; si ninguna falla pero alguna es `INDETERMINADO`, es `INDETERMINADO`; solo es `PASS` cuando todas pasan.

Un `PASS` necesita evidencia fiable. Si un snapshot no es vigente, ninguna regla se acredita: lo que coincide se describe en el detalle, pero la regla queda `INDETERMINADO` con causa `SNAPSHOT_OBSOLETO`. Si D0 o Df tienen identificadores repetidos, las reglas que comparan por identificador (`geometria.por-id`, `inversiones.registro`, `apariencia.atributos`) quedan `INDETERMINADO` con causa `IDS_AMBIGUOS`. Una infracción demostrada sigue siendo `FAIL`.

| Regla | Ámbito | Comprueba | `INDETERMINADO` cuando |
|---|---|---|---|
| `herramienta.editor-document` | herramienta | `EditorDocument` es la versión fijada | No coincide con la huella fijada o no se puede comprobar |
| `snapshot.vigencia` | documento | Snapshots completos, no obsoletos, con la huella esperada y sin modificar desde su lectura | Faltan datos, captura obsoleta, huella distinta de `expected` o contenido que ya no corresponde a su huella |
| `estructura.documentos` | documento | `EditorDocument.validate` acepta ambos | Rechaza D0 (rechazar Df es `FAIL`) |
| `identidad.ids-unicos` | documento | Sin identificadores repetidos | Repetidos en D0 |
| `identidad.conjunto` | documento | Mismo conjunto de identificadores | — |
| `identidad.cardinalidad` | documento | Mismo número de trazos | — |
| `geometria.por-id` | documento | `d` idéntico por identificador, salvo inversiones registradas | La diferencia coincide con una inversión sin registro válido |
| `inversiones.registro` | documento | El registro reproducido sobre D0 da exactamente Df | Hay inversiones sin registro, o el registro es de otro D0 |
| `apariencia.atributos` | documento | Todo campo no organizativo del trazo es igual | — |
| `lienzo.dimensiones` | documento | `width`, `height` y `version` iguales | — |
| `secuencia.permutacion` | documento | `strokes[]` es permutación completa de D0; `manualOrder` también, si existe | — |
| `referencias.zonas` | documento | Zonas únicas; cada trazo en una zona existente o en ninguna | — |
| `referencias.grupos` | documento | Grupos únicos; miembros existentes y sin repetir | — |
| `clasificacion.pasadas-fijaciones` | documento | Pasada reconocida y fijaciones booleanas | — |
| `orden.estado-final` | documento | Política reconocida y `orderStale = false` | — |
| `documento.campos-protegidos` | documento | Campos del documento fuera de la lista organizativa, iguales | — |
| `contexto.evidencia` | proyecto | Versiones y evidencia estructural suficiente del proyecto, en D0 y Df | Evidencia ausente o versión/representación no soportada; una contradicción demostrada es FAIL |
| `contexto.protegido` | proyecto | Secciones protegidas iguales | Alguno de los dos no es un proyecto guardado, o falta una sección que debe acreditarse |
| `contexto.trazos-derivados` | proyecto | El SVG incrustado es el que Studio escribe para el documento final: mismos trazos y orden, texto `d` tal como está almacenado, identificador, grosor y color escritos de forma explícita, lienzo, raíz en el espacio de nombres SVG y ningún atributo que los mueva o repinte | Df no es un proyecto guardado o el SVG no es legible |

Campos organizativos, los únicos que una reorganización puede escribir:

- Del documento: `strokes` (su orden), `groups`, `zones`, `manualOrder`, `orderPolicy`, `orderStale`, `zoneGrid`.
- Del trazo: `zone`, `zonePinned`, `pass`, `passPinned`, `exterior`, y `d` únicamente mediante inversiones registradas.

Todo lo demás, incluidos los campos que este módulo no conoce, debe permanecer igual.

Cuando una diferencia de geometría no está acreditada, `evidence` la diagnostica: `INVERSION_NO_REGISTRADA`, `TRASLACION` con su desplazamiento, `ESCRITURA_DISTINTA` (misma curva, otro texto) o `GEOMETRIA_MODIFICADA`. El diagnóstico explica el resultado; no lo cambia.

## 7. Registro de inversiones (`trazos-inversiones`)

```
kind: "trazos-inversiones", schema: 1
d0Fingerprint   huella del D0 al que pertenece
events[]        { seq, action, ids[], before?, after? }
```

- `seq` es un entero creciente; `action` es `invertir`, `deshacer` o `rehacer`; `ids` son los trazos de esa acción.
- `before` y `after` asocian a cada identificador el SHA-256 de su texto `d` antes y después. Son opcionales; si están, se comprueban.
- El registro se reproduce con el modelo de historial del Studio: una entrada por acción, deshacer y rehacer en orden estricto, y una nueva inversión descarta lo que quedaba por rehacer.
- `invertir` aplica `EditorDocument.reversePath`. `deshacer` y `rehacer` recuperan el texto exacto del estado correspondiente; no se simulan con otra inversión.
- El resultado debe coincidir **exactamente** con el `d` de Df. No hay tolerancias ni equivalencias geométricas.

`inversions.record(registro, acción, ids, documentoAntes, documentoDespués)` añade un evento tras comprobarlo contra los dos documentos observados y contra el historial ya registrado: una inversión debe coincidir con `reversePath`, y un deshacer o un rehacer deben volver exactamente a un estado registrado. Si no corresponden, rechaza el evento y no modifica el registro.

Problemas de reproducción: `REGISTRO_INVALIDO`, `EVENTO_INVALIDO`, `ID_DESCONOCIDO`, `HUELLA_ANTERIOR`, `HUELLA_POSTERIOR`, `ORDEN_DE_HISTORIAL`, `INVERSION_NO_SOPORTADA`.

## 8. Línea de órdenes

| Orden | Código de salida |
|---|---|
| `fingerprint`, `inspect`, `render` | 0 correcto · 64 uso · 65 datos no legibles |
| `validate` | 0 `PASS` · 1 `FAIL` · 2 `INDETERMINADO` · 64 · 65 |
| `import-capture` | 0 completa y vigente · 2 obsoleta o incompleta |
| `capture-script`, `help` | 0 |

Ninguna orden escribe en un archivo que lee: ni sus entradas, ni el `EditorDocument` en uso, ni su huella fijada. La comprobación se hace por ruta, por ruta real a través de enlaces y por identidad del archivo. Sobrescribir cualquier otra salida existente requiere `--force`.

## 9. Compatibilidad y versiones

- Documento de trazos: versión 2.
- `EditorDocument`: la versión fijada en `editor-document.lock.json` (SHA-256 del archivo con finales de línea LF).
- Node.js 20 o posterior; navegadores con `TextEncoder`, `TextDecoder` y `atob`.
- Un cambio incompatible en una forma de salida o en el significado de una regla incrementa `contract`. Añadir campos o reglas no lo incrementa.

## 10. Lo que no garantiza

- Que D0 sea la extracción original: es el documento que se le entrega como referencia.
- Que el contexto de una sesión viva coincida con un archivo guardado.
- Calidad artística, naturalidad de la secuencia ni compatibilidad con herramientas externas.
- Corrección de `EditorDocument`: se usa la versión fijada tal como es. Un límite conocido: `reversePath("M x y Z")` lanza un error; esos recorridos no se pueden invertir.

## 11. Endurecimiento rc.2: alcance de la evidencia

Presencia, estructura, suficiencia, conservación y coherencia derivada son comprobaciones distintas. `contexto.evidencia` informa por lado y sección; `contexto.protegido` compara valores incluso cuando son insuficientes, y `contexto.trazos-derivados` contrasta el SVG final con el documento. Una diferencia demostrada mantiene FAIL aunque otra regla sea INDETERMINADO. `documentVerdict` sigue limitado al documento, separado del proyecto.

Se reconocen proyecto/editor v1 y documento v2. Fuente vacía o incompleta y sourceStrokes vacío son evidencia insuficiente; tipos incorrectos, base64 inválido, máscara inválida o contenido SVG contradictorio son FAIL. El recuento `resultado.paths` debe estar presente y ser un entero no negativo en ambos lados. El SVG debe ser legible en ambos lados; su correspondencia completa con los trazos y el orden se verifica en Df. Versiones o representaciones no soportadas producen INDETERMINADO. Los trazos originales no necesitan coincidir con D0: D0 puede ser una edición posterior.

El sobre de `resultado.trazos-svg` admite `mime` (Studio real) y el `type` usado en los fixtures/ejemplos rc.1. Cada campo presente debe valer `image/svg+xml`; sin ninguno falta evidencia. Solo `data` es derivado: el resto, incluidos atributos desconocidos, se conserva en `resultado.trazos-metadata`. `editor.appliedOptions` puede ser el texto vacío legítimo del Studio. Los atributos SVG requieren separadores XML; el grosor admite números decimales y exponentes SVG, no literales hexadecimales o binarios de JavaScript.

Estas comprobaciones son acotadas al contrato de transición. No sustituyen `validateProject` del Studio: no decodifican imágenes ni verifican todos los controles de opciones, estados de color, versiones históricas o el ZIP de capas. La igualdad de esas secciones acredita conservación, no validez completa del archivo. Un PASS no certifica que un `.trazo` pueda abrirse ni que ya se haya reabierto; eso exige comprobar la carga real por separado. Los fixtures mínimos son evidencia de estas reglas, no proyectos completos certificados para reapertura.

## 12. Candidata integrada rc.3: compatibilidad con EditorDocument

La distribución rc.3 pertenece a `TS-OT-STUDIO-INTEGRATION-001`. Conserva el contrato `1`, las reglas del validador de rc.2 y sus límites de evidencia. Actualiza explícitamente la huella LF de `EditorDocument` porque añade `pruneEmpty(documento)`. La comprobación de dependencia fijada continúa activa; el paquete lleva la copia correspondiente en `vendor/editor-document.js`. No modifica los paquetes ni los resultados históricos rc.2.

`EditorDocument.pruneEmpty` acepta documentos versión 2 que su validador acepte. Primero valida todo el documento; solo después devuelve una copia independiente que elimina zonas sin ningún trazo asignado y grupos con `members: []`. Conserva literalmente los demás campos JSON, incluidos los opcionales ausentes, todos los trazos y microtrazos, sus geometrías y direcciones, pertenencias solapadas, `manualOrder`, política y estado del orden, y el orden relativo de zonas y grupos conservados. No normaliza el documento usando los valores por defecto del validador y no repara referencias incorrectas. Un documento versión 1 exige la conversión explícita previa mediante `EditorDocument.upgrade`; abrirlo en Studio ya realiza esa conversión.

La operación es pura, determinista e idempotente. El llamante aplica su resultado con el historial existente: `EditorDocument.commit(historial, 'Limpiar vacías', resultado)` crea una sola entrada cuando cambia el documento y ninguna cuando no cambia. Undo/redo recuperan los estados completos. No se invoca automáticamente al abrir, guardar o analizar.

La API del módulo sigue siendo de solo lectura: la integración del Studio consume `project.read`, `inspector.inspect`, `inspector.select` y `render.view`, y la acción explícita de limpieza pertenece a `EditorDocument`. Un PASS D0/Df acredita las reglas indicadas; la limpieza añade comprobaciones de conservación exacta y de secuencia en sus pruebas. La reapertura real y la interacción con la interfaz se acreditan por separado en el expediente de integración.
