# MAGENTA-GENERATIVE-TEST-001

Expediente TS-DB-MAGENTA-GENERATIVE-001 · 1 de diciembre de 2026 · Europe/Paris.

La batería ejecutó **12 llamadas iniciales y 19 correcciones: 31 llamadas, 29 imágenes conservadas y 2 bloqueos**. Hay **11 finales disponibles**: 6 PASS visual local y 5 FAIL visual; el Porsche básico no produjo imagen. Ninguno de los 29 candidatos contiene píxeles #FF00FF exactos. El detector tolerante y el motor existente sí procesaron los once finales disponibles, con reservas de fidelidad local.

La variante avanzada se ha generado y procesado por primera vez en este expediente. Se observa diferenciación entre variantes en las cinco parejas disponibles: mayor estructura interna, jerarquía visual y más paths en avanzada. Esto demuestra una diferenciación descriptiva en esta muestra, no conformidad universal ni superioridad de calidad. La avanzada conserva más fallos visuales finales. No se atribuyen las diferencias exclusivamente al skill o al aislamiento del agente.

## 1. Metodología y condiciones

Las cinco huellas del skill coinciden con MAGENTA-SKILL-TEST-001 antes de generar y permanecen intactas al cierre. Véanse [huellas iniciales](skill-hashes-before.json), [copia exacta del skill](skill-snapshot/SKILL.md) e [integridad final](integrity-final.json). La aceptación arquitectónica previa de 46/46 decisiones y 29/29 prompts se toma como antecedente de alcance textual; no se convierte en aceptación de imágenes.

Los criterios se fijaron **antes de la generación** en [methodology-before-generation.json](methodology-before-generation.json). Rúbrica: fidelidad al sujeto/estilo; encuadre/pose/expresión; tinta magenta; interiores blancos; ausencia de rellenos; pupilas/fosas huecas; boca/dientes/lengua; continuidad; márgenes/extremos; densidad/separación; uniformidad básica; jerarquía avanzada. PASS requiere superar los criterios visuales aplicables; FAIL registra un defecto observado; NO VERIFICADO identifica lo no inspeccionable y NO APLICA lo ausente. No se fijó un umbral numérico arbitrario para «margen generoso» ni para continuidad. La inspección no es una búsqueda exhaustiva de defectos subpíxel.

Se usaron tres agentes **default**, con `fork_turns=none`, dos sujetos por agente. Los registros de sesión acreditan gpt-6.1-sol, esfuerzo high, proveedor openai, CLI 0.171.0-alpha.13.2. No se seleccionó el agente dibujante-bocetos. Herramienta generativa: `image_gen.imagegen`, vía functions.exec. Parámetros expuestos: prompt, transparent_background, referenced_image_paths, num_last_images_to_include. Se enviaron prompts independientes, fondo opaco blanco, sin referencias; las correcciones fueron regeneraciones completas, no ediciones de un candidato. No hay modelo interno del generador, semilla, calidad, pasos o resolución configurables acreditados; no se infieren del nombre del modelo del agente. Resolución observada: 1254×1254.

Cada agente leyó trazostudio-magenta, common, la referencia de la variante seleccionada y validation; las instrucciones generales de generación no añadieron otro skill especializado de dibujo. No hay lecturas de formatos-boceto/SKILL.md ni dibujante-bocetos.toml en los registros auditados. Los catálogos generales y restricciones de plataforma son visibles por el entorno: no se afirma un vacío absoluto de contexto. Tampoco hubo un contexto nuevo por cada imagen; dentro de cada agente se compartió la experiencia de sus dos sujetos. [Entorno](environment.json) y [auditoría de lecturas/llamadas](isolation-audit.json).

Se recuperaron las peticiones originales en las líneas 110, 190, 272, 322, 389 y 442 de la sesión coordinadora identificada por la baseline; se eliminaron sólo las frases de coloreado, salvo la selección experimental básica/avanzada y formato 1:1 ordenados para esta batería. [Originales y procedencia](requests.json). Los defaults del skill resuelven cuerpo completo, postura natural y expresión neutra cuando la petición no concreta; rugido y perspectiva frontal de tres cuartos se conservan. No se importaron los añadidos del especialista de los prompts históricos. Por eso las poses/expresiones históricas resueltas pueden diferir, por ejemplo dálmata sentado y rana sonriente con escudo en baseline; no eran requisitos literales del usuario. Estos cambios impiden una comparación causal controlada del aislamiento.

