# Prueba de pintado por capas

El 29 de noviembre de 2026 se probó en VideoScribe para Windows una figura
sintética y la ilustración de soldados con tinta magenta facilitada por el
usuario. La versión exacta de VideoScribe no se anotó.

Se importó la primera capa, se duplicó y se sustituyó la imagen del duplicado
por la segunda. En ambas pruebas se observó el dibujo progresivo de la tinta
seguido del revelado por pasadas de la imagen completa. En el caso de los
soldados, las capas se vieron alineadas sin un ajuste manual apreciable. La
observación es visual: no establece compatibilidad universal ni mide errores en
píxeles, cobertura de todos los trazos o calidad del recorrido de la mano.

Durante el experimento, limitarse a conservar un `viewBox` común no bastó para
alinear las capas. La versión probada usa imágenes incrustadas con idéntica
caja y dos guías invisibles en las esquinas. Estas guías pueden provocar saltos
adicionales de la mano; se debe comprobar el resultado en cada ilustración.

Posteriormente se cambió el recorrido: el pintado se divide en zonas próximas y
alterna pasadas horizontales y verticales, con cambios de sentido. En la imagen
de soldados se contaron 593 guías con pincel de 24 px, 193 con 48 px y 121 con
64 px. Esos recuentos describen el SVG generado, no la duración de reproducción.
La nueva secuencia de 48 px se importó y reprodujo en VideoScribe para Windows:
la imagen se reveló por zonas y el resultado final se vio alineado con la capa
de líneas. Es una comprobación visual con esta imagen, no una medición de la
cobertura de todos los fotogramas; la variante de 64 px no se probó allí.

Después de esa reproducción se separó la tinta de la segunda capa. En los SVG
regenerados de los soldados, los PNG incrustados tienen la misma caja y sus
píxeles visibles de tinta y color no se solapan; se conservaron 7708 píxeles de
color oscuro (RGB inferior a 80). Es una comprobación de los archivos, no una
nueva reproducción de la variante sin tinta en VideoScribe.

La muestra de Julio César mostró un halo gris junto a los trazos. Se añadió
una protección de dos píxeles alrededor de la máscara al crear la capa de color.
Al aplicar la corrección a las imágenes incrustadas en los SVG de esa muestra,
el recuento de píxeles grises definidos como casi neutros, luminosidad inferior
a 235 y distancia euclídea hasta 2,83 px de la tinta pasó de 10 400 a cero.
El resultado mantiene la caja y el lienzo. Este recuento no garantiza ausencia
de halos en otras imágenes; el margen puede eliminar detalles finos de color.

El 29 de noviembre de 2026 se volvió a probar en VideoScribe para Windows,
con la versión sin anotar, el ZIP generado desde Studio para la muestra de
Julio César. Se editó un grupo de color a `#13aaf5`, se seleccionó un margen
de 3 px y se utilizó un pincel de 48 px. Se importó el SVG de líneas, se duplicó
y se sustituyó el duplicado por el SVG de color guiado. Durante la reproducción
se observó primero el trazado y después el revelado del color azul elegido; las
capas se vieron alineadas en esa muestra. Es una comprobación visual, no una
medición de precisión ni una garantía para otras imágenes o versiones.
