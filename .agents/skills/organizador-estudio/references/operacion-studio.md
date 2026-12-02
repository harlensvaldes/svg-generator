# Planificar, simular y aplicar en Studio

Leer [herramientas reales](herramientas.md); usar Studio existente sin presumir puerto ni cerrar trabajo ajeno. Conservar D0 real y su huella antes de editar. Abrir proyecto extraído no requiere generar capas ni tocar máscara/color. El modelo decide nombres, semántica y narrativa; el motor valida y ejecuta.

## Una propuesta verificable

1. Esperar `StudioEditor.organization.ready`; exigir ready y comprobar `getCapabilities()` versión/contrato/schemas actuales. Leer `getDocument()` e `inspect()`. Elegir IDs con `query` y comprobación visual; `select({expected,ids})` solo cambia selección.
2. Formular el propósito y construir `{requestId, expected: current.expected, operations}` con tokens íntegros del documento leído, ID de petición nuevo y operaciones JSON del discovery. La propuesta incluye decisiones del profesional, no clasificación semántica del motor.
3. Llamar `simulateOrganization(request)`. Exigir `simulated`, revisar `validation`, permutación, pertenencias, aliases, cambios de pasada, inversiones/integridad, entidades vacías y todas las advertencias. No confundir simulación con edición. Corregir la propuesta si hace falta y volver a simular antes de aplicar.
4. Confirmar vigencia leyendo tokens; aplicar **la misma petición simulada** solo si sigue vigente. La aplicación revalida atómicamente. Si hubo cambios humanos, no sustituir tokens a ciegas: releer, inspeccionar lo cambiado, reconciliar intención y simular nueva petición con otro requestId.
5. Conservar recibo completo y petición: identidad/contentHash, huellas anterior/posterior, operaciones/operationsApplied, IDs afectados, creados/eliminados, aliases activos, inversiones, integridad, order, advertencias/errores e historyEntries. Comparar getDocument vigente y estado real de historial; no deducirlo de un toast. Aplicación efectiva tiene un commit; no_change/rejected no crean entrada ni destruyen redo.
6. Inspeccionar visualmente organización y progresión usando inspector/visor y Reproducir/Avance. Corregir solo lo autorizado con nuevas propuestas vigentes y recibos; no repetir comprobaciones no invalidadas. Varias transacciones pueden ser la respuesta adecuada al proceso artístico.

## Operaciones disponibles

Esta tabla resume nombres/campos de contrato 1; **los schemas de discovery son la autoridad**. `ids` es siempre array de IDs de trazos reales únicos. No enviar columnas de esta tabla como JSON ni campos extra.

[Lote de ejemplo contractual](lote-ejemplo.json): fixture sintético con a/b/c, 24 operaciones y todos los tipos actuales. Solo ilustra forma y referencias; sus nombres no son taxonomía y sus IDs no pertenecen a un proyecto del usuario. No aplicarlo a la sesión real. Para otra ilustración, decidir y verificar nombres, miembros, direcciones y secuencia desde su propio documento.

| type | Campos además de type | Uso |
|---|---|---|
| createZone / createGroup | `as, name, ids` | Crear con nombre semántico elegido por modelo/usuario y alias local. |
| renameZone / renameGroup | `zone, name` / `group, name` | Renombrar conserva ID y referencias. |
| assignZone | `ids, zone` | Zona primaria única; zone puede ser null para retirar. |
| setZoneMembers / addZoneMembers / removeZoneMembers | `zone, ids` | Pertenencia exacta / añadir / retirar; no cortar paths ni borrar trazos. |
| setGroupMembers / addGroupMembers / removeGroupMembers | `group, ids` | Grupos solapados admitidos; set fija miembros y orden exactos. create usa orden documental de miembros. |
| moveZone | `zone, before` | Orden de zonas; before null sitúa al final. No es permutación completa de trazos. |
| deleteZone | `zone, reassignTo` | Eliminar entidad organizativa con reasignación explícita a zona o null. |
| deleteGroup | `group` | Eliminar grupo, conservar trazos. |
| setPass | `ids, pass` | main/detail/micro por función narrativa. |
| setPins | `ids`, uno o ambos `zonePinned, passPinned` | Booleanos; no enviar un setPins sin ninguno. Verificar fijaciones resultantes. |
| reverseStrokes | `ids` | Inversión explícita, registro oficial y snapshots reales. |
| setOrderPolicy | `policy` | manual / objects / passes; comprobar secuencia que resulta. |
| permute | `ids` | Permutación completa, cada trazo exactamente una vez; instala manualOrder, política manual y orden no pendiente. |
| pruneEmpty | Ninguno | Retirar solo zonas y grupos vacíos; no reparar documento inválido ni borrar microtrazos. |

