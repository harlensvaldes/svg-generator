# organizador-estudio · 1.0.0-rc.1

Release candidate instalada documentalmente; conserva su condición candidata hasta superar pruebas integradas y recibir la decisión del Owner. Versión definitiva propuesta: **1.0.0**, únicamente tras evaluación y decisión del Owner.

## Procedencia

Destilado de dos sesiones reales y verificadas del Studio (2026-12-01): un pulpo y una jirafa estilo Disney generados con `trazostudio-magenta` (variante avanzada), organizados con zonas, política *Por objeto* y pasadas, verificados con el control *Avance* y exportados a GIF, MP4 y `.trazo`. Las heurísticas de orden, las lecciones sobre paths que cruzan zonas y los identificadores de automatización provienen de esa evidencia; no son garantías del motor.

## Alcance y reservas

- Cubre la fase posterior a la generación: organización de trazos, análisis básico de color con margen y exportación. No genera bocetos (`trazostudio-magenta`), no valida originales (`validacion-boceto`) y no certifica VideoScribe (`videoscribe-svg` describe el contrato del SVG).
- La edición de paleta y regiones individuales de color queda fuera del alcance de esta versión: ese hito del producto está en desarrollo. Si un mandato la exige, debe declararse experimental y no certificada.
- Las zonas del Studio son geométricas y varían por imagen; este skill prescribe criterios y obligaciones de verificación, no números universales.
- Los identificadores de interfaz documentados (`#editor-seek`, `#editor-group-name`, `#project-name`) corresponden a `studio/static/studio-editor.js` en la fecha de instalación; una refactorización de la interfaz exige revisarlos.

Se distribuye en carpeta hermana de `trazostudio-magenta` y `validacion-boceto`; los enlaces relativos permiten su uso conjunto cuando están disponibles.
