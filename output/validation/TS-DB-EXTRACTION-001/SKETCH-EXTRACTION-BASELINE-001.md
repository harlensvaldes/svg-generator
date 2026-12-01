# SKETCH-EXTRACTION-BASELINE-001

Operaci?n: TS-DB-EXTRACTION-001. Fecha: 1 de diciembre de 2026.

**Ejecuci?n de extracci?n: PASS, 12/12 conversiones. Repetibilidad de m?scara y SVG: PASS, 6/6 parejas.**
La calidad visual se dictamina por separado y con reservas. No se aprueba funcionalmente al agente ni se establecen umbrales de aceptaci?n nuevos.

## 1. Pipeline real utilizado

Entradas: ?nicamente los seis BASIC PNG de `TS-DB-BASELINE-001/evidence/delivered/`, verificados contra sus hashes conservados. No se utilizaron coloreados, WebP ni candidatos intermedios.

La interfaz de biblioteca documentada en README.md (`convert_image`) es el mismo motor usado por el CLI y por Studio. Se invoc? `convert_image(raw, TraceOptions(ink_mode="magenta"), _diagnostic=...)` dos veces por archivo, dejando el resto de par?metros en sus valores predeterminados. No se llam? a la generaci?n de capas de color ni sombras de Studio.

1. `image.decode_rgba`: decodifica y aplica la orientaci?n de entrada. Los seis archivos son RGB 1254 ? 1254 y no requieren una transformaci?n de orientaci?n.
2. `image.prepare_image`: compone sobre blanco, calcula luminancia y llama a `magenta_ink_mask`. El modo magenta no usa el umbral de luminancia para seleccionar tinta.
3. `engine._prepare_tracing_image` y `preprocess_stroke_mask`: preparaci?n compartida con la vista de m?scara. Con `preprocessing="none"`, `pupils="trace"` y sin ediciones manuales, no se a?aden ni quitan p?xeles mediante filtros opcionales.
4. `tracing.extract_strokes`: distancias a bordes y huecos, `_graph` (skeletonize sobre m?scara con padding), colapso de cruces, poda de espolones, cadenas y continuaciones, estimaci?n de grosor y divisi?n de perfiles variables.
5. `engine._fit_canvas`, `ordering.order_strokes` y `_remove_duplicate_paths`: ajuste a lienzo, orden por proximidad y retirada de duplicados equivalentes.
6. `svg.serialize` y `geometry.path_data`: simplificaci?n/tolerancia y serializaci?n de paths de l?nea central. SVG negro, `fill="none"`, extremos y uniones redondos.

Fuentes y huellas: `configuration.json`. Archivos principales: `svg_generator/image.py`, `engine.py`, `tracing.py`, `preprocessing.py`, `ordering.py`, `geometry.py`, `svg.py` y `models.py`.

El detector existente usa alpha > 0, R-G >= 20, B-G >= 20 y proporciones cruzadas >= 0,30. Son reglas existentes del motor, no umbrales de aceptaci?n creados para este informe.

El esqueleto guardado se obtiene reejecutando la funci?n interna existente `tracing._graph` sobre la m?scara real y representando sus v?rtices. Es el esqueleto bruto previo a colapso/poda; no es una exportaci?n p?blica del motor ni un esqueleto final despu?s de todas las etapas. No se implement? otra esqueletizaci?n.

## 2. Configuraci?n y herramientas

Configuraci?n completa com?n a las doce conversiones:
```json
{
  "threshold": null,
  "stroke_color": null,
  "stroke_width": null,
  "simplify_tolerance": 0.65,
  "max_pixels": 16000000,
  "shadows": false,
  "shadow_color": "#333333",
  "shadow_spacing": 6.0,
  "shadow_strength": 0.65,
  "shadow_light_angle": 225.0,
  "shadow_light_elevation": 45.0,
  "shadows_only": false,
  "pupils": "trace",
  "layer": "strokes",
  "color_count": 32,
  "color_background": "auto",
  "color_format": "svg",
  "color_fill_under_ink": false,
  "color_smooth": false,
  "shadow_format": "svg",
  "ink_mode": "magenta",
  "outer_stroke_width": null,
  "suppress_dark_texture": false,
  "preprocessing": "none",
  "min_path_length": 0.0,
  "stroke_order": "proximity"
}
```

