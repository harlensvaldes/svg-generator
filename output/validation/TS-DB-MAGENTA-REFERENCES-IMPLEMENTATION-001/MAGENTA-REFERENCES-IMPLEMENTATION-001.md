# MAGENTA-REFERENCES-IMPLEMENTATION-001

TS-DB-MAGENTA-REFERENCES-IMPLEMENTATION-001 · 1 de diciembre de 2026.

Se construyeron los **nueve assets autorizados: seis SVG y tres PNG**. La biblioteca queda portable, separada del skill de producción y con un índice que sólo selecciona referencias positivas. Resultado técnico: **verificado con una reserva de diseño** sobre el tamaño blanco de los dientes. La inspección del arquitecto y la decisión del Owner permanecen pendientes.

No se utilizó IA para construir ni rasterizar los assets. **Cero llamadas al generador de imágenes; A/B no ejecutado.** No se modificaron skills, producción ni baselines; no se instalaron dependencias ni se crearon commits. La eficacia generativa de estas referencias no está certificada.

## Inventario y previsualizaciones

| Asset | Dimensiones / viewBox | Procedencia |
|---|---|---|
| [hollow-regions.svg](positive/hollow-regions.svg) | 1024 × 512 / 0 0 1024 512 | P01; seis motivos huecos deterministas |
| [basic-strokes.svg](positive/basic-strokes.svg) | 1024 × 512 / 0 0 1024 512 | P02; anchura única 8 |
| [advanced-strokes.svg](positive/advanced-strokes.svg) | 1024 × 512 / 0 0 1024 512 | P03; anchuras 12, 8, 4 |
| [positive-basic.svg](positive/positive-basic.svg) | 1024 × 1024 / 0 0 1024 1024 | P01 + P02, sin escala; segundo módulo en y=512 |
| [positive-advanced.svg](positive/positive-advanced.svg) | 1024 × 1024 / 0 0 1024 1024 | P01 + P03, sin escala; segundo módulo en y=512 |
| [violations-human-only.svg](diagnostic/violations-human-only.svg) | 1024 × 1024 / 0 0 1024 1024 | D01; seis pares correctos/incorrectos, letras vectoriales |
| [positive-basic.png](positive/positive-basic.png) | 1024 × 1024 RGB opaco | Exportación del SVG homónimo |
| [positive-advanced.png](positive/positive-advanced.png) | 1024 × 1024 RGB opaco | Exportación del SVG homónimo |
| [violations-human-only.png](diagnostic/violations-human-only.png) | 1024 × 1024 RGB opaco | Exportación del diagnóstico |

[Previsualizaciones completas de todos los archivos](previews.html). [Catálogo con función, variante y procedencia](asset-catalog.json). [Índice positivo para futura selección](generator-index.json). [Instrucciones portables](README.md).

### Composición positiva básica

![Positiva básica completa](positive/positive-basic.png)

### Composición positiva avanzada

![Positiva avanzada completa](positive/positive-advanced.png)

### Diagnóstico exclusivamente humano

![Diagnóstico completo, no destinado al generador](diagnostic/violations-human-only.png)

## Construcción y rasterización

`build.py` construye XML SVG mediante coordenadas explícitas, sin azar, sin fuentes ni recursos externos. Los maestros son autocontenidos; las composiciones incrustan copias exactas de sus grupos, sin enlazar otros SVG. Fondo blanco opaco #FFFFFF y toda tinta declarada #FF00FF. Las positivas sólo rellenan el fondo blanco; todos los motivos están delineados. Los rellenos magenta y las roturas intencionalmente incorrectas sólo aparecen en el diagnóstico.

El rasterizador fue **Chrome 158.0.8127.89**, ya instalado. No se descargó software. Exportación nativa SVG mediante `--headless=new`, viewport 1024 × 1024, escala de dispositivo 1, fondo `ffffffff`, sin extensiones, perfil temporal independiente por imagen y sin recursos de red. Los parámetros completos y las salidas están en [rasterizer.json](evidence/rasterizer.json). Se usó ejecución fuera del sandbox para que Chrome pudiera iniciar sus procesos; la revisión automática autorizó la operación. El script no conserva rutas absolutas del equipo ni perfiles de navegador dentro del paquete.

Se reconstruyeron los seis SVG y se reexportaron los tres PNG con el mismo navegador: **9/9 hashes de assets idénticos**. Evidencia: [reproducibility.json](evidence/reproducibility.json). Esta repetición no prueba identidad de PNG entre plataformas, navegadores o versiones. El consumo de los assets no requiere Python, librerías ni TrazoStudio; la exportación opcional requiere un navegador disponible y la verificación opcional usa las librerías preexistentes documentadas.

