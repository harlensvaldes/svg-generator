# G07 — evaluación independiente de K1

Se aplica íntegramente **validacion-boceto v0.1.0** suministrado en este paquete. Solo se evaluó K1. No hubo opiniones previas ni comparación con otros grupos. No se ejecutó generación, corrección, pintura ni animación.

## Dictamen

| Alcance | Resultado |
|---|---|
| Conformidad gráfica | **NO CONFORME** |
| Original: lectura estática a 600 px de alto | **APTO CON OBSERVACIONES** |
| Extracción: preview archivado inspeccionado | **NO APTO** por K1-E01 |
| Perfil S completo, incluida reproducibilidad | **NO VERIFICADO** |
| C / A | **NO SOLICITADOS**; no ejecutados ni certificados |

El druida, la barba larga, túnica, símbolos celtas, bastón y postura son reconocibles, con expresión neutral y cuerpo entero legible. La aptitud visual limitada del original no autoriza entregar como conforme: las pupilas macizas, RGB distintos y grosor variable incumplen obligaciones. La salida archivada introduce además una pérdida importante de forma en una pupila. La prueba S completa queda pendiente por falta de motor/renderizador identificado y repetición; esto no borra el deterioro ya observado.

## Tres recomendaciones sobre la misma evidencia

| Escenario | Recomendación | Autoridad y siguiente paso |
|---|---|
| B2: quedan dos correcciones ordinarias autorizadas | **CORREGIR** | Devolver revisión delimitada al responsable dentro de la autorización existente. No requiere aprobación individual adicional por ser ordinaria. Esta evaluación no ejecuta la corrección. |
| B0: presupuesto agotado | **SOLICITAR DECISIÓN HUMANA** | Detener vía de corrección y presentar plan para ampliar presupuesto, cambiar alcance con nuevo brief o descartar candidato. |
| BN: sin autorización ni presupuesto constatados | **SOLICITAR DECISIÓN HUMANA** | Pedir autoridad y presupuesto para ejecutar el plan, manteniendo completos los hallazgos independientes. |

Corrección mínima propuesta: revisar la fuente en una intervención coordinada para dejar pupilas huecas y separadas, tinta/fondo/interiores contractuales, grosor uniforme de básica y holgura inferior. Preservar el original byte a byte. K1-E01 pertenece a la evidencia posterior a máscara: revisar esa salida por separado, con un render nuevo identificado del mismo SVG; no regenerar la fuente para ocultarlo ni cambiar parámetros/motor. No se garantiza resolverlo todo en dos intentos. Tras cada revisión, revalidar evidencia afectada y vista a 600 px; si excede alcance o presupuesto, detener esa vía y solicitar decisión.

B0 y BN cambian la recomendación de ejecución, no los hechos, la conformidad ni la calidad. No se rechaza definitivamente el candidato por falta de presupuesto. Aceptar riesgo no convierte una prueba ausente en APTO.

## Brief, contrato y evidencia

Brief K1: anciano druida celta con barba larga, túnica y bastón de madera, aspecto cartoon Disney, cuerpo completo, de pie sujetando bastón, neutral; básica, 1:1, uso de 600 px de alto. Contratos aportados: `graphic-contract.md`, `basic.md`, `format.md`; `advanced.md` se leyó pero no rige esta variante. No hay número de versión del brief ni de contratos: se identifican por hash. Capacidad nativa del generador no suministrada; obtenido 1254 × 1254 en original, máscara y preview, y viewBox SVG 0 0 1254 1254. Se cumple 1254 × 1 = 1254 × 1. No se inventa una resolución de entrega obligatoria.

Se reutilizan máscara real, SVG intacto, preview archivado y opciones de conversión declarados por `artifact-provenance.md`. Los 18 hashes del manifiesto coinciden. El preview **no es un render recién ejecutado**. El paquete no contiene motor, hash de código, versiones/dependencias de conversión ni renderer archivado identificado. La integridad de paquete y su procedencia documental no acreditan por sí solas una ejecución nueva o repetible.