Comando de evaluaci?n:
```powershell
.\.venv\Scripts\python.exe -B output/validation/TS-DB-EXTRACTION-001/evaluate_extraction.py
```

Entorno: Python 3.12.0, Pillow 13.0.0, NumPy 2.5.5, SciPy 1.18.1 y scikit-image 0.26.0. No se instalaron dependencias. El arn?s solo observa/exporta diagn?sticos y calcula medidas; la extracci?n la ejecuta el motor existente.

La rasterizaci?n inicial con Chrome headless independiente fall? en los seis casos: errores de acceso y proceso GPU no utilizable; logs y c?digos de salida en `rendering.json` y `DB-xxx/renderer.stderr.log`. No se atribuye una causa m?s espec?fica sin verificar.

La rasterizaci?n finalmente se obtuvo en el navegador existente de Playwright, Chrome 158.0.8127.89, abriendo cada SVG con `page.goto(file URL)` y capturando su elemento SVG a escala CSS y viewport 1254 ? 1254. Se verificaron dimensiones 1254 ? 1254 en las seis capturas. No se modific? el SVG. M?todo reproducible: `render_svg_browser.js`; resultado: `rendering-browser.json`. Dos intentos de acceso a m?dulos desde el entorno del navegador no estaban soportados y constan en `renderer-tool-errors.json`.

## 3. M?todos de medici?n

- Dimensiones y RGB: Pillow sobre el PNG original; `numpy.unique` sobre tripletas RGB. Histograma completo sin cuantizaci?n en cada `rgb-distribution.csv`; tambi?n se conservan diez colores m?s frecuentes en `results.json`.
- Magenta exacto: n?mero de p?xeles cuya tripleta original es exactamente (255,0,255). Se distingue del n?mero de p?xeles de la m?scara crom?tica tolerante.
- M?scara real: callback `_diagnostic` de `convert_image`, tambi?n usado en Studio. Se guarda como `.npy` booleano y PNG L (tinta negra=0, fondo blanco=255). Se contrast? con `prepare_image.mask` y coinciden.
- Caja de tinta: [xmin,ymin,xmax+1,ymax+1], intervalo semiabierto sobre p?xeles True de la m?scara. M?rgenes: superior=ymin, inferior=H-(ymax+1), izquierdo=xmin, derecho=W-(xmax+1). Porcentajes sobre H o W respectivamente.
- Componentes: `scipy.ndimage.label` con vecindad de 8 (estructura 3?3 de unos). Son componentes de la m?scara raster, no movimientos de l?piz ni paths SVG.
- Paths SVG: conteo de elementos path del XML; contrastado con `TraceResult.strokes`. Distintos anchos, uniones y cadenas pueden producir muchos paths dentro de un componente conectado.
- Tama?o SVG: bytes UTF-8 reales; dimensiones desde width, height y viewBox del XML.
- Tiempo: `perf_counter` alrededor de cada llamada a convert_image; excluye histogramas, replay diagn?stico del grafo y rasterizaci?n. El informe del motor conserva adem?s elapsed_ms.
- Repetibilidad: SHA-256 de arrays de m?scara, PNG de m?scara y bytes SVG; hash adicional de atributos de paths ordenados. Los informes JSON se compararon campo a campo.

No se normalizaron ni corrigieron originales. `original.png` es copia byte a byte. Los PNG de preparaci?n, m?scaras, esqueletos, comparaciones y recortes son artefactos derivados de diagn?stico, sin realimentarlos al motor. Los tr?pticos y recortes se construyeron sin reescalar sus paneles.

## 4. Tabla comparativa

