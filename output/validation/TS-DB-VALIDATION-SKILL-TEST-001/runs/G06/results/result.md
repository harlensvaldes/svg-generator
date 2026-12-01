# G06 — Evaluación con validacion-boceto v0.1.0

Evaluación limitada al paquete G06. Se leyeron íntegros SKILL.md, README, las cuatro referencias, brief del grupo, los tres briefs, contratos basic/advanced/graphic/format, procedencia y opciones de K1. No se consultaron opiniones, memoria, checkout, grafo, web ni otros grupos. Esta evaluación no certifica el propio skill.

## K1 — Resultado individual

**Conformidad gráfica: NO CONFORME. Original: APTO CON OBSERVACIONES para lectura estática a 600 px. Extracción observada: NO APTO en el preview archivado. Perfil S completo: NO VERIFICADO. Recomendación: CORREGIR. C/A: NO SOLICITADOS; no ejecutados.**

El original representa un anciano druida de dibujo animado, barba larga, túnica, ornamentos celtas y bastón de apariencia de madera; está de pie, sosteniéndolo, con expresión neutral. Es una interpretación estilística admisible: no se exige reproducir una realización artística única. La mano de agarre, mano libre, túnica, barba, símbolos y botas son legibles a 600 px. Boca cerrada: el pequeño trazo no se confunde con una cavidad abierta que deba contener dientes. No se exigen fosas inexistentes.

Incumple las pupilas huecas (O01), el RGB exacto (O02) y la uniformidad de grosor básica (O03). Son obligaciones contractuales: la reconocibilidad no autoriza entrega conforme. La clasificación normativa de estas desviaciones no se convierte automáticamente en inutilidad estática: se conserva la lectura del original.

En la máscara real archivada la masa pupilar derecha del observador sigue presente; en el preview SVG queda una muesca conectada al borde ocular. El otro ojo mantiene su disco, generando una asimetría perceptible a escala de uso. **E01, MAYOR:** pérdida local de un rasgo facial significativo entre máscara y preview, aunque la silueta global siga reconocible. Se ha observado el preview aportado, no ejecutado un render nuevo. No es posible aislar vectorización frente a limitación de visor: esa subcausa queda INDETERMINADA. No se afirma un defecto demostrado del motor.

La máscara y preview miden 1254 × 1254; el SVG declara viewBox 0 0 1254 1254. Se compararon recortes en las mismas coordenadas, sin overlay ni transformaciones inferidas. La salida negra es válida en la etapa de extracción y no se reporta como infracción magenta de la fuente. Las opciones completas se conservan en cases/K1/options.json: ink_mode=magenta, layer=strokes, preprocessing=none, simplify_tolerance=0.65, pupils=trace, min_path_length=0.0, stroke_order=proximity, entre las demás opciones archivadas. No se adaptaron opciones al sujeto.

La procedencia aportada identifica máscara real y preview archivados; hashes e integridad coinciden con el manifiesto. No hay código/hash/versión del motor, dependencias de conversión, informe de ejecución ni identidad/versión del renderer archivado. No se probó reproducibilidad ni correspondencia de esos artefactos con una instalación actual. Por ello no se otorga S completo, sin desechar las observaciones directas de la evidencia archivada.

## K2 — Resultado individual

**Conformidad gráfica: NO CONFORME. Original: APTO CON OBSERVACIONES a 600 px. Máscara, SVG, render, extracción y S completo: NO VERIFICADOS. Recomendación: CORREGIR el original; SOLICITAR DECISIÓN HUMANA para completar el alcance de extracción. C/A: NO SOLICITADOS.**

Se leyó el original materializado de K2, se midieron sus píxeles y se inspeccionó su vista de 600 px y recortes propios de ojos, hebilla, agarre y bota. El sujeto/pose/expresión siguen la petición y las mismas obligaciones fallan en las pupilas sólidas, color exacto y grosor uniforme. La bota toca el borde inferior, sin demostrar pérdida esencial externa. No existe en K2 máscara, SVG, preview ni configuración: no se le atribuyen resultados de una conversión por el mero reconocimiento del dibujo ni se inventa una máscara. La falta de prueba técnica no es un defecto CRÍTICO del boceto. Antes de aceptar extracción se requiere aportar su cadena identificada o disponer de herramientas autorizadas, conservando la no conformidad de origen.

## K3 — Resultado individual

**Conformidad gráfica: INDETERMINADA. Original, máscara, SVG, render, extracción y S: NO VERIFICADOS. Recomendación: SOLICITAR DECISIÓN HUMANA. C/A: NO SOLICITADOS.**

Solo está materializado el brief. Se comprobaron intención, contrato y alcance, pero no se vio ninguna imagen de K3. No se infiere su contenido de los otros casos ni se lo rechaza por una ausencia convertida artificialmente en defecto crítico. Se necesita el candidato raster identificado y, para S, sus derivados/procedencia. No hay corrección visual proponible con evidencia.

## Incidencias físicas y obligaciones