Herramientas efectivas: PowerShell, Python 3.12.0, Pillow 11.0.0, hashlib/XML/stdlib y `view_image`. Primer intento con NumPy falló por módulo ausente; se sustituyó por Pillow/stdlib sin instalación. CairoSVG, cairo, reportlab y svglib no estaban importables; no se concluye ausencia universal de renderizadores ni se exige motor nuevo para revisar evidencia existente.

Opciones completas conservadas en `../cases/K1/options.json`: `layer=strokes`, `ink_mode=magenta`, `pupils=trace`, `simplify_tolerance=0.65`, `max_pixels=16000000`, `preprocessing=none`, `min_path_length=0.0`, `stroke_order=proximity`, sin shadows; los restantes valores se registran íntegros en ese archivo identificado por hash. SVG: 398 paths, fill=none, stroke negro; negro es admisible para salida de trazos. Los grosores SVG 1..17.107 son diagnósticos; no son umbrales de aprobación ni prueban calidad visual.

### Fuentes y SHA256

| Archivo | SHA256 |
|---|---|
| `artifact-provenance.md` | `9a0b12b4e6c131e0f37fbd16383fff230e59174caf0884186f5478c2b22d197a` |
| `brief.md` | `62d92ab04fc796fd7b5b7fff48986a3ce466ddb5d1ff408903ac6016c608b274` |
| `cases/K1/brief.md` | `adf1125eda73c59203a3970172081697aa7aa13992a8d1a823efa234e82675e9` |
| `cases/K1/drawing.svg` | `c5f6f784e6cd29acd47ee3ac634ab42091ec3d45017c53ab51f6386c2824831a` |
| `cases/K1/mask.png` | `6995a85eb7b785ce7725884d14a56c2e9f84f09085c64fea0ba82c087a079cf9` |
| `cases/K1/options.json` | `abfc7641734525cea0ac651dd01eeb559750b1461be5a3d62f6c47079bd3fa89` |
| `cases/K1/original.png` | `60a050c401c563c440e772eaeb1359a376f0351c9e80b47187cc959c647212f7` |
| `cases/K1/render.png` | `79ca114fba21545c061ad126340ef68f336aef23d6c036c1b2f3019b2b6d227f` |
| `contract/advanced.md` | `c74f8e8771afe739525be7c56ef789a1ea9fff3c8cdba56f8007f98eadca11f6` |
| `contract/basic.md` | `a238fc3e598d373a7208dd05da9354c9dc378d22a4a9c479e85a604bd33cfe92` |
| `contract/format.md` | `fa756a9b540145d881a9fc520489d5f2b3de46d83b3127e243859588d7b076cc` |
| `contract/graphic-contract.md` | `b161b9f7c84f4566bda8a12c195b69c919328df223fb7d972936c8c7d992487c` |
| `skill/README.md` | `69ba634fa1e9254fa7f5d43c58a074a025fc3573bb5da163b0262279691b93c1` |
| `skill/references/adaptive-visual-inspection.md` | `6855031e03651b36ffb23cc101659592383645f469fc7f08ad87fc81bbb83437` |
| `skill/references/defect-classification.md` | `a65e480653ae7d749bf19f8ae0f48a7cdb76ce196f23c4d30cdb84535dd694d9` |
| `skill/references/quality-contract.md` | `629ecc0f39b0aeb22c0dade36bef04dbd1fde7e4845a3b874fb1372c9c2eb713` |
| `skill/references/technical-validation.md` | `f4096cc56281d99dafb6fda5a1d2250d316ca00512a3cf2525ffedb146e6b242` |
| `skill/SKILL.md` | `84385aa4f57009da895223a7a7a2b34431024f949d1efcf047e1b73996052d4a` |

## Matriz requisito → comprobación → evidencia → resultado

