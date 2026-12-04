# Organización estructurada local · candidata 0.1.0-rc.2

TS-ENGINE-STROKE-MERGE-PROXIMITY-001 amplía los mismos métodos de fusión con
`config.mode:'proximity'`, separación máxima, tolerancias y evidencia de la recta
añadida. Schemas en discovery; véase [fusión por proximidad](stroke-merge-proximity.md).
Las políticas exactas y el transactor compartido permanecen.

TS-ENGINE-STROKE-MERGE-EXACT-001 añade `findMergeCandidates`,
`simulateMergeStrokes` y `mergeStrokes` sobre el mismo transactor e historial
de eliminación. Véase [fusión exacta controlada](stroke-merge.md) para uso,
políticas, identidad, cobertura y límites. Las exclusiones históricas de fusión
indicadas más abajo describen la candidata anterior.

Extensión diagnóstica de solo lectura: `diagnose`, `diagnosticResults`,
`diagnosticEvidence` y `compareGeometry`, anunciadas en discovery.
Véase [diagnóstico geométrico](geometric-diagnostics.md) para contratos y límites.

TS-ENGINE-STROKE-DELETION-001 añade simulación y eliminación explícita mediante
`simulateDeleteStrokes`, `inspectDeletionImpact`, `deleteStrokes` y `undo/redo`.
Sus schemas están en discovery; véase [eliminación controlada](stroke-deletion.md).
Las limitaciones históricas que indicaban ausencia de eliminación corresponden a
la candidata anterior; sus operaciones de organización y su validador D0/Df se
conservan. La nueva retirada tiene prueba específica de conservación restante.

Contrato 1 de `StudioEditor.organization`, implementado en `studio/static/structured-organization.js`. Permite consultar, simular y aplicar decisiones organizativas al documento activo del Studio. Los nombres, las pertenencias y la secuencia los decide el usuario o especialista. El motor ejecuta y comprueba esas decisiones.

## Descubrimiento y entrada

```js
const api = StudioEditor.organization;
const readiness = await api.ready;
const capabilities = api.getCapabilities();
const current = api.getDocument();
```

`ready` resuelve con `ready` o `rejected`; el fallo de inicialización no se oculta. La fachada rechaza intervenciones antes de verificar el lock. `getCapabilities()` está disponible durante la inicialización y devuelve las mismas schemas JSON que valida el runtime: métodos, efectos, operaciones, parámetros, tipos, enumeraciones, precondiciones, resultados y límites. No anuncia adaptadores CLI, REST ni MCP.

`getDocument()` devuelve una copia del documento existente, `expected: {documentId, revision, fingerprint}`, estado del orden, selección y profundidad del historial. `documentId` identifica la sesión y la instancia de historial; cambia al abrir o restaurar un documento, incluso si su contenido coincide. `revision` usa la revisión real del Studio. `fingerprint` es el SHA-256 canónico completo de trazos-deterministas. Los tres valores son obligatorios en una intervención. No se obtiene vigencia utilizando únicamente el nombre del archivo.

## Consultas y selección

| Método | Efecto | Resultado adicional |
|---|---|---|
| `getDocument()` | Lectura | Documento, expected, historial, selección y orden completo |
| `inspect()` | Lectura | Inventario oficial: IDs, nombres, geometría, extremos, longitud, grosor, zonas, grupos, pertenencias, pasadas, fijaciones y dimensiones |
| `query(criteria)` | Lectura | `ids` en el orden efectivo del documento |
| `select({expected, ids})` | Selección visual | Selección efectiva; no hace commit ni incrementa revisión/dirty |
| `simulateOrganization(request)` | Lectura | Propuesta validada, sin cambiar selección, historial, revisión o dirty |
| `applyOrganization(request)` | Documento | Un recibo y, si hay cambios, un commit en el historial real |
| `getRequestStatus(requestId)` | Lectura | Recibo de esta sesión o `unknown` |
| `reconcile({requestId, contentHash, afterFingerprint})` | Lectura | `matches_receipt` o `indeterminate`, sin ejecutar operaciones |