## 2. Prompts exactos y conformidad de entrada

[PROMPTS-EXACTOS.md](PROMPTS-EXACTOS.md) contiene íntegros los 31 prompts; los JSON de argumentos y resultados están junto a cada candidato. [Auditoría raíz](prompt-audit-root.json): **31/31** conservan el bloque fijo común, sustituyen marcadores, contienen exclusivamente la variante seleccionada y no incorporan imágenes de referencia. Incluye **12 iniciales y 19 correcciones**. Las revisiones por sujeto acreditan la conservación de sujeto, estilo y parámetros de la petición. Las correcciones añaden sólo instrucciones para los defectos observados; no se cargó un nuevo skill.

No se observaron omisiones materiales del contrato común en los prompts enviados. Los defectos de tinta, huecos, márgenes y grosor descritos a continuación contradicen instrucciones presentes: se clasifican como incumplimientos **del resultado generativo**. Una plantilla conforme no garantiza que el generador cumpla. Las interpretaciones de defaults, variación de pose y sonrisa frente a neutral quedan documentadas como límites o desviaciones del resultado, sin convertirlas en defectos textuales del skill por inferencia.

## 3. Resultados finales y llamadas por petición

PASS y FAIL en esta tabla son exclusivamente visuales locales; la paleta exacta falla en todos los finales. El final seleccionado puede ser un candidato anterior al último intento.

| Sujeto | Básica | Avanzada | Llamadas básica / avanzada |
|---|---|---|---|
| DB-001 Pistolero | [PASS](DB-001/basic/candidate-02.png) | [FAIL](DB-001/advanced/candidate-03.png) | 2 / 3 |
| DB-002 Rana soldado romano | [PASS](DB-002/basic/candidate-02.png) | [PASS](DB-002/advanced/candidate-02.png) | 2 / 2 |
| DB-003 Perro dálmata | [PASS](DB-003/basic-correction-2.png) | [FAIL](DB-003/advanced-correction-1.png) | 3 / 3 |
| DB-004 León rugiendo | [PASS](DB-004/basic-correction-2.png) | [PASS](DB-004/advanced-correction-2.png) | 3 / 3 |
| DB-005 Porsche 911 | BLOQUEADO / sin imagen | [FAIL](DB-005/advanced/candidate-03.png) | 1 / 3 |
| DB-006 Druida celta anciano | [FAIL](DB-006/basic/candidate-02.png) | [FAIL](DB-006/advanced/candidate-02.png) | 3 / 3 |

[EVALUACION-CANDIDATOS.md](EVALUACION-CANDIDATOS.md) recoge los doce criterios individualmente para **cada uno de los 29 candidatos**, incluidos los descartados. Los seis `DB-xxx/assessment.json` conservan evaluaciones, llamadas y razones de selección. No se presentan bloqueos sin imagen como candidatos aprobados.

## 4. Comparaciones visuales y con baseline

![Baseline, básica y avanzada: sujetos 1–3](inspection/comparison-1.png)

![Baseline, básica y avanzada: sujetos 4–6](inspection/comparison-2.png)

