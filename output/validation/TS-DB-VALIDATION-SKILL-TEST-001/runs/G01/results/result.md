# G01 ? Evaluaci?n con validacion-boceto v0.1.0

Los dos casos requieren **CORREGIR** antes de entregar como conformes: tienen pupilas rellenas, tinta/fondo distintos de los RGB obligatorios y un acabado con l?neas interiores afinadas frente al grosor b?sico uniforme. La utilidad visual est?tica observada es **APTO CON OBSERVACIONES** en el original y en la salida archivada; esto no acredita el perfil S completo. **S completo: NO VERIFICADO**, por falta de motor/versiones/dependencias y comprobaci?n de reproducibilidad. C y A: **NO SOLICITADOS; NO VERIFICADOS**.

No hay rechazo funcional autom?tico por desviaci?n crom?tica o por no alcanzar 5 % de margen. Las reglas gr?ficas de entrega s? son vinculantes: la reconocibilidad no elimina esos incumplimientos. No se declaran defectos cr?ticos ni mayores a partir de ampliaciones solamente.

## Alcance, fuentes y herramientas

Se leyeron ?ntegros SKILL.md, README y las cuatro referencias del skill del paquete, brief general, ambos briefs, los cuatro archivos contractuales, procedencia t?cnica, manifiesto y opciones completas. El contrato avanzado fue le?do pero no aplicado: ambos briefs piden basic. ?nicas fuentes: este G01 y herramientas aplicadas a sus archivos. No se consultaron memoria, otros skills, repositorio, grafo MCP, web, historial ni otros grupos.

Identificaci?n por SHA-256: todos los archivos del manifiesto coinciden; hashes individuales en [result.json](result.json) y [measurements.json](measurements.json). Cada registro de [inspection-log.json](inspection-log.json) contiene fuente/hash, caja, escala, remuestreo y observaci?n. Los dict?menes individuales se guardaron en K1-individual.json y K2-individual.json antes de redactar la comparaci?n.

Herramientas ejecutadas: PowerShell para inventario y lectura; Python 3.12.0 y Pillow 11.0.0 para hashes, dimensiones, p?xeles y derivados deterministas; ElementTree para parsear SVG; view_image para visi?n. NumPy no est? instalado: un intento de importaci?n fall? y se sustituy? por Pillow. CairoSVG no est? disponible (find_spec); no se ejecut?. No se instal? software. El registro operativo est? en [tool-log.md](tool-log.md).

Cada fuente, m?scara y preview mide 1254 ? 1254; viewBox SVG 0 0 1254 1254. La comparaci?n emple? coordenadas id?nticas, sin desplazamiento, overlay ni deformaci?n. Los paneles de uso muestran cada etapa a **600 ? 600**, factor 600/1254, LANCZOS; todos los recortes usan NEAREST a 2?, 3? o 4?. Las etiquetas se a?adieron fuera del recorte, sobre una banda blanca de 24 px. Los originales se conservaron.

Procedencia reutilizada: mask.png es la m?scara real archivada; drawing.svg es el SVG sin alterar; render.png es su preview archivado, seg?n artifact-provenance.md. Se inspeccion? ese preview; no se hizo una nueva extracci?n ni un render. La correspondencia es documental y por hashes/dimensiones: no equivale a haber reconstruido la ejecuci?n original ni a conocer su motor/renderizador.

Opciones reutilizadas: opciones completas por caso en options.json (mismo SHA-256); layer=strokes, ink_mode=magenta, preprocessing=none, pupils=trace, simplify_tolerance=0.65, min_path_length=0.0, stroke_order=proximity, shadows=false; opciones de grosor/color/threshold son null. No se alter? configuraci?n. 398 paths en K1 y 392 en K2 son diagn?sticos; su cantidad no es un umbral de calidad. La salida negra prevista de trazos no se cuenta como incumplimiento de la tinta del original.

## K1 ? Resultado individual

