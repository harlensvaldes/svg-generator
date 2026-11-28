# Prueba: robot explorador

Referencia generada con la herramienta de imágenes integrada siguiendo
[`prompt-master.md`](../../prompt-master.md). Esta iteración combina superficies
claras, una pantalla gris oscura texturizada y bordes de distintos grosores.

- `robot-original.png`: referencia original, 1199 × 1312 píxeles.
- `robot-color.png` y `robot-color.svg`: capas de color e informes JSON.
  `robot-color-vista.jpg` muestra el PNG sobre blanco.
- `robot-color-v2.png` y `robot-color-v2.svg`: comparación posterior con la
  reconstrucción restringida junto a la silueta; incluye informes y vista PNG.
- `robot-trazos-base.svg`: umbral 55, tinta neutra y simplificación de 3 px.
- `robot-trazos-limpios.svg`: mismos ajustes, con reducción experimental de
  textura oscura. Cada SVG tiene su informe JSON.
- `robot-bordes.svg`: trazos con reducción de textura y grosor exterior de 8 px.
- `robot-base-vista.png`, `robot-limpios-vista.png` y `robot-bordes-vista.png`:
  vistas geométricas de los recorridos, respectivamente. Son representaciones
  de los puntos de trazo, no renderizados independientes de los SVG. En la
  vista de bordes, el rosa identifica tramos clasificados como exteriores.

## Resultados y límites

En una ejecución de CLI, la variante base generó 3780 caminos en 8,7 s. Con
`--suppress-dark-texture` se generaron 1689 en 6,0 s y se retiraron 18 419
píxeles de tinta de interiores oscuros. La duración depende del equipo y de la
imagen. La reducción elimina gran parte de la textura de la pantalla, pero
todavía quedan marcas alrededor de los detalles claros y puede suprimir líneas
intencionadas dentro de superficies oscuras. Se recomienda comparar las versiones.

La vista de bordes identifica gran parte de la silueta exterior, con algunos
tramos sin clasificar y transiciones gruesas. La capa de color conserva los tonos,
pero muestra huecos y fragmentos oscuros alrededor de contornos y accesorios;
la versión v2 reduce parte de las manchas exteriores dejando transparencia en
esa franja. La corrección experimental de textura no modifica la capa de color. El renderizado SVG
independiente y la importación y reproducción en VideoScribe siguen pendientes.

En una comparación posterior de exportación de `robot-color-v2.svg` en el mismo
proceso, descartar antes los contornos de un píxel redujo el tiempo de 33,7 a
25,8 segundos. Las salidas fueron idénticas byte por byte; el resultado temporal
es una muestra, no una garantía para otras ejecuciones o imágenes.

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/robot-explorador/robot-original.png -o examples/referencias/robot-explorador/robot-trazos-limpios.svg --threshold 55 --ink-mode neutral --simplify-tolerance 3 --suppress-dark-texture --report examples/referencias/robot-explorador/robot-trazos-limpios.json
```

Prompt utilizado:

> A professional whiteboard animation style character, full-body small robot explorer with a rounded light-gray body, a dark charcoal backpack, a warm yellow scarf and simple teal details, clean vector-like black marker outline strokes, minimal shading with flat pastel tones and marker texture, clean lines, professional educational illustration style, isolated on a clean solid white background, high quality, vector feel. Clear silhouette with distinct interior details and a range of thick outer lines and fine inner lines, limited texture, suitable for evaluating the extraction and ordering of drawing strokes and color areas. Centered, full figure visible, no text, no logo.
