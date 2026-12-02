# TS-OT-STRUCTURED-OPERATIONS-001 · entrega candidata

2 de diciembre de 2026. **Interfaz local implementada y comprobada, pendiente de evaluación del arquitecto y del Owner.** Mandato principal y addendum semántico incluidos. Sin commit, push ni cambios de skills. Se conserva la reserva de persistencia de flatColor; no hay conformidad global del proyecto.

## Resultado y diseño

`StudioEditor.organization` ofrece discovery con schemas usadas por el runtime, lectura del documento y del inventario oficial, filtrado geométrico, selección separada, simulación y aplicación transaccional. Incluye nombres definidos por el llamante, renombrado con ID estable, pertenencias exactas/aditivas/sustractivas, reordenación y eliminación de entidades organizativas, pasadas, fijaciones, inversiones explícitas, limpieza de vacías y permutación completa.

El núcleo `structured-organization.js` no depende del DOM. Reutiliza EditorDocument y trazos-deterministas; prepara en copia, comprueba integridad documental sin debilitar el comparador, verifica identidad de sesión/revisión/huella de nuevo y hace un único commit en el historial real. La actualización de dirty, revisión y vista se ejecuta después. La nueva función pura `EditorDocument.permute` expresa la permutación completa validada; no existe un modelo documental ni historial alternativo. `StrokeWorkspace.isBusy` impide intervenir mientras está activo el análisis de zonas. La fachada no usa restore como operación de edición.

El [contrato y diseño de integración](../../organization-api.md) incluye operaciones, esquemas, límites, referencias, efectos, estados y recuperación de peticiones. El [ejemplo ejecutable](../../../examples/organization/plan-selection.js) construye y aplica una propuesta usando nombres y decisiones suministrados por el llamante. Los [tests unitarios](../../../tests/structured_organization.test.cjs) y la [integración real](../../../tests/browser/structured_organization.cjs) son mantenibles y visibles.

## Comprobaciones y alcance

| Caso | Resultado comprobado |
|---|---|
| Unitarias de aplicación y dependencia | **312 PASS, 0 FAIL, 1 SKIP**, 313 pruebas. El skip pertenece a una prueba histórica que busca la cabra en su antigua ruta local; esta entrega sí prueba la cabra extraída del paquete publicado. |
| Dependencia rc.4 extraída del ZIP | **113 PASS, 0 FAIL, 3 SKIP**, 116 pruebas. Los casos opcionales ausentes del paquete no se fabrican. |
| Cabra, 166 trazos: permutación de C | **PASS**: lista exacta, un commit, undo/redo completos, repetición sin duplicar, no-op sin entrada. |
| Cabra, organización completa | **PASS documental**: 21 operaciones en un lote reproducen literalmente todo el documento C, incluidos seis nombres de zona, dos grupos, orden literal de miembros, pasadas, fijaciones y dos inversiones. |
| Lote inválido y propuesta obsoleta | **PASS**: rechazo sin modificaciones parciales de documento, selección, revisión, dirty o historial. |
| Simulación y consultas | **PASS**: sin mutación; selección efectiva separada, basada en los IDs y mediciones oficiales. |
| Maniquí, 138 trazos | **PASS documental**: 14 operaciones semánticas en un commit; nombres, IDs, pertenencias, eliminaciones y referencias válidas; undo/redo. |
| Fallo posterior al commit real | **PASS de comportamiento**: fallo inyectado en replaceChildren durante render; resultado applied_visualization_failed, documento e historial conservados, repetición sin segundo commit y undo/redo funcionales. |
| Documento guardado/reabierto desde disco | **PASS**: el documento completo coincide con C antes/después, sin alterar los originales. |
| Proyecto A → final y final → reabierto guardado | **FAIL de contexto**: única regla FAIL contexto.protegido, por registros adicionales de flatColor. Se conservan ambos informes. |
| Serpiente, 349 trazos | No disponible en el checkout; no comprobada. |
| Consola del navegador | Cero pageErrors en la ejecución final. |

La precondición se revisó antes de tocar componentes compartidos: árbol rastreado inicial limpio, sin cambios concurrentes observables y sin cierre de TS-PROJECT-FLATCOLOR-PERSISTENCE-001. Los antecedentes disponibles ya advertían de flatColor. Los archivos flat-color, serializador, exportador y validador permanecen intactos. Se comprobó guardado/reapertura para conocer su resultado, sin convertir un PASS documental en PASS de proyecto ni atribuir el defecto a una migración no demostrada.

Copias de A/C obtenidas del paquete publicado OT-PROFESSIONAL-PILOT-001; su ZIP y todos los originales permanecen intactos. [Procedencia](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001/pilot-provenance.json), [recibo de permutación](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001/permutation-receipt.json), [recibo del lote](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001/full-batch-receipt.json), [resultado de navegador](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001/browser-results.json), [integridad de proyecto A/final](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001/project-A-final-integrity.json) e [integridad de reapertura](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001/project-reopen-integrity.json). Las inversiones 0052 y 0102 se registraron durante la transacción y se reprodujeron con el contrato oficial; no se infirió una paridad retrospectiva.

