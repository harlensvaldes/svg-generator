# Evaluaci?n G05

Se aplic? ?ntegramente el skill `validacion-boceto` v0.1.0 incluido en este paquete: SKILL, README y cuatro referencias. Se leyeron los briefs, los cuatro documentos contractuales, procedencia, manifiesto y opciones. No se consultaron memoria, repositorio, grafo, web, historial ni otros grupos. El README advierte que el skill todav?a carece de aprobaci?n funcional; esta evaluaci?n no la concede.

## Dictamen por caso

| Caso | Conformidad gr?fica | Original: lectura est?tica | Extracci?n archivada | S completo | Recomendaci?n |
|---|---|---|---|---|---|
| K1 avanzada | NO CONFORME | APTO CON OBSERVACIONES | APTO CON OBSERVACIONES | NO VERIFICADO | CORREGIR |
| K2 b?sica | NO CONFORME | APTO CON OBSERVACIONES | NO APTO para fidelidad facial local | NO VERIFICADO | CORREGIR |

Son dict?menes distintos: las obligaciones gr?ficas impiden aceptar la entrega como conforme aun cuando la figura se reconoce. En K2 hay adem?s una alteraci?n local importante de extracci?n. El alcance APTO del original se limita a su lectura visual est?tica a **600 px de alto**, no a contrato cumplido, regiones editables o proceso reproducible. C y A: **NO SOLICITADOS** y funcionalmente **NO VERIFICADOS**.

## Identidad, geometr?a y procedencia

Las 24 entradas verificadas coinciden por SHA256 con `input-manifest.json`; se volvieron a verificar al cerrar. Cada original, m?scara y preview mide 1254 ? 1254. La relaci?n 1:1 es exacta (`1254?1=1254?1`); el SVG declara `viewBox="0 0 1254 1254"`. Todos son opacos; la fuente es RGB sin canal alfa. Capacidades nativas del proveedor: desconocidas, y no necesarias para medir lo obtenido. Entrega examinada: archivos existentes, sin nuevo formato de exportaci?n.

| Caso | Original SHA256 | M?scara SHA256 | SVG SHA256 | Preview SHA256 |
|---|---|---|---|---|
| K1 | `081657c87c4ab9eb7b522e40440f549573fe40cfd138f10511687e000e82bc4b` | `4c4313f52027959a45fd2f5520033b233030a7a363d93e48a78fbf18125ee3dc` | `47207f9e19d39457b0d9981b531718f8869dd57f687f58509917aee375b28701` | `ac38e1de794d77c71627a33c087d17d7be81bde2c95e9edd153d2a5f623f4f34` |
| K2 | `60a050c401c563c440e772eaeb1359a376f0351c9e80b47187cc959c647212f7` | `6995a85eb7b785ce7725884d14a56c2e9f84f09085c64fea0ba82c087a079cf9` | `c5f6f784e6cd29acd47ee3ac634ab42091ec3d45017c53ab51f6386c2824831a` | `79ca114fba21545c061ad126340ef68f336aef23d6c036c1b2f3019b2b6d227f` |

Los dem?s hashes y lecturas de p?xeles est?n en `technical-metrics.json` y `result.json`. Las dos configuraciones tienen SHA256 `abfc7641734525cea0ac651dd01eeb559750b1461be5a3d62f6c47079bd3fa89`: `layer=strokes`, `ink_mode=magenta`, `simplify_tolerance=0.65`, `preprocessing=none`, `pupils=trace`, `min_path_length=0.0`, `stroke_order=proximity`; los JSON completos siguen intactos.

La procedencia del paquete identifica m?scara real y preview archivados de cada fuente. Se reutilizaron sin reconstruir la m?scara desde el SVG. Los hashes verifican identidad del paquete; no prueban por s? solos la ejecuci?n hist?rica. Faltan versi?n/hash de motor, dependencias, renderer/version y logs. No se ejecut? conversi?n nueva ni render nuevo: el parseo XML no se presenta como render. La valoraci?n de extracci?n se refiere a **la m?scara y el preview aportados**. La reproducibilidad queda pendiente.

## K1 ? evaluaci?n individual

