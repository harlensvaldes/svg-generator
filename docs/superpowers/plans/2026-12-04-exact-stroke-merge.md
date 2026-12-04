# TS-ENGINE-STROKE-MERGE-EXACT-001 — implementación autorizada

Especificación: mandato adjunto del Owner, 2026-12-04. Acepta eliminación controlada y autoriza fusión exacta; se continúa sin nueva aprobación de decisiones técnicas ordinarias.

## Auditoría y política inicial

EditorDocument representa M/L/C/A/Z absolutos mediante pathSegments; reversePath ya invierte controles cúbicos y flags de arco. El historial y serializador de Studio son comunes a las operaciones previas. merge no cambia EditorDocument ni su lock. El grafo MCP consultado no devuelve las funciones JS; se leen las fuentes vigentes. Diagnóstico/eliminación locales y originales se conservan.

Primera política segura: exactamente dos recorridos abiertos, consecutivos en la secuencia manual; ID resultante = primer ID en esa secuencia. Geometría formada exclusivamente por segmentos existentes, con inversiones solicitadas explícitamente en reverseIds. Nada de snapping, conexión, suavizado ni reordenación de terceros. Solo extremos exactamente iguales. Compatible requiere mismo grosor, color, estilo opaco seguro, atributos organizativos y pertenencias; sin referencias desconocidas al ID retirado. Se rechazan bifurcaciones de extremos, cierres y tangentes no continuas o no demostrables según esta política conservadora de caps/joins redondos. Los candidatos rechazados y próximos siguen siendo consultables.

La procedencia original/resultante, orientaciones y prueba geométrica quedan en simulación/recibo, fuera del formato documental. Los datos cromáticos no se regeneran. La reducción de entidades no acredita mejora artística ni equivalencia temporal.

Decisión técnica de integración: se mantiene `tangent-continuous` como default. La consulta del bar encontró 469 orientaciones próximas y ninguna elegible con ese default. Se añade `junctionPolicy: round-opaque-explicit`, opt-in visible que permite evaluar giros analíticos solo cuando coinciden extremos, atributos opacos y caps/joins redondos. No flexibiliza distancias, compactos, bifurcaciones, referencias ni orden. La unión de las regiones de trazado redondas no necesita segmentos nuevos; su rasterización/composición en un único path aún debe compararse y nunca se acredita automáticamente. Permite conservar casos reales favorables y adversos sin alterar la política estricta.

## Contratos y propiedad

- [x] merge_core: merge.js, tests/merge.test.cjs, toolkit index.js y viewer/boot.js. kit.merge.candidates(doc,config), prepare(doc,ids,reverseIds), simulate(...)->{next,impact,integrity}. Filtrado a vecinos de secuencia O(n), con límites; proximidad separada de elegibilidad exacta.
- [x] merge_facade: structured-organization.js y tests/stroke_merge_facade.test.cjs. findMergeCandidates, simulateMergeStrokes, mergeStrokes. Un helper de mutación compartido con deleteStrokes para expected/requestId/recibos/concurrencia/commit e historial; no una copia del transactor.
- [x] merge_ui: merge-panel.js, parámetros/helpers compartidos de deletion-panel.js, stroke-inspector.js e index.html; tests/merge_panel.test.cjs. Misma selección/vistas/raster/modal/recibo/historial; inversiones explícitas, aplicación tras simulación vigente, bloqueo durante aplicación.
- [x] Coordinador: generalizar comparación de eliminación mediante compareDocuments(before,after,focusIds,config,options), un único algoritmo acumulado de pérdida/adición frente a las uniones completas; pruebas y persistencia real, docs e integración.
- [x] Revisor independiente distinto de implementadores: revisar pruebas, integridad/atributos/caps/joins, registro/procedencia, concurrencia, conservación y límites; resolver problemas encontrados y ejecutar regresión completa.

Sin originales modificados, fusiones masivas, nuevas conexiones, solapamientos parciales, Drawing Units, vectorización, detectores, agentes permanentes/skills, commits ni push. El independiente permanece no destructivo. Las imágenes de evidencia son capturas y diferencias derivadas requeridas por el mandato, no nuevas ilustraciones.

## Verificacion y entrega

766 pruebas aprobadas (434 Node, 332 Python), 0 fallos, 1 omision historica. Revision independiente y navegador real sobre copias. Uso y limites en docs/stroke-merge.md; resultados en docs/closures/TS-ENGINE-STROKE-MERGE-EXACT-001/RESULTS.md. Originales intactos; sin commits ni push.