**Conformidad gr?fica: NO CONFORME. Original: APTO CON OBSERVACIONES. Extracci?n visual archivada: APTO CON OBSERVACIONES. S completo: NO VERIFICADO. Recomendaci?n: CORREGIR.**

Anciano druida caricaturesco, barba larga, t?nica, signos celtas y bast?n de madera reconocibles. Pose simple de pie y agarre claros. A 600 px se conserva la expresi?n neutral. Las diferencias de interpretaci?n art?stica no se consideran errores.

Dimensiones: 1254 ? 1254; 1254?1 = 1254?1, formato 1:1 exacto. Capacidad nativa del generador: desconocida; no se infiere del resultado. Fuente RGB, opaca. M?rgenes diagn?sticos L/T/R/B: **[210, 8, 253, 0] px** ([16.7464, 0.638, 20.1754, 0.0] %). Objetivo orientativo 5 %: 63 px por borde; no vinculante. No aplica separaci?n entre varios sujetos.

RGB: **0 p?xeles #FF00FF**. Fondo (0,0) = (253,253,253), exterior (100,600) = (254,254,253), interior de t?nica (600,800) = (254,254,253). Muestra de pupila [585, 145] = [251, 3, 221]. Estas muestras no se limitan a bordes antialiasados: el blanco y la tinta exactos no se cumplen. No se inventa una tolerancia crom?tica.

| Requisito | Comprobaci?n | Resultado |
|---|---|---|
| Druida anciano, barba larga, t?nica, bast?n de madera y aspecto caricaturesco Disney | Global native, 600 px, face, grip, belt/hem; Visual qualitative judgment; no single artistic template imposed. | CUMPLE |
| De pie en pose natural/simple, agarre visible y expresi?n neutral | Global 600, face, grip; Identidad, cuerpo de pie, bast?n, tunica y neutralidad reconocibles. La alteraci?n ocular es focal; no se demuestra cambio esencial de expresi?n. | CUMPLE |
| Formato 1:1 y opacidad | Pillow dimensions, alpha extrema; 1254x1254, source RGB opaque; alpha conversion 255 everywhere. | CUMPLE |
| Cuerpo completo y extremos protegidos | Global + crown/feet/grip; Dos botas y extremo inferior del bast?n legibles. La bota izquierda de la imagen toca el borde inferior; no se demuestra p?rdida esencial m?s all? del marco. Contacto inferior confirmado, p?rdida/continuaci?n fuera del marco indeterminada. | NO VERIFICADO |
| Pupilas huecas con centro blanco visible y separadas | Eyes x4 NEAREST and 600 px; Two solid pupil masses; no white interior; contours already contact adjacent outline in source. | INCUMPLE |
| Tinta #FF00FF y fondo/interiores #FFFFFF | Exact RGB inventory and non-edge pixel samples; 0 exact #FF00FF pixels; off-white background/interior samples. Not merely AA at contour edges. | INCUMPLE |
| Variante b?sica: grosor uniforme exterior/interior | Hand/belt, hem, face and full view; Thin tapering interior folds/beard/staff grooves compared with broader contours; no numeric tolerance invented. | INCUMPLE |
| Simplificaci?n reconocible, detalles esenciales legibles y sin sombreado | Full 600, hands, ornament; Celtic ornament remains readable, not a dense solid region. Repetition alone does not demonstrate major damage. | CUMPLE |
| M?rgenes 5 % y separaci?n 3 % | Measured bbox plus global composition; Margins L,T,R,B=[210, 8, 253, 0]; vertical target missed, not an automatic functional rejection; one subject. | OBSERVACION |
| Correspondencia documental original/m?scara/SVG/preview/configuraci?n | Manifest SHA256 + supplied provenance/options + dimensions/viewBox; All manifest hashes match. Provenance is supplied documentary evidence, not independently reconstructed conversion. | CUMPLE |
| Fidelidad de extracci?n est?tica observada | Original/real archived mask/archived preview aligned at 600 and local crops; Pupilas s?lidas ya en fuente y m?scara; la pupila derecha de la imagen pierde su volumen redondeado en preview y queda una cu?a unida al contorno. No p?rdida esencial de silueta/pose demostrada. | OBSERVACION |
| Reproducibilidad integral del procesamiento con mismo motor/dependencias | Inspect package inventory/provenance; No engine/code hash/version, dependencies or preview renderer/version supplied; no rerun performed. | NO VERIFICADO |