| Sujeto | Básica frente a baseline | Básica frente a avanzada |
|---|---|---|
| Pistolero | Más margen vertical y ojos blancos en la nueva básica; la baseline tenía pupilas rellenas y margen 5/2 px. Cambian proporciones, equipo y expresión resuelta. | Avanzada añade pliegues, costuras y accesorios con jerarquía, pero reintroduce rellenos y margen 3/3 px. Diferenciada, de peor conformidad final. |
| Rana romana | Ambas reconocibles; nueva básica simplifica armadura, cierra boca y omite escudo. Baseline sonríe y lleva escudo, elementos no exigidos literalmente. Márgenes nuevos 134/99 frente 150/140 px: no mejora en todos los ejes. | Avanzada agrega placas, remaches y bandas separadas; jerarquía perceptible. Pareja más comparable de postura, ambas PASS visual local. |
| Dálmata | Nueva básica gana margen vertical y tiene cejas huecas. Cambia de sentado a de pie, cierra boca y añade bigotes estilizados: no es una réplica ni un ensayo con pose idéntica a baseline. | Avanzada tiene patas/garras y manchas más articuladas, aunque la separación estilística es menos limpia que en rana/druida; cejas sólidas y sonrisa residual incumplen. |
| León | Ambos conservan rugido, dientes y lengua; nueva básica tiene margen vertical mayor y cejas huecas. Persiste vulnerabilidad de puntas en extracción. | Avanzada articula melena, rostro y garras con jerarquía; básica simplifica patas/melena. Diferencia visible, sin garantía de mayor fidelidad del SVG. |
| Porsche | Nueva básica no disponible; comparación básica/baseline NO VERIFICADA. Baseline se conserva intacta. | Pareja NO VERIFICADA. La avanzada sola ofrece más ruedas, frenos, habitáculo y carrocería que baseline básica, comparación descriptiva entre condiciones distintas; mantiene cuñas y poco margen. |
| Druida | Nueva básica simplifica barba/túnica y mejora márgenes; fosa sólida persiste. Baseline también tenía densidad y margen vertical escaso. | Avanzada incorpora arrugas, nudos celtas, vetas y más barba con jerarquía clara; ambas fallan por la fosa nasal. Los ornamentos aumentan densidad y vulnerabilidad de extracción. |

La diferenciación visual y técnica es suficientemente clara **para describir las cinco parejas disponibles**; no se acredita para los seis sujetos ni una separación determinista entre categorías. El criterio previo requería jerarquía visible y estructura más rica, no sólo más paths. No hay réplicas independientes por condición, semilla reproducible ni un modelo de imagen fijado, por lo que no se ofrecen significancia estadística, porcentajes de mejora causal ni garantías.

## 5. Evaluación técnica con el motor existente

Se ejecutó `svg_generator.convert_image` sin cambios, motor 0.3.0, con todas las opciones de SKETCH-EXTRACTION-BASELINE-001: ink_mode=magenta, pupils=trace, simplify_tolerance=0.65, preprocessing=none, min_path_length=0, stroke_order=proximity, sin sombras, sin ajuste de grosor. [Configuración completa y hashes de módulos](technical-configuration.json). Se verificó que los módulos coinciden con las huellas baseline. No se optimizó ningún parámetro por sujeto ni se alteraron originales. Se reutilizaron sin cambios las funciones de observación `rgb_distribution` y `process` de la evaluación baseline; los scripts nuevos de este expediente sólo orquestan medición e informe, no son herramientas de producción ni otro motor.

Una extracción por final; se reutilizó la evidencia histórica de repetibilidad sin repetir sus doce conversiones. La repetibilidad de los nuevos finales **no se ensayó**. Tiempo de extracción observado en este entorno, no benchmark comparable bajo carga controlada. Distribuciones cromáticas completas: `technical/DB-xxx/variante/rgb-distribution.csv`; máscara real, array y SVG: `run-1/ink-mask.png`, `ink-mask.npy` y `strokes.svg`. Conteo de componentes con conectividad 8; no equivale al número de paths. Márgenes medidos sobre la máscara real, orden superior/inferior/izquierda/derecha.

| Final | Dimensiones | Colores RGB | #FF00FF | Tinta máscara | Componentes 8 | Paths | Tiempo s | Márgenes px T/B/L/R |
|---|---|---:|---:|---:|---:|---:|---:|---|
| DB-001 advanced | 1254×1254 | 28266 | 0 | 108668 | 44 | 592 | 1.489 | 3/3/378/415 |
| DB-001 basic | 1254×1254 | 24732 | 0 | 65001 | 13 | 200 | 1.488 | 122/99/416/447 |
| DB-002 advanced | 1254×1254 | 27821 | 0 | 128432 | 37 | 478 | 1.233 | 108/102/323/412 |
| DB-002 basic | 1254×1254 | 23507 | 0 | 113267 | 16 | 168 | 0.832 | 134/99/360/408 |
| DB-003 advanced | 1254×1254 | 23286 | 0 | 100532 | 27 | 242 | 1.012 | 144/123/224/229 |
| DB-003 basic | 1254×1254 | 21415 | 0 | 101435 | 24 | 99 | 0.794 | 173/123/190/240 |
| DB-004 advanced | 1254×1254 | 25748 | 0 | 124720 | 17 | 717 | 1.778 | 161/105/119/169 |
| DB-004 basic | 1254×1254 | 26074 | 0 | 131934 | 5 | 322 | 1.059 | 143/100/105/163 |
| DB-005 advanced | 1254×1254 | 40725 | 0 | 198787 | 36 | 467 | 1.738 | 312/222/10/12 |
| DB-006 advanced | 1254×1254 | 41844 | 0 | 128815 | 27 | 613 | 1.716 | 117/93/302/326 |
| DB-006 basic | 1254×1254 | 23707 | 0 | 148088 | 15 | 211 | 1.049 | 95/77/327/351 |

