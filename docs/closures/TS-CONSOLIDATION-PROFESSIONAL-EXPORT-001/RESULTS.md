# TS-CONSOLIDATION-PROFESSIONAL-EXPORT-001

## Alcance e hitos

El Owner autoriz? la consolidaci?n y el push ordinario y comunic? aprobaci?n visual de las exportaciones Full HD/4K y de la correcci?n crom?tica. Esa aprobaci?n no reemplaza las reservas t?cnicas de este informe. Las capacidades de diagn?stico y edici?n geom?trica, persistencia, microtrazos, organizaci?n, candidatos y producci?n de cinco oficios ya estaban registradas en commits anteriores, especialmente `a52d3c2`, `1dd7559`, `ab4f5a7`, `1c1ff7d` y `59709dc`; no se duplicaron paquetes. Los cambios nuevos comprenden PNG profesional, evaluador temporal, MP4 local, opciones de Color y limpieza localizada.

La salida 1080p/30 consta de 600 fotogramas y la 4K/60 de 1200, ambas de 20 s; los JSON de comprobaci?n seleccionados acompa?an esta revisi?n. Las muestras fueron verificadas mediante ffprobe y decodificaci?n en la campa?a previa, sin repetir las exportaciones. FFmpeg local no se distribuye; su licencia y las patentes para distribuci?n comercial siguen pendientes.

## Pruebas y revisi?n

- Regresi?n Node/toolkit: 491 pruebas, 490 aprobadas, 1 omitida, 0 fallos.
- Regresi?n Python completa: 362 pruebas, **11 fallos y 4 errores**. Cinco fallos corresponden a comprobaciones de identidad/instalaci?n de candidatos con snapshots distintos. Seis son de `test_color_layers`: cuatro expectativas de alfa difieren al usar el nuevo valor predeterminado; otra supera el umbral de p?xeles oscuros y otra obtiene color de piel en vez de un detalle oscuro esperado. Las 20 pruebas de ese m?dulo pasan al fijar expl?citamente `color_fill_under_ink=False`; con el valor nuevo, la sustituci?n del detalle oscuro es un cambio crom?tico reproducible que requiere evaluaci?n. Los cuatro errores incluyen `jsonschema` ausente, dos pruebas que requieren `baseline.json` local ausente y una prueba live de v?deo ejecutada al importar sin el servicio preparado. El registro completo permanece local en `%TEMP%/trazo-consolidation-python.log`. La regresi?n completa no se declara aprobada.
- Una prueba real de navegador con copias temporales guard? y reabri? dos proyectos dos veces; verific? estado crom?tico, documentos, undo/redo e hist?ricos sin editor y con versi?n crom?tica anterior. Evidencia local `%TEMP%/trazo-consolidation-persistence/flatcolor-browser-results.json`. Su alcance no acredita todas las combinaciones del nuevo control de relleno.
- Revisi?n independiente con acceso efectivo: se reprodujo la sustituci?n de una sombra sint?tica leg?tima cercana a tinta por color vecino. Al reanalizar color simplificado de un proyecto con color encima y relleno bajo tinta, el color puede tapar los trazos. Tambi?n se comprob? que `rate` se anula en la preparaci?n MP4 con duraci?n total fija; tasas 1 y 2 producen el mismo progreso. Son observaciones pendientes, no una revisi?n libre de hallazgos. No se cambiaron los algoritmos durante la consolidaci?n.

## Paquetes y dependencias

El preflight de organizador 1.2.0-rc.3 falla contra el runtime actual en `animation-preview.js`; el pin de EditorDocument coincide. El verificador rc.2 encuentra cinco fuentes divergentes; inspeccion? inicialmente seis ZIP, pero no complet? la verificaci?n posterior. El preflight del dibujante detecta 24 diferencias de bytes CRLF/LF frente al compositor archivado: los 26 archivos comparados coinciden tras normalizaci?n, pero el contrato exige bytes exactos. Ning?n fallo acredita compatibilidad del candidato con el runtime actual. Locks, paquetes e identidades no se modificaron ni se promovieron.

## Artefactos

Se seleccionaron los dos paneles comparativos crom?ticos y los tres JSON de verificaci?n audiovisual. No se incluyen los MP4, binarios FFmpeg ni carpetas completas de trabajo. Se conservan en su ruta 165 archivos no versionados, de 109.105.547 bytes en conjunto, con ruta, tama?o y SHA-256 en `artifacts/evidence/TS-CONSOLIDATION-PROFESSIONAL-EXPORT-001/inventario-local.json` (SHA-256 `06cefd6ac58b08f2fcc5f294d3b937d2793c603aa69ee570f3e7234f5c081494`). Incluyen originales, experimentos, im?genes, v?deos y el inventario hist?rico anterior; no se movieron ni eliminaron. Las exclusiones son individuales en `.git/info/exclude`, no se propagan a otros clones y no constituyen una copia de seguridad. Las carpetas ignoradas `.venv`, `.work`, `.worktrees` y `artifacts` permanecen locales. La sensibilidad de los expedientes no seleccionados queda pendiente de revisi?n antes de cualquier publicaci?n adicional.

Investigaciones geom?tricas y crom?ticas congeladas; no se reabrieron para esta consolidaci?n. No se introdujo multiescena ni se promovieron candidatos.