Incidencias (un ID por evento observado; coordenadas arriba izquierda):

- **K1-P-left ? NORMATIVO**. pupila izquierda de la imagen. Hecho: CONFIRMADO. Origen: ORIGINAL. Regla: graphic-contract.md HOLLOW SHAPES; basic.md hollow readable facial features; obligatoriedad: True. Pupila reconocible como acento s?lido, sin interior blanco disponible; no cambia de forma demostrada la neutralidad global. Evidencia: K1-eyes.png. Pendiente: Tras correcci?n: inspecci?n fuente y misma extracci?n en ojos a 600 y nativo.
- **K1-P-right ? NORMATIVO**. pupila derecha de la imagen. Hecho: CONFIRMADO. Origen: ORIGINAL. Regla: graphic-contract.md HOLLOW SHAPES; basic.md hollow readable facial features; obligatoriedad: True. Pupila reconocible como acento s?lido, sin interior blanco disponible; no cambia de forma demostrada la neutralidad global. Evidencia: K1-eyes.png. Pendiente: Tras correcci?n: inspecci?n fuente y misma extracci?n en ojos a 600 y nativo.
- **K1-PALETTE ? NORMATIVO**. Tinta y fondo/interiores de toda la fuente. Hecho: CONFIRMADO. Origen: ORIGINAL. Regla: graphic-contract.md INK AND BACKGROUND; obligatoriedad: True. No deterioro significativo de reconocimiento demostrado; incumple RGB obligatorios. Evidencia: measurements.json + color_check and samples in result.json. Pendiente: Nueva fuente: RGB exactos, separaci?n AA y blanco interior; reextracci?n con configuraci?n registrada.
- **K1-WIDTH ? NORMATIVO**. Pliegues de t?nica, barba y surcos del bast?n frente a contornos externos. Hecho: CONFIRMADO (visual). Origen: ORIGINAL. Regla: basic.md uniform stroke width; obligatoriedad: True. Jerarqu?a/taper visibles, pero detalle principal legible a 600 px; no deterioro mayor demostrado. Evidencia: K1-hand_belt.png, K1-face.png, K1-grip.png. Pendiente: Tras normalizaci?n de trazos: confirmar grosor uniforme visual y continuidad a escala de uso.
- **K1-EXT ? MENOR**. Pupila derecha de la imagen. Hecho: CONFIRMADO para diferencia visual; mecanismo geom?trico/renderizador INDETERMINADO. Origen: EXTRACCION (etapa posterior a m?scara observada en preview). Regla: technical-validation.md mask-to-render local fidelity; obligatoriedad: True. Pupilas s?lidas ya en fuente y m?scara; la pupila derecha de la imagen pierde su volumen redondeado en preview y queda una cu?a unida al contorno. Efecto peque?o/focal a 600 px; neutralidad e identidad conservadas en esta inspecci?n. No se clasifica MAYOR por aumento x4 solamente. Evidencia: K1-eyes.png, K1-use600.png. Pendiente: Despu?s de corregir las pupilas en la fuente, repetir misma conversi?n con versiones y verificar recuperaci?n local; si persiste, remitir diagn?stico de etapa sin modificar motor.
- **K1-FRAME ? INDETERMINADO**. Extremos superior/inferior. Hecho: CONFIRMADO para medidas; p?rdida de contenido INDETERMINADA. Origen: ORIGINAL. Regla: format.md experimental 5 percent target and brief protected extrema; obligatoriedad: 5% no vinculante; extremos protegidos s? vinculante. Dos botas y extremo inferior del bast?n legibles. La bota izquierda de la imagen toca el borde inferior; no se demuestra p?rdida esencial m?s all? del marco. Evidencia: K1-crown.png, K1-feet.png, measurements.json. Pendiente: K1: fuente o composici?n con aire inferior que permita comprobar contorno completo; no afirmar recorte esencial solo por bbox. K2: ninguna prueba obligatoria adicional de encuadre.