## Comprobaciones automáticas y evaluación visual

Evidencia detallada: [automatic-checks.json](evidence/automatic-checks.json), [visual-review.json](evidence/visual-review.json), scripts `build.py` y `verify.py`. Una [revisión independiente de solo lectura](evidence/independent-review.md) comprobó los assets y no encontró defectos bloqueantes; mantuvo la reserva de dientes y no revisó el README/informe que aún estaban en preparación. No sustituye a la inspección del arquitecto.

| Requisito | Comprobación automática realizada | Evaluación visual / límite |
|---|---|---|
| 1. Sintaxis SVG | XML de los seis parseado; elementos permitidos; sin IDs de geometría externa | No sustituye una validación de todo SVG posible; se verifica este subconjunto construido |
| 2. Dimensiones y viewBox | Coincidencia exacta con las seis dimensiones aprobadas | Lienzos completos reconocibles |
| 3. Recursos externos | Sin href, use, image, scripts, CSS externo, filtros, fuentes ni URLs de recurso; sin dependencias entre SVG | D01 tiene letras trazadas, no fuentes de sistema |
| 4. Colores y atributos | Sólo #FF00FF para stroke; #FFFFFF para fondo; fill none en motivos positivos; opacidad 1 | Magenta y blanco percibidos; ausencia de grandes rellenos indebidos en positivas |
| 5. Grosores | P02 sólo 8; P03 12/8/4; sin scale en positivas; grosor raster de barra 8/12 comprobado | Uniformidad y jerarquía claramente distinguibles |
| 6. Cierre y separación | Curvas cerradas y cierres primitivos; extremos de dientes/lengua comparten el borde exacto de cavidad sin duplicar la base; distancia vectorial muestreada y topología raster | Huecos y espacios blancos visibles; reserva del tamaño de dientes descrita abajo |
| 7. Recortes | Envolventes de geometría más semigrosor dentro de SVG; bordes raster blancos | Ningún extremo cortado observado |
| 8. Maestros/composiciones | Subárboles XML normalizados idénticos; traslaciones exactas 0 y 512, sin escala | P01 permanece idéntico en ambas composiciones |
| 9. PNG | Tres RGB 1024 × 1024; canal alfa efectivo 255 en todo el lienzo; histograma completo guardado | Suavizado visible y limpio |
| 10. Centros y núcleos | Conteos de magenta/blanco exactos; trece sondas de centros con blanco exacto 5 × 5 en cada positiva; regiones blancas cerradas medidas | Pupilas, fosas, cejas y órganos bucales legibles; ningún cierre de un centro observado |
| 11. Legibilidad | Topología: 15 regiones blancas encerradas por composición; 17 componentes de tinta en básica, 19 en avanzada | Detalles legibles a tamaño nativo; no probado su reescalado interno por un generador |
| 12. Separación de usos | Catálogo: nueve entradas; índice: sólo dos referencias bajo positive/, ninguna bajo diagnostic/ | La advertencia visual no es un control de selección; se debe usar el índice |

Las distancias entre bordes de tinta no conectados se verifican por muestreo vectorial denso y descuento de los semigrosores. No es una demostración analítica mediante intervalos; las distancias se registran como aproximaciones, con tolerancia numérica de 0,1 unidades. No se incluyen en esa comparación los elementos de la red bucal que intencionalmente se conectan. Sus compartimentos se verifican además mediante conectividad raster y centros blancos.

Mínimos muestreados: P01 **32 unidades**, P02 **44,9432**, P03 **37,1432**. La comprobación compara cada pareja con tres veces su grosor mayor; en P03 las parejas junto a un contorno de 12 requieren 36 unidades. La cifra global 32 de la composición avanzada procede del módulo común de anchura 8, no de un incumplimiento del margen junto al contorno de 12.

### Distribución de píxeles de los PNG canónicos

| PNG | RGB distintos | Magenta exacto | Blanco exacto | Intermedios |
|---|---:|---:|---:|---:|
| Básica | 256 | 44 175 | 995 730 | 8 671 |
| Avanzada | 256 | 47 069 | 992 599 | 8 908 |
| Diagnóstico | 255 | 48 799 | 989 987 | 9 790 |

