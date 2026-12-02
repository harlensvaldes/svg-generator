# Protocolo de evidencia

| Dimensión | Evidencia necesaria | Límite |
|---|---|---|
| Técnica documental | Snapshots D0/Df coherentes, pin compatible y reglas de trazos-deterministas; registro de inversiones cuando aplique. | documentVerdict puede pasar sin acreditar contexto global. |
| Contexto del proyecto | Ambos .trazo guardados con fuente/capas/configuración suficientes y consistentes según las reglas. | Un PASS de transición no certifica por sí solo validez completa, reapertura o arte. |
| Artística | Progresión vista y eventos vinculados al encargo; IDs y efecto observado de los hallazgos. | Captura final o desplazamientos mínimos no prueban naturalidad. |
| Persistencia | Archivo realmente descargado, carga completa por Abrir proyecto y comparación del restaurado; decisiones y contexto pertinente comprobados. | Parsear JSON o modificar una copia con restore no es reapertura real. |

No regenerar ni simular D0 cuando falta. Si se usa sourceStrokes como referencia de extracción, exigir correspondencia por IDs, geometría y apariencia con el caso y declarar esa procedencia; el recuento solo no basta. Mantener el original recibido fuera del límite de versiones internas.

El registro de inversiones se crea a partir de capturas reales antes/después llamando al servicio existente, no a un script nuevo de comparación. Si hay deshacer/rehacer, usar sus acciones y estados observados; si una captura es de otro D0, no ajustar la huella para aceptarla. Si no se acreditó una dirección alterada, conservar el resultado INDETERMINADO o FAIL que emita el módulo.

Ejemplos de lectura de dictámenes, no de competencia ejecutada:

- Fixture con mismos IDs y geometría, dos grupos solapados y orden completo: puede dar PASS técnico. Sin reproducción, arte INDETERMINADO; sin Abrir proyecto, persistencia INDETERMINADA.
- Curva visualmente idéntica reescrita con distinto texto d sin inversión acreditada: conservar el diagnóstico del módulo; no introducir tolerancia de proximidad.
- FAIL histórico por flatColor: conservar original, comparación y dictamen. La corrección actual evita nuevas revisiones injustificadas al restaurar; verificar el objeto completo y registros legítimos en los nuevos archivos. No heredar automáticamente ni FAIL ni PASS de otra intervención.
- Se afirma «reabierto» pero solo hay JSON: pedir la evidencia de carga real o declarar persistencia INDETERMINADA. No fabricar una captura ni una prueba de navegador para completar el informe.

El consumidor puede recibir la nota natural o el contrato JSON; en ambos casos se conserva la separación tripartita y la diferencia entre observado, calculado y atribuido. No hace falta copiar todo el inventario en cada revisión.


## Recibos, vigencia e historial

Descubrir la fachada y schemas en la página real según [herramientas](herramientas.md). Validar recibos contra peticiones conservadas: requestId y contentHash, expected.documentId/revision/fingerprint completos, beforeFingerprint/afterFingerprint, operaciones previstas frente a operationsApplied, affectedIds, created/deleted, aliases activos, registro oficial de inversiones, integrity, order, warnings/errors e historyEntries. Releer documento, huella y `history.past/future/limit`; un recibo describe un evento, no garantiza que siga siendo el estado actual. No confundir un replay con otro commit, ni la longitud neta de past con todas las acciones cuando hay undo, redo o límite 60.

| Estado | Lectura exigida |
|---|---|
| rejected | Rechazo completo sin modificación documental ni entrada de historial; conservar causa y comparar estado. |
| no_change | Estado deseado ya efectivo, cero operationsApplied/entradas; conserva redo. No llamarlo transacción aplicada nueva. |
| applied | Huella y un commit comprobados; revisar integridad de alcance documental y observar resultado. |
| applied_visualization_failed | Commit conservado pese a fallo visual; no repetir automáticamente. Comprobar recibo/estado e inspección visual pendiente. |
| indeterminate | Resultado sin atribución suficiente; conservar evidencia y reconciliar, sin afirmar rollback ni repetir. |

`getRequestStatus(requestId)` devuelve identidad de sesión si existe. Mismo ID/contenido canónico: recibo original y anotación `currentMatchesReceipt`; false tras undo no significa que nunca ocurrió. Contenido distinto: conflicto. Registro máximo 1000, sin expulsión, de página y no persistente. Tras recarga, `unknown` requiere recibo conservado y nueva lectura. `reconcile({requestId,contentHash,afterFingerprint})` puede devolver matches_receipt (solo coincidencia final, sin acreditar autoría/historia) o indeterminate. No alterar expected para forzar una petición anterior sobre otro estado. Mantener aliases dentro de su lote; eliminados por delete/prune no son referencias válidas, ni sus IDs pueden apuntar a una creación posterior en ese lote.

Los registros de inversión de distintos lotes tienen D0 distintos. Conservar snapshots/eventos en orden y usar el servicio oficial para un registro de la intervención referenciado a su D0, incluyendo undo/redo reales. No concatenar eventos incompatibles, cambiar huellas ni deducir paridad. Si faltan eventos, declarar lo no acreditado. Recibo de operación e integridad documental no sustituyen comparar proyectos completos descargados, ni abrir realmente el guardado.

Registrar compactamente consultas estructuradas, simulaciones, llamadas y transacciones efectivas, operationsApplied realmente comprometidas (sin contar replays dos veces), movimientos UI, decisiones creativas/correcciones, auxiliares y fricciones cuando proceda. Una categoría no medida se declara; cero solo cuando se observó. El número de transacciones no mide calidad artística. La validación no aplica correcciones sin un encargo organizativo independiente.