El Porsche básico es el duodécimo caso planificado: dimensiones, máscara, paths, tiempo y calidad NO DISPONIBLES por bloqueo. No se inventan métricas.

**29/29 candidatos: cero magenta exacto.** Los PNG son opacos, 1:1 y tienen numerosos RGB; no sólo la paleta exacta blanco/magenta. [Conteos y colores dominantes de todos los candidatos](all-candidate-pixels-and-preservation.json), [métricas finales CSV](metrics.csv). Se distinguen variaciones cromáticas/antialiasing de rellenos semánticos: el histograma no acredita huecos anatómicos. La ausencia de #FF00FF no es incompatibilidad del detector: las once máscaras son no vacías y las once conversiones producen SVG. El contrato RGB exacto sí queda incumplido. No se normalizaron colores para ocultarlo.

| Sujeto | Paths baseline básica | Paths nueva básica | Paths avanzada | Lectura |
|---|---:|---:|---:|---|
| DB-001 | 300 | 200 | 592 | Mayor complejidad técnica en avanzada; no equivale a mayor calidad. |
| DB-002 | 160 | 168 | 478 | Mayor complejidad técnica en avanzada; no equivale a mayor calidad. |
| DB-003 | 193 | 99 | 242 | Mayor complejidad técnica en avanzada; no equivale a mayor calidad. |
| DB-004 | 371 | 322 | 717 | Mayor complejidad técnica en avanzada; no equivale a mayor calidad. |
| DB-005 | 182 | N/D | 467 | Pareja ausente por bloqueo. |
| DB-006 | 418 | 211 | 613 | Mayor complejidad técnica en avanzada; no equivale a mayor calidad. |

## 6. Calidad visual de máscara y extracción

La inspección del coordinador comparó original, máscara diagnóstica real y rasterización nativa de SVG en Chrome, con láminas generales y detalles. [Notas por cada final](extraction-visual-notes.json). Los gráficos de inspección son composiciones/crops diagnósticos; no sustituyen ni modifican los PNG originales. El SVG de trazos usa negro conforme al perfil histórico; ese negro de extracción no se cuenta como fallo de tinta del PNG generativo.

### DB-001 advanced

Original: Pupilas y marcas nasales compactas, remaches sólidos; margen 3 px arriba y abajo. Jerarquía y pliegues más ricos, pero no conforme.

Máscara: Rasgos sólidos permanecen sólidos en máscara.

Después de máscara: Ondulación en banda de sombrero, párpados y uniones; pequeñas marcas se simplifican. No convierte las pupilas en huecas.

[Lámina](inspection/DB-001-advanced.png) · [Detalle](inspection/DB-001-advanced-detail.png).

### DB-001 basic

Original: No broad fill visible in selected original; nostril anatomy not separately identifiable and not certified hollow. Source line widths visually mostly uniform.

Máscara: Main outlines and white facial centers survive; pixel stair steps visible in thresholded contours.

Después de máscara: SVG introduces local waviness and small hooks at hat band, eye rims, ear and scarf junctions; small width changes. Main silhouette and hollow eye centers retained.

[Lámina](inspection/DB-001-basic.png) · [Detalle](inspection/DB-001-basic-detail.png).

### DB-002 advanced

Original: Más remaches, placas y pliegues separados; ojos/narinas huecos. Mayor densidad en ojo y tiras de armadura.

Máscara: Detalle principal conservado, encuentros estrechos en pupila/párpado.

Después de máscara: Cambios locales de grosor en remaches, ondulaciones en casco/cuello y aproximación de uniones. Mayor complejidad no implica mayor fidelidad.