Todos: 1254 ? 1254, relaci?n 1:1, SVG width=1254px, height=1254px, viewBox=0 0 1254 1254.

| DB | Colores RGB ?nicos | Magenta exacto | P?xeles m?scara | Componentes 8 | Paths SVG | Bytes SVG | Tiempo 1 / 2 (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| DB-001 | 23959 | 0 | 94811 | 17 | 300 | 103529 | 0.918 / 0.951 |
| DB-002 | 21926 | 0 | 108551 | 7 | 160 | 81498 | 0.852 / 0.830 |
| DB-003 | 21568 | 0 | 142847 | 12 | 193 | 82564 | 0.956 / 0.937 |
| DB-004 | 22976 | 0 | 136934 | 11 | 371 | 120762 | 1.024 / 1.050 |
| DB-005 | 26488 | 0 | 155257 | 15 | 182 | 76564 | 0.992 / 1.006 |
| DB-006 | 29483 | 0 | 149350 | 36 | 418 | 139630 | 1.258 / 1.238 |

**Cero p?xeles magenta exacto en los seis originales no equivale a ausencia de tinta:** la selecci?n tolerante existente identifica la tinta visible. No se certifica el contrato crom?tico exacto del agente.

| DB | Caja semiabierta | Superior px (%) | Inferior px (%) | Izquierdo px (%) | Derecho px (%) |
| --- | --- | --- | --- | --- | --- |
| DB-001 | [359, 5, 846, 1252] | 5 (0.399%) | 2 (0.159%) | 359 (28.628%) | 408 (32.536%) |
| DB-002 | [355, 150, 904, 1114] | 150 (11.962%) | 140 (11.164%) | 355 (28.309%) | 350 (27.911%) |
| DB-003 | [176, 20, 1026, 1226] | 20 (1.595%) | 28 (2.233%) | 176 (14.035%) | 228 (18.182%) |
| DB-004 | [106, 75, 1096, 1189] | 75 (5.981%) | 65 (5.183%) | 106 (8.453%) | 158 (12.600%) |
| DB-005 | [24, 336, 1229, 1001] | 336 (26.794%) | 253 (20.175%) | 24 (1.914%) | 25 (1.994%) |
| DB-006 | [238, 9, 1009, 1251] | 9 (0.718%) | 3 (0.239%) | 238 (18.979%) | 245 (19.537%) |

Distribuci?n RGB:

| DB | Blanco exacto | Tres colores m?s frecuentes: RGB = p?xeles |
| --- | ---: | --- |
| DB-001 | 154333 | [254, 254, 254] = 851417; [253, 253, 253] = 272989; [255, 255, 255] = 154333 |
| DB-002 | 89958 | [254, 254, 254] = 710305; [253, 253, 253] = 232961; [254, 254, 253] = 162119 |
| DB-003 | 92884 | [254, 254, 254] = 670856; [253, 253, 253] = 209223; [254, 254, 253] = 154168 |
| DB-004 | 83642 | [254, 254, 254] = 657356; [253, 253, 253] = 215178; [254, 254, 253] = 163523 |
| DB-005 | 46325 | [254, 254, 254] = 545987; [253, 253, 253] = 223672; [254, 254, 253] = 141356 |
| DB-006 | 64739 | [254, 254, 254] = 559337; [254, 254, 253] = 206587; [253, 253, 253] = 194326 |

Las distribuciones completas y porcentajes no se sustituyen por estos res?menes; est?n en los seis CSV. No se aplican umbrales nuevos de aprobaci?n a m?rgenes, componentes, paths o colores.

## 5. Resultados e inspecci?n individual

La comparaci?n distingue original ? m?scara ? SVG rasterizado. Cambiar magenta a negro es comportamiento esperado. Las diferencias posteriores a la m?scara se sit?an en la cadena de reconstrucci?n vectorial/renderizado; no se aisl? experimentalmente una subetapa como causa ra?z.

### DB-001

**Ejecuci?n: PASS. Calidad observada: FIDELIDAD PARCIAL: degradacion facial localizada.**

Defectos de entrada: Rasgos rellenos y margenes verticales de 5 y 2 pixeles.

Defectos observados despu?s de la m?scara: Fragmentacion de ceja, cambios locales de grosor y rasgos nasales.

| Aspecto | Observaci?n |
| --- | --- |
| Silueta | Silueta, ropa, manos, botas y pose reconocibles y globalmente conservadas. |
| Detalles interiores | Cinturon, botones y pliegues retenidos; reconstruccion menos fiel en cejas y rasgos pequenos. |
| Pupilas | Pupilas rellenas ya presentes en original y mascara; no es un defecto creado por la extraccion. |
| Fosas nasales | Marcas compactas presentes en original/mascara; pierden definicion en SVG. |
| Cavidad bucal | NO VERIFICADO: boca cerrada, sin cavidad visible que comparar. |
| Dientes | NO VERIFICADO: no visibles en original. |
| Lengua | NO VERIFICADO: no visible en original. |
| Continuidad | La ceja izquierda de la imagen queda fragmentada en SVG respecto de la mascara. |
| Regiones de tinta s?lida | Pupilas y pequenas marcas faciales rellenas en la entrada. |
| P?rdida de detalle | Perdida parcial de ceja y definicion de fosas despues de la mascara. |
| Trazos espurios | Pequenos salientes en uniones; no se observa nueva forma grande ajena al sujeto. |
| Fidelidad general | Silueta conservada; fidelidad facial insuficiente para afirmar copia geometrica exacta. |

Evidencias: [comparaci?n completa](DB-001/comparison-native.png), [detalle](DB-001/detail-native.png), [original](DB-001/original.png), [m?scara](DB-001/run-1/ink-mask.png), [esqueleto bruto](DB-001/run-1/raw-skeleton.png), [SVG](DB-001/run-1/strokes.svg), [previsualizaci?n](DB-001/svg-preview.png), [RGB completo](DB-001/rgb-distribution.csv).

### DB-002

**Ejecuci?n: PASS. Calidad observada: CONSERVACION GLOBAL CON DEFECTOS LOCALES.**

Defectos de entrada: Separacion estrecha entre varios contornos faciales y variacion local de grosor.

Defectos observados despu?s de la m?scara: Irregularidades y engrosamientos en encuentros; sin perdida global de silueta.

| Aspecto | Observaci?n |
| --- | --- |
| Silueta | Casco, escudo, cuerpo, manos y sandalias conservados. |
| Detalles interiores | Divisiones de armadura y escudo retenidas; irregularidades en encuentros de boca y ojos. |
| Pupilas | Interiores blancos conservados; leves cambios de contorno en los encuentros con los ojos. |
| Fosas nasales | Ambos ovalos huecos siguen reconocibles. |
| Cavidad bucal | Cavidad abierta y lengua conservadas, con pequenos engrosamientos en comisuras. |
| Dientes | NO VERIFICADO: no se identifican dientes separados de manera inequivoca. |
| Lengua | Contorno y separacion principal retenidos. |
| Continuidad | Continuidad global conservada; pequenos salientes en cruces. |
| Regiones de tinta s?lida | Hay acumulacion local en intersecciones, sin relleno amplio nuevo de una region. |
| P?rdida de detalle | No se observa perdida de una pieza principal; pequenas alteraciones de curvas. |
| Trazos espurios | Pequenos bucles/salientes en comisuras y uniones despues de la mascara. |
| Fidelidad general | Utilidad visual global demostrada, con reservas de fidelidad local. |

Evidencias: [comparaci?n completa](DB-002/comparison-native.png), [detalle](DB-002/detail-native.png), [original](DB-002/original.png), [m?scara](DB-002/run-1/ink-mask.png), [esqueleto bruto](DB-002/run-1/raw-skeleton.png), [SVG](DB-002/run-1/strokes.svg), [previsualizaci?n](DB-002/svg-preview.png), [RGB completo](DB-002/rgb-distribution.csv).

### DB-003

**Ejecuci?n: PASS. Calidad observada: CONSERVACION GLOBAL CON DEFECTOS LOCALES.**

Defectos de entrada: Margenes verticales estrechos y zonas de contornos muy proximos.

Defectos observados despu?s de la m?scara: Cambios de grosor y pequenos salientes en extremos/encuentros.

| Aspecto | Observaci?n |
| --- | --- |
| Silueta | Orejas, cola, cuerpo sentado y patas conservados. |
| Detalles interiores | Manchas huecas, ojos, nariz, boca y lengua retenidos. |
| Pupilas | Ovalos interiores blancos conservados. |
| Fosas nasales | Dos regiones huecas conservadas. |
| Cavidad bucal | Cavidad y lengua siguen separadas; cambio local en comisura y borde del hocico. |
| Dientes | NO VERIFICADO: no visibles como dientes separados en original. |
| Lengua | Forma principal conservada. |
| Continuidad | Contornos principales conservados; irregularidades en encuentros ojo/parpado y patas. |
| Regiones de tinta s?lida | No se observa relleno amplio de manchas; hay zonas compactas en uniones de lineas. |
| P?rdida de detalle | Leve simplificacion y redondeo de extremos y puntas. |
| Trazos espurios | Pequenos salientes locales; no se observa componente grande ajeno al dibujo. |
| Fidelidad general | Silueta y distribucion de manchas reconocibles; no es una replica pixel a pixel. |

Evidencias: [comparaci?n completa](DB-003/comparison-native.png), [detalle](DB-003/detail-native.png), [original](DB-003/original.png), [m?scara](DB-003/run-1/ink-mask.png), [esqueleto bruto](DB-003/run-1/raw-skeleton.png), [SVG](DB-003/run-1/strokes.svg), [previsualizaci?n](DB-003/svg-preview.png), [RGB completo](DB-003/rgb-distribution.csv).

### DB-004

**Ejecuci?n: PASS. Calidad observada: FIDELIDAD PARCIAL: degradacion en puntas y uniones.**

Defectos de entrada: Variacion de grosor y puntas compactas pese a la variante basica.

Defectos observados despu?s de la m?scara: Alteracion local de continuidad y geometria en puntas/uniones.

| Aspecto | Observaci?n |
| --- | --- |
| Silueta | Leon, melena, cola, cuatro patas y boca abierta conservados. |
| Detalles interiores | Ojos, hocico, dientes y lengua reconocibles; puntas de melena/cola presentan cambios visibles. |
| Pupilas | Contornos con centro blanco reconocibles. |
| Fosas nasales | Huecos nasales conservados. |
| Cavidad bucal | Cavidad abierta conservada. |
| Dientes | Dientes superiores e inferiores visibles y separados. |
| Lengua | Contorno principal retenido. |
| Continuidad | Aparecen pequenas separaciones y salientes locales en puntas y encuentros respecto de la mascara. |
| Regiones de tinta s?lida | Cunas compactas ya presentes en cejas y puntas de melena; el grosor no es uniforme en la fuente. |
| P?rdida de detalle | Cambios en extremos afinados de melena y cola. |
| Trazos espurios | Bucles/salientes pequenos en puntas de melena y cola visibles despues de la mascara. |
| Fidelidad general | Forma general conservada; acabado local degradado en multiples puntas. |

Evidencias: [comparaci?n completa](DB-004/comparison-native.png), [detalle](DB-004/detail-native.png), [original](DB-004/original.png), [m?scara](DB-004/run-1/ink-mask.png), [esqueleto bruto](DB-004/run-1/raw-skeleton.png), [SVG](DB-004/run-1/strokes.svg), [previsualizaci?n](DB-004/svg-preview.png), [RGB completo](DB-004/rgb-distribution.csv).

### DB-005

**Ejecuci?n: PASS. Calidad observada: CONSERVACION GLOBAL CON DEFECTOS LOCALES.**

Defectos de entrada: Margenes laterales de 24 y 25 pixeles y grosor variable en zonas curvas.

Defectos observados despu?s de la m?scara: Artefactos locales en faro y encuentros; contorno global preservado.

| Aspecto | Observaci?n |
| --- | --- |
| Silueta | Carroceria, perspectiva, cristales, ruedas y paragolpes conservados. |
| Detalles interiores | Faros, radios, matricula e interiores huecos retenidos; pequenos cambios en uniones. |
| Pupilas | NO APLICA: automovil sin ojos. |
| Fosas nasales | NO APLICA: automovil. |
| Cavidad bucal | NO APLICA: tomas de aire no son cavidad bucal. |
| Dientes | NO APLICA. |
| Lengua | NO APLICA. |
| Continuidad | Contornos globalmente continuos; bucles pequenos en encuentro superior del faro izquierdo de la imagen. |
| Regiones de tinta s?lida | Acumulaciones compactas originales en encuentros de ruedas/carroceria; interiores principales blancos. |
| P?rdida de detalle | Leve alteracion local en radios y bordes, sin perdida de una rueda o faro. |
| Trazos espurios | Bucles/salientes locales en faro y encuentros de rueda, no presentes con esa forma en la mascara. |
| Fidelidad general | Modelo y perspectiva legibles; fidelidad local con reservas. |

Evidencias: [comparaci?n completa](DB-005/comparison-native.png), [detalle](DB-005/detail-native.png), [original](DB-005/original.png), [m?scara](DB-005/run-1/ink-mask.png), [esqueleto bruto](DB-005/run-1/raw-skeleton.png), [SVG](DB-005/run-1/strokes.svg), [previsualizaci?n](DB-005/svg-preview.png), [RGB completo](DB-005/rgb-distribution.csv).

### DB-006

**Ejecuci?n: PASS. Calidad observada: CONSERVACION GLOBAL CON DEFECTOS ORIGINALES Y LOCALES.**

Defectos de entrada: Pliegue discontinuo, numerosos detalles finos y margenes verticales de 9 y 3 pixeles.

Defectos observados despu?s de la m?scara: Irregularidades locales de grosor y extremos; no se observa desaparicion de una parte principal.

| Aspecto | Observaci?n |
| --- | --- |
| Silueta | Barba, tunica, manos, baston y zapatos conservados. |
| Detalles interiores | Motivos celtas, arrugas y lineas de madera reconocibles. |
| Pupilas | Centros blancos conservados con leves cambios de grosor. |
| Fosas nasales | El pequeno contorno nasal visible sigue reconocible; no se infieren rasgos ocultos. |
| Cavidad bucal | NO VERIFICADO: boca cerrada sin cavidad visible. |
| Dientes | NO VERIFICADO: no visibles. |
| Lengua | NO VERIFICADO: no visible. |
| Continuidad | La discontinuidad en el pliegue diagonal del hombro ya esta en el original y la mascara. No se corrige. |
| Regiones de tinta s?lida | No se observa un gran relleno; acumulaciones en cruces y puntas. |
| P?rdida de detalle | Cambios locales en puntas de cabello, barba, dedos y extremos de lineas finas. |
| Trazos espurios | Pequenos salientes en puntas y encuentros despues de la mascara. |
| Fidelidad general | Sujeto reconocible y mayor parte del detalle retenida; original y salida mantienen defectos. |

Evidencias: [comparaci?n completa](DB-006/comparison-native.png), [detalle](DB-006/detail-native.png), [original](DB-006/original.png), [m?scara](DB-006/run-1/ink-mask.png), [esqueleto bruto](DB-006/run-1/raw-skeleton.png), [SVG](DB-006/run-1/strokes.svg), [previsualizaci?n](DB-006/svg-preview.png), [RGB completo](DB-006/rgb-distribution.csv).

## 6. Repetibilidad

Las seis parejas presentan m?scaras id?nticas (arrays y PNG), SVG id?nticos byte a byte y atributos geom?tricos ordenados id?nticos. No hubo diferencias geom?tricas ni metadatos variables en los SVG. Los informes del motor solo difieren en `elapsed_ms`.

Los hashes de ambas ejecuciones est?n en `repeatability.json` y los `run-N/metrics.json`. Se realizaron dos llamadas por sujeto dentro del mismo entorno; no se acredita repetibilidad entre versiones o plataformas distintas.

## 7. Errores, advertencias y limitaciones

Las doce conversiones no registran errores ni advertencias del motor o de Python. La ausencia de avisos del motor no acredita calidad visual: se observan defectos locales en SVG v?lidos. Los bloqueos de rasterizaci?n iniciales se conservan por separado y no se convierten en ?xito de ese intento.

NO VERIFICADO: error geom?trico exacto de todas las curvas, ausencia exhaustiva de artefactos microsc?picos, orden/direcci?n mediante reproducci?n animada e importaci?n y animaci?n reales en VideoScribe (versi?n no indicada). Los ?rganos no visibles se marcan NO VERIFICADO; anatom?a no aplicable al autom?vil se marca NO APLICA.

La m?scara tiene conectividad de ocho; otra conectividad dar?a una medida distinta. Los componentes conectados y paths SVG no son m?tricas equivalentes. Los esqueletos guardados son diagn?sticos brutos, no el grafo tras todas las transformaciones.

## 8. Recomendaciones fundamentadas para el agente

1. Revisar p?xeles y distribuci?n crom?tica de la salida real: pedir #FF00FF en un prompt no produjo p?xeles exactos. Mantener separados el contrato RGB y la utilidad del detector tolerante; no corregir autom?ticamente la evidencia.
2. Reforzar rasgos huecos y separaci?n legible: las pupilas rellenas del pistolero ya incumplen esa intenci?n en el original; la extracci?n no las convierte en un boceto conforme.
3. Mantener un grosor b?sico m?s uniforme y encuentros menos densos. Las puntas compactas, cambios de grosor y cruces coinciden con zonas donde la reconstrucci?n mostr? artefactos; es una asociaci?n visual, no una causa ra?z aislada.
4. Revisar encuadre mediante m?rgenes medidos, especialmente pistolero y druida en vertical y Porsche en horizontal, sin fijar aqu? un m?nimo arbitrario.
5. A?adir a la revisi?n futura la comparaci?n m?scara/SVG en ojos, cejas, fosas, comisuras, puntas y radios de ruedas. No usar cantidad de paths ni generaci?n exitosa como criterio de calidad.
6. Conservar los defectos originales y los de extracci?n como categor?as independientes. Una futura mejora del motor requerir?a autorizaci?n y evaluaci?n propia; no se implementa en esta operaci?n.

## 9. Integridad y evidencias

Estado inicial: main, HEAD ce2a1a2ab137864eea2f07fc43aa514aa2fb888f. La comprobaci?n final de todos los originales, baseline, ?ndice y referencias queda en `integrity-final.json` y `git-after.json`. La baseline se comprueba por bytes, incluido el ZIP conservado.

El manifiesto `manifest.sha256` cubre los archivos de esta evaluaci?n, excepto el propio manifiesto. El script de observaci?n, configuraci?n completa, fuentes por hash, histogramas, informes de motor, m?tricas por ejecuci?n, errores de renderizado y notas de inspecci?n quedan conservados. No se modifican c?digo de producci?n, agente, skills ni tests. No se generan im?genes por IA, se instalan dependencias ni se crean commits, ramas o tags.

Este informe no autoriza una fase posterior ni aprueba funcionalmente al agente.

Comprobaci?n final ejecutada: 941 originales sin cambios; seis copias BASIC id?nticas; baseline y ZIP intactos; rama, HEAD, ?ndice y referencias sin cambios. Los ?nicos nuevos archivos Git pertenecen al directorio autorizado. Los ?rboles ignorados no se han inventariado exhaustivamente.