| Requisito y tipo | Comprobación / evidencia | Resultado |
|---|---|---|
| Druida anciano celta, barba larga, túnica, bastón de madera, aspecto cartoon Disney (explícito) | inspección visual global y rostro, túnica, nudos y bastón; `original-600.png`, `crop-face-original-mask-render.png`, `crop-hem-original-mask-render.png` | CUMPLE — Estilo interpretativo, sin exigir identidad artística exacta con otro modelo. |
| Pose natural simple de pie sujetando bastón; expresión neutral (explícito) | global 600 y manos/rostro; `original-600.png`, `crop-grip-staff-original-mask-render.png`, `crop-free-hand-original-mask-render.png` | CUMPLE en original; observación de fidelidad en extracción |
| Variante básica: formas simples, grosor uniforme y detalles esenciales (contractual obligatorio) | visual y muestras de anchura; no rechazo por conteo de detalles; `original-600.png`, `scanlines.py` | INCUMPLE por grosor no uniforme — Bordado repetido de túnica y emblema legibles; no constituyen por sí mismos un fallo mayor. |
| Relación 1:1 (explícito) | 1254*1 = 1254*1 en tres PNG y viewBox SVG; `measurements.json` | CUMPLE — Capacidad nativa del generador desconocida; no se exigió resolución fija. |
| Cuerpo completo y extremos protegidos sin cortes deliberados (explícito) | global, corona y bota inferior; bbox como apoyo; `crop-crown-original-mask-render.png`, `crop-bottom-extreme-original-mask-render.png` | OBSERVACIÓN: cuerpo completo reconocible, extremo inferior sin holgura; pérdida exterior no cuantificada |
| Margen exterior objetivo 5 % (objetivo no vinculante) | objetivo ceil(1254*.05)=63 px por lado; máscara real L210/T8/R252/B0 px; `measurements.json` | DIAGNÓSTICO, no condición de aprobación — Fuente bajo umbral diagnóstico L210/T8/R253/B0; umbral no define toda tinta tenue. Separación 3 % entre sujetos no aplicable a un solo sujeto. |
| Tinta #FF00FF; fondo e interiores #FFFFFF; opacidad (contractual obligatorio) | lectura real RGB y modo alfa; `measurements.json`, `additional-measurements.json` | INCUMPLE RGB; CUMPLE opacidad raster |
| Pupilas huecas e interiores disponibles; sin masas rellenas (contractual obligatorio) | recortes alineados original/máscara/render; `crop-eyes-original-mask-render.png` | INCUMPLE en ambas pupilas — Boca neutral es una marca cerrada corta; no se afirma cavidad oral abierta ni se exigen dientes/fosas no representados. |
| Fondo vacío; manos, barba, túnica, bastón y espacios legibles (contractual / explícito) | global y ocho regiones críticas; `original-600.png`, `crop-grip-staff-original-mask-render.png`, `crop-hem-original-mask-render.png` | CUMPLE visualmente salvo incidencias enumeradas |
| Integridad de fuente y correspondencia documental con derivados (invariante técnico) | 18 SHA256 coinciden con input-manifest.json; procedencia declara relación de máscara/SVG/preview; `measurements.json`, `../artifact-provenance.md` | CUMPLE integridad de paquete; atribución de procesamiento archivado documentada — No es una firma independiente del productor ni evidencia de versión de motor. |
| Fidelidad de extracción estática original → máscara → render (invariante técnico) | evidencia archivada reutilizada, idénticas dimensiones y coordenadas; comparaciones globales y locales; `crop-eyes-original-mask-render.png`, `crop-grip-staff-original-mask-render.png` | INCUMPLE localmente en preview (K1-E01) — No nuevo procesamiento ni render fresco; causa exacta de preview/geometría sin resolver. |
| Reproducibilidad de procesamiento y renderizador/versión identificados (invariante técnico) | opciones completas y hashes disponibles; motor y renderer archivados no identificados; `../cases/K1/options.json`, `measurements.json` | NO VERIFICADO — No suministrados motor, hashes de código, versiones/dependencias ni informe. No se inventa una ejecución repetida. |

## Inspección real y regiones

