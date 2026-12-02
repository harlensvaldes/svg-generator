# Herramientas reales · contratos 1

Dependencias: **studio-organization 0.1.0-rc.2**, **trazos-deterministas 0.1.0-rc.4**, EditorDocument formato 2. Versiones, paquetes SHA-256 y pin LF en [dependencies.json](../dependencies.json). Esta referencia es documental y autónoma; no contiene otra implementación. Consultar README/CONTRACT/INSTALLATION de la dependencia instalada antes de usar funciones adicionales.

## Descubrir en la página real

```javascript
const org = StudioEditor.organization;
const readiness = await org.ready; // exigir status === "ready"
const capabilities = org.getCapabilities();
const current = org.getDocument(); // exigir status === "ok"
const inventory = org.inspect();
```

Comprobar nombre, versión, contrato, `methods`, `querySchema`, `operations` y `requestSchema` del descriptor real. Si falta fachada, ready falla o contrato difiere, detener lo dependiente y declarar la carencia; no crear un puente. Estas llamadas se hacen mediante la herramienta de interacción existente **en el contexto de la página**, no mediante un endpoint HTTP, un CLI de mutación o `require()` para escribir el documento activo. No presupongas puerto ni instancia conectada.

`getDocument()` devuelve copia documental, `expected` (`documentId`, `revision`, `fingerprint` SHA-256 completo), `order`, `history` (`past`, `future`, `limit`) y `selection`. `inspect()` usa el inspector determinista existente. Son lecturas; no seleccionan ni editan. Consultar documento y entidad vigentes para relacionar nombre, ID y pertenencias; el nombre semántico no es un selector.

## Consultas y selección

`org.query(criteria)` devuelve IDs en secuencia efectiva. Campos combinables del schema real:

| Criterio | Campos y significado |
|---|---|
| Identidad/pertenencia | `ids`, `zones`, `groups`: arrays de IDs exactos, nunca nombre, número de fila o sufijo; `passes`: main/detail/micro. |
| Estado | `unzoned`, `pinned`, `closed`: booleanos; pinned considera fijación de zona o pasada. |
| Longitud y grosor | `lengthMin`, `lengthMax`, `widthMin`, `widthMax`; width es grosor del trazo. |
| Dimensiones | `boundsWidthMin`, `boundsWidthMax`, `boundsHeightMin`, `boundsHeightMax`: caja de línea central en píxeles de imagen, no caja de tinta ni tamaño de lienzo. |

AND entre criterios, OR dentro de cada lista; lista vacía no encuentra elementos. Rangos inclusivos, finitos y no negativos; comprobar mínimos/máximos. Los límites los decide el profesional para esta observación, sin umbrales universales. Ejemplo de forma sin umbral artístico: `org.query({ids: idsObservados, passes: ["main", "detail"], closed: false})`; `idsObservados` debe proceder del documento real.

Consultar no selecciona. Para resaltado explícito: `org.select({expected: org.getDocument().expected, ids: idsVerificados})`; exige tokens vigentes y conserva documento, revisión, dirty e historial. Verificar respuesta y selección efectiva; si la observación requiere lectura estricta sin cambiar vista, usar visor separado. `select` no autoriza ejecutar organización.

Inspector integrado y visor auxiliar permiten encuadrar selección, vista completa, atenuar/aislar, etiquetas paginadas, inicio/final y dirección. La selección puede quedar fuera de filtros. Reutilizarlos para interpretar visualmente; no escribir otros algoritmos geométricos o renderizadores. Las colecciones calculadas no son grupos editables ni Drawing Units.

## Ejecución documental y alcance

`simulateOrganization(request)` prepara sin cambiar documento, selección, revisión, dirty, historial ni registro de peticiones. `applyOrganization(request)` ejecuta únicamente lo autorizado tras validación y tokens vigentes; una transacción efectiva añade una entrada real de historial. Una petición rechazada no cambia documento ni rama redo. Descubrir los schemas reales, no enviar campos inventados ni funciones JavaScript como operaciones.

`request = {requestId, expected, operations}`; expected es la terna vigente completa. De 1 a 1000 operaciones por lote, JSON estricto según discovery; también rigen los límites documentales. No existe edición mediante `restore`, escritura de estructuras internas, reemplazo de documentos o commit privado. Los helpers puros de EditorDocument no aplican cambios al Studio.