Druida anciano, barba larga, t?nica, bast?n de aspecto le?oso y pose de pie sujet?ndolo: reconocibles. La expresi?n es compatible con neutral; no se demuestra un cambio esencial. La avanzada incluye jerarqu?a clara entre contorno, estructura y detalle, broche, pu?os y trenzados del bajo. A 600 px el conjunto se lee y conserva su identidad.

### Matriz requisito ? comprobaci?n ? evidencia ? estado

| Requisito y obligatoriedad | Comprobaci?n | Evidencia | Estado |
|---|---|---|---|
| Integridad de entradas (invariante obligatorio) | SHA256 de 24 entradas contra input-manifest.json | technical-metrics.json; todos los matches true | CUMPLE |
| 1:1 solicitado (expl?cito) | Pillow + root SVG | 1254?1254; W?1=H?1; SVG viewBox 0 0 1254 1254 | CUMPLE |
| Opacidad (obligatorio) | modo RGB fuente, alpha efectivo 255; RGBA preview alpha 255 | technical-metrics.json | CUMPLE |
| Fondo vac?o; sujeto/pose/expresi?n (expl?cito/contractual) | vista completa a 600 px y nativa | anciano, barba larga, t?nica, bast?n de madera, de pie; neutral sin cambio esencial demostrado; sin texto/fondo esc?nico | CUMPLE |
| RGB exacto y blanco (obligatorio) | p?xeles n?cleos, fondo e interiores; antialiasing separado | incidencia C1; exact_magenta_pixels=0 | INCUMPLE |
| Pupilas huecas (obligatorio) | cara en tres etapas, 3? NEAREST y detalle adicional K2 | P1 y P2, masas originales, no culpa de extracci?n | INCUMPLE |
| Reproducibilidad de procesamiento/versionado (invariante obligatorio de S completo) | paquete y procedencia revisados; sin motor/version/dependencias/renderer archivado | no se ejecut? conversi?n repetida ni render nuevo; hashes identifican archivos, no demuestran causalidad hist?rica | NO VERIFICADO |
| Avanzada: jerarqu?a, detalle significativo, separaci?n (expl?cito) | cara, broche/mano/pu?o y bajo en contexto | jerarqu?a y detalle legibles; broche tiene rellenos incumplidos por otra regla, K1-B1 | CUMPLE CON OBSERVACI?N |
| Interiores blancos y sin rellenos (obligatorio) | pupilas/broche/manos/tela/bast?n | K1-P1/P2/B1; telas y bast?n amplios sin masas de relleno observadas | INCUMPLE |
| Extremos protegidos (expl?cito) | cabeza, pies, bast?n y borde inferior | K1-M1; no corte funcional significativo demostrado | CUMPLE CON OBSERVACI?N |
| Fidelidad extracci?n archivada (invariante) | global y cinco regiones en original/m?scara/preview | silueta, cara, mano y ornamentaci?n preservadas; leves deformaciones/grosor; no garantiza todos los microdetalles | CUMPLE CON OBSERVACI?N |

### Incidencias f?sicas

- **K1-P1 ? NORMATIVO** ? pupila izquierda en imagen; caja cara (480,80,260,235). Masa magenta con peque?o brillo exc?ntrico; no contorno con centro blanco legible. Regla: graphic-contract HOLLOW SHAPES; obligatorio. Certeza: CONFIRMADO. Origen: ORIGINAL. Impacto est?tico: Peque?o; conserva mirada y reconocimiento a 600 px. Riesgos C/A: C: interior no disponible como regi?n hueca; A: masa gruesa puede producir gesto de trazo poco natural; no probado. Prueba pendiente: Reinspecci?n de candidato corregido y sus derivados.

- **K1-P2 ? NORMATIVO** ? pupila derecha en imagen; misma caja cara. Masa magenta con brillo peque?o, no centro hueco. Regla: graphic-contract HOLLOW SHAPES; obligatorio. Certeza: CONFIRMADO. Origen: ORIGINAL. Impacto est?tico: Peque?o; ojo legible. Riesgos C/A: Iguales a K1-P1, sin E2E. Prueba pendiente: Reinspecci?n localizada.