## Fricción observada

| Alcance | Aplicación estructurada | Historial | Tiempo observado de la llamada |
|---|---|---|---|
| Orden completo de C | 1 llamada applyOrganization, 1 operación permute | 1 entrada | 97,78 ms |
| Organización completa de C | 1 llamada applyOrganization, 21 operaciones | 1 entrada | 170,32 ms |
| Lote semántico del maniquí | 1 llamada applyOrganization, 14 operaciones | 1 entrada | No se cronometró |

Los tiempos corresponden a una ejecución local en Edge headless, incluyendo el viaje de evaluación Playwright, preparación, validación, commit y render síncrono; no son un benchmark ni una garantía. La consulta de expected y la simulación son llamadas adicionales: el recorrido mínimo con simulación usa getDocument + simulateOrganization + applyOrganization, además de discovery inicial y las consultas que necesite el especialista. Las llamadas auxiliares de verificación, undo/redo y reapertura del harness no forman parte de la aplicación medida.

La comparación técnica se limita a los **98 movimientos UI de ordenación principal** registrados por el piloto: el mismo orden puede aplicarse de una sola vez. No se afirma que una operación sustituya toda la organización ni el trabajo del especialista. Persisten reconocimiento semántico, identificación de IDs, decisión de orden y dirección, revisión artística, manejo de recorridos mixtos, reconciliación tras recarga y reserva flatColor. No se calculan porcentajes de productividad ni se vuelve a evaluar creatividad.

## Versiones, conservación y estado

Organización local candidata **0.1.0-rc.1, contrato 1**. EditorDocument conserva formato 2 y añade permute; su SHA-256 LF fijado es `fb490ce214052d3dc700c4dd114da8ece72e808f96c229904565697beccff59d`. Dependencia candidata **trazos-deterministas 0.1.0-rc.4, contrato 1**. El lock no se elude. Los paquetes rc.1–rc.3, dibujante, organizador, skills y evidencias históricas se conservan; no se propone una promoción estable sin evaluación. [Versiones y paquetes candidatos](versions.json), [inventario de modificaciones](modifications.json) y [verificación seleccionada](verification.json).

La comprobación de conservación coteja **9044 archivos rastreados protegidos** de output, agentes/skills, referencias y fuentes flat-color contra sus hashes previos. El resultado se conserva en [preservation.json](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001/preservation.json). Las incidencias del harness y de preparación se explican en [plan.md](plan.md); la ejecución final y el paquete portable se probaron después de corregirlas.

El árbol queda deliberadamente modificado con las fuentes, pruebas y documentación de este mandato; el índice permanece vacío. Se conservan los once elementos no rastreados preexistentes de output (incluidas las carpetas evidencia-local-producto y rana-romana), descritos por git status; no se incluyen en el trabajo de esta entrega. Estado exhaustivo en [worktree-state.txt](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001/worktree-state.txt). `git diff --check` pasa. Las reglas existentes de artifacts/evidence y generated se comprobaron con controles negativos de código, tests, skills, agentes, docs y un mandato nuevo de output; no se alteraron exclusiones.

Evidencias completas en `artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001/`; paquetes candidatos y copia portable en `artifacts/generated/TS-OT-STRUCTURED-OPERATIONS-001/`; temporales en `artifacts/tmp/TS-OT-STRUCTURED-OPERATIONS-001/`. Son ubicaciones locales ignoradas. El manifiesto registra hashes, tamaños, procedencia, utilidad, sensibilidad, versionado, reproducibilidad y conservación. Los diagnósticos pueden contener rutas de máquina, por lo que el expediente no se declara apto para publicación automática. No se inicia otra campaña ni adaptación de skills.

[ZIP de evidencias](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001-evidencias.zip) · [SHA-256 del ZIP](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001-evidencias.zip.sha256).

## Reproducción

```powershell
python scripts/structured_organization_evidence.py prepare
node --test tests/*.test.cjs studio/herramientas/trazos-deterministas/tests/*.test.cjs
# Arrancar un Studio de este árbol en un puerto libre y ejecutar:
node tests/browser/structured_organization.cjs --url http://127.0.0.1:8772 --evidence artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001 --playwright <ruta-modulo-playwright> --browser <ruta-navegador>
python studio/herramientas/trazos-deterministas/scripts/build_package.py artifacts/generated/TS-OT-STRUCTURED-OPERATIONS-001/packages
# Tras conservar las salidas unit-tests.txt y portable-rc4-tests.txt:
python scripts/structured_organization_evidence.py finalize
```

La ejecución de referencia usa Playwright Node ya instalado y Microsoft Edge del sistema, sin modificar dependencias globales. La ruta absoluta del equipo no está fijada en el código mantenido. El script de finalización comprueba conservación, resultados, índice vacío y diff antes de generar los ZIP; no publica ni crea commits.