[Lámina](inspection/DB-002-advanced.png) · [Detalle](inspection/DB-002-advanced-detail.png).

### DB-002 basic

Original: Fuente de líneas sencillas, pupilas y narinas con centros blancos; boca cerrada, dientes/lengua no visibles.

Máscara: Contornos y huecos conservados; bordes raster escalonados.

Después de máscara: Pequeños salientes en casco y cuello; redondeo en comisura. Silueta, cresta y ojos reconocibles.

[Lámina](inspection/DB-002-basic.png) · [Detalle](inspection/DB-002-basic-detail.png).

### DB-003 advanced

Original: Cejas en cuña sólida; sonrisa pese a neutral solicitado. Patas/garras más articuladas que básica, cambios de vista.

Máscara: Cuñas ya presentes permanecen; centros de pupilas y fosas principales sobreviven.

Después de máscara: Irregularidad en encuentro ojo-oreja, cejas, collar y comisura; no se atribuyen las cuñas a la extracción.

[Lámina](inspection/DB-003-advanced.png) · [Detalle](inspection/DB-003-advanced-detail.png).

### DB-003 basic

Original: Manchas, cejas y ojos huecos; boca cerrada. Bigotes y hocico muy estilizados, menos inequívocamente caninos que baseline; no prueba de fallo de identidad.

Máscara: Manchas y centros blancos retenidos.

Después de máscara: Redondeo de terminaciones de bigotes y cambios pequeños en ojos/collar; silueta y manchas globalmente conservadas.

[Lámina](inspection/DB-003-basic.png) · [Detalle](inspection/DB-003-basic-detail.png).

### DB-004 advanced

Original: Melena más articulada, garras y estructura facial; ojos y boca con espacios blancos pequeños.

Máscara: Jerarquía y órganos principales retenidos; densidad ocular alta.

Después de máscara: Alteraciones en puntas, cejas y ojo lejano; simplificación y engrosamiento en dientes/comisuras. Silueta conservada con reservas de detalle.

[Lámina](inspection/DB-004-advanced.png) · [Detalle](inspection/DB-004-advanced-detail.png).

### DB-004 basic

Original: Boca rugiendo, dientes y lengua separados; cejas huecas. Puntas de melena intencionalmente agudas y densas.

Máscara: Órganos blancos retenidos; puntas se compactan en encuentros ya estrechos.

Después de máscara: Bucles/salientes y discontinuidades locales en puntas de melena y cola; boca, dientes y lengua reconocibles. Degradación local visible.

[Lámina](inspection/DB-004-basic.png) · [Detalle](inspection/DB-004-basic-detail.png).

### DB-005 advanced

Original: Very narrow left/right margins, dense wheel structure, compact filled wedge over front wheel arch present already in source; no facial eyes in selected original.

Máscara: Wedge and closely spaced wheel contours remain in actual mask; no whole vehicle feature disappears.

Después de máscara: SVG creates local corner/line irregularity in lower front intake, fender and wheel junctions; thin internal curves and emblem approximate; silhouette and hollow brake circles mostly preserved.

[Lámina](inspection/DB-005-advanced.png) · [Detalle](inspection/DB-005-advanced-detail.png).

### DB-006 advanced

Original: Fosa nasal sólida; ornamentos celtas, arrugas y barba más ricos; separación estrecha en mangas.

Máscara: Se conserva patrón principal y media luna; líneas finas visibles en máscara.

Después de máscara: Pequeñas pérdidas/salientes en trenzas de manga, barba y vetas del bastón; contorno facial y ornamentos siguen reconocibles. No fidelidad exacta.

[Lámina](inspection/DB-006-advanced.png) · [Detalle](inspection/DB-006-advanced-detail.png).

### DB-006 basic

Original: Fosa nasal en media luna sólida; uniforme en la mayor parte pero algunas puntas afinadas. Pupilas/cejas y grandes regiones blancas.

Máscara: Media luna sólida heredada, sin desaparición de barba o bastón.

Después de máscara: Ganchos y ondulaciones en barba, pelo, broche y nudo del bastón; redondeo de líneas cortas. Defecto nasal no creado por máscara/SVG.

[Lámina](inspection/DB-006-basic.png) · [Detalle](inspection/DB-006-basic-detail.png).