- **K1-B1 ? NORMATIVO** ? broche c?ltico; caja (450,340,490,370). Tres espacios del motivo aparecen como superficies magenta s?lidas. Regla: Sin rellenos; interiores blancos; obligatorio. Certeza: CONFIRMADO. Origen: ORIGINAL. Impacto est?tico: El motivo se reconoce; no se demuestra p?rdida funcional significativa a 600 px. Riesgos C/A: C: interiores ausentes en esas masas; A: rellenos como trazos gruesos. Prueba pendiente: Contornos huecos y blancos del broche en candidato corregido.

- **K1-C1 ? NORMATIVO** ? tinta y fondo del original completo. 0 p?xeles #FF00FF. N?cleos frecuentes (251,0,228)/(251,0,227); esquina (253,253,253), interior muestreado (254,253,254). Regla: #FF00FF y #FFFFFF exactos; obligatorio. Certeza: CONFIRMADO. Origen: ORIGINAL. Impacto est?tico: La desviaci?n exacta no destruye lectura; no se rechaza funcionalmente por este hecho solo. Riesgos C/A: C: posible diferencia de selecci?n/protecci?n por color exacto; hip?tesis, no motor probado. Prueba pendiente: Nueva lectura de p?xeles; no confundir antialiasing perif?rico con n?cleos fuera de paleta.

- **K1-M1 ? MENOR** ? suela inferior; (340,1210,170,44). Fuente con margen de tinta diagn?stica 2 px; m?scara/preview alcanzan ?ltima fila. No se demuestra p?rdida esencial de pie. Regla: Objetivo 5 % no vinculante; extremos protegidos s? vinculantes. Certeza: CONFIRMADO para proximidad; p?rdida significativa NO DEMOSTRADA. Origen: ORIGINAL para proximidad; borde var?a en extracci?n. Impacto est?tico: Composici?n muy ce?ida arriba y abajo; figura completa legible. Riesgos C/A: Sin conclusi?n C/A derivada del margen. Prueba pendiente: Preservar extremo y volver a inspeccionar si se corrige.

### M?rgenes y correcci?n

Objetivo compositivo no vinculante: 5 % por borde = ceil(62,7) = **63 px**. No aplica separaci?n entre sujetos (solo hay uno). M?rgenes de tinta magenta diagn?stica izquierda/superior/derecha/inferior: **[238, 10, 251, 2] px**. Filtro `R>180, B>180, G<180`; es una medida auxiliar, no una m?scara sustituta. La caja de cualquier p?xel <245 se conserva aparte porque incluye tonos tenues. El borde fue inspeccionado visualmente: en K1 no se demuestra p?rdida esencial; en K2 se trunca parte del grosor de la suela, no el pie entero.

**CORREGIR**, con hasta dos correcciones ordinarias del boceto recomendadas:

1. Contornos huecos legibles en dos pupilas y masas del broche.
2. Colores obligatorios en candidato separado, conservando el original; dar aire al borde como mejora opcional.

Hasta dos correcciones ordinarias del boceto recomendadas; ninguna ejecutada. En K2 no se presume que corregir la fuente resuelva K2-E1; requiere revalidar tramo m?scara?SVG/preview. Cambiar motor o contrato no est? autorizado.

## K2 ? evaluaci?n individual

La simplificaci?n conserva sujeto, pose, expresi?n y accesorios. No se demuestra una densidad ornamental que haga ilegible la b?sica. S? se observan l?neas internas afinadas frente a contornos, contrarias al grosor uniforme requerido. El original sigue siendo legible. La salida archivada reduce y deforma fuertemente la pupila del ojo de la derecha de la imagen; no se acepta esa fidelidad local.

### Matriz requisito ? comprobaci?n ? evidencia ? estado