Los criterios de consulta son `ids`, `zones`, `groups`, `passes`, `unzoned`, `pinned`, `closed`, y los pares `lengthMin/Max`, `widthMin/Max`, `boundsWidthMin/Max`, `boundsHeightMin/Max`. Los mínimos y máximos son inclusivos, finitos y no negativos; un rango invertido se rechaza. Los campos desconocidos también se rechazan. Las dimensiones son las de la caja geométrica de la línea central, en píxeles de imagen; `width` es grosor. El cierre y las medidas proceden del inspector determinista, sin duplicar sus algoritmos.

Los criterios distintos se combinan con AND y cada lista con OR. Una lista vacía selecciona cero recorridos. `pinned` significa que existe fijación de zona o de pasada, como en el inspector. Solo se aceptan IDs exactos; un nombre o un sufijo no se interpreta como referencia. Así, nombres semánticos iguales no crean ambigüedad. Consultar no cambia la selección. No hay umbrales artísticos predeterminados.

## Petición y transacción

```js
const current = api.getDocument();
const request = {
  requestId: crypto.randomUUID(),
  expected: current.expected,
  operations: [
    {type: 'createZone', as: 'face', name: 'Rostro', ids: chosenIds},
    {type: 'createGroup', as: 'expression', name: 'Expresión', ids: chosenIds},
    {type: 'renameZone', zone: {ref: 'face'}, name: 'Cabeza y rostro'},
    {type: 'setPass', ids: chosenIds, pass: 'main'},
    {type: 'permute', ids: completeDesiredOrder}
  ]
};
const preview = api.simulateOrganization(request);
// Inspeccionar preview; conserva el request y no reserva su requestId.
const result = preview.status === 'simulated'
  ? api.applyOrganization(preview.proposal) : preview;
```

`chosenIds` y `completeDesiredOrder` son decisiones del llamante, obtenidas del inventario y de su análisis. El [ejemplo ejecutable](../examples/organization/plan-selection.js) permite aportar nombres, consulta, pasada, inversiones y orden completo; exporta `plan` y `apply` en Node o `OrganizationExample` al cargarse en el navegador.

El núcleo prepara el resultado en una copia, valida cada paso con EditorDocument y valida el resultado con trazos-deterministas. No sustituye libremente el documento ni usa `StudioEditor.restore`. Tras comprobar otra vez expected, llama una sola vez a `EditorDocument.commit` sobre el historial activo. Dirty, revisión y render se actualizan después del commit. No existe un historial paralelo.

Un lote admite de 1 a 1000 operaciones. Las listas de trazos deben contener IDs existentes y únicos; el documento conserva su límite existente de 50000 recorridos y 1000 zonas/grupos. No hay aplicación parcial de un lote inválido. El estado final debe superar `documentVerdict === 'PASS'`, incluido `orderStale === false`. Si una asignación deja pendiente una política no manual, el llamante debe incluir una política explícita o terminar con `permute`. No se fuerza una optimización al final.

## Operaciones documentales

Cada fila tiene un campo `type` con el nombre indicado. Las schemas completas, incluida la prohibición de campos adicionales, se obtienen mediante discovery.