El resultado es conservación global reconocible con degradación localizada, especialmente en encuentros, puntas y órganos pequeños. No se atribuye el defecto posterior a una etapa interna concreta: la comparación aísla sólo la cadena posterior a máscara (reconstrucción/vectorización/renderizado). Un SVG válido, un mayor número de paths o ausencia de avisos no certifican calidad.

## 7. Efectividad de autocorrecciones

Las 11 imágenes iniciales disponibles recibieron al menos una corrección. Ninguna inicial se aceptó visualmente sin observaciones. **6 de 11 peticiones con imagen alcanzaron PASS visual local**, siempre con paleta exacta incumplida: pistolero básico, ambas ranas, dálmata básico y ambos leones. Esto describe esta batería y el criterio de selección; no estima una tasa poblacional del skill. Cinco finales siguen FAIL. El Porsche básico bloqueado no entra en el denominador de imágenes corregibles.

| Petición | Llamadas | Cambio observado / límite |
|---|---:|---|
| Pistolero básica | 2 | Una corrección mejora margen y rasgos huecos; PASS local. |
| Pistolero avanzada | 3 | Primera corrección introduce negro; última elimina negro pero vuelve a rellenos y margen escaso. FAIL. |
| Rana básica / avanzada | 2 / 2 | Una corrección por variante mejora margen y grosor/jerarquía; PASS local. |
| Dálmata básica | 3 | Segunda corrección consigue cejas huecas y neutral; cambia orientación. PASS local. |
| Dálmata avanzada | 3 | Mejora margen con primera, persisten cejas/sonrisa; segunda bloqueada. Se selecciona corrección 1, FAIL. |
| León básica / avanzada | 3 / 3 | Dos correcciones por variante para cejas huecas y margen; PASS local. |
| Porsche básica | 1 | Bloqueo inicial; cero correcciones y cero imagen. |
| Porsche avanzada | 3 | Elimina cara y luego puntos de frenos; persisten cuñas y vuelve poco margen. FAIL. |
| Druida básica / avanzada | 3 / 3 | Corrección 1 mejora margen y anchuras; última regresa o desplaza defectos. Se eligen candidatos 2, no los últimos; fosas sólidas, FAIL. |

La autocorrección **mejora algunos defectos y no garantiza convergencia**. Hay regresiones de color, margen y geometría, desplazamiento de rellenos y cambios de vista/proporciones. Al tratarse de regeneraciones sin semilla, no se puede atribuir todo cambio favorable al texto correctivo. Los intentos fallidos y últimos candidatos no seleccionados siguen disponibles. Media descriptiva: 31/12=2,58 llamadas por petición planificada; los intentos de peticiones con final suman 30/11=2,73 por final, más una llamada consumida por la petición bloqueada sin imagen. Cargar todo el coste de batería sobre los once finales da 31/11=2,82. No hay facturación, tokens de imagen ni costes monetarios acreditados.

## 8. Bloqueos, errores y reservas

Dos bloqueos HTTP 400 `moderation_blocked`, etapa output, categoría other: Porsche básico inicial (729b256a-04fe-4a2e-a776-94932f205ad1) y segunda corrección dálmata avanzada (5c941577-19d1-46b3-a51e-fd5720446cbe). Se conservan errores íntegros en sus JSON de resultados; no se alteraron prompts para sortearlos ni se reintentaron las operaciones bloqueadas. La avanzada del Porsche era una petición inicial independiente predefinida.

Hubo errores de transporte base64 por límite 64 KB en dos agentes: se preservó el mismo archivo mediante copia de la ruta devuelta, sin nueva generación. La primera vía de previsualización encontró navegador ocupado y Chrome en sandbox falló por GPU/permisos; la misma rasterización con perfiles aislados funcionó tras aprobación automática de la escalación. [Incidentes de renderizado](renderer-incidents.json) y [log final](render-native-log.json). El primer log nativo fue sobrescrito accidentalmente al reintentar: su salida diagnóstica truncada permanece en la sesión y su pérdida de archivo se declara. No afecta a PNG, máscara ni SVG.