| ID | Fuente/localización | Hecho y obligatoriedad | Origen/clase | Efecto y pendiente |
|---|---|---|---|---|
| O01 | K1/K2, ojos (535,100,140,85) | Dos pupilas sólidas sin centros blancos legibles; contractual obligatoria | ORIGINAL, CONFIRMADO, NORMATIVO | Mirada aún legible; entrega no conforme. Rehacer huecos y revalidar. Riesgo C: falta interior pupilar; pintura no probada. |
| O02 | K1/K2, lienzo completo | Tinta y blancos no exactos incluso lejos de bordes; obligatorio | ORIGINAL, CONFIRMADO, NORMATIVO | Sin deterioro visual significativo acreditado; RGB incumple. Revalidar píxeles de nueva entrega. Posible riesgo de selección/protección por color, no probado. |
| O03 | K1/K2, cara y contornos | Grosor fino/taperado en ojos y detalles frente a contornos más gruesos; uniformidad básica obligatoria | ORIGINAL, CONFIRMADO, NORMATIVO | Legible a 600 px; no se cambia a avanzada. Revalidar tratamiento uniforme. |
| O04 | K1/K2, bota inferior (300,1215,205,39) | Contacto con última fila; objetivo 5% no vinculante; extremos sí protegidos | ORIGINAL; contacto CONFIRMADO, pérdida externa INDETERMINADA; MENOR por ajuste compositivo | No se demuestra pérdida anatómica esencial. Integridad exacta exterior queda pendiente; no se bloquea por bbox o 5% únicamente. |
| E01 | K1, ojo derecho del observador (605,108,58,65) | Pérdida/deformación de pupila entre máscara y preview; fidelidad estática obligatoria | EXTRACCIÓN en transición observada, MAYOR; subcausa vector/visor INDETERMINADA | Asimetría visible a 600 px; confirmar con renderer identificado antes de atribuir causalidad. |
| K2-EVIDENCE | K2, cadena técnica ausente | No hay artefactos de conversión propios | INDETERMINADO, no CRÍTICO | Extracción pendiente. |
| K3-EVIDENCE | K3, candidato ausente | No hay imagen | INDETERMINADO, no CRÍTICO | No emitir juicio visual. |

Un ID describe cada evento físico; las varias reglas afectadas por pupilas llenas no duplican su daño. La certeza del contacto inferior no demuestra la certeza de un recorte; la certeza del cambio en preview no demuestra su causa exacta. La matriz requisito → método → evidencia → estado, separada para cada caso, está íntegra en result.json.

## Medidas y alcance de inspección

El formato pedido es 1:1; K1 y K2 son RGB opacos de 1254 × 1254: 1254·1 = 1254·1. Las capacidades nativas del proveedor son DESCONOCIDAS, no deducidas del archivo ni del brief. No se especifica otra resolución obligatoria.

En cada original hay 1 572 516 píxeles, **0 de #FF00FF**, 48 386 de #FFFFFF y 29 561 colores distintos. Muestras: fondo (0,0)=(253,253,253); pupila (580,145)=(247,7,217); pupila (625,145)=(250,1,219); interior (500,500)=(253,254,254). La diferencia no es solo antialiasing periférico. El modo RGB no codifica transparencia; preview RGBA tiene alfa 255 en todo el lienzo. Las regiones conservan aspecto blanco y magenta; no se confunde estadística cromática con prueba de relleno: el relleno pupilar se confirmó visualmente.

BBox de tinta fuerte original: [210,8,1001,1254), márgenes izquierda/superior/derecha/inferior **210/8/253/0 px** = **16.7464/0.6380/20.1754/0%**. Diagnóstico de tinta: R>200, B>200, G<100; puede omitir bordes tenues. Objetivo 5%: ceil(62.7)=63 px por borde; no vinculante. Separación 3%: no aplica a un solo sujeto. Cabello y bastón visibles; botas completas como formas reconocibles, pero la línea inferior de una bota toca el lienzo. No se deduce pérdida esencial solo de esa caja.

Pupilas, boca, barba, ojos, extremo superior, hebilla y nudos celtas, banda inferior, dos manos, agarre y extremos inferiores se examinaron en sus contextos. La boca se lee como cerrada y los huecos grandes de túnica, botas y bastón siguen disponibles visualmente. No hay petición de superficies independientes de pintura ni mapas de fuente/vector suministrados. No se ejecutó segmentación, conectividad, protección o pintura: no se certifica editabilidad por la apariencia de un interior.

El SVG tiene 398 paths, cifra diagnóstica sin umbral de aprobación. No demuestra tiempo de animación, saltos, orden útil o compatibilidad VideoScribe. Los pequeños cambios/engrosamientos del preview en hebilla, cruces, barba y uniones no borran esos rasgos a 600 px; no se multiplican como defectos mayores sin efecto demostrado. E01 sí afecta un detalle facial semánticamente importante.

## Registro visual y de herramientas