| type | Parámetros | Semántica |
|---|---|---|
| `permute` | `ids` | Lista completa y única del mismo conjunto de recorridos. Aplica exactamente el orden, actualiza manualOrder, política Manual y sin pendiente. |
| `createZone` | `as, name, ids` | Crea zona manual con nombre del llamante y asigna los IDs, fijando su zona. Admite zona inicialmente vacía. |
| `renameZone` | `zone, name` | Cambia únicamente el nombre; conserva ID y pertenencias. |
| `assignZone` | `ids, zone` | Mueve IDs a una zona o a null. Una asignación no nula fija zona; null quita la fijación. |
| `setZoneMembers` | `zone, ids` | Pertenencia exacta: retira a null los miembros omitidos y asigna los indicados. |
| `addZoneMembers` | `zone, ids` | Asigna los IDs a esa zona; cada trazo conserva una sola zona principal. |
| `removeZoneMembers` | `zone, ids` | Retira a null los indicados que pertenecen a esa zona. |
| `moveZone` | `zone, before` | Mueve una zona antes de otra, o al final con null. |
| `deleteZone` | `zone, reassignTo` | Elimina la entidad y reasigna explícitamente sus miembros a otra zona o a null. No admite autorreferencia. |
| `createGroup` | `as, name, ids` | Crea grupo manual. Puede estar vacío y solaparse con otros. La creación reutiliza el orden de miembros de la UI. |
| `renameGroup` | `group, name` | Renombra sin cambiar ID ni miembros. |
| `setGroupMembers` | `group, ids` | Reemplaza exactamente la lista de miembros, incluido el orden recibido. |
| `addGroupMembers` | `group, ids` | Añade sin duplicar, conservando primero los miembros existentes. |
| `removeGroupMembers` | `group, ids` | Retira los miembros indicados; conserva la entidad aunque quede vacía. |
| `deleteGroup` | `group` | Elimina únicamente ese grupo y sus pertenencias; conserva trazos y otros grupos. |
| `setPass` | `ids, pass` | main, detail o micro; fija la pasada como la UI. |
| `setPins` | `ids, zonePinned?, passPinned?` | Cambia las fijaciones booleanas indicadas; requiere al menos una. |
| `reverseStrokes` | `ids` | Invierte explícitamente cada recorrido con EditorDocument.reversePath; registra y comprueba las huellas literales antes/después. |
| `setOrderPolicy` | `policy` | manual, objects o passes, utilizando el algoritmo existente y sus extremos deterministas. |
| `pruneEmpty` | Ninguno | Usa EditorDocument.pruneEmpty y conserva sus restricciones. |

Las referencias a entidades existentes son IDs exactos. Una creación declara un alias único `as`; solo operaciones posteriores del mismo lote pueden usar `{ref: alias}`. El alias tiene tipo zona/grupo: usarlo con el tipo equivocado se rechaza. Los aliases no se guardan en el modelo documental. Las creaciones usan los identificadores internos del modelo existente. Renombrar no reasigna IDs. Una entidad eliminada deja de ser referenciable, incluso por alias. No se equiparan zonas, grupos, colecciones ni Drawing Units.

Desde rc.2, cada lote reserva los IDs de todas las entidades iniciales y creadas hasta que termina la transacción. Eliminar mediante deleteGroup, deleteZone o pruneEmpty retira también todos sus aliases. El nombre de alias sigue reservado y no se puede redeclarar. Una creación posterior recibe un ID que no se ha usado en ese lote: una referencia literal o un alias antiguos nunca alcanzan a la entidad nueva. Los aliases retirados no aparecen como referencias activas en el recibo. Esta reserva vive solo durante la preparación del lote; no añade campos al documento ni cambia su esquema persistente. Entre transacciones se debe consultar el inventario vigente y usar expected actual, como exige el contrato de concurrencia.

Una política no manual posterior a una permutación explícita se rechaza; no puede sustituir el orden solicitado. Una permutación que coincide con la secuencia solo es `no_change` si manualOrder, política y estado ya son coherentes. No se crean entradas redundantes ni se destruye redo por un no-op.

## Resultados, integridad y fallos

Los recibos contienen `status`, requestId, huellas anterior/posterior, operaciones previstas, `operationsApplied`, IDs afectados, entidades creadas/eliminadas, aliases, inversiones, integridad, estado del orden, advertencias, errores e historial añadido. La simulación añade cambios de pasadas, entidades vacías, permutación y `proposal`. Discovery describe los campos y sus tipos. Los datos no disponibles son null; no se inventa una huella o un PASS.

| status | Interpretación |
|---|---|
| `rejected` | No hay un commit confirmado de esta petición; errores estructurados explican el rechazo. |
| `no_change` | Resultado idéntico; cero entradas y conservación del redo. |
| `applied` | Commit confirmado y estado documental esperado observado después de actualizar la vista. |
| `applied_visualization_failed` | El documento final está aplicado; falló la actualización posterior o su confirmación. Conserva el commit y permite undo. No significa rollback. |
| `indeterminate` | El estado observado no permite confirmar el resultado solicitado; reconciliar antes de repetir. |