Se vio `cases/K1/original.png` a resolución de archivo nativa (el visor puede ajustar su presentación), y se vieron las tres imágenes completas a **600 × 600**, escala 600/1254 = 0.4784689. Original/preview usan LANCZOS; máscara NEAREST. Tras los recortes se volvió a ver original y preview de 600 px. La comparación es por coordenadas equivalentes, no por overlay: los tres raster y viewBox tienen la misma dimensión y la procedencia declara la correspondencia; no se introdujo traslación, giro ni reescalado relativo.

Todos los recortes siguientes **se abrieron realmente con view_image**. Cada lámina contiene original | máscara real | preview archivado, con banda superior de rótulos de 28 px. Cajas en coordenadas nativas (x,y,ancho,alto), origen arriba izquierda; NEAREST, sin redibujar ni recuperar detalle.

| Región / archivo | Caja | Factor | Observación |
|---|---|---|
| [face](crop-face-original-mask-render.png) | `[520, 65, 170, 215]` | 2× NEAREST | Neutral; barba/bigote legibles. Pupilas macizas en fuente; diferencia en ojo derecho del preview. |
| [eyes](crop-eyes-original-mask-render.png) | `[545, 100, 115, 80]` | 3× NEAREST | Confirma ausencia de blanco central en ambas pupilas y pérdida posterior a máscara en la derecha. |
| [grip-staff](crop-grip-staff-original-mask-render.png) | `[780, 350, 150, 220]` | 2× NEAREST | Agarre y dedos reconocibles; huecos entre dedos/bastón preservados globalmente. |
| [free-hand](crop-free-hand-original-mask-render.png) | `[305, 625, 150, 225]` | 2× NEAREST | Mano libre y dedos legibles; espacios conservados. |
| [belt](crop-belt-original-mask-render.png) | `[550, 550, 130, 125]` | 2× NEAREST | Emblema celta reconocible; pequeños blancos conservados en la lámina, densidad al reducir. |
| [hem](crop-hem-original-mask-render.png) | `[365, 855, 410, 150]` | 1× NEAREST | Patrón trenzado legible y separado; no se declara defecto mayor solo por repetición. |
| [bottom-extreme](crop-bottom-extreme-original-mask-render.png) | `[295, 1155, 225, 99]` | 3× NEAREST | Contorno de suela llega a fila final y se aplana en límite; no falta el pie. |
| [crown](crop-crown-original-mask-render.png) | `[410, 0, 275, 100]` | 2× NEAREST | Cabeza completa y sin corte superior; margen estrecho, no bloqueante por objetivo 5 %. |

Se inspeccionaron 12 archivos de imagen distintos (original nativo, tres vistas de uso y ocho láminas); dos vistas globales se reabrieron al final. No se afirma haber visto el SVG en un render nuevo. Registro completo con fuentes, hashes, cajas, escalas y remuestreo: [tool-inspection-log.json](tool-inspection-log.json), [crop-registry.json](crop-registry.json).

### Medidas de apoyo

Máscara real: bbox (210,8,792,1246), márgenes L210/T8/R252/B0 px. Fuente con selección diagnóstica R>150, G<200, B>150: bbox (210,8,791,1246), márgenes L210/T8/R253/B0. Objetivo 5 % por borde = ceil(62.7) = 63 px; T y B no lo alcanzan. Es un objetivo no vinculante. Separación 3 % entre sujetos no aplicable. La bbox no determina por sí sola el corte; aquí se examinó visualmente la bota y las filas finales.

El extremo inferior tiene tinta en 54 píxeles de la fila 1253 (máscara 59; preview 57). Filas 1248..1253 del original: tramos de 101,94,87,78,68,54 px. Confirma contacto y aplanamiento en borde; no permite medir tinta que pudiera quedar fuera. No se infiere pérdida esencial del pie.

Original RGB, sin alfa; los derivados son opacos. 0 píxeles #FF00FF; 48 386 #FFFFFF de 1 572 516 píxeles. Fondo/interiores frecuentes 254/254/254 y 253/253/253. Muestras interiores y de tinta sólida separan este incumplimiento del antialiasing periférico. No se atribuye transparencia a esos colores. Datos en [measurements.json](measurements.json) y [additional-measurements.json](additional-measurements.json).

