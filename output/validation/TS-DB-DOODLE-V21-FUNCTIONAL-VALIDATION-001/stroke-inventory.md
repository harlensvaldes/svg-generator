# Inventario semántico y redundancia de recorridos

Se revisaron los seis SVG intactos (937 paths), asociando los índices/IDs de `animation-analysis.json` con los bbox/semillas de `primitive-measurements.json`. Cada asociación se verificó contra el índice, identificador y atributo `d` del SVG real. La geometría procede de `kit.project.svgPaths` y `kit.geometry.describe`, sin recrear un parser de curvas. `stroke-inventory.js` reproduce el análisis y `stroke-inventory.json` contiene geometría completa, anchos, extremos, hashes y coberturas. No se modificaron originales, SVG, motor, secuencia ni logs de animación.

De las **16 marcas aisladas seleccionadas, 15 tienen un solo path**. La pupila izquierda de V21-05 tiene dos paths consecutivos. No hay `d` literalmente duplicados en los 937 paths. Esta última comprobación no excluye curvas equivalentes escritas de otra forma, invertidas o solapamientos parciales; no es una certificación universal de ausencia de redundancia.

## Marcas aisladas

Izquierda/derecha se refieren a la imagen. Longitudes y anchos en coordenadas del SVG, que corresponden a píxeles de los originales. Todos estos paths conservan `fill="none"`, tinta negra de salida del motor y extremos/uniones redondos. Son trazos anchos y cortos que producen marcas compactas; no hay una primitiva MARK diferenciada en su SVG.

| Caso | Marca | ID(s) | Longitud del centro (px) | Ancho (px) |
|---|---|---|---:|---:|
| 02 | Ojo puntual izquierdo | stroke-0041 | 1.423 | 26.927 |
| 02 | Ojo puntual derecho | stroke-0034 | 1.416 | 26.293 |
| 02 | Fosa izquierda | stroke-0086 | 1.000 | 23.290 |
| 02 | Fosa derecha | stroke-0085 | 0.050 | 22.409 |
| 04 | Ojo puntual izquierdo | stroke-0071 | 1.414 | 26.505 |
| 04 | Ojo puntual derecho | stroke-0072 | 1.000 | 22.951 |
| 04 | Fosa izquierda | stroke-0183 | 0.050 | 19.396 |
| 04 | Fosa derecha | stroke-0182 | 0.050 | 17.439 |
| 05 | Pupila izquierda | stroke-0061 / stroke-0062 | 6.328 / 8.597 | 13.910 / 2.037 |
| 05 | Pupila derecha | stroke-0094 | 1.415 | 20.753 |
| 05 | Fosa izquierda | stroke-0059 | 7.721 | 6.334 |
| 05 | Fosa derecha | stroke-0058 | 7.562 | 6.249 |
| 06 | Ojo puntual izquierdo | stroke-0059 | 0.050 | 36.202 |
| 06 | Ojo puntual derecho | stroke-0064 | 1.000 | 35.052 |
| 06 | Fosa izquierda | stroke-0073 | 4.473 | 27.844 |
| 06 | Fosa derecha | stroke-0072 | 0.050 | 30.305 |

Las longitudes 0.050 no son cero. El ancho puede ser cientos de veces mayor que la longitud del centro: una apariencia de punto en el render final no demuestra por sí sola tratamiento especial de punto durante reproducción. V21-03 no aporta una marca aislada a este conjunto de medición; sus 123 paths sí participaron en la comprobación de duplicados literales.

## V21-05: partición de la pupila izquierda

`stroke-0061` va de (567.400,249.525) a (565.409,243.909). `stroke-0062` comienza exactamente en (565.409,243.909) y termina en (563.500,237.500). Son consecutivos en el SVG (índices 60 y 61, base cero), con separación de extremos **0 px**, y el ancho cae de 13.910 a 2.037 px. Sus centros recorren segmentos diferentes: no se repite literalmente la curva ni se vuelve sobre el centro anterior. Hay partición conectada, no dos fragmentos espacialmente desconectados.

Sin embargo, la anchura del primer tramo cubre gran parte del segundo. Se renderizó cada constituyente por separado, únicamente en memoria y sin modificar fuentes, mediante PyMuPDF 1.26.6 a escala 4x, contando gris <128:

| Tramo | Área propia | Área no cubierta por el otro | Fracción única |
|---|---:|---:|---:|
| stroke-0061 | 237.125 px² | 218.625 px² | 92.20% |
| stroke-0062 | 19.750 px² | 1.250 px² | 6.33% |

La intersección es 18.500 px²: **93.67% de la tinta de 0062 ya está cubierta por 0061**. La segunda trayectoria es predominantemente redundante en cobertura y aporta un pequeño apéndice, no un segundo disco complementario. La comparación existente `V21-05/face-comparison-2x.png`, inspeccionada visualmente, muestra una pupila izquierda más estrecha/irregular en el SVG que en la máscara original. No atribuir toda esa pérdida al solapamiento: el ancho y la geometría del tramo principal también condicionan la forma reconstruida.

