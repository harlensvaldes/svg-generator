# TS-IA-RUNTIME-RECONCILIATION-001

**Disponibilidad operativa de dependencias: PASS.** Instalados y distribuidos optimizacion-geometrica **0.1.0-rc.2**, organizador-trazos **1.1.0-rc.2** y dibujante-bocetos **1.1.0-rc.2**, todavía candidatos. El runtime de referencia es `1c1ff7de96eafc1daa20ee0297bb3bced590319b`; no se modificó producción.

## Reconciliación

El snapshot anterior del organizador divergía en nueve fuentes de Studio tras la integración de revelado. El nuevo fija las **25 fuentes del toolkit y 27 de Studio**, mantiene el pin EditorDocument `fb490ce214052d3dc700c4dd114da8ece72e808f96c229904565697beccff59d` y conserva las identidades/contratos base. Su comprobación no se limitó a hashes: se ejecutaron contratos existentes, preflights extraídos y discovery de la fachada activa.

El compositor conserva sus **26 archivos exactos** y sus sumas históricas. Las 24 entradas discordantes del lock del dibujante eran diferencias CRLF/LF, demostradas antes de escribir el nuevo lock. Este fija el payload íntegro del ZIP histórico, distribuido sin conversión. Los verificadores existentes permanecen intactos y comparan bytes crudos; los negativos de contenido, EOL y archivo ausente siguen rechazándose. No se añadió tolerancia general ni se modificó el compositor.

Los núcleos profesionales, instrucciones artísticas y métodos del skill se comprobaron contra sus versiones anteriores: solo cambian tokens de versión. Las instrucciones nativas incluyen literalmente los CORE correspondientes. El identificador heredado `DB-EVOLVED-RC1` del dibujante se conserva; su versión recibida es rc.2, sin reinterpretar ese identificador como versión.

## Comprobaciones focalizadas

| Comprobación | Resultado |
| --- | --- |
| Empaquetado/reconciliación | **8/8 PASS**, incluye rechazo de sobrescritura, cambios semánticos/EOL y verificación sin expediente local ignorado |
| Integración existente del dibujante | **17/17 PASS** |
| Contratos de fachada, eliminación/fusión, persistencia y reproducción | **76/76 PASS**; fixtures existentes, sin campaña geométrica |
| Distribuciones | **6 ZIP** con CRC, licencia, inventario, manifiestos y sumas válidos; tres candidatas nuevas y tres skills estables reutilizados |
| Skill independiente | Payload exacto respecto al instalado desde el ZIP del organizador; dependencias/snapshot verificados |
| Organizador | Checkout y extracción nueva: **PASS, 71 archivos**, fuentes, pin, toolkit y descriptor |
| Dibujante | Extracción nueva y checkout: `ok:true`, sin discrepancias; seis dependencias conservan sus versiones |
| Fachada activa | **23 métodos efectivos**, schemas idénticos al descriptor de fuentes; getDocument, inspect, query y getPlaybackSettings responden correctamente |
| Lectura de proyecto real | 166 recorridos, documento/huella y original intactos; ninguna operación geométrica aplicada |
| Herramientas | ImageGen expuesto sin invocación; Chrome/Playwright y controles presentes, GIF disponible, soporte MP4 declarado por MediaRecorder |
| Perfiles nativos nuevos | Ambos declararon **1.1.0-rc.2 antes de leer disco** y ejecutaron exclusivamente sus preflights, con PASS |

Total focalizado: **101 pruebas aprobadas**. No se repitió la regresión completa ni se presenta ese total como un nuevo recuento global. No se ejecutaron campañas artísticas/geométricas, extracción, exportación audiovisual, generación de imágenes ni producción integral. La aceptación visual previa permanece bajo su alcance original.

La revisión técnica independiente no encontró hallazgos críticos/importantes. Un enlace del README raíz del ZIP del organizador se corrigió antes de entrega: una regresión falló en el borrador y pasó tras corregirlo. El borrador completo se conservó byte a byte en backup; solo cambiaron README y archivos de integridad del ZIP afectado. Los otros cinco ZIP permanecen exactos. El revisor confirmó la corrección y revisó la verificación portable de históricos.

## Preservación y límites

Se inventariaron **831 archivos**: 19 cambios autorizados de identidad/dependencias/metadatos con backup previo y **812 intactos**. Todos los ZIP históricos, snapshots históricos, compositor, otros skills, runtime, extractor, renderer y experimentos permanecen intactos. Las instalaciones anteriores completas están en `artifacts/backups/TS-IA-RUNTIME-RECONCILIATION-001/`; el snapshot viejo continúa también dentro de sus paquetes inmutables. Hay además un inventario portable de 45 archivos ZIP históricos rastreados para comprobaciones sin expedientes locales.

El reconocimiento nativo es una declaración observada de sesiones nuevas y se distingue de los hashes; no acredita calidad artística. El soporte declarado de MP4 y la salud de GIF no equivalen a una exportación nueva. El flujo integral desde una única petición todavía no se ha ejecutado. El presupuesto operativo del acabado mantiene sus límites y reservas anteriores; esta reconciliación no acredita su rendimiento práctico.

Los bloqueos de dependencias documentados en readiness quedan resueltos para estos candidatos y el runtime fijado. El anterior FAIL del snapshot rc.1 sigue siendo correcto para ese paquete histórico; no se reescribió.

## Entrega

[Paquetes e instalación](../../../output/releases/TS-IA-RUNTIME-RECONCILIATION-001/README.md) · [SHA-256](../../../output/releases/TS-IA-RUNTIME-RECONCILIATION-001/packages/SHA256SUMS.txt).

Expediente: `artifacts/evidence/TS-IA-RUNTIME-RECONCILIATION-001/`: RED/GREEN, equivalencia previa al lock, verificación de distribuciones, 76+17+8 tests, comprobación viva, reconocimiento nativo, preservación y revisión independiente con sus adendas. No se realizaron commits ni push; los cuatro commits consolidados anteriores siguen locales. La producción integral y cualquier push requieren el mandato correspondiente del Owner.
