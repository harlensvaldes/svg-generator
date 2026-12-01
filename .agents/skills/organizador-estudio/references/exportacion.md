# Exportación y comprobación de entregables

Matriz de exportaciones del Studio y comprobaciones mínimas antes de declarar un entregable producido. Ninguna exportación certifica el comportamiento en VideoScribe.

## Matriz

| Entregable | Ruta en la interfaz | Contenido | Notas |
|---|---|---|---|
| GIF | `Exportar → Vista previa · GIF / MP4` (formato GIF) | Trazos sobre blanco; termina en color editado si se analizaron grupos, si no en color original | 6/12/20 s · 320/480/640 px · mano opcional; generación local a 10 fps, puede tardar |
| MP4 | misma ruta (formato MP4) | **Solo trazos**, sin color ni sombras | Se graba en tiempo real: mantener la pestaña activa hasta «Grabando MP4: 100 %» |
| ZIP editado | `Exportar → Resultado editado · ZIP` | Trazos + color simplificado con paleta y margen actuales + sombras si existen | Requiere grupos analizados para incluir color editado |
| ZIP original | `Exportar capas originales` | Capas del motor sin ediciones | Siempre disponible tras generar |
| SVG Inkscape | `Exportar → SVG para Inkscape` | Geometría limpia con orden, dirección, grosor y lienzo actuales | No reimporta cambios |
| Proyecto | `Archivo → Guardar proyecto` | `.trazo` con imagen, ajustes, capas, zonas, pasadas, orden y versiones | Conservarlo siempre que el trabajo deba retomarse |

## Comprobaciones mínimas

1. El archivo existe en la carpeta de descargas del navegador y su tamaño es plausible (> 100 KB para animaciones de personajes; un archivo de pocos KB indica fallo).
2. Formato real: un MP4 comienza con la caja `ftyp` (bytes `66 74 79 70` en el offset 4); un GIF comienza con `GIF8`.
3. La exportación usó la secuencia verificada: no exportar con el aviso «Orden pendiente de actualizar» activo ni con cambios de máscara pendientes de generar.
4. Si el servidor fue actualizado y el GIF reporta backend desactualizado, guardar el proyecto y reiniciar el servidor antes de reintentar.
5. Declarar en la entrega qué incluye y qué no incluye cada archivo (p. ej. MP4 sin color; GIF sin sombras; ZIP original sin ediciones).