No se eliminó ni se propuso eliminar automáticamente el segundo tramo. La redundancia de cobertura no equivale a identidad geométrica ni autoriza cambiar secuencias durante esta evaluación.

## V21-01: pupilas en contacto con el contorno

Los bbox seleccionados abarcan componentes donde la pupila **ya toca el ojo en el raster**. Los 8 y 7 paths asociados son inventarios de esos componentes mixtos, no 8 y 7 fragmentos de una pupila aislada. La asignación semántica siguiente combina geometría y la comparación facial existente, con fronteras funcionales necesariamente aproximadas en el contacto.

| Componente | Contorno y otras ramas | Núcleo principal de pupila | Transiciones locales |
|---|---|---|---|
| Izquierdo, 8 paths | 0067,0068,0069,0070; 0074 rama superior/pestaña | 0072 (longitud 11.051, ancho 16.735) | 0071 y 0073 |
| Derecho, 7 paths | 0060,0061,0065; 0066 rama fina del contorno | 0063 (longitud 11.655, ancho 17.502) | 0062 y 0064 |

Los tramos locales alrededor del núcleo tienen continuidad exacta de extremos: izquierdo 0070→0071→0072→0073→inicio de 0067; derecho 0060→0061→0062→0063→0064→0065→inicio de 0060. Las ramas superiores y la rama fina no son nuevos núcleos pupilares.

La misma prueba de cobertura 4x encuentra solapamiento considerable de los tramos de transición con sus vecinos:

| Caso 01, tramo | Área propia | Área única frente a todos los otros paths del componente |
|---|---:|---:|
| Izquierdo 0071 | 117.5625 px² | 0.1875 px² (0.16%) |
| Izquierdo 0073 | 98.5000 px² | 0 px² |
| Derecho 0062 | 117.8125 px² | 0 px² |
| Derecho 0064 | 159.2500 px² | 0.9375 px² (0.59%) |

Hay por tanto recorridos con cobertura final totalmente o casi totalmente redundante bajo esta medición, aunque los centros sean tramos consecutivos distintos y no duplicados literales. Esto puede describirse como partición por anchuras con fuerte solapamiento de extremos; no demuestra que la marca se fragmente perceptiblemente durante reproducción. Tampoco demuestra que la fusión pupila-contorno naciera en el motor: el contacto existe en el original.

## Límites

Las coberturas usan muestras binarias renderizadas y dependen de escala/umbral; 0 px² significa ninguna muestra única bajo ese método, no equivalencia vectorial matemática. No se realizó simplificación, supresión ni reconstrucción. Las observaciones de animación natural y seek pertenecen al informe de reproducción separado; este inventario no extrae conclusiones de los logs iniciales throttled ni modifica sus dictámenes.

## Comprobación adicional V21-03: microtrazos dentro de fosas huecas

Se añadió una comprobación separada a `hollow_nostril_probes` y `overlap_analysis` del JSON. No aumenta el conjunto de 16 marcas compactas intencionales: aquí se examinan dos contornos que delimitan REGION y microtrazos dentro de sus cavidades.

| Fosa | Contorno | Microtrazo interior | Longitud/ancho del microtrazo | Área única 4x | Solapamiento con contorno |
|---|---|---|---|---:|---:|
| Imagen derecha | stroke-0058 | stroke-0059, índice 58 | 0.050 / 1 px | 0.75 px², 100% | 0 |
| Imagen izquierda | stroke-0060 | stroke-0061, índice 60 | 1.000 / 1 px | 1.75 px², 100% | 0 |

Son tinta adicional interior respecto al contorno, **no recorridos redundantes por solapamiento**. El centro de 0059 está en (368.5,489.5); 0061 recorre (339.5,494.5)→(339.5,493.5), por lo que su punto medio es (339.5,494.0). Cada contorno retorna a su propio punto inicial, aunque el parser indique `closed:false` por no terminar con comando Z; este flag no demuestra apertura geométrica.

La lectura nativa a 1254×1254 de la máscara real muestra que estos píxeles **ya son tinta antes de vectorizar**: (368,489), (339,493) y (339,494). Los vecinos 3×3 restantes de las muestras son blancos. El raster original contiene un leve tinte magenta en esos lugares: RGB (254,233,253), (254,233,253) y (254,229,252), respectivamente. Por tanto, la cadena verificable es tinte tenue en raster → pequeños componentes de la máscara → microtrazos negros. No hay evidencia de invención de estas marcas por el vectorizador; sí de conversión de residuo cromático tenue en tinta opaca. No se deduce intención artística a partir de esos píxeles.

Las cavidades siguen existiendo y los microtrazos ocupan una parte diminuta de su interior. El análisis independiente de regiones conserva ambas fosas, con áreas topológicas 24→28 y 26→32 px. No afirmar desaparición, relleno integral ni división de esas cavidades. Este hallazgo distingue residuo del raster/detección, nueva tinta relativa al contorno y redundancia de recorridos; ninguno justifica eliminar paths en esta evaluación.
