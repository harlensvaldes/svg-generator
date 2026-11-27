# Prueba de sombreado opcional

Entrada: `examples/referencias/designer/Designer.png`, 1024 x 1536, SHA-256
`2ed3a957db78fdb3b2f66d40940ea93f41dccef55cb54f59c2bf59138c7a021a`.
Estilo: rayado fino oscuro de `examples/referencias/sombreado/sombreado.png`; se usa como referencia visual,
no como entrada para añadir mas sombras al dinosaurio ya sombreado.

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/designer/Designer.png -o examples/shadows/designer-drawing.svg --report examples/shadows/designer-drawing.json
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/designer/Designer.png -o examples/shadows/designer-shadows.svg --report examples/shadows/designer-shadows.json --shadows
```

- `designer-drawing.svg`: 1016 trazos del motor sin sombras.
- `designer-shadows.svg`: mismos 1016 trazos, seguidos de 1719 trazos de sombra.
- `designer-shadows-only.svg`: extraccion de esos 1719 caminos para inspeccion.
- `comparison.png`: original, dibujo y dibujo con sombras, renderizado en Chromium.
- `engine-validation.json`: igualdad exacta de los trazos y repeticion determinista.
- `browser-validation.json`: mediciones del SVG real y hashes de los archivos.

El SVG con sombras se genero en aproximadamente 1.9 s en este equipo. No contiene
rellenos, imagenes incrustadas, mascaras ni filtros. El render no presento caminos
nulos o recortados, ni pixeles de sombra sobre tinta oscura del original.

`render_review.py` reproduce las vistas y observaciones. Es una herramienta de
revision que requiere Pillow y Playwright con Chromium, fuera de las dependencias
del motor. Ejecutar desde la raiz con un interprete que tenga esas herramientas.

La estimacion es geometrica y convexa; las sombras de contacto y al suelo de la
referencia no forman parte de esta primera version. La importacion y animacion
de estos archivos exactos en VideoScribe siguen pendientes.