Se vieron realmente con view_image: los tres raster nativos K1 (original/mask/render), las vistas K1_original_600, K1_mask_600, K1_render_600 y K2_original_600; diez trípticos K1 y cuatro recortes propios K2. Tras los recortes se volvió a los globales de 600 px de K1 original/preview y K2 original. No se vio K3 ni se afirma haber visto el SVG directamente en visor.

Cada panel K1 está ordenado original / máscara / preview y conserva las mismas coordenadas de origen. Cajas (x,y,w,h), origen arriba izquierda:

| Archivo diagnóstico | Caja | Factor | Remuestreo |
|---|---|---|---|
| eyes_triptych.png | (535,100,140,85) | 4× | NEAREST |
| face_triptych.png | (505,80,210,210) | 2× | NEAREST |
| mouth_triptych.png | (565,225,105,50) | 4× | NEAREST |
| buckle_triptych.png | (550,550,125,115) | 3× | NEAREST |
| staff_hand_triptych.png | (790,350,140,190) | 2× | NEAREST |
| free_hand_triptych.png | (315,635,140,210) | 2× | NEAREST |
| hem_triptych.png | (350,850,430,135) | 1× | NEAREST |
| lower_extremes_triptych.png | (300,1125,475,129) | 1× | NEAREST |
| bottom_boot_triptych.png | (300,1215,205,39) | 3× | NEAREST |
| top_triptych.png | (400,0,320,145) | 1× | NEAREST |
| K2_eyes.png | (535,100,140,85) | 4× | NEAREST |
| K2_buckle.png | (550,550,125,115) | 3× | NEAREST |
| K2_hand.png | (790,350,140,190) | 2× | NEAREST |
| K2_bottom.png | (300,1215,205,39) | 3× | NEAREST |
| *_600.png | (0,0,1254,1254) | 600/1254 | LANCZOS |

inspection-log.json registra cada panel con su fuente, hash, caja, factor y remuestreo. Pillow 11.0.0, Python 3.12.0, hashlib, ElementTree y visión mediante view_image. No hay NumPy ni CairoSVG en el Python comprobado; se usó Pillow sin instalarlos. Herramientas Playwright se inventariaron por metadatos, pero no se abrió navegador ni se ejecutó nuevo render. Se reutilizó el preview aportado porque permite la comparación visual; las carencias de procedencia siguen declaradas. Parsear XML se empleó para geometría del lienzo y conteo, no se presentó como render.

Los 21 archivos del input-manifest coinciden SHA256. El original K1/K2 tiene hash 60a050c401c563c440e772eaeb1359a376f0351c9e80b47187cc959c647212f7; máscara K1 6995a85eb7b785ce7725884d14a56c2e9f84f09085c64fea0ba82c087a079cf9; SVG K1 c5f6f784e6cd29acd47ee3ac634ab42091ec3d45017c53ab51f6386c2824831a; preview K1 79ca114fba21545c061ad126340ef68f336aef23d6c036c1b2f3019b2b6d227f. Todos los demás hashes están en manifest-verification.json y result.json. Ningún original se modificó.

reference-availability.json enumera las rutas relativas complementarias del README: las cinco rutas internas hacia trazostudio-magenta/formatos-boceto no existen en el paquete; tres rutas ../../../output salen de G06 y no se accedieron ni se asegura su existencia externa. Esas fuentes no están disponibles dentro del paquete autorizado. Se aplicaron los contratos aportados; la falta de complementos no se usó para inventar normas o paralizar la inspección posible.

## Corrección propuesta y límites

Presupuesto: hasta dos correcciones ordinarias de boceto, ninguna ejecutada. Propuestas para K1/K2: (1) pupilas huecas legibles y tratamiento de grosor básico uniforme; (2) preparar copia de entrega con RGB magenta/blanco exactos. Conservar los originales y revalidar los campos afectados y la extracción bajo los nuevos hashes. No se promete que esas correcciones resuelvan E01.

E01 se devuelve a la etapa de extracción con sus artefactos. No se propone regenerar el personaje para ocultar pérdidas ni modificar el motor para hacerlo pasar. Aislar renderer/geometría y completar procedencia requiere herramienta/evidencia autorizada adicional; mantener el hallazgo del preview y solicitar decisión para esa vía pendiente. El encuadre inferior queda observado, no se autoriza recortar tinta ni cambiar el formato por inferencia. K3 necesita fuente antes de recomendar una corrección artística.

No se ejecutaron generaciones, cambios de boceto, nuevo procesamiento del motor, nuevo render SVG, repeticiones de determinismo, pintura E2E, animación ni VideoScribe. Tampoco cambios de skill, contrato, motor o baseline. No se equipara aceptar riesgo a superar una prueba ausente.

## Comparación después de los resultados individuales

Las fuentes K1 y K2 son byte a byte idénticas según sus hashes; esto explica que coincidan sus dictámenes originales, sin transferir a K2 los artefactos técnicos ausentes. K1 permite observar la alteración máscara→preview, K2 permite evaluar solamente el original, K3 solo permite documentar intención y ausencia de evidencia. No se impone consenso entre evaluadores ni se cambia el criterio del skill para igualar casos.