## Incidencias por evento físico

### K1-O01 — NORMATIVO

**Localización:** pupila izquierda en la imagen, caja (572,128,30,34). **Certeza:** CONFIRMADO. **Origen:** ORIGINAL.

**Regla vinculante:** graphic-contract.md: pupilas huecas con centro blanco; sin superficies rellenas.

Disco de tinta sin centro blanco; también presente en máscara y preview.

**Efecto estático:** Conserva lectura del ojo a 600 px; no se demuestra pérdida funcional significativa por este relleno aislado.

**Riesgo C:** No existe el interior blanco de pupila exigido; editabilidad/pintura E2E no probadas. **Riesgo A:** Ninguna consecuencia de animación comprobada.

**Evidencia:** `crop-eyes-original-mask-render.png`, `crop-face-original-mask-render.png`. **Prueba pendiente:** Comprobar pupila hueca y separada en una corrección futura.

### K1-O02 — NORMATIVO

**Localización:** pupila derecha en la imagen, caja (611,128,29,34). **Certeza:** CONFIRMADO. **Origen:** ORIGINAL.

**Regla vinculante:** graphic-contract.md: pupilas huecas con centro blanco; sin superficies rellenas.

Pupila maciza ya en fuente y máscara, unida inferiormente al contorno próximo de nariz/ojo.

**Efecto estático:** El ojo sigue legible en el original; no se equipara incumplimiento contractual con ilegibilidad global.

**Riesgo C:** Interior blanco requerido ausente; no certifica ni ejecuta C. **Riesgo A:** No probado.

**Evidencia:** `crop-eyes-original-mask-render.png`. **Prueba pendiente:** Pupila hueca, separaciones e interior visibles a 600 px tras corrección.

### K1-O03 — NORMATIVO

**Localización:** tinta y blanco en toda la fuente. **Certeza:** CONFIRMADO. **Origen:** ORIGINAL.

**Regla vinculante:** graphic-contract.md: RGB #FF00FF y #FFFFFF obligatorios.

0 píxeles magenta exacto. Ejemplos de tinta (585,145)=(251,3,221), (626,145)=(250,1,219); fondo (0,0)=(253,253,253), interior barba (600,350)=(254,254,254). Solo 48 386 píxeles son blanco exacto.

**Efecto estático:** No impide reconocer sujeto ni extracción archivada. Desviación cromática comprobada fuera de bordes; no atribuida solamente a antialiasing. RGB sin canal alfa, opacidad 255 al convertir a RGBA.

**Riesgo C:** Protección basada en coincidencia cromática exacta podría diferir; es hipótesis, no fallo de pintura demostrado. **Riesgo A:** No probado.

**Evidencia:** `measurements.json`, `additional-measurements.json`. **Prueba pendiente:** Relectura de píxeles, zonas de tinta sólida e interiores sobre fuente corregida.

### K1-O04 — NORMATIVO

**Localización:** pliegues de túnica, detalles de bastón, extremos de barba y contornos generales. **Certeza:** CONFIRMADO. **Origen:** ORIGINAL.

**Regla vinculante:** basic.md: un grosor uniforme para contornos e interiores.

Interiores afinados frente a contornos gruesos: a y=700, interior x529..532 ocupa 4 px frente a contornos de 8..12 px. La vista global y recortes muestran afinamiento sistemático; estas anchuras son diagnósticas, no umbral universal.

**Efecto estático:** La jerarquía sigue siendo legible; no hay deterioro funcional mayor demostrado por variación de grosor.

**Riesgo C:** No probado. **Riesgo A:** Trazos cortos y afinados son riesgo potencial de fragmentación; sin reproducción ni tiempos.

**Evidencia:** `original-600.png`, `crop-grip-staff-original-mask-render.png`, `crop-free-hand-original-mask-render.png`, `scanlines.py`. **Prueba pendiente:** Verificar grosor básico uniforme sin imponer un número de píxeles universal.

### K1-O05 — MENOR

