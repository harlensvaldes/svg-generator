# Evidencias del editor y de la organización de trazos

Esta colección conserva el trabajo de diagnóstico y verificación de la sesión. Incluye resultados finales, pruebas negativas y capturas anteriores a las correcciones; los archivos históricos no se reinterpretan como fallos del estado actual.

- `prior-editor/`: evidencias de la edición de máscara, reconstrucción de color, secuencia e interfaz anteriores a las zonas deterministas. Incluye pruebas RED y errores de validación esperados.
- `references/` y `reference-audit-input/`: referencias y conversiones originales utilizadas para el estudio de agrupación.
- `grouping-check/`: análisis repetidos de las 15 referencias, mapas de zonas y verificación de exportación. `results.json` contiene los resultados del estudio; los archivos `contact-final.png` y `studio-car.png` corresponden a la calibración final.
- `tutorial/`: comprobaciones del recorrido con el maniquí magenta, arrastre de zonas, retorno automático y exportación. Las capturas destinadas al usuario están en `docs/assets/tutorial-trazos/`.
- `order-notice/`: comprobaciones del aviso de orden pendiente, la acción de actualización y el nombre del archivo de proyecto.
- `publication/`: pruebas completas repetidas antes de publicar y manifiesto SHA-256 de los recursos de esta entrega.

Los proyectos descargados varias veces se conservan como evidencia en sus carpetas `browser-downloads`. Los `.trazo` guardan sus imágenes incrustadas; no son cachés del navegador. Las medidas y las verificaciones de Chromium no equivalen a una prueba de importación en VideoScribe.

La documentación de uso está en [el tutorial](../../docs/tutorial-trazos.md) y [la guía de Studio](../../docs/guia-studio.md). La reproducción del corpus usa `experiments/grouping-reference-check.py`; requiere las referencias y entradas preservadas en esta colección.
