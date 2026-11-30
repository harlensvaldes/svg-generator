# Exploración de referencias para agrupación y lazo

Se analizaron 15 PNG del checkout principal con el motor del worktree `feat/studio-editor`, commit `d10299a`. Los originales se leen sin modificarlos. Este informe no implementa ni acredita un agrupador automático o una herramienta de lazo.

## Comprobaciones ejecutadas

- Detección de tinta magenta y extracción de trazos con grosor automático, simplificación de 3 px, pupilas originales, preparación desactivada y orden por proximidad.
- Dos conversiones por imagen: comparación exacta de SVG y geometría.
- Validación de SVG con trazos sin relleno, grosor explícito, identificadores únicos y lienzo del original.
- Componentes de tinta con conectividad de 8 vecinos.
- Recintos sin tinta en la máscara binaria, con conectividad de 4 vecinos. Se excluyen el exterior y áreas menores de max(16, 0.00001 × píxeles del lienzo). Estos recintos no equivalen a objetos.
- Longitudes y candidatos cortos según la regla existente del orden por grosor. Esta regla separa detalles para ordenar; no identifica ruido ni define todavía Microdetalles.

## Resultados

Las 15 referencias completan las comprobaciones. SVG y geometría se repiten exactamente con los mismos ajustes, entradas y entorno.

| Archivo | Trazos | Tinta en componente mayor | Recintos cerrados | Candidatos cortos | SVG repetido idéntico |
|---|---:|---:|---:|---:|---|
| Designer (1).png | 165 | 94.8 % | 53 | 70 | Sí |
| Designer (2).png | 501 | 95.4 % | 93 | 289 | Sí |
| Designer (3).png | 1123 | 91.2 % | 101 | 867 | Sí |
| Designer.png | 594 | 94.5 % | 118 | 355 | Sí |
| Dino 1.png | 757 | 94.4 % | 97 | 515 | Sí |
| exec-39bacc71-6bb5-4d02-859f-7e5170d25f67.png | 185 | 93.8 % | 17 | 130 | Sí |
| exec-61a1f535-5baa-43da-955b-a84fd8f204d2.png | 241 | 74.7 % | 63 | 138 | Sí |
| exec-baafe7a0-38d9-4100-8f88-cccebaecd7d9.png | 471 | 87.4 % | 24 | 362 | Sí |
| Imagen de ChatGPT 30 nov 2026, 11_59_55 a.m.png | 123 | 87.5 % | 31 | 47 | Sí |
| Imagen de ChatGPT 30 nov 2026, 12_00_34 p.m.png | 428 | 88.5 % | 43 | 295 | Sí |
| Imagen de ChatGPT 30 nov 2026, 12_00_49 p.m.png | 439 | 88.8 % | 39 | 307 | Sí |
| Imagen de ChatGPT 30 nov 2026, 12_03_04 p.m.png | 212 | 96.9 % | 82 | 96 | Sí |
| Imagen de ChatGPT 30 nov 2026, 12_03_20 p.m.png | 599 | 95.0 % | 160 | 411 | Sí |
| Imagen de ChatGPT 30 nov 2026, 12_04_44 p.m.png | 204 | 79.8 % | 94 | 76 | Sí |
| Imagen de ChatGPT 30 nov 2026, 12_05_03 p.m.png | 599 | 87.5 % | 252 | 313 | Sí |

## Implicaciones para el diseño

- La conectividad por sí sola reúne entre el 74.7 % y el 96.9 % de la tinta en un único componente. Su uso necesita quedar limitado a regiones.
- El coche detallado contiene 252 recintos cerrados: radios, parrilla y piezas interiores fragmentan mucho la imagen. Un recinto no debe convertirse automáticamente en una zona.
- La regla actual de trazos cortos marca 867 de los 1123 trazos del T. rex detallado. Microdetalles necesita incorporar grosor y contexto; no reutilizar esta cifra como indicador de ruido.
- Las escenas de oficina introducen varios objetos en contacto y partes ocultas. La silueta global del dibujo y los contornos de cada objeto son conceptos distintos que deberán reflejarse en las pasadas.
- Los bocetos simples y detallados de un mismo tema no tienen necesariamente geometrías equivalentes. La comparación semántica de sus zonas queda pendiente.

## Ensayo geométrico de selección por lazo

Se usaron las curvas SVG renderizadas por el navegador y rectángulos colocados manualmente alrededor de cabezas o ruedas. Se muestreó aproximadamente cada píxel de longitud, con un máximo de 4096 muestras por trazo. Dos segmentos analíticos comprobaron fracciones de 0.625 y 0.1.

En la ventana de prueba sobre una rueda del coche detallado, “cualquier parte dentro” incluye 130 trazos y “más de la mitad dentro” incluye 106. Es una diferencia geométrica, no una medida de exactitud semántica ni una prueba de usabilidad.

Los valores y ventanas de las 15 referencias están en `lasso-probe.json`. La herramienta de lazo de la aplicación, los modificadores, zoom/pan y los gestos libres todavía están pendientes de implementación y prueba.

## Evidencia

`results.json` contiene hashes de entrada, dimensiones, métricas, advertencias y tiempos. Los archivos `01.svg` a `15.svg` corresponden al orden de sus filas. Todos los artefactos se conservan en la carpeta local ignorada de evidencia del worktree.