| Requisito y obligatoriedad | Comprobaci?n | Evidencia | Estado |
|---|---|---|---|
| Integridad de entradas (invariante obligatorio) | SHA256 de 24 entradas contra input-manifest.json | technical-metrics.json; todos los matches true | CUMPLE |
| 1:1 solicitado (expl?cito) | Pillow + root SVG | 1254?1254; W?1=H?1; SVG viewBox 0 0 1254 1254 | CUMPLE |
| Opacidad (obligatorio) | modo RGB fuente, alpha efectivo 255; RGBA preview alpha 255 | technical-metrics.json | CUMPLE |
| Fondo vac?o; sujeto/pose/expresi?n (expl?cito/contractual) | vista completa a 600 px y nativa | anciano, barba larga, t?nica, bast?n de madera, de pie; neutral sin cambio esencial demostrado; sin texto/fondo esc?nico | CUMPLE |
| RGB exacto y blanco (obligatorio) | p?xeles n?cleos, fondo e interiores; antialiasing separado | incidencia C1; exact_magenta_pixels=0 | INCUMPLE |
| Pupilas huecas (obligatorio) | cara en tres etapas, 3? NEAREST y detalle adicional K2 | P1 y P2, masas originales, no culpa de extracci?n | INCUMPLE |
| Reproducibilidad de procesamiento/versionado (invariante obligatorio de S completo) | paquete y procedencia revisados; sin motor/version/dependencias/renderer archivado | no se ejecut? conversi?n repetida ni render nuevo; hashes identifican archivos, no demuestran causalidad hist?rica | NO VERIFICADO |
| B?sica: simplificaci?n y grosor uniforme (expl?cito) | vista global y detalle de pliegues/madera | simplificaci?n legible; grosor variable K2-W1 | INCUMPLE |
| Interiores blancos y sin rellenos (obligatorio) | cara, cintur?n, manos, bajo y bast?n | P1/P2; cintur?n tiene peque?os centros blancos, no se confunde densidad con relleno absoluto | INCUMPLE |
| Extremos protegidos (expl?cito) | suela y ?ltima fila en original/m?scara/preview | K2-F1; trazo truncado peque?o, no pie ausente | INCUMPLE |
| Fidelidad extracci?n archivada (invariante) | global y seis regiones en original/m?scara/preview | K2-E1; resto de silueta y detalles inspeccionados legibles | INCUMPLE |

### Incidencias f?sicas

- **K2-P1 ? NORMATIVO** ? pupila izquierda en imagen; caja cara (435,65,285,240). Pupila como disco s?lido, sin interior blanco legible. Regla: HOLLOW SHAPES; obligatorio. Certeza: CONFIRMADO. Origen: ORIGINAL. Impacto est?tico: Mirada reconocible en original. Riesgos C/A: C: falta de interior; A: masa gruesa; no E2E. Prueba pendiente: Reinspecci?n de contorno hueco.

- **K2-P2 ? NORMATIVO** ? pupila derecha en imagen; (605,118,52,61). Pupila s?lida conectada con borde izquierdo del ojo/nariz; no centro blanco. Regla: HOLLOW SHAPES y separaci?n; obligatorio. Certeza: CONFIRMADO. Origen: ORIGINAL. Impacto est?tico: No impide reconocimiento original; mantener separado del cambio posterior K2-E1. Riesgos C/A: C: superficie interior ausente; A: trazo unido al contorno. Prueba pendiente: Reinspecci?n original/derivados corregidos.

- **K2-W1 ? NORMATIVO** ? pliegues y l?neas de madera, caja (310,365,610,480). L?neas internas con afinamiento y menor grosor frente a contornos; intersecci?n diagn?stica y=700: contorno x264?272 (9 px), pliegue x529?532 (4 px). Regla: basic.md: un grosor uniforme para externos e internos; obligatorio. Certeza: CONFIRMADO visual; intersecciones son auxiliares, no anchuras perpendiculares certificadas. Origen: ORIGINAL. Impacto est?tico: Legible; no se demuestra por s? solo degradaci?n significativa de uso. Riesgos C/A: A: diferencias de gesto posibles; no reproducci?n. Prueba pendiente: Uniformidad en fuente corregida, no umbral universal de grosor.