Las pupilas rellenas son hallazgos del original, no p?rdidas provocadas por la extracci?n. En K1 la deformaci?n adicional posterior a m?scara se distingue de ese incumplimiento previo; en K2 se conservan dos masas pupilares reconocibles. Con preview archivado solamente no se separa con certeza geometr?a vectorial y efecto del renderizador.

Superficies relevantes inspeccionadas: cara y ojos, pelo/barba, t?nica/capa, manos, hebilla/motivo celta, trenza del bajo, botas y bast?n. T?nica, capa, calzado, cabello y bast?n conservan interiores visualmente claros; no se han certificado como superficies editables independientes. Pupilas carecen de interior propio blanco. No se infiere boca abierta o dientes que el sujeto/brief no requieran. No se utilizaron mapas reconstruidos del SVG como protecci?n de la fuente.

Riesgos C: centros pupilares no disponibles y contornos pr?ximos pueden dificultar superficies, pero no se midieron permisos/conectividad ni se ejecut? pintura. Riesgos A: posibles efectos de fragmentaci?n, uniones y trazos cortos/gruesos; orden, saltos, duraci?n y compatibilidad no verificados. No se convierten en defectos E2E observados.

Correcciones recomendadas, dentro de las dos ordinarias permitidas; ninguna ejecutada:

1. Redibujar las pupilas como contornos huecos suficientemente grandes y separados de los contornos vecinos, con blanco visible a 600 px. Preservar mirada y expresi?n. Revalidar: source RGB/hollow regions, same-options extraction, eyes mask/preview and full 600.
2. Normalizar el acabado t?cnico en una revisi?n: tinta #FF00FF, fondo/interiores #FFFFFF y grosor uniforme de l?neas b?sicas; conservar motivos legibles. En K1 disponer aire inferior para verificar la bota completa sin cortar tinta existente. Revalidar: RGB and alpha, stroke uniformity, dimensions and margins/extrema, all affected extraction stages.

No se recomienda cambiar el motor para ocultar p?rdidas ni uniformar las decisiones art?sticas entre candidatos. Si el diagn?stico persiste tras una fuente corregida, corresponde remitir evidencia de etapa al responsable; no es autorizaci?n para modificarlo.

Vistas cr?ticas realmente inspeccionadas:

| Panel | Caja original (x,y,w,h) | Factor / remuestreo | Observaci?n |
|---|---|---|---|
| [K1-eyes.png](K1-eyes.png) | [535, 100, 135, 85] | 4? / NEAREST | Pupilas s?lidas ya en fuente y m?scara; la pupila derecha de la imagen pierde su volumen redondeado en preview y queda una cu?a unida al contorno. |
| [K1-face.png](K1-face.png) | [500, 45, 230, 260] | 2? / NEAREST | Barba larga, nariz, ojos y expresi?n neutral legibles; el peque?o acento de boca cerrada no prueba una cavidad bucal abierta. |
| [K1-grip.png](K1-grip.png) | [745, 345, 190, 340] | 2? / NEAREST | Mano y bast?n distinguibles; el hueco estrecho manga/bast?n se estrecha localmente y aparecen peque?as uniones/irregularidades del preview. |
| [K1-hand_belt.png](K1-hand_belt.png) | [300, 535, 425, 315] | 2? / NEAREST | Mano ca?da y medall?n celta legibles; vac?os peque?os del nudo algo deformados, sin p?rdida del motivo a 600 px. |
| [K1-hem.png](K1-hem.png) | [355, 850, 430, 165] | 2? / NEAREST | Trenza celta con huecos perceptibles conservados; no se observa desaparici?n del motivo en salida. |
| [K1-feet.png](K1-feet.png) | [295, 1030, 560, 224] | 2? / NEAREST | Dos botas y extremo inferior del bast?n legibles. La bota izquierda de la imagen toca el borde inferior; no se demuestra p?rdida esencial m?s all? del marco. |
| [K1-crown.png](K1-crown.png) | [425, 0, 265, 90] | 3? / NEAREST | Cabeza contenida con margen peque?o; mechones y contorno superior conservados. |
| [K1-use600.png](K1-use600.png) | [0, 0, 1254, 1254] | 0.478469? / LANCZOS | Identidad, cuerpo de pie, bast?n, tunica y neutralidad reconocibles. La alteraci?n ocular es focal; no se demuestra cambio esencial de expresi?n. |