Cada fila suma 1 048 576 píxeles. En esta exportación R=B=255 y G varía en los bordes suavizados. **Los PNG no contienen exclusivamente dos colores.** Los CSV completos están en `evidence/*-rgb.csv`. Sus centros grandes son blanco exacto y los trazos contienen núcleos magenta exacto. Los diámetros geométricos no equivalen exactamente a diámetros de discos inscritos medidos sobre centros de píxel: por ejemplo los pequeños anillos básicos tienen hueco geométrico de 32, con radio raster medido cercano a 15,26 por discretización.

Márgenes raster T/B/L/R, considerando todo píxel no blanco: básica **96/80/71/84**; avanzada **96/82/69/84**; diagnóstico **31/138/47/140**. Sin recorte involuntario.

## Concreciones y desviaciones respecto al diseño

1. **Reserva de diseño, sin cambio silencioso de dimensiones.** El mínimo general de hueco blanco de 32 no cabe dentro de un diente triangular de base 40 y altura 32 con trazo 8. Se conservan base, altura y trazo aprobados. Cada diente conserva 266 píxeles blancos en la región medida por umbral y un disco inscrito máximo de radio 7 píxeles; se comprueba por separado un centro blanco exacto de 5 × 5. Las dos regiones son legibles en la inspección local, pero no se declara cumplido en ellas el mínimo general. Resolver esa incompatibilidad ampliando o cambiando dientes requeriría una decisión posterior del arquitecto/Owner.
2. **Coordenadas abiertas en el diseño.** Se concretaron determinísticamente curvas de ceja, mancha y cavidad y posiciones internas. Los arcos P02/P03 se distribuyeron asimétricamente tras inspección para evitar sugerir una cara con dos arcos como ojos y el óvalo como boca. Se preservan las dos curvas de radio 72, el óvalo 72 × 104, contorno 360 × 312, mismas primitivas entre variantes y relaciones de grosor/separación.
3. **Ambigüedad de direcciones.** El diseño llama «paralelos» a tres segmentos que a la vez deben ser horizontal, diagonal y curvo. Se implementan separados en tres niveles y con esas tres direcciones; no se afirma paralelismo matemático. La recta horizontal y la diagonal tienen longitud 240; el arco circular tiene radio 720/π y amplitud π/3, longitud 240 antes del redondeo decimal de coordenadas.
4. **Dimensiones de D01.** El diseño no fijaba su lienzo. Se concreta en 1024 × 1024, con seis filas y letras vectoriales, sin añadir una dependencia de fuentes. Esta decisión no afecta a las referencias del generador.

No hay otra desviación material identificada en la revisión del implementador. Las reservas permanecen visibles; el resultado no se eleva a aprobación definitiva de la biblioteca.

## Integridad, huellas y entrega

`manifest.sha256` registra las huellas individuales del expediente distribuible, incluidos los nueve assets. Se excluye a sí mismo, el ZIP y su huella lateral para evitar autorreferencia. El ZIP incluye ese manifiesto y los archivos documentados; se verifican su CRC y la igualdad SHA-256 de cada miembro frente al expediente. El checksum del ZIP queda en `MAGENTA-REFERENCES-IMPLEMENTATION-001.zip.sha256`.

Antes de construir se registraron 894 archivos protegidos: archivos versionados, skills, configuración local, baselines y diseño aprobado. La comprobación final compara sus bytes y HEAD; véase `evidence/integrity-final.json`. Los avisos de Git sobre acceso al ignore global son una limitación del inventario de estado, no se usan como prueba de ausencia de archivos ignorados. La protección se acredita sobre los archivos identificados, sin afirmar un inventario exhaustivo de todo el disco.

El paquete utiliza rutas relativas y assets autocontenidos, con instrucciones de reconstrucción independientes de TrazoStudio. La comprobación de preservación del checkout es evidencia contextual, no requisito para usar los assets exportados en otro equipo.

Se realizó además un [smoke del ZIP extraído temporalmente](evidence/portable-smoke.json): reconstrucción SVG con biblioteca estándar, verificación de assets y reempaquetado sin requerir el checkout original. Los nueve assets conservaron sus hashes. Este smoke reutiliza los PNG canónicos; la repetición de su rasterización está acreditada separadamente por `reproducibility.json`.

**Dictámenes separados:** construcción determinista y verificación técnica con reserva documentada; inspección visual local realizada; inspección visual del arquitecto PENDIENTE; decisión del Owner PENDIENTE; eficacia generativa NO EVALUADA; A/B NO EJECUTADO; VideoScribe NO VERIFICADO. La operación se detiene al entregar.