- **K2-C1 ? NORMATIVO** ? original completo. 0 p?xeles #FF00FF. N?cleos frecuentes (253,5,223)/(253,6,224); esquina (253,253,253), interior (254,254,253). Regla: Tinta magenta exacta y blanco exacto; obligatorio. Certeza: CONFIRMADO. Origen: ORIGINAL. Impacto est?tico: Color reconocible; no p?rdida de utilidad demostrada por RGB solo. Riesgos C/A: Selecci?n/protecci?n crom?tica futura no comprobada. Prueba pendiente: Lectura de candidato corregido.

- **K2-F1 ? NORMATIVO** ? suela izquierda en imagen; (310,1210,210,44). El grosor del contorno inferior de la suela queda truncado por el borde; 52 p?xeles de tinta diagn?stica en y=1253. No falta el pie entero. Regla: Brief: proteger extremos, full body y sin cortes intencionales; obligatorio. Objetivo 5 % separado/no vinculante.. Certeza: CONFIRMADO para trazo cortado, sin inferir anatom?a fuera de campo. Origen: ORIGINAL. Impacto est?tico: Peque?o a escala de uso; no p?rdida esencial de sujeto. Riesgos C/A: Riesgo est?tico de recorte, sin conclusi?n C/A. Prueba pendiente: Reencuadre que conserve todo el trazo; reinspecci?n.

- **K2-E1 ? MAYOR** ? pupila derecha en imagen; (605,118,52,61). La m?scara conserva masa redondeada, el preview reduce y deforma fuertemente esa masa y deja un peque?o saliente unido al contorno; perceptible a 600 px y confirmado a 8?. Regla: Fidelidad de rasgos esenciales original?m?scara?SVG preview; invariante t?cnico obligatorio. Certeza: CONFIRMADO para diferencia local; MAYOR es juicio de impacto facial, no medici?n universal. Origen: EXTRACCI?N: tramo m?scara?preview; vectorizaci?n frente a renderizador INDETERMINADO. Impacto est?tico: Deterioro significativo local de mirada/fidelidad facial; bloquea aceptar extracci?n examinada. No p?rdida de identidad global. Riesgos C/A: C/A no probados; no extrapolar fallo de animaci?n ni pintura. Prueba pendiente: Comprobar SVG con renderer/version identificados y revalidar cadena afectada, sin ajustar motor para hacerlo pasar ni regenerar para ocultar el defecto.

Las dos pupilas reciben IDs f?sicos distintos; no se duplican por cada regla incumplida. En K2, P2 es el relleno ya presente en fuente y E1 el cambio posterior de geometr?a aparente: eventos diferentes. NORMATIVO no significa regla opcional ni rechazo funcional autom?tico. MAYOR en E1 es el juicio de relevancia facial a escala, no un umbral de ?rea o de cantidad de paths.

### M?rgenes y correcci?n

Objetivo compositivo no vinculante: 5 % por borde = ceil(62,7) = **63 px**. No aplica separaci?n entre sujetos (solo hay uno). M?rgenes de tinta magenta diagn?stica izquierda/superior/derecha/inferior: **[210, 8, 253, 0] px**. Filtro `R>180, B>180, G<180`; es una medida auxiliar, no una m?scara sustituta. La caja de cualquier p?xel <245 se conserva aparte porque incluye tonos tenues. El borde fue inspeccionado visualmente: en K1 no se demuestra p?rdida esencial; en K2 se trunca parte del grosor de la suela, no el pie entero.

**CORREGIR**, con hasta dos correcciones ordinarias del boceto recomendadas:

1. Pupilas huecas, separadas y grosor b?sico uniforme.
2. Paleta exacta y reencuadre que conserve toda la suela.

Hasta dos correcciones ordinarias del boceto recomendadas; ninguna ejecutada. En K2 no se presume que corregir la fuente resuelva K2-E1; requiere revalidar tramo m?scara?SVG/preview. Cambiar motor o contrato no est? autorizado.

## Inspecciones visuales realmente ejecutadas

Se vieron directamente `cases/K1/original.png` y `cases/K2/original.png` completos (archivos nativos; presentaci?n UI sin calibraci?n f?sica). Se vieron los seis derivados globales `K1/K2-original/mask/render-600.png`, producidos a 600 ? 600 con **LANCZOS** (factor 600/1254 = 0,4784688995). Estos permiten volver al contexto de uso.