Cada panel contiene original / m?scara / preview, todos vistos. Adem?s se vieron directamente los tres archivos nativos del caso. Las im?genes de gran ancho pueden mostrarse reducidas por la interfaz; el juicio global a 600 px se hizo sobre los paneles producidos a esa escala, con ampliaciones nativas para aclarar el detalle.

## K2 ? Resultado individual

**Conformidad gr?fica: NO CONFORME. Original: APTO CON OBSERVACIONES. Extracci?n visual archivada: APTO CON OBSERVACIONES. S completo: NO VERIFICADO. Recomendaci?n: CORREGIR.**

Anciano druida caricaturesco, barba larga, t?nica, signos celtas y bast?n de madera reconocibles. Pose simple de pie y agarre claros. A 600 px se conserva la expresi?n neutral. Las diferencias de interpretaci?n art?stica no se consideran errores.

Dimensiones: 1254 ? 1254; 1254?1 = 1254?1, formato 1:1 exacto. Capacidad nativa del generador: desconocida; no se infiere del resultado. Fuente RGB, opaca. M?rgenes diagn?sticos L/T/R/B: **[217, 13, 224, 7] px** ([17.3046, 1.0367, 17.8628, 0.5582] %). Objetivo orientativo 5 %: 63 px por borde; no vinculante. No aplica separaci?n entre varios sujetos.

RGB: **0 p?xeles #FF00FF**. Fondo (0,0) = (253,253,253), exterior (100,600) = (254,254,253), interior de t?nica (600,800) = (254,254,253). Muestra de pupila [594, 165] = [253, 2, 221]. Estas muestras no se limitan a bordes antialiasados: el blanco y la tinta exactos no se cumplen. No se inventa una tolerancia crom?tica.

