# Prueba de importación en VideoScribe

Prueba manual del 29 de noviembre de 2026 en VideoScribe para Windows; versión
exacta no indicada. Los archivos son sintéticos y se importaron sobre un lienzo
vacío, sin redimensionarlos manualmente:

- `cuadrado-trazos.svg`: contorno negro, `viewBox="100 50 300 300"`, de
  aproximadamente 300 × 300 unidades incluyendo el grosor.
- `cuadrado-color.png`: imagen RGBA de 300 × 300 px, con un margen transparente
  de 2 px por lado y relleno naranja.
- `cuadrado-opaco.png`: imagen RGB azul de 300 × 300 px, sin transparencia.
- `cuadrado-color.svg`: relleno naranja con el mismo `viewBox` que el contorno;
  el relleno ocupa 296 × 296 unidades.
- `cuadrado-trazos-margen.svg`: contorno de 300 × 300 unidades dentro de un
  `viewBox` de 340 × 340, con un margen de 20 unidades por lado.

En el visor, el SVG de trazos ocupó aproximadamente 400 × 400 px. El contenido
del PNG opaco ocupó aproximadamente 355 × 355 px dentro de una caja de
selección de unos 400 × 400 px. El margen era visible tanto con **Draw / Reveal**
como con **Fade In**; también aparecía en el PNG transparente. El relleno SVG
se mostró aproximadamente del tamaño de su selección. El SVG de trazos con
margen también se mostró aproximadamente del tamaño de su selección: ampliar
solo su `viewBox` no redujo el contorno en esta prueba. Las cifras proceden de
una inspección visual de la interfaz, no de medidas internas de la aplicación.

La prueba descarta que el margen observado se explique únicamente por la
transparencia de los archivos de entrada y demuestra que dimensiones y caja
compartidas no bastan en este caso. No demuestra que el SVG de color funcione
para todas las ilustraciones, ni cómo lo animará VideoScribe. No se ha
determinado una corrección universal ni se ha cambiado la exportación del motor.