`getRequestStatus(requestId)` y `reconcile({requestId, contentHash, afterFingerprint})` son lecturas. El registro vive en la fachada/página, compartido entre cambios de documento: capacidad 1000, sin expulsión, no persistente. Simular no reserva identidad. Igual requestId y contenido canónico devuelve el recibo original con `replayed`, `current` y `currentMatchesReceipt`; payload distinto con el mismo ID se rechaza. Si está lleno, no forzar reintentos ni recargar para eludirlo: conservar recibos, declarar fricción y reconciliar antes de otra sesión.

Tras recarga el registro se pierde y el antiguo documentId no es vigente. Un estado `unknown` no demuestra que no se aplicó. Releer documento e historial disponibles y reconciliar recibo conservado. `matches_receipt` solo acredita coincidencia de contenido final; no prueba autoría, historia ni autenticidad. `indeterminate` no autoriza repetir a ciegas.

## Herramientas offline existentes

Desde la raíz de la única instalación de trazos-deterministas:

```powershell
node -e "const k=require('./src/node.js').toolkit(); console.log(k.tool,k.editorDocument)"
node bin/trazos.js fingerprint entrada.trazo
node bin/trazos.js inspect entrada.trazo --out inventario.json --csv inventario.csv
node bin/trazos.js render entrada.trazo --out region.svg --ids ID_REAL --frame focus --route --label-text id
node bin/trazos.js capture-script --out captura.js
node bin/trazos.js import-capture captura.json
node bin/trazos.js validate --d0 original.trazo --df organizado.trazo --inversions inversiones.json --out integridad.json
```

Verificar identidad rc.4/contrato 1 y `editorDocument.matches=true` con pin autorizado antes de validar. No cambiar lock ni reglas ante discrepancia. Las rutas de salida deben ser nuevas y propias del encargo, nunca originales o evidencia anterior. Sin inversiones omitir `--inversions`. Código 0 PASS, 1 FAIL, 2 INDETERMINADO; 64 uso y 65 datos no legibles. Conservar informe completo; `documentVerdict` no es `verdict` global del proyecto.

`capture-script` genera la expresión oficial de lectura coherente de la sesión con intentos acotados; evaluarla en la página real y guardar su JSON, no ejecutarla en Node como proyecto. No reimplementar captura. Archivo offline y captura activa son fuentes distintas. El visor `viewer/index.html` abre archivos/capturas sin comunicarse con Studio. El inventario ofrece longitud, width, extremos, bounds/inkBounds, cierre, zonas/grupos/pasadas/fijaciones y saltos; distinguir exactitud, cálculo, aproximación y procedencia navegador.

Inversiones: conservar snapshots antes/después y recibos ordenados. El recibo incluye el registro oficial relativo al D0 **de ese lote**. Para una intervención con varios lotes, no concatenar registros de D0 distintos ni inventar paridad: usar el servicio compartido `kit.inversions.create(huellaD0)` y `kit.inversions.record(registro, accion, ids, antes, despues)` (`invertir`, `deshacer`, `rehacer`) sobre eventos/snapshots reales, respetando su historial. Undo/redo recuperan el estado correspondiente, no equivalen a invertir otra vez. Si no puede acreditarse la dirección, conservarla o declarar el resultado incompleto/fallido que corresponda. No hay CLI de registro. No reescribir `d`; solo reverseStrokes autorizado, verificable con reversePath de la dependencia. Conservar sin aproximar casos degenerados no soportados.

## UI y evidencia de proyecto

La UI sigue disponible para observar, reproducir/Avance, deshacer/rehacer, guardar, abrir y funciones no expuestas. Archivo → Guardar proyecto descarga `.trazo`; recuperar el archivo real con nombre distinto. Abrir ese archivo por el flujo real, esperar restauración completa y comparar contenido/decisiones. JSON parseado, recibo aplicado o serialize no prueban reapertura. La historia de sesión tiene límite 60; no equivale a persistencia.

La corrección TS-PROJECT-FLATCOLOR-PERSISTENCE-001 evita añadir revisiones cromáticas injustificadas durante restauración, conservando las generaciones reales y todos los registros legítimos. No borrar/ignorar/normalizar registros protegidos, rebajar el validador o reescribir FAIL históricos. Comparar flatColor completo y contexto guardado en cada misión; no asumir PASS por instalar la corrección.

No se ofrece MCP, REST, servicio headless completo, eliminación/fusión/división de trazos, Drawing Units ni exportación audiovisual en estos contratos. Una capacidad no expuesta requiere observar la UI o declarar limitación, sin construir herramientas sustitutivas.
