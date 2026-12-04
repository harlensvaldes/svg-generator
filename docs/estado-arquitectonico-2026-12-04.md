# Estado arquitectónico — 4 de diciembre de 2026

Actualización posterior: [TS-IA-RUNTIME-RECONCILIATION-001](closures/TS-IA-RUNTIME-RECONCILIATION-001/RESULTS.md) instala las revisiones candidatas rc.2 de ambos agentes y del skill de optimización. Sus preflights contra el runtime consolidado pasan. El FAIL del snapshot rc.1 descrito abajo se conserva como antecedente de consolidación; no describe un bloqueo de las nuevas rc.2 ni se ha reescrito el paquete histórico.

Estado de cierre de TS-ENGINE-CONSOLIDATION-001, posterior a la aceptación del revelado por el Owner. No introduce una arquitectura nueva ni modifica los valores predeterminados aprobados.

## Fronteras vigentes

| Componente | Responsabilidad y contrato |
| --- | --- |
| `svg_generator/` y detector magenta | Extracción y detección anteriores; sin cambios en esta etapa consolidada |
| `studio/static/editor-document.js` | Modelo geométrico existente, v2; pin LF `fb490ce214052d3dc700c4dd114da8ece72e808f96c229904565697beccff59d` conservado |
| `studio/herramientas/trazos-deterministas/` | Geometría, diagnóstico, preparación/simulación de eliminación y fusión exacta/proximidad; sin escritura de originales desde esos núcleos puros |
| `StudioEditor.organization` | Fachada JavaScript local: discovery/schemas, tokens, simulaciones, aplicaciones explícitas, recibos y reconciliación; sin nuevo REST/MCP |
| Inspector y tarjeta de diagnóstico/edición | Interacción con servicios compartidos; no sustituyen guardas documentales ni juicio artístico |
| Opciones de proyecto en `app.js` | Fuente/baseline/touched preservan ausencias y extensiones históricas; la preferencia del navegador solo afecta creaciones futuras |
| `animation-timeline.js` | Reloj, pausa, avance, reinicio, velocidad y fase cromática separada |
| `animation-renderer.js` | Plan único de reproducción y presentación SVG/Canvas, consumido por modal, preview, vista anterior y exportación |

Diagnóstico no autoriza una modificación. Eliminación y fusión requieren una decisión explícita, simulación y validación específica, conservando el dictamen literal del comparador. La fusión por proximidad añade únicamente el conector autorizado bajo sus guardas; no desplaza caminos. No se convierte una diferencia geométrica permitida en PASS de geometría idéntica.

La reproducción usa la pasada micro ya existente, sin reclasificar ni editar geometría. El proyecto nuevo adopta reveal o la preferencia local; el histórico ausente adopta draw sin materializarlo; el explícito conserva su valor. El API modifica la configuración actual sin transacción geométrica. GIF y MP4 comparten modalidad y color disponible; mantienen sus cadencias y controles temporales existentes. Canvas redibuja O(n) rutas visibles por fotograma; no hay certificación de mejora de coste.

## Versiones, distribuciones y reservas

Las identidades de trazos-deterministas **0.1.0-rc.4**, studio-organization **0.1.0-rc.2**, organizador-trazos **1.1.0-rc.1** y optimizacion-geometrica **0.1.0-rc.1** se conservan; no se promueven ni retaggean automáticamente. Los contratos y documentación de extensiones describen el código actual. Los ZIP históricos no se presentan como distribuciones nuevas del runtime.

Los cinco ZIP de `output/releases/TS-OT-MICROSTROKE-OPTIMIZATION-SKILL-001/packages/` conservan CRC, inventarios, manifiestos y sumas válidos; el agente reutiliza exactamente los cuatro payloads de skills. **Su snapshot de runtime es anterior al revelado integrado. El verificador de instalación contra Studio actual devuelve FAIL por divergencia en `animation-export.js`.** Es una guarda vigente y una reserva de compatibilidad del candidato, no un fallo de la regresión de Studio. Se conservan pins, paquetes y dictámenes originales; no se reescriben para fabricar compatibilidad. Una revisión futura de dependencias/distribución necesita alcance propio; no se afirma que el candidato esté revalidado contra este runtime.