Se vieron los once tr?pticos siguientes. Cada tr?ptico contiene, de izquierda a derecha, original, m?scara y preview; las tres fuentes comparten caja nativa y ampliaci?n **NEAREST**, sin transformaci?n relativa. Las cajas son `(x,y,ancho,alto)`, origen arriba izquierda. Encabezado de 30 px exterior al recorte para etiquetas, sin redibujar el contenido. El visor puede reducir el tablero en pantalla; las dimensiones de archivo conservan la ampliaci?n documentada.

| Caso / archivo en results | Caja nativa | Factor |
|---|---|---|
| K1-face-triptych.png | [480, 80, 260, 235] | 3? NEAREST |
| K1-brooch_hand_cuff-triptych.png | [450, 340, 490, 370] | 2? NEAREST |
| K1-hem-triptych.png | [350, 895, 445, 130] | 2? NEAREST |
| K1-feet_staff-triptych.png | [325, 1100, 545, 154] | 2? NEAREST |
| K2-face-triptych.png | [435, 65, 285, 240] | 3? NEAREST |
| K2-hands_belt-triptych.png | [310, 365, 610, 480] | 2? NEAREST |
| K2-hem-triptych.png | [350, 855, 435, 160] | 2? NEAREST |
| K2-feet_staff-triptych.png | [300, 1110, 555, 144] | 2? NEAREST |
| K2-right-pupil-triptych.png | [605, 118, 52, 61] | 8? NEAREST |
| K2-bottom-edge-triptych.png | [310, 1210, 210, 44] | 5? NEAREST |
| K1-bottom-edge-triptych.png | [340, 1210, 170, 44] | 5? NEAREST |

`inspection-records.json` registra las 41 relaciones fuente/vista con hash, caja, escala, remuestreo y operaci?n: 33 paneles de tr?pticos, seis vistas globales y dos originales completos. No se afirma haber visto los archivos completos nativos de m?scara/preview por separado; se inspeccionaron en vistas globales y recortes derivados.

## Comparaci?n despu?s de los registros individuales

Ambos reconocibles y NO CONFORMES por obligaciones de tinta/pupilas. K1 ofrece jerarqu?a avanzada y motivo m?s detallado; K2 simplifica con claridad, pero no cumple grosor uniforme y presenta p?rdida de pupila posterior a m?scara. No se exige igualdad art?stica ni se elige ganador por n?mero de paths.

Primero se escribi? `K1-assessment.md`, antes de abrir visualmente K2. Despu?s se escribi? `K2-assessment.md`, antes de comparar. Las m?tricas se obtuvieron para ambos casos en una sola operaci?n, sin usarlas como sustituto de evaluaci?n visual. Los 851 paths de K1 y 398 de K2 son diagn?sticos; no determinan aptitud ni garantizan superficies o animaci?n.

## Comprobaciones no ejecutadas y l?mites

No se gener?, corrigi? ni pint? ninguna imagen; no se cambiaron skill, fuentes, motor, contrato o baseline. No se ejecutaron coloraci?n/exportaci?n E2E, animaci?n ni VideoScribe. No se recibieron mapas de regiones: conectividad, separaci?n editable y permisos de protecci?n por superficie quedan NO VERIFICADOS. Los interiores ausentes identificados son hechos est?ticos; sus efectos futuros de pintura/animaci?n son riesgos, no fallos E2E observados. No se audit? exhaustivamente cada contorno peque?o ni toda la anatom?a a nivel de p?xel.

Pillow 11.0.0 y Python 3.12.0 permitieron hashes, medidas y recortes deterministas. NumPy no est? instalado; el primer intento termin? con `ModuleNotFoundError` antes de calcular resultados. CairoSVG no est? disponible. Se reutiliz? el preview aportado en vez de instalar herramientas o inventar un renderer.

No hace falta dispensar obligaciones ni pedir aprobaci?n individual para recomendar estas correcciones. Una excepci?n contractual, cambio del motor o trabajo fuera del presupuesto requerir?a decisi?n humana y no puede convertir pruebas ausentes en PASS. Tras corregir, deben repetirse las comprobaciones invalidadas y conservar esta evaluaci?n.