Referencias `zone/group/before/reassignTo`: ID literal existente o `{ref:"alias"}` de un create anterior del tipo adecuado (null solo donde el schema lo permite). Alias único incluso entre tipos y después de su eliminación; no redeclararlo en ese lote. deleteZone/deleteGroup/pruneEmpty retiran referencias literales y todos sus aliases. Los IDs usados quedan reservados hasta finalizar la transacción, aunque se eliminen. Un alias eliminado no pasa a la entidad nueva. Después del lote, leer IDs vigentes del documento; no trasladar aliases a otra petición ni tratar reservas transaccionales como registro global persistente.

Planifica set/add/remove según intención y verifica efectos en otros miembros/zona única. La eliminación de una entidad pertenece al alcance organizativo autorizado; no elimina recorridos. Al cerrar, si hay vacías, incluir pruneEmpty explícito; si no, no forzar una entrada sin cambios. No confundirlo con papelera de Microdetalles.

Una secuencia ya decidida favorece una permutación completa frente a muchos movimientos UI. No reclasificar semántica para satisfacer una política. Cambios de zona/pasada/dirección pueden dejar orden no manual pendiente: resolverlo explícitamente con política o permutación final. No aplicar otra política no manual después de una permutación explícita para sobrescribirla; no optimizar automáticamente el gesto artístico. El documento final debe pasar integridad con `order.stale=false`.

## Peticiones y recuperación

Conservar identidad y recibo antes de cualquier reintento. Consultar `getRequestStatus(requestId)`; mismo ID/contenido es replay, contenido distinto es conflicto. Un replay no es nuevo commit y su estado actual puede diferir del resultado original después de undo o intervención humana. Registro de página máximo 1000, sin expulsión ni persistencia. Tras recarga, `unknown` requiere lectura/reconciliación, nunca repetir a ciegas. El contrato de [herramientas](herramientas.md) precisa sus límites.

- `rejected`: verificar errores, documento e historial intactos; replantear tras corregir la causa, con nueva identidad si cambia contenido.
- `no_change`: cero operaciones comprometidas y cero entradas; verificar estado deseado, no declarar nueva edición.
- `applied`: comprobar recibo, huella actual, operaciones e historial, luego observar visualmente.
- `applied_visualization_failed`: el cambio y su entrada existen; conservarlos, no repetir automáticamente. Comprobar documento/recibo y recuperar o revisar visualización mediante capacidades existentes.
- `indeterminate`: conservar toda evidencia, leer/reconciliar antes de más cambios; si no puede resolverse, declarar alcance pendiente.

Undo/redo se realizan mediante UI existente y se verifican con estado real; no hay método organization.undo anunciado. El historial es finito y de sesión. Registrar inversiones por lote e intervención como explica herramientas; no concatenar registros con D0 diferentes.

Para revisar, usar Reproducir/Avance o vista previa existente sin exportar animación nueva. Esperar actualización; índice, longitud y tiempo no son escalas intercambiables. Guardar y abrir el archivo real según [entrega](exportacion.md). Sin capacidad disponible, conservar estado y declarar carencia; no usar restore, estructuras internas ni reconstrucción documental para eludir este contrato.