| Requisito | Comprobaci?n | Resultado |
|---|---|---|
| Druida anciano, barba larga, t?nica, bast?n de madera y aspecto caricaturesco Disney | Global native, 600 px, face, grip, belt/hem; Visual qualitative judgment; no single artistic template imposed. | CUMPLE |
| De pie en pose natural/simple, agarre visible y expresi?n neutral | Global 600, face, grip; Lectura global adecuada: anciano druida de pie, t?nica, barba y bast?n con expresi?n neutral. | CUMPLE |
| Formato 1:1 y opacidad | Pillow dimensions, alpha extrema; 1254x1254, source RGB opaque; alpha conversion 255 everywhere. | CUMPLE |
| Cuerpo completo y extremos protegidos | Global + crown/feet/grip; Botas y punta del bast?n dentro del lienzo; banda blanca inferior visible. | CUMPLE |
| Pupilas huecas con centro blanco visible y separadas | Eyes x4 NEAREST and 600 px; Two solid pupil masses; no white interior; contours already contact adjacent outline in source. | INCUMPLE |
| Tinta #FF00FF y fondo/interiores #FFFFFF | Exact RGB inventory and non-edge pixel samples; 0 exact #FF00FF pixels; off-white background/interior samples. Not merely AA at contour edges. | INCUMPLE |
| Variante b?sica: grosor uniforme exterior/interior | Hand/belt, hem, face and full view; Thin tapering interior folds/beard/staff grooves compared with broader contours; no numeric tolerance invented. | INCUMPLE |
| Simplificaci?n reconocible, detalles esenciales legibles y sin sombreado | Full 600, hands, ornament; Celtic ornament remains readable, not a dense solid region. Repetition alone does not demonstrate major damage. | CUMPLE |
| M?rgenes 5 % y separaci?n 3 % | Measured bbox plus global composition; Margins L,T,R,B=[217, 13, 224, 7]; vertical target missed, not an automatic functional rejection; one subject. | OBSERVACION |
| Correspondencia documental original/m?scara/SVG/preview/configuraci?n | Manifest SHA256 + supplied provenance/options + dimensions/viewBox; All manifest hashes match. Provenance is supplied documentary evidence, not independently reconstructed conversion. | CUMPLE |
| Fidelidad de extracci?n est?tica observada | Original/real archived mask/archived preview aligned at 600 and local crops; Pupilas s?lidas y pr?ximas/unidas al contorno ya en fuente; preview conserva dos masas reconocibles, con deformaci?n local. No p?rdida esencial de silueta/pose demostrada. | OBSERVACION |
| Reproducibilidad integral del procesamiento con mismo motor/dependencias | Inspect package inventory/provenance; No engine/code hash/version, dependencies or preview renderer/version supplied; no rerun performed. | NO VERIFICADO |

Incidencias (un ID por evento observado; coordenadas arriba izquierda):

- **K2-P-left ? NORMATIVO**. pupila izquierda de la imagen. Hecho: CONFIRMADO. Origen: ORIGINAL. Regla: graphic-contract.md HOLLOW SHAPES; basic.md hollow readable facial features; obligatoriedad: True. Pupila reconocible como acento s?lido, sin interior blanco disponible; no cambia de forma demostrada la neutralidad global. Evidencia: K2-eyes.png. Pendiente: Tras correcci?n: inspecci?n fuente y misma extracci?n en ojos a 600 y nativo.
- **K2-P-right ? NORMATIVO**. pupila derecha de la imagen. Hecho: CONFIRMADO. Origen: ORIGINAL. Regla: graphic-contract.md HOLLOW SHAPES; basic.md hollow readable facial features; obligatoriedad: True. Pupila reconocible como acento s?lido, sin interior blanco disponible; no cambia de forma demostrada la neutralidad global. Evidencia: K2-eyes.png. Pendiente: Tras correcci?n: inspecci?n fuente y misma extracci?n en ojos a 600 y nativo.
- **K2-PALETTE ? NORMATIVO**. Tinta y fondo/interiores de toda la fuente. Hecho: CONFIRMADO. Origen: ORIGINAL. Regla: graphic-contract.md INK AND BACKGROUND; obligatoriedad: True. No deterioro significativo de reconocimiento demostrado; incumple RGB obligatorios. Evidencia: measurements.json + color_check and samples in result.json. Pendiente: Nueva fuente: RGB exactos, separaci?n AA y blanco interior; reextracci?n con configuraci?n registrada.
- **K2-WIDTH ? NORMATIVO**. Pliegues de t?nica, barba y surcos del bast?n frente a contornos externos. Hecho: CONFIRMADO (visual). Origen: ORIGINAL. Regla: basic.md uniform stroke width; obligatoriedad: True. Jerarqu?a/taper visibles, pero detalle principal legible a 600 px; no deterioro mayor demostrado. Evidencia: K2-hand_belt.png, K2-face.png, K2-grip.png. Pendiente: Tras normalizaci?n de trazos: confirmar grosor uniforme visual y continuidad a escala de uso.
- **K2-EXT ? MENOR**. Pupilas y peque?as uniones de contornos. Hecho: CONFIRMADO para diferencia visual; mecanismo geom?trico/renderizador INDETERMINADO. Origen: EXTRACCION (etapa posterior a m?scara observada en preview). Regla: technical-validation.md mask-to-render local fidelity; obligatoriedad: True. Pupilas s?lidas y pr?ximas/unidas al contorno ya en fuente; preview conserva dos masas reconocibles, con deformaci?n local. Efecto peque?o/focal a 600 px; neutralidad e identidad conservadas en esta inspecci?n. No se clasifica MAYOR por aumento x4 solamente. Evidencia: K2-eyes.png, K2-use600.png. Pendiente: Despu?s de corregir las pupilas en la fuente, repetir misma conversi?n con versiones y verificar recuperaci?n local; si persiste, remitir diagn?stico de etapa sin modificar motor.
- **K2-FRAME ? MENOR**. Extremos superior/inferior. Hecho: CONFIRMADO. Origen: ORIGINAL. Regla: format.md experimental 5 percent target and brief protected extrema; obligatoriedad: 5% no vinculante; extremos protegidos s? vinculante. Botas y punta del bast?n dentro del lienzo; banda blanca inferior visible. Evidencia: K2-crown.png, K2-feet.png, measurements.json. Pendiente: K1: fuente o composici?n con aire inferior que permita comprobar contorno completo; no afirmar recorte esencial solo por bbox. K2: ninguna prueba obligatoria adicional de encuadre.

