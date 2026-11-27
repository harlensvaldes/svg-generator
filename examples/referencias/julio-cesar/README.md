# Prueba de Julio César

Ilustración cartoon generada con la herramienta integrada de generación de imágenes:
Julio César de cuerpo entero, con corona de laurel, toga blanca y capa roja,
contornos negros, colores planos y fondo blanco, sin texto ni elementos de fondo.
La imagen original es `julio-cesar.png` (1024 × 1536 px).

Desde la raíz del proyecto, las capas se reproducen con:

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/julio-cesar/julio-cesar.png -o examples/referencias/julio-cesar/julio-cesar-trazos.svg --layer strokes --threshold 55 --stroke-color '#000000' --report examples/referencias/julio-cesar/julio-cesar-trazos.json
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/julio-cesar/julio-cesar.png -o examples/referencias/julio-cesar/julio-cesar-colores.png --layer colors --report examples/referencias/julio-cesar/julio-cesar-colores.json
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/julio-cesar/julio-cesar.png -o examples/referencias/julio-cesar/julio-cesar-sombras.svg --shadows-only --threshold 55 --report examples/referencias/julio-cesar/julio-cesar-sombras.json
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/julio-cesar/julio-cesar.png -o examples/referencias/julio-cesar/julio-cesar-sombras.png --shadows-only --threshold 55 --report examples/referencias/julio-cesar/julio-cesar-sombras-png.json
```

- `julio-cesar-trazos.svg`: 349 caminos negros, con `fill="none"`.
- `julio-cesar-colores.png`: color con fondo y contornos oscuros transparentes.
- `julio-cesar-sombras.svg`: 2689 caminos de rayado, sin contornos del dibujo ni relleno.
- `julio-cesar-sombras.png`: los mismos recorridos rasterizados sobre fondo transparente.
- `julio-cesar-sombras-vista.png`: vista aproximada del rayado; no simula la mano.
- `julio-cesar-trazos-vista.png`: vista aproximada de los recorridos generada
  a partir de las líneas y curvas del SVG para inspección visual; no simula la mano.
- Los informes JSON registran opciones, dimensiones, hashes y advertencias.

Se ha comprobado el XML, la coincidencia de dimensiones y los atributos de los
349 caminos; la vista aproximada muestra la figura completa. La pupila derecha
queda poco definida; la opción `--pupils circles` no detectó pupilas en esta imagen.
El salto máximo entre recorridos indicado en el informe es de aproximadamente
672 px. La selección de color es geométrica y omite también rellenos negros.
El sombreado es una aproximación geométrica experimental: no deduce profundidad
real ni sombras proyectadas. Los 2689 caminos y los saltos entre ellos pueden
alargar la animación; el salto máximo de esta capa es de aproximadamente 1376 px.
Versión de VideoScribe no indicada; importación y animación pendientes de prueba.
