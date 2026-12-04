# TS-ENGINE-STROKE-DELETION-001 — implementación autorizada

Especificación: mandato del Owner adjunto el 2026-12-04; acepta diagnóstico e inicia eliminación controlada. Sin fase adicional de aprobación para decisiones técnicas ordinarias. Originales intactos; solo copias de evaluación; sin vectorización, fusión, Drawing Units, agentes permanentes/skills, commits ni push.

## Auditoría y contratos compartidos

EditorDocument.removeStrokes ya valida y copia, elimina IDs, filtra group.members y manualOrder, conserva zonas/grupos vacíos y rechaza eliminar todos. E.commit/undo/redo son el historial canónico. La fachada organiza mediante expected(documentId,revision,fingerprint), simulación, commit y recibos; sus invariantes de conservación de IDs no sirven sin ampliación para una eliminación autorizada. El inspector independiente sigue exclusivamente de lectura. El grafo MCP no ofrece las definiciones JS; se leen las fuentes actuales.

El guardado existente serializa editor.document separado de sourceStrokes/result originales y conserva colorEditor/flatColor. Una retirada no debe regenerar color ni sustituir sus regiones: se advertirá del efecto en cavidades y del carácter independiente de las capas guardadas. Se comprobará guardado/reapertura real sobre copias.

Contrato del núcleo: kit.deletion.prepare(document,ids) síncrono -> {next,integrity,references,removedIds,removedLength}; simulate(document,ids,config,options) asíncrono -> {next,impact}. IDs exactos no vacíos ni duplicados. E.removeStrokes es la única eliminación base. Simulación separada y estimación acumulada frente a todos los supervivientes, con medidas y vistas antes/después/diferencias; método numérico explícito, sin equivalencia artística automática.

Fachada: simulateDeleteStrokes({expected,ids,config?}), inspectDeletionImpact igual consulta; deleteStrokes({requestId,expected,ids,config?}) transacción explícita atómica; undo/redo({expected}) usan el historial existente. Revalidación antes/después del cálculo, recibos idempotentes, sin aplicación parcial ni referencias inciertas reparadas silenciosamente.

## Propiedad y secuencia

- [x] Núcleo y pruebas: trabajador deletion_core; deletion.js, toolkit index.js, viewer boot.js y tests/deletion.test.cjs.
- [x] Fachada y pruebas: trabajador deletion_facade; structured-organization.js y tests/stroke_deletion_facade.test.cjs.
- [x] UI integrada: trabajador deletion_ui; deletion-panel.js, stroke-inspector.js e index.html; carga del nuevo núcleo antes de index.js. El independiente no habilita escritura.
- [x] Coordinador: adaptador undo/redo en studio-editor.js, auditoría cromática, casos reales y evidencia de navegador, documentación, regresión completa y conservación de originales.
- [x] Revisión final por otro revisor que no haya implementado los archivos revisados; resolver incidencias y repetir únicamente comprobaciones afectadas.

Se compararán las dos alternativas de cada uno de los seis pares A/B del bar; ninguna se aplica al original ni a 974 hallazgos. Conservar propuestas desaconsejables. Una eliminación explícita puede retirar tinta; no se convierte en PASS de conservación D0/Df del diagnóstico.

Final: 402 Node PASS +1 historical SKIP, 332 Python PASS. Independent review final31/31; all mandatory findings resolved. Real12alternatives/browsercopies/save/reopen, nativepixelcomparison and UIundo/redo evidenced. No commit/push.
