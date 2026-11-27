# Prueba de color y trazos: Fidel Castro

La conversión usa `fidel.png` para producir un SVG de trazos y un PNG de color
con idénticas dimensiones:

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/fidel/fidel.png -o examples/referencias/fidel/fidel-trazos.svg --layer strokes --threshold 55 --stroke-color '#000000'
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/fidel/fidel.png -o examples/referencias/fidel/fidel-colores-personaje.png --layer colors --report examples/referencias/fidel/fidel-colores-personaje-png.json
```

El modo `colors` identifica el fondo azul y selecciona la figura principal por
tamaño y conectividad. `fidel-seleccion.png` permite inspeccionar esa selección;
el PNG de color omite además los píxeles oscuros que interpreta como contornos,
que quedan transparentes.
Los detalles oscuros rellenos también pueden desaparecer. Usa
`--color-background keep` para conservar el fondo y los objetos de la escena.
La selección geométrica puede fallar con fondos complejos o figuras separadas.
La importación, alineación y transición en VideoScribe siguen pendientes de comprobación.