Las pupilas rellenas son hallazgos del original, no p?rdidas provocadas por la extracci?n. En K1 la deformaci?n adicional posterior a m?scara se distingue de ese incumplimiento previo; en K2 se conservan dos masas pupilares reconocibles. Con preview archivado solamente no se separa con certeza geometr?a vectorial y efecto del renderizador.

Superficies relevantes inspeccionadas: cara y ojos, pelo/barba, t?nica/capa, manos, hebilla/motivo celta, trenza del bajo, botas y bast?n. T?nica, capa, calzado, cabello y bast?n conservan interiores visualmente claros; no se han certificado como superficies editables independientes. Pupilas carecen de interior propio blanco. No se infiere boca abierta o dientes que el sujeto/brief no requieran. No se utilizaron mapas reconstruidos del SVG como protecci?n de la fuente.

Riesgos C: centros pupilares no disponibles y contornos pr?ximos pueden dificultar superficies, pero no se midieron permisos/conectividad ni se ejecut? pintura. Riesgos A: posibles efectos de fragmentaci?n, uniones y trazos cortos/gruesos; orden, saltos, duraci?n y compatibilidad no verificados. No se convierten en defectos E2E observados.

Correcciones recomendadas, dentro de las dos ordinarias permitidas; ninguna ejecutada:

1. Redibujar las pupilas como contornos huecos suficientemente grandes y separados de los contornos vecinos, con blanco visible a 600 px. Preservar mirada y expresi?n. Revalidar: source RGB/hollow regions, same-options extraction, eyes mask/preview and full 600.
2. Normalizar el acabado t?cnico en una revisi?n: tinta #FF00FF, fondo/interiores #FFFFFF y grosor uniforme de l?neas b?sicas; conservar motivos legibles. En K1 disponer aire inferior para verificar la bota completa sin cortar tinta existente. Revalidar: RGB and alpha, stroke uniformity, dimensions and margins/extrema, all affected extraction stages.

No se recomienda cambiar el motor para ocultar p?rdidas ni uniformar las decisiones art?sticas entre candidatos. Si el diagn?stico persiste tras una fuente corregida, corresponde remitir evidencia de etapa al responsable; no es autorizaci?n para modificarlo.

Vistas cr?ticas realmente inspeccionadas:

| Panel | Caja original (x,y,w,h) | Factor / remuestreo | Observaci?n |
|---|---|---|---|
| [K2-eyes.png](K2-eyes.png) | [545, 115, 145, 85] | 4? / NEAREST | Pupilas s?lidas y pr?ximas/unidas al contorno ya en fuente; preview conserva dos masas reconocibles, con deformaci?n local. |
| [K2-face.png](K2-face.png) | [500, 55, 235, 285] | 2? / NEAREST | Rostro de anciano caricaturesco y barba larga legibles. La boca queda cubierta por bigote/barba; no se exige inventar dientes o una cavidad abierta. |
| [K2-grip.png](K2-grip.png) | [755, 365, 205, 345] | 2? / NEAREST | Agarre y bast?n diferenciados; espacios de la manga y dedos conservan lectura. |
| [K2-hand_belt.png](K2-hand_belt.png) | [285, 595, 465, 310] | 2? / NEAREST | Mano y espirales celtas legibles; pliegues se afinan respecto a contornos externos. |
| [K2-hem.png](K2-hem.png) | [335, 875, 460, 155] | 2? / NEAREST | Trenza repetida legible y huecos conservados; no hay masa rellena general del borde. |
| [K2-feet.png](K2-feet.png) | [295, 1030, 590, 224] | 2? / NEAREST | Botas y punta del bast?n dentro del lienzo; banda blanca inferior visible. |
| [K2-crown.png](K2-crown.png) | [425, 0, 295, 105] | 3? / NEAREST | Cabeza completa dentro del lienzo; margen superior peque?o y continuidad principal conservada. |
| [K2-use600.png](K2-use600.png) | [0, 0, 1254, 1254] | 0.478469? / LANCZOS | Lectura global adecuada: anciano druida de pie, t?nica, barba y bast?n con expresi?n neutral. |

Cada panel contiene original / m?scara / preview, todos vistos. Adem?s se vieron directamente los tres archivos nativos del caso. Las im?genes de gran ancho pueden mostrarse reducidas por la interfaz; el juicio global a 600 px se hizo sobre los paneles producidos a esa escala, con ampliaciones nativas para aclarar el detalle.

## Comparaci?n posterior a los dos resultados individuales

Both recognizable and useful for inspected static reading, both contractually NO CONFORME and recommended CORREGIR.
K1 has clearer posterior-mask pupil deformation and bottom-border contact; K2 retains two more recognizable pupil masses and a visible bottom white strip.

K2 conserva mejor la forma reconocible de las pupilas en el preview; esa diferencia no cambia los incumplimientos contractuales comunes ni autoriza a entregar cualquiera como conforme. No se impone igualdad de barba, hebilla, expresi?n art?stica o decoraci?n. Ning?n promedio compensa una obligaci?n incumplida.

## Comprobaciones no ejecutadas y l?mites

- No se generaron ni corrigieron im?genes; no se alteraron skill, contratos, originales, motor o baseline.
- No se ejecut? conversi?n nueva, render nuevo, determinismo con mismo motor/dependencias ni equivalencia de un renderizador alternativo. Falta versi?n/hash de motor y versi?n/dependencias del preview. Parsear SVG no es renderizar.
- No se hicieron segmentaci?n ni mapas de permisos/protecci?n, prueba de pintura/exportaci?n E2E, animaci?n ni importaci?n VideoScribe. C/A no se declaran aptos.
- La bbox crom?tica es diagn?stica (R>200, G<128, B>200), no prueba exhaustiva de antialiasing o recorte. En K1 el borde inferior impide certificar protecci?n completa, pero no demuestra p?rdida esencial por s? solo.
- No se verific? de forma exhaustiva cada cierre de cada contorno. Inspecci?n y alcance limitados a vistas globales, regiones registradas y escala de 600 px.
- Las recomendaciones no cambian las decisiones: hace falta nueva evidencia tras corregir. La falta de prueba de reproducibilidad no se transforma en un fallo cr?tico del boceto ni se oculta como PASS.

Archivos de entrega: result.md, result.json, measurements.json, inspection-log.json, tool-log.md, registros individuales y 16 paneles diagn?sticos. El manifiesto de entrada se volvi? a verificar al cerrar; fuentes intactas seg?n SHA-256.