Un PASS documental verifica el conjunto de IDs, geometría literal salvo inversiones registradas, grosor, color, atributos adicionales, lienzo, campos documentales protegidos y referencias. El informe original conserva sus reglas y sus veredictos de contexto: un documento vivo sin proyecto completo produce INDETERMINADO global de proyecto. La transacción local no sustituye la comprobación de guardado y reapertura del proyecto completo. TS-PROJECT-FLATCOLOR-PERSISTENCE-001 corrige por separado la creación espuria de una revisión cromática al cargar capas guardadas: la restauración hidrata los trazos, incluidos proyectos antiguos sin editor, sin notificar una generación cromática nueva. Las generaciones reales conservan ese evento. Los FAIL históricos de TS-OT-STRUCTURED-OPERATIONS-001 permanecen intactos; las verificaciones posteriores se documentan en los nuevos cierres, sin normalizar ni eliminar registros anteriores.

## Repetición y recarga

El registro vive exclusivamente en memoria de la instancia de la fachada durante la página; sobrevive a cambios de documento en esa página, hasta 1000 peticiones con ID válido y contenido JSON canónico, incluidos rechazos. No expulsa recibos: al llenarse rechaza nuevas intervenciones. Las simulaciones no lo modifican. Mismo ID/contenido devuelve el recibo original con `replayed`, estado actual y `currentMatchesReceipt`; no vuelve a aplicar ni siquiera después de undo. Mismo ID/contenido distinto se rechaza. El recibo histórico no demuestra que su resultado siga activo: se debe leer la anotación actual.

Al recargar se pierde el registro y cambia documentId. Una petición antigua falla por vigencia. Conservar el recibo fuera de la página permite llamar a reconcile y comparar la huella final esperada con el contenido vigente. `matches_receipt` solo acredita esa coincidencia: no autentica el recibo, no reconstruye historial y no registra ni repite la petición. Si no coincide, el llamante debe inspeccionar y decidir una nueva propuesta sobre expected actual. No existe recuperación automática ni garantía de ejecución única entre recargas.

## Compatibilidad y alcance

EditorDocument mantiene formato 2 y añade únicamente la función pura `permute`. Su lock SHA-256 LF se actualiza junto a trazos-deterministas candidata 0.1.0-rc.4, contrato 1. La gramática, la inversión y el validador conservan sus contratos. Los paquetes rc.1–rc.3 permanecen intactos. Las funciones adicionales de organización reproducen operaciones que ya realizaba la UI sobre su mismo modelo; no añaden Drawing Units ni nuevos campos documentales. `StrokeWorkspace.isBusy` es una consulta para impedir interferencias con un análisis en curso.

La candidata rc.2 mantiene EditorDocument y trazos-deterministas rc.4 con el mismo lock y sin reconstruir su paquete anterior: el endurecimiento es local al ámbito transaccional. La corrección de persistencia del Studio se identifica como `20261202-persistence-rc1` y se distribuye junto a la integración rc.2. No se añaden operaciones ni se alteran sus parámetros.

La candidata no cambia skills ni instrucciones de agentes. No admite código arbitrario, geometría libre, eliminación/duplicación/fusión/división de recorridos, cambios de apariencia, motor de extracción o exportador. El núcleo recibe un adaptador pequeño del historial activo y puede reutilizarse después desde otros transportes, sin implementarlos ahora. La candidata queda pendiente de evaluación arquitectónica y del Owner.

## Configuración de reproducción

Después de `await StudioEditor.organization.ready`:

```js
StudioEditor.organization.getPlaybackSettings();
// {status:'ok', settings:{microstrokes:'draw'}}
StudioEditor.organization.setPlaybackSettings({microstrokes:'reveal'});
// {status:'ok', settings:{microstrokes:'reveal'}}
```

Discovery anuncia ambos métodos y el schema estricto: una única propiedad
obligatoria `microstrokes`, enum `draw | reveal`, sin propiedades adicionales.
El getter funciona antes de cargar una imagen. El setter tiene efecto
`configuration`: utiliza el mismo cambio explícito y persistente que el control
del reproductor, sin transacción de organización, selección ni historial
geométrico. Las entradas inválidas devuelven `status:'rejected'` sin cambio.
La configuración puede consultarse sin abrir controles gráficos.

La integración no modifica ni promueve agentes/skills candidatos ni sus pins
históricos de compatibilidad.
