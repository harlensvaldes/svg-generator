# Estudio nuevo: proyectos, orden y máscaras

Tres imágenes nuevas generadas para este estudio a partir del estilo de
`examples/prompt-master.md`; no se modificaron las referencias anteriores.

- **Exploradora:** figura de pie, brazos extendidos, botas separadas y brújula.
- **Búho:** figura estilizada, grises claros, tramado fino y chaleco oscuro.
- **Bicicleta:** objeto no bípedo con radios y líneas finas.

Los originales están en `*/original.png`; las copias de trabajo están en
`*/trabajo-512.png`. Para la comparación se redujo cada
imagen a un máximo de 512 × 512 px, manteniendo proporciones. Se usaron umbral
90, tinta neutra, simplificación 1,5 px, trazo negro y sin sombras. Cada carpeta
contiene la máscara y el PNG de color de tamaño completo, además de los SVG de
trazos por proximidad y por franjas verticales. El modo por franjas se muestra
también en la bicicleta solo como control; no se aplica automáticamente.

| Caso | Caminos | Salto máximo proximidad | Salto máximo franjas | Distancia total proximidad | Distancia total franjas |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exploradora | 205 | 204,4 px | 194,4 px | 2388 px | 2572 px |
| Búho | 1563 | 134,9 px | 308,3 px | 6953 px | 8114 px |
| Bicicleta | 814 | 204,0 px | 158,4 px | 4894 px | 5302 px |

La [lámina de comparación](comparacion.png) presenta el original reducido, la
máscara y el color sobre blanco. En el búho se observan numerosos huecos en los
grises del plumaje; en la bicicleta hay pérdida de continuidad en radios y
detalles. El color aún requiere mejoras y no se considera resuelto.

La ordenación por franjas conserva el número de recorridos en estas conversiones,
pero empeora el salto máximo del búho; no es una mejora universal. La máscara
del búho todavía incluye gran parte del chaleco como tinta y la bicicleta pierde
continuidad en algunos radios tras la reducción. Hay que revisar visualmente el
SVG y la animación; no hay máscaras anotadas manualmente ni prueba de estos
archivos en VideoScribe. Menos distancia o menos caminos no demuestra fidelidad.

## Resolución y retoques de color

La [comparación de la bicicleta](bicicleta/comparacion-resoluciones.png) usa el
mismo umbral 90 y tinta neutra con dimensiones máximas de 512 y 1024 px. A 1024
se aprecian radios más continuos. En esta ejecución se obtuvieron 814 y 932
caminos, respectivamente; los menores de 8 px fueron 618 y 447. El límite es
absoluto en píxeles y la simplificación de 1,5 px representa una tolerancia
relativa distinta: estos números no son una medida normalizada de calidad. No
hay una máscara anotada que permita medir precisión o recuperación.

La unión opcional de extremos alineados añadió 115 píxeles a 512 y 46 a 1024;
los caminos resultantes fueron 701 y 895. Puede unir detalles independientes,
por lo que las cifras no demuestran que todas las conexiones sean correctas.
Los SVG y métricas quedan junto al original nuevo en `bicicleta/`.

La [comparación del color](comparacion-color-ajustes.png) muestra el resultado
base, el relleno bajo la tinta y el relleno con suavizado. Se reducen huecos en
el pantalón y el plumaje, pero quedan marcas oscuras y la reconstrucción es
aproximada. Las variantes y recuentos están en cada carpeta y en
`comparacion-color-ajustes.json`; no se ha verificado su importación en VideoScribe.

```powershell
.\.venv\Scripts\python.exe -m experiments.evaluate_bicycle_resolution
.\.venv\Scripts\python.exe -m experiments.evaluate_bicycle_gaps
.\.venv\Scripts\python.exe -m experiments.evaluate_color_adjustments
```

Los scripts sobrescriben sus resultados derivados dentro de esta carpeta, no los
originales. Los tiempos son de una sola ejecución en este equipo.

`resultados.json` recoge dimensiones, hash del original, parámetros, métricas y
una medición de tiempo por etapa. Es una ejecución por caso en este equipo, no
una garantía de rendimiento.

En una medición adicional del búho a 485 × 512 px, solicitando ambos formatos
de color, reutilizar la selección produjo PNG y SVG idénticos a los calculados
por separado. La etapa de color midió 4463 ms sin reutilizar y 4519 ms con
reutilización: esta única ejecución **no demuestra una mejora de tiempo**;
la vectorización del SVG sigue siendo una parte importante del trabajo.

Para repetir la comparación principal desde la raíz del proyecto:

```powershell
.\.venv\Scripts\python.exe -m experiments.evaluate_new_study
```

El script sobrescribe `resultados.json`, `comparacion.png`, las copias de trabajo y los SVG/PNG de salida de esta carpeta;
los archivos `original.png` no se modifican.
