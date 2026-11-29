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