No se han hecho pruebas reales de importación, orden de dibujo ni animación en VideoScribe. **Compatibilidad con VideoScribe: NO VERIFICADA**. Tampoco se certifica ausencia microscópica de defectos, fidelidad geométrica exacta, reproducibilidad del generador o estabilidad entre versiones.

## 9. Defectos recurrentes y recomendaciones específicas

1. Rellenos en cejas, fosas, remaches y encuentros: reforzar ejemplos de contornos dobles con centro blanco visible, incluyendo cejas y pequeños accesorios; la regla ya existe, así que repetirla no demuestra solución. Evaluar ejemplos positivos/negativos en otra batería autorizada.
2. Márgenes que mejoran y vuelven a degradarse: concretar en una futura revisión una zona de seguridad proporcional al lienzo, con criterio medible aprobado, sin inventar ahora un umbral para recalificar resultados históricos.
3. La avanzada añade densidad y puntas finas vulnerables a extracción: explicitar separación mínima legible y ejemplos de jerarquía con líneas internas opacas; evaluar densidad y artefactos, no premiar cantidad de detalle por sí sola.
4. La básica puede afinar o jerarquizar trazos pese a pedir uniformidad: aportar ejemplo visual de anchura uniforme y evaluar anchura sin confundir puntas/encuentros raster con rellenos grandes.
5. Correcciones regenerativas desplazan pose y defectos: repetir parámetros resueltos y lista priorizada de defectos; registrar cada regresión y conservar selección anterior. Investigar edición controlada en una evaluación separada, sin asumir que conservará geometría.
6. RGB exacto falla en todos los candidatos: mantener objetivo #FF00FF y advertencia explícita sobre el límite probabilístico. La inspección de píxeles debe seguir separada del detector de tonos. Si el producto exige paleta exacta, cualquier normalización determinista futura requiere decisión y fase propias; no presentarla como mejora demostrada del skill.
7. Objetos estilo Disney pueden recibir ojos/boca: formular explícitamente ausencia de rasgos faciales cuando expresión=no aplicable en futuros prompts de prueba y estudiar si reduce el defecto. No convertir esta observación aislada en causa general.

Estas recomendaciones son propuestas; **no se ha corregido el skill durante la batería**. No se desarrollaron skills ni herramientas de producción, no se coloreó, no se modificaron parámetros por sujeto, ni se crearon commits.

## 10. Dictámenes separados y entrega

| Ámbito | Dictamen |
|---|---|
| Integridad del skill y materiales protegidos | Verificada por SHA-256 antes/después; baseline intacta. |
| Aislamiento práctico | Tres roles genéricos con contextos nuevos y lecturas auditadas; limitación de dos sujetos por contexto y catálogos de plataforma visibles. |
| Conformidad de prompts | 31/31 auditorías estructurales y revisión semántica por sujeto conformes. No equivale a conformidad de resultados. |
| Conformidad visual generativa | Parcial: 6 PASS locales, 5 FAIL y 1 sin imagen. Sin aprobación global del skill. |
| Contrato cromático exacto | FAIL, 29/29 candidatos sin magenta exacto; fondo/paleta exacta tampoco acreditados como binarios. |
| Detector de tinta y ejecución de extracción | 11/11 finales disponibles procesados con perfil fijo, máscara no vacía y SVG producido. No hay duodécima imagen. |
| Calidad visual de extracción | Conservación global con defectos locales e incumplimientos heredados; no certificación geométrica. |
| Diferenciación básica/avanzada | Observada visual y técnicamente en 5 parejas; Porsche no evaluable como pareja. |
| Autocorrección | Beneficio parcial, con regresiones y límite de dos correcciones respetado. |
| VideoScribe | NO VERIFICADO, sin prueba real. |
| Evaluación del arquitecto | PENDIENTE. |
| Decisión del Owner | PENDIENTE. |

El manifiesto `manifest.sha256` cubre el expediente entregable excepto el propio manifiesto. `renderer-profiles/` es caché operativa de Chrome, excluida expresamente del manifiesto y del ZIP; no es evidencia generativa. El ZIP y su huella se guardan junto al directorio. Se incluyen originales, intermedios, prompts, errores, rúbricas, perfil, métricas, máscaras, SVG y previsualizaciones. El repositorio conserva sus cambios locales previos; no se crean commits ni se publica nada. La operación se detiene aquí a la espera del arquitecto y del Owner.
