# Evidencia de identidad visual

- `browser-report.json`: 34 comprobaciones reales en Chromium, reproducibles con `experiments/visual-identity-browser-check.js` y Studio en `127.0.0.1:8768`. Incluyen cambios reales de la preferencia del sistema y nombres largos en las transiciones de anchura 601/801/810 px.
- `studio-light.png`, `studio-dark.png`, `mobile-light.png`, `mobile-dark.png`, `mobile-320.png`, `versions-dark.png`, `file-menu-dark.png`, `mask-light.png`: interfaz final, con proyecto real, selector, zonas, secuencia y diálogos. Las capturas de Studio se repitieron esperando a que desapareciera el aviso temporal de apertura.
- `node-tests.txt` y `python-tests.txt`: suites de la implementación.
- Los archivos `*-initial.png`, `first-ui.png`, `logo-original.png` y `zones-halo-before.png` conservan estados intermedios de la revisión. No representan el resultado final. El halo oscuro se debía a que la ayuda de zonas heredaba el borde global de los iconos SVG; la corrección se comprobó primero fallando y después pasando en ambos temas.

Las capturas son nativas, sin editar. El logo original y todos los paths y colores de su presentación como símbolo se verificaron por bytes y XML. El cambio de tema conserva la serialización del editor, selección, zoom, estado de cambios y SVG exportado.
