# Pupila pequena: causa y reconstruccion circular

Entrada del usuario: `examples/referencias/indiana/indiana.jpg`, 1376 x 768, SHA-256
`77bf3e5d29c20f53cad9351b8487aeec2cf50e3ffb6bc91c75120cf1126de28e`.

La conversion predeterminada reproduce exactamente `indiana-default.svg` en esta carpeta. El ojo pequeno
contiene una pupila de 11 x 13 pixeles. El limite escalar para proteger blancos
reduce dos recorridos a unos 2 px y los deja como aro.

`cause-comparison.png` documenta la investigacion: quitar la simplificacion no
soluciona el fallo; omitir aisladamente el limite de grosor recupera la masa negra
pero no su forma circular ni su brillo. Los archivos `diagnostic-*` son pruebas
de causa, no una configuracion de produccion ni una correccion global.

La opcion nueva se reproduce con:

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/indiana/indiana.jpg -o examples/diagnostics/indiana-eye/indiana-circular-pupils.svg --pupils circles --report examples/diagnostics/indiana-eye/circular-pupils.json
```

- `indiana-circular-pupils.svg`: dibujo completo, dos pupilas circulares y dos brillos.
- `indiana-circular-pupils.png`: render del archivo completo.
- `circular-pupils-comparison.png`: original, conversion anterior y nueva, a 8x.
- `circular-pupils-validation.json`: observaciones del SVG real en Chromium.
- `pupil-chains.json`: grosores del recorrido responsable del fallo anterior.

`render_pupils_review.py` reproduce las vistas finales con Pillow y Playwright
con Chromium disponibles en el interprete utilizado. Es una herramienta de revision,
fuera de las dependencias de ejecucion del motor. Importacion y animacion en
VideoScribe pendientes para este SVG exacto.