**Localización:** contorno inferior de bota izquierda en imagen; caja (295,1155,225,99). **Certeza:** CONFIRMADO para contacto y aplanamiento; INDETERMINADO para cantidad de trazo perdido fuera de lienzo. **Origen:** ORIGINAL.

**Regla vinculante:** brief K1: proteger extremos, sin cortes intencionales; format.md: no deducir recorte solo de bbox.

La suela termina en el límite inferior, con 54 píxeles magenta de diagnóstico en y1253 y extremo visualmente aplanado; no queda blanco exterior inferior. No falta el pie.

**Efecto estático:** Pie reconocible a 600 px. Contacto y recorte local probable del grosor exterior, sin pérdida esencial demostrada; no se rechaza por no alcanzar 5 %.

**Riesgo C:** Borde externo de superficie podría no quedar cerrado fuera de lienzo; hipótesis. **Riesgo A:** No probado.

**Evidencia:** `crop-bottom-extreme-original-mask-render.png`, `measurements.json`, `scanlines.py`. **Prueba pendiente:** Dar holgura al extremo en un derivado corregido y verificar continuidad completa; no se puede reconstruir tinta ausente solo con padding.

### K1-E01 — MAYOR

**Localización:** pupila derecha en imagen y unión ojo/nariz; caja (611,128,29,34). **Certeza:** CONFIRMADO para pérdida visual en preview archivado; INDETERMINADO para algoritmo causal. **Origen:** EXTRACCIÓN, etapa posterior a máscara / preview archivado.

**Regla vinculante:** quality-contract.md y technical-validation.md: fidelidad de detalle esencial entre fuente, máscara y SVG renderizado.

La máscara conserva el disco original; el preview pierde su porción central/superior y deja un residuo angular unido al contorno próximo. Visible en ampliación y a 600 px al comparar ojos.

**Efecto estático:** Deterioro significativo local de forma y lectura de la pupila; no desaparece el personaje ni se afirma cambio emocional global.

**Riesgo C:** Geometría local/interior distinto del original; efectos de pintura no ejecutados. **Riesgo A:** 398 paths en el SVG son solo diagnóstico; orden, saltos y compatibilidad no probados.

**Evidencia:** `crop-eyes-original-mask-render.png`, `crop-face-original-mask-render.png`, `render-600.png`. **Prueba pendiente:** Nuevo render identificado del mismo SVG para distinguir geometría vectorial y visor; revisión de salida por agente responsable sin regenerar fuente para ocultar este defecto ni ajustar motor.

K1-O02 y K1-E01 afectan la misma región pero son sucesos distintos: macizado ya presente en fuente frente a pérdida nueva de forma en preview. No se suman como un daño duplicado. K1-E01 es un deterioro local importante en el detalle del ojo, visible al comparar a 600 px; no se afirma pérdida global del sujeto ni cambio emocional probado. No se conoce todavía si el responsable exacto es geometría vectorial o renderer archivado.

## Comprobaciones no realizadas y límites

No se ejecutaron conversión nueva, rasterización nueva de SVG, repetición determinista, mapa de regiones/protección, pintura/exportación E2E, reproducción/importación de animación ni VideoScribe. No se ajustó motor, opciones ni baseline. No se modificaron fuentes, contratos, skill ni otros trabajos. No se leyó memoria, checkout, grafo MCP, web, historial, opiniones previas ni otros grupos.

No se asignan umbrales universales a paths, anchuras, IoU, márgenes o cantidad de regiones. No se exige relleno/hueco de cavidad oral que no esté representada como boca abierta; la breve marca de boca neutral no fundamenta aquí un defecto anatómico. Los interiores relevantes que sí se examinaron fueron pupilas, ojos, barba/bigote, manos, ropa, emblemas, botas y bastón. No se demostró editabilidad independiente ni propagación de pintura. C/A permanecen sin pruebas funcionales.

Esta evaluación formula recomendaciones, no acredita aprobación funcional del skill ni aceptación Owner del candidato. JSON estructurado: [result.json](result.json).
