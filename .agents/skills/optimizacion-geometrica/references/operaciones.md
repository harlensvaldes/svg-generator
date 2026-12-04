# Operaciones existentes, no herramientas nuevas

La autoridad de formas/parámetros es `getCapabilities()` de la página vigente, después de `await StudioEditor.organization.ready`. Contratos base 1; runtime ampliado fijado en `../runtime-sources.json`. Un paquete histórico con la misma versión base puede carecer de estas extensiones. Este skill no ofrece MCP/REST/CLI de mutación ni servicio headless propio.

## Lectura y selección

Reutiliza `getDocument`, `inspect`, `query`, `select` y los visores descritos por `inspeccion-trazos`. `diagnosticResults({ids})`/`diagnosticEvidence(id)` consultan hallazgos vigentes; `compareGeometry({a,b,config})` compara IDs reales. `diagnose(config,{signal,maxMs})` es acotable pero no acepta un filtro inventado de IDs: no es excusa para una auditoría global. G/H son corto aislado/conectado bajo criterios activos; A/B identidad normalizada directa/inversa; C/D/E son candidatos de cobertura/solapamiento numéricos. El significado lo aporta el contexto artístico anterior.

## Retirada explícita

`simulateDeleteStrokes({expected,ids,config},{signal})` produce hipotético, impacto, renders e integridad específica. Examina `coverage` (exclusive/lost ink, resolución, partial), `connectivity`, `references`, `sequence`, warnings y antes/después. `inspectDeletionImpact` es la misma clase de simulación, no una consulta gratuita del presupuesto. La retirada utiliza `deleteStrokes({requestId,expected,ids,config},{signal})` tras la decisión y con los mismos IDs/parámetros. La geometría de no retirados y su orden relativo deben quedar exactos.

## Fusión explícita

`findMergeCandidates(config)` consulta vecinos de secuencia y alternativas de orientación, no semántica. Selecciona solo parejas con un microtrazo objetivo y el vecino ya consecutivo, dentro de la misma estructura. `simulateMergeStrokes({expected,ids,reverseIds,config},{signal})` entrega hipotético/impacto/mapping/orientaciones/integridad. `mergeStrokes({requestId,expected,ids,reverseIds,config},{signal})` aplica la propuesta examinada. No infieras IDs, campos o valores de tolerancia: discovery es obligatorio.

Exacta conserva los segmentos originales orientados, retirando un límite entre entidades. La política exacta predeterminada es `tangent-continuous`; `round-opaque-explicit` es una política explícita del motor, no una vía para ignorar semántica/estilo. Consulta advertencias reales y `capsJoinAssessment`; compatibilidad numérica no garantiza igualdad raster.

Proximidad requiere `config.mode:'proximity'` explícito; añade una recta L, no ajusta extremos ni suaviza curvas. Registra maxGap/maxTangentAngle/maxConnectorAngle y límites elegidos sin aflojarlos para fabricar un candidato. Exige simulación completa vigente, `intersectionAssessment` despejada y evidencia suficiente de continuidad querida; revisa `geometry.connector` y `connectorCoverage`. Intersecciones bloqueadas/indeterminadas, marca compacta, bifurcación, incompatibilidad de referencias o regiones relevantes sin resolver obligan a conservar. No convierte tinta añadida estimada cero en equivalencia visual.

## Presentación, aplicación y reconciliación

Las vistas oficiales antes/después/diferencia y comparación raster del panel existente son evidencia distinta de cobertura binaria. No sustituyas esos servicios por un renderizador/comparador propio. Una evidencia parcial no permite aplicar dentro de este skill.

Conserva expected completo (documentId/revision/fingerprint), requestId, petición, resultados, snapshots y recibo. Tras rejected/no_change verifica el estado; no cuentes commits inexistentes. applied_visualization_failed significa que hubo commit; indeterminate requiere lectura/reconciliación (`getRequestStatus`, `reconcile`) antes de más cambios. Cancelación se respeta antes del commit; no equivale a deshacerlo. Si el presupuesto vence con una aplicación pendiente, cancela donde el contrato lo permita y conserva/reconcilia su estado, sin otra intervención ni reintento automático.

Undo/redo existentes recuperan historial; no son otra optimización ni justifican ocultar el registro. Si el resultado aplicado contradice el propósito autorizado, solo corregir dentro de autorización y presupuesto restante; en otro caso declarar pendiente y conservar el estado/evidencia. No resetear tiempo ni sustituir Dsemántico.
