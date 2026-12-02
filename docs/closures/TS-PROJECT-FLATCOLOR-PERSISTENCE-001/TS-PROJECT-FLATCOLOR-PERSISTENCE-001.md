# TS-PROJECT-FLATCOLOR-PERSISTENCE-001 · corrección diferenciada

2 de diciembre de 2026. **Corrección implementada como candidata `20261202-persistence-rc1`**, incluida en la integración studio-organization 0.1.0-rc.2. Autorización explícita del apartado 3 de TS-OT-STRUCTURED-OPERATIONS-HARDENING-001. No se encontró una implementación o cierre previo de este mandato; los FAIL anteriores permanecen intactos.

## Causa y corrección

Al abrir un proyecto, `openProject` marca `state.restoring` y muestra las capas guardadas con `showResults`. Esta función notifica a `StudioEditor.generated`, que también se usa tras una generación real. Antes, esa notificación llamaba incondicionalmente a `flatWorkspace.generated()`: creaba una nueva revisión cromática. El documento se restauraba después a su referencia histórica, pero la revisión añadida quedaba dentro de `flatColor.records` y se serializaba. No era una edición de color del usuario ni una migración demostrada.

La corrección se limita al coordinador `studio-editor.js`: durante la restauración de un proyecto se siguen hidratando los trazos de sus capas, pero **solo una generación real** puede notificar una generación cromática nueva. Se mantiene la hidratación para proyectos antiguos que tienen capas y no tienen envoltorio `editor`. La restauración interna de versiones conserva su guardia existente. No se cambia el modelo cromático, el serializador, el exportador, el motor de extracción, las reglas del validador ni el formato persistente.

No se deduplican, borran, reescriben ni normalizan registros antiguos. También se conserva un registro histórico que ya estuviera en el archivo aunque las pruebas anteriores lo hubieran identificado como adicional. La corrección evita crear el siguiente registro espurio.

## Evidencia antes/después

La reproducción previa vuelve a ejecutar el Studio de la candidata anterior sobre copias de A/C: documento PASS y proyecto FAIL, exclusivamente por `contexto.protegido → flatColor`. El expediente anterior completo se conserva por SHA-256 y no se modifica retrospectivamente.

| Comprobación posterior | Resultado |
|---|---|
| A: abrir, organizar, deshacer/rehacer, guardar y reabrir, dos ciclos | **PASS**; 3 registros → 3 en ambos ciclos; todo flatColor idéntico literalmente. |
| C histórico: mismo recorrido, dos ciclos | **PASS**; 5 registros → 5; se conservan todos los históricos. |
| A → organización completa C → guardado | **PASS global** de las 19 reglas; mismo documento C, dos inversiones registradas y contexto protegido conservado. |
| Guardado → reapertura real → nuevo guardado | **PASS global**, con identidad documental y cromática. |
| Proyecto antiguo sin editor, con capas guardadas | **PASS**; hidrata 166 trazos editables y no cambia flatColor al abrir. |
| Versión guardada que referencia una revisión cromática anterior | **PASS**; referencia, contenido de versiones y todos los registros se conservan al guardar/reabrir. |
| Generación real y restauración interna | Regresiones unitarias: la generación real mantiene su nueva referencia cromática; cargar capas guardadas no crea esa revisión. |

La comprobación de versiones usa una copia identificada de C con una versión de prueba que referencia `flatColor.clean`; no altera C ni los originales. Las pruebas existentes del workspace también verifican preservación de activos, propuestas, revisiones y rechazo de datos corruptos, y se ejecutan dentro de la suite completa.

[Prueba de navegador mantenida](../../../tests/browser/flat_color_persistence.cjs), [regresiones del coordinador](../../../tests/flat_color_project.test.cjs), [resultados específicos](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/flatcolor-browser-results.json), [comparación previa](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/before-browser/project-A-final-integrity.json), [comparación posterior](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/project-A-final-integrity.json) y [reapertura posterior](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/project-reopen-integrity.json).

El alcance comprobado es el de estos proyectos y recorridos de persistencia. El PASS posterior corresponde a archivos nuevos de esta operación; no reclasifica los FAIL históricos. Distribución, versiones, inventario, conservación y ZIP compartido se documentan en el [cierre de hardening](../TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001.md). Pendiente de evaluación; sin commit ni push.
