# Prueba: perro steampunk

Referencia generada con la herramienta de imágenes integrada utilizando
[`prompt-master.md`](../../prompt-master.md). Se eligieron pelaje texturizado,
cuero oscuro y accesorios grises y dorados para evaluar la separación de tinta y
color. El original se conserva sin modificaciones.

## Archivos

- `steampunk-dog-original.png`: referencia, 1199 × 1312 píxeles.
- `steampunk-dog-color.png` y `steampunk-dog-color.svg`: capas de color, con
  informes `steampunk-dog-color.json` y `steampunk-dog-color-svg.json`.
- `steampunk-dog-color-v2.png`: comparación con la reconstrucción restringida
  junto a la silueta, con informe JSON y vista sobre blanco.
- `steampunk-dog-color-vista.jpg`: visualización del PNG sobre blanco; el PNG
  conserva transparencia.
- `steampunk-dog-trazos.svg`: SVG de trazos con umbral automático y tolerancia de 3 px.
- `steampunk-dog-trazos-limpios.svg`: variante con umbral 55, tinta neutra y
  tolerancia de 3 px. Ambos SVG tienen su informe JSON correspondiente.

## Observaciones

El PNG conserva el pelaje marrón, el cuero y las piezas metálicas. Sobre blanco
se aprecian huecos donde se eliminaron trazos, algunos fragmentos oscuros y
pequeñas irregularidades en los accesorios. La textura y los tonos oscuros aún
plantean dificultades para reconstruir una capa de color sin marcas ni huecos.

La variante automática contiene 5961 caminos y la de tinta neutra 3005; esta
última reduce la cantidad de recorridos, aunque debe revisarse visualmente para
comprobar qué detalles conserva. El análisis XML encontró cinco datos de camino
duplicados en la variante automática y ninguno en la neutra; no se ha determinado
si todos esos recorridos coincidentes tienen la misma apariencia. Ambas usan
trazos explícitos, `fill="none"`, una orden de inicio por camino y el mismo
`viewBox` que el PNG. El renderizado, la secuencia de animación y la importación
en VideoScribe están pendientes; versión de VideoScribe no indicada.

Una conversión posterior con el motor actualizado se guardó como
`steampunk-dog-trazos-optimizados.svg` y su JSON correspondiente. Reconoce trazos
idénticos también en sentido inverso y elimina 36 recorridos redundantes: 5925
frente a los 5961 de la versión automática original. Conserva los caminos con
grosor, color o clasificación exterior diferentes. La versión anterior permanece
para comparar; la reproducción de ambas en VideoScribe sigue pendiente.

En esta máquina, el PNG de color tardó aproximadamente 2,3 s y el SVG de color
42 s. El SVG de color ocupa 4,5 MB; la textura aumenta su complejidad.

## Reproducir

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/steampunk-dog/steampunk-dog-original.png -o examples/referencias/steampunk-dog/steampunk-dog-color.png --layer colors --report examples/referencias/steampunk-dog/steampunk-dog-color.json
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/steampunk-dog/steampunk-dog-original.png -o examples/referencias/steampunk-dog/steampunk-dog-color.svg --layer colors --color-count 32 --report examples/referencias/steampunk-dog/steampunk-dog-color-svg.json
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/steampunk-dog/steampunk-dog-original.png -o examples/referencias/steampunk-dog/steampunk-dog-trazos.svg --layer strokes --simplify-tolerance 3 --report examples/referencias/steampunk-dog/steampunk-dog-trazos.json
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/steampunk-dog/steampunk-dog-original.png -o examples/referencias/steampunk-dog/steampunk-dog-trazos-limpios.svg --layer strokes --threshold 55 --ink-mode neutral --simplify-tolerance 3 --report examples/referencias/steampunk-dog/steampunk-dog-trazos-limpios.json
```

Prompt utilizado:

> A professional whiteboard animation style character, full-body steampunk dog wearing aviator goggles, a leather vest and a few brass mechanical accessories, clean vector-like black marker outline strokes, minimal shading with flat pastel tones and marker texture, clean lines, professional educational illustration style, isolated on a clean solid white background, high quality, vector feel. Include brown fur, gray and brass metal, dark leather, and fine ink details to evaluate separation of outlines from color. One dog only, centered with all parts visible, no text, no logos.