La evaluación operativa histórica interrumpida no demuestra eliminación/fusión práctica ni decisión artística de conservación. El prototipo de grosor variable queda íntegro y suspendido, incluida la regresión terminal de Cabra. La aceptación visual del A/B y de su integración es la decisión previa del Owner; no se vuelve a experimentar ni se certifica una competencia artística general.

## Verificación y conservación

Regresión final: **339 Python PASS y 488 Node PASS, total 827; 1 SKIP histórico**. La revisión independiente de integración fue PASS y conserva su alcance; no se sustituye por una nueva campaña. Las pruebas de empaquetado usan snapshots de fixture actuales; su PASS no anula el FAIL del snapshot congelado real.

La política [gestión de artefactos](governance/artifact-management.md) separa código/pruebas mantenidos, candidatos/distribuibles, cierres y expedientes locales. Los experimentos y harnesses de sesión inventariados permanecen en sus rutas originales, byte a byte; sus exclusiones locales son individuales y no afectan código futuro. Esos expedientes locales no se recuperan con un clon nuevo. No se ha establecido ni verificado un backup externo mediante esta consolidación.

Referencias: [diagnóstico](geometric-diagnostics.md), [eliminación](stroke-deletion.md), [exacta](stroke-merge.md), [proximidad](stroke-merge-proximity.md), [persistencia](project-persistence.md), [reproducción](animation-playback.md), [API](organization-api.md), [hoja de ruta](hoja-ruta-2026-12-04.md) y [cierre](closures/TS-ENGINE-CONSOLIDATION-001/RESULTS.md).


## Actualizaci?n: exportaci?n profesional y color

El PNG profesional permite dimensi?n original o personalizada, capas y fondo; el plan temporal compartido eval?a fotogramas arbitrarios y el MP4 profesional alimenta progresivamente FFmpeg nativo con im?genes PNG. Las salidas Full HD y 4K existentes fueron aprobadas visualmente por el Owner; su evidencia t?cnica se limita a los casos, dispositivo y verificaciones descritos en [EXP-004](TS-PROFESSIONAL-EXPORT-004.md). No se redistribuye FFmpeg; sus licencias GPL y patentes H.264 siguen pendientes de resoluci?n para distribuci?n comercial. No se repiti? la campa?a 4K.

El Owner aprueba visualmente la correcci?n crom?tica. En operaciones nuevas el margen por defecto es 0 y el relleno bajo tinta est? activado; los valores expl?citos e hist?ricos mantienen su contrato. La reconstrucci?n es aproximada: una revisi?n independiente reprodujo la sustituci?n de una sombra leg?tima adyacente a tinta por considerarla antialias. Al reanalizar color simplificado de un proyecto con ?color encima de trazos? y relleno activado, el color puede tapar los trazos. Abrir la capa ya guardada no implica esa regeneraci?n. Quedan pendientes estas reservas t?cnicas; la aprobaci?n visual no acredita preservaci?n universal.

Los candidatos y paquetes hist?ricos permanecen inmutables y sin promoci?n. La comprobaci?n del candidato rc.2 contra el runtime actual detecta divergencia en cinco fuentes; el preflight del dibujante detecta 24 diferencias de bytes CRLF/LF frente al snapshot, aunque los 26 archivos comparados coinciden tras normalizaci?n. Ninguna de estas comprobaciones acredita compatibilidad del paquete con este runtime. Ver [cierre de consolidaci?n](closures/TS-CONSOLIDATION-PROFESSIONAL-EXPORT-001/RESULTS.md).

La revisi?n independiente identific? que el par?metro program?tico `rate` de MP4 queda anulado para una duraci?n total fija: no se acredita que reproduzca la velocidad configurada. El preflight de organizador 1.2.0-rc.3 falla contra el runtime actual en `animation-preview.js`, aunque el pin de EditorDocument coincide.
