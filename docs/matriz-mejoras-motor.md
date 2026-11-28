# Matriz de pruebas y soluciones del motor

Registro de casos reales y pruebas de regresión. Cada mejora debe indicar su
referencia, parámetros, evidencia, riesgos y estado. Una prueba local no equivale
a una importación o animación verificada en VideoScribe.

| Caso | Problema observado | Solución y evidencia | Estado y límites |
| --- | --- | --- | --- |
| [Martí](../examples/referencias/Marti/Marti.jpg) | Cabello y bigote oscuros desaparecían de la capa de color. | Se aproximan zonas de tinta densa usando tonos oscuros próximos. `tests/test_color_layers.py` comprueba cobertura de cabello y bigote, piel y fondo. | Implementado; la aproximación aún puede conservar trazos o crear manchas. |
| [Filósofo gris](../examples/referencias/pruebas-grises/README.md) | El rayado negro de cabello gris se reconstruía demasiado oscuro. | Se usa gris cercano cuando hay una trama repetida y suficientes muestras grises. Prueba sintética de grises en `tests/test_color_layers.py` y comparación visual en la referencia. | Implementado; quedan huecos y fragmentos. |
| [Ratón filósofo](../examples/referencias/raton-filosofo/README.md) | Contornos negros gruesos se confundían con rellenos oscuros y reaparecían en la capa de color. | Se exige evidencia local de gris oscuro o casi negro antes de reconstruir tinta densa. En esta imagen los píxeles visibles de luminancia menor que 50 pasaron de 167 346 a 13 863. Hay pruebas con esta referencia y con un relleno casi negro rayado. | Implementado; siguen manchas, huecos y regiones ambiguas. La cifra incluye cualquier color legítimo oscuro: no es una medida completa de calidad. |
| [Perro steampunk](../examples/referencias/steampunk-dog/README.md) y [robot](../examples/referencias/robot-explorador/README.md) | Aparecían manchas oscuras reconstruidas en el exterior de la figura. | En modo de fondo automático se evita reconstruir tinta en una franja próxima a la silueta. PNG y SVG comparten selección; prueba sintética de borde en `tests/test_color_layers.py`. Comparación medida abajo. | Implementado; parte de esa franja pasa a transparencia y otros fragmentos oscuros permanecen. Revisar visualmente. |
| [Robot](../examples/referencias/robot-explorador/README.md) | La textura de la pantalla oscura produjo 3780 recorridos. | La opción experimental `--suppress-dark-texture` produjo 1689 en la misma referencia y condiciones; también está en Studio. | Optativa y desactivada por defecto: puede eliminar detalles y aún deja ruido. Tiempos de una ejecución: 8,7 s y 6,0 s. |
| [Perro steampunk](../examples/referencias/steampunk-dog/README.md) | Algunas rutas se repetían tras simplificar y ordenar. | Se eliminan rutas abiertas con geometría SVG y estilo idénticos, también en sentido inverso; 5961 → 5925 en la variante automática. `tests/test_engine.py` comprueba que no se eliminen grosores, formas o roles distintos. | Implementado para duplicados exactos; no elimina caminos parecidos ni todos los microtrazos. |
| [Robot](../examples/referencias/robot-explorador/README.md) | La capa de color SVG demoraba decenas de segundos con textura. | Los contornos de un píxel que serían descartados por la simplificación se omiten antes. En una medición comparativa: 33,7 → 25,8 s; SVG idéntico byte por byte. `tests/test_color_layers.py` verifica las configuraciones locales de 3 × 3 píxeles. | Implementado; una sola medición en el mismo proceso, no una garantía de velocidad. Las imágenes muy texturizadas siguen siendo costosas. |
| [Águila](../examples/referencias/aguila/README.md) y [robot](../examples/referencias/robot-explorador/robot-bordes-vista.png) | El grosor exterior puede seleccionar interiores o dejar cortes en transiciones. | Se clasifican segmentos de trazos existentes mediante una silueta estimada; `tests/test_outer_strokes.py` comprueba casos geométricos. | Experimental: la vista del robot conserva transiciones imperfectas; no se ha validado en VideoScribe. |
| [Tamaños de César](../examples/referencias/cesar-tamanos/) | El PNG y el SVG pueden mostrarse a distinta escala en VideoScribe pese a compartir lienzo. | PNG y SVG se generan con dimensiones y `viewBox` alineados. | La caja de selección/importación depende del programa; no se garantiza el encaje automático en VideoScribe. |
| [Preparación de trazos](../examples/referencias/preprocesamiento/README.md) | Texturas, rellenos y partículas se convierten en tinta y generan recorridos adicionales. | Se implementan seis métodos independientes y optativos; comparación de máscaras y recuentos en cuatro referencias reducidas a 512 px. | Experimental y desactivado: puede borrar detalles, unir trazos o duplicar contornos. No hay máscara manual ni prueba en VideoScribe. |
| Umbral automático: [perro](../examples/referencias/steampunk-dog/README.md), [César](../examples/referencias/julio-cesar/) y [águila](../examples/referencias/aguila/README.md) | Otsu global incluye áreas de ropa o pelo como si fueran trazos. | Refinamiento condicionado por tinta oscura y una región intermedia extensa. Reducidos a 512 px: perro 168 → 85 (88.034 → 38.825 píxeles de tinta); César 149 → 55 (46.439 → 19.506); águila 170 → 170. Pruebas sintéticas para relleno y líneas grises. | Heurística sin referencia segmentada: reducir tinta no demuestra fidelidad. Puede perder detalles grises o coloreados; revisar los trazos y ajustar manualmente. Sin prueba en VideoScribe. |
| [Estudio nuevo](../examples/referencias/estudio-nuevo/README.md) | Necesidad de comparar secuencias y máscaras con referencias no usadas anteriormente. | Exploradora, búho y bicicleta generados para esta prueba; franjas opcionales, máscara de diagnóstico y tiempos por etapa. | En el búho el salto máximo pasa de 135 a 308 px; el chaleco sigue produciendo tinta. Las franjas son experimentales y no reconocen anatomía. |
| [Detalles finos y color](../examples/referencias/estudio-nuevo/README.md#resolución-y-retoques-de-color) | Huecos bajo contornos, textura y pérdida de radios a baja resolución. | Relleno interior y mediana opcionales; unión de extremos alineados; comparación de bicicleta a 512 y 1024 px. | Las opciones son experimentales; pueden unir detalles o reconstruir colores incorrectos. La vista a 1024 conserva visualmente más radios, sin verdad de referencia anotada. |
| [Parámetros del prompt maestro](../examples/referencias/estudio-parametros-mapache/README.md) | Elegir ajustes iniciales y detectar errores en dibujos sencillos. | Mapache generado, variantes de umbral, simplificación, preprocesado, color, sombras y orden; revisión en Chromium. El relleno usa muestras interiores para reducir halos oscuros. | Una muestra: pueden persistir bordes, pupilas solo detecta un ojo, borde fijo añade fragmentos, SVG de color presenta granulado; VideoScribe pendiente. |

Studio permite exportar el PNG de color recortado o con lienzo completo;
conserva la vista previa de lienzo completo. Las pruebas de Studio comprueban
los límites, píxeles y contenido del ZIP en ambos modos. La CLI y el SVG de color
mantienen el lienzo original. **Pendiente:** comprobar ambos modos en VideoScribe;
los límites visibles del color pueden diferir de los trazos y requerir ajustes.
La respuesta de Studio conserva el PNG completo en `files` para vistas previas
antiguas y entrega por separado el PNG recortado de exportación. Una prueba con
contenido descentrado verifica que la vista mantenga su posición original.

## Comparación de la franja exterior de color

En los PNG de referencia, se contó el número de píxeles visibles con luminancia
inferior a 50 dentro de los primeros 6 píxeles de la silueta estimada. Es un
indicador de tinta oscura residual, **no una máscara de verdad ni una medida de
calidad completa**: algunos píxeles oscuros podrían ser color legítimo.

| Referencia | Antes | Después | Transparencia añadida en esa franja |
| --- | ---: | ---: | ---: |
| Robot | 14 500 | 11 289 | 3412 píxeles |
| Perro | 7657 | 934 | 7156 píxeles |

Los resultados anteriores están en `*-color.png`; los posteriores, en
`*-color-v2.png`, con vistas sobre blanco e informes JSON en cada carpeta. La
mejora evita parte de las manchas, pero no recupera el color bajo esos contornos.

## Cómo continuar

1. Conservar el original y las salidas anteriores; registrar parámetros, formato,
   versión o commit, dimensiones y tiempos de forma reproducible.
2. Medir un problema concreto y añadir una prueba que también proteja un caso
   donde la corrección no debe aplicarse. Revisar PNG y SVG cuando compartan lógica.
3. Registrar resultados y compensaciones en esta matriz; enlazar los archivos
   concretos. Marcar pendiente cualquier renderizado, animación o prueba externa
   que no se haya ejecutado.
4. Si se prueba en VideoScribe, anotar versión, opciones, archivo exacto y
   resultado observado antes de declarar la compatibilidad.
