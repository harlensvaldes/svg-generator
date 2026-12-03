# Análisis documental de prompts Doodle V2.1

## Resultado y alcance

La compactación viable consiste en trasladar al prompt las decisiones ya resueltas del dibujante y un contrato técnico localizado, manteniendo el conocimiento profesional en el perfil del especialista. No consiste en eliminar las obligaciones de ojos, marcas o regiones ni en imponer un límite universal de longitud.

Se revisaron `v2.1/evaluation-01/cases.json`, sus seis prompts efectivos, `intentions.json` y los bloques consolidados V2.1. Este informe propone una composición revisable y presenta un ejemplo; no modifica los prompts usados, la candidata, el dibujante, los skills, el motor ni los originales. No se generaron imágenes. No acredita que un prompt corto produzca mejor arte, mayor cumplimiento o menor consumo real: eso necesita evidencia posterior específica.

## Cuatro capas que hoy aparecen mezcladas

| Capa | Función | Ejemplo observado | Destino propuesto |
|---|---|---|---|
| Conocimiento profesional del perfil | Enseñar a interpretar y concebir el personaje | Principios de actuación, lista de fuentes de humor, «a large smile alone does not establish humor» | Permanece en el perfil y revisión del agente; no se copia como temario a cada prompt |
| Decisiones autónomas del dibujante | Resolver los campos abiertos antes de generar | Intención, premisa, pose, expresión y clasificación de rasgos registradas en `intentions.json` | Ficha conservada con procedencia; su resultado visual concreto entra en el prompt |
| Instrucciones visuales concretas | Decir qué debe aparecer y cómo debe leerse | Balance del caso 2, mirada del caso 1, postura fija del caso 5 | Brief del generador, sin reabrir decisiones mediante menús de alternativas |
| Obligaciones técnicas y explícitas | Restringir cualquier solución gráfica | Magenta/blanco, STROKE/MARK/REGION, ojo frente a pupila, variante, encuadre | Contrato explícito autosuficiente en cada prompt, especializado al caso y trazado a sus fuentes |

La distinción no significa que la teoría sea inútil. Ya fue utilizada por el especialista para decidir. Volver a pedir al generador que elija una premisa, después de haberle fijado una, puede reabrir una decisión cerrada; es un riesgo de redacción, no una causa demostrada de un resultado visual concreto.

## Medición reproducible de estructura

Se cuenta `len(prompt)` sobre la cadena Unicode de `cases.json`, incluidos espacios y saltos LF. No son bytes, tokens ni facturación. Los límites de sección son los encabezados literales del prompt. El bloque común incluye campos resueltos del brief, por lo que su longitud no equivale a texto prescindible.

| Caso | Total caracteres | Común resuelto | Variante técnica | Precedencia | Dirección artística general | Brief de actuación | Roles |
|---|---:|---:|---:|---:|---:|---:|---:|
| V21-01 | 9.782 | 4.903 | 530 | 660 | 2.943 | 524 | 222 |
| V21-02 | 9.866 | 4.989 | 530 | 660 | 2.943 | 526 | 218 |
| V21-03 | 10.023 | 5.172 | 530 | 660 | 2.943 | 464 | 254 |
| V21-04 | 10.138 | 4.989 | 624 | 660 | 2.948 | 699 | 218 |
| V21-05 | 8.625 | 4.648 | 530 | 660 | 2.105 | 492 | 190 |
| V21-06 | 8.689 | 4.785 | 530 | 660 | 2.105 | 423 | 186 |

Total: **57.123 caracteres**. La dirección artística general suma **15.987 caracteres, 28,0 %** del total; contiene conocimiento de oficio y guías que pueden transformarse en decisiones sin suprimir sus fines. La sección de precedencia suma 3.960 caracteres; conviene conservar su resolución técnica en forma compacta, no quitarla.

Hay **cero párrafos idénticos repetidos dentro de cada prompt**, comparando bloques separados por líneas en blanco y quitando espacios exteriores. Los casos 1–4 tienen 44 bloques así definidos; 5–6 tienen 33. Por tanto, un eliminador mecánico de párrafos duplicados no resolvería la redundancia principal.

Los seis prompts comparten **23 párrafos exactos**, que suman **4.513 caracteres sin separadores**. Esa repetición entre llamadas no es por sí sola un defecto: cada solicitud debe llevar sus obligaciones. Tampoco equivale a 4.513 caracteres eliminables de cada prompt.

## Redundancia semántica y fricción observada

| Tema | Dónde reaparece | Consolidación propuesta |
|---|---|---|
| Blanco regional, magenta y no rellenos extensos | `INK AND BACKGROUND`, `STRUCTURAL…`, `LINE QUALITY`, `FINAL VISUAL CHECK`, variante y `EXPERIMENTAL CONTRACT PRECEDENCE` | Una cláusula cromática y una cláusula de función STROKE/MARK/REGION, con la excepción específica expresa |
| Ojo/pupila y forma de representación | Campo ocular concreto, reglas genéricas de ojos anatómicos y dot eyes, revisión final, mapa de roles | Una representación ocular activa, incluyendo su permiso y su prohibición. Las ramas no aplicables quedan resueltas en la ficha |
| Marcas compactas | Permiso general de pupilas/fosas/pecas, mapa de roles restringido y «Do not add unlisted solid graphic features» | Lista cerrada de MARK de ese caso. El permiso general del perfil no introduce marcas que la ficha no autorizó |
| Simplicidad y detalle | Variante técnica, sección artística de variante y detalle del brief | Una cláusula de variante más los detalles propios del personaje |
| Actuación y humor | Catálogo de principios, catálogo de recursos cómicos, personalidad/intención/premisa y pose ya resuelta | Mantener la intención y su actuación concreta; dejar el repertorio de opciones en el conocimiento profesional |
| Fondo vacío y recursos prohibidos | Composición, precedencia, dirección artística, detalle del caso | Una prohibición explícita completa, sin omitir símbolos, objetos o texto |

Casos específicos:

- **V21-03:** el común permite dot eyes y pupilas compactas de forma genérica aunque la ficha exige exclusivamente regiones oculares huecas y el mapa dice `MARK: none`. La especificidad permite resolverlo, pero obliga a procesar una alternativa que no está autorizada en ese caso.
- **V21-04:** la variante dice «do not add … filled areas», después la precedencia aclara que no prohíbe MARK. Es necesario expresar esa distinción una vez de forma inequívoca. Su sección de precedencia también menciona el grosor de la básica aunque la variante activa es avanzada; ese recordatorio es innecesario en este caso.
- **V21-05:** la guía general invita a evitar posturas genéricas mientras el encargo exige frontalidad recta y brazos abajo. El brief concreto lo corrige, pero el prompt compacto debe transmitir directamente la pose explícita y no reabrirla.
- **V21-05/06:** no incluyen la sección `Humorous direction`, lo que ya es una selección correcta. Aun así mantienen comentarios generales sobre humor dentro de `Expressive restraint`; se puede conservar la personalidad resuelta sin imponer esa teoría al generador.
- **V21-01 a 06:** hay dobles puntos finales por interpolación de campos terminados en punto. Es ruido de composición, sin daño funcional demostrado; no debe confundirse con un problema artístico.

## Mecanismo compacto propuesto, sin implementación

1. **Seleccionar el contrato** de forma explícita: ensayo V2.1 y su enmienda, no permisos globales ni C1. El agente resuelve primero instrucciones explícitas; Doodle decide solo campos abiertos; defaults generales se aplican al final. No se vuelve a inferir neutralidad desde un campo abierto.
2. **Congelar la ficha artística y el mapa de rasgos** antes de generar: intención, pose, expresión, representación ocular, variante, encuadre y origen de cada decisión. Las fichas de 2/4 comparten identidad artística; solo cambia el detalle técnico de variante.
3. **Componer cuatro unidades operativas**: brief visual resuelto; variante activa; roles y ojos específicos; tinta/calidad/composición/salida. Mantener el tono Doodle y la intención comunicativa, no solo restricciones negativas.
4. **Trazar requisito → cláusula**. Para cada obligación relevante registrar fuente, condición de aplicación, cláusula efectiva y método de comprobación. Una rama no aplicable se marca como tal con motivo; no se borra una obligación para alcanzar una longitud objetivo. No enviar identificadores internos ni tablas de trazabilidad a la imagen.
5. **Comprobar el texto antes de generar**: sin placeholders; solo una variante; una representación ocular coherente por rasgo; toda REGION obligatoria cubierta; MARK permitidos enumerados; las prohibiciones de relleno no anulan los MARK; campos explícitos preservados; ningún bloque genérico vuelve a decidir la premisa. La medición de longitud informa, no aprueba.

Un cambio así requiere aprobación de la forma compacta como nueva candidata de composición: la autorización anterior exigía conservar los bloques consolidados completos. Este ejemplo es una propuesta documental y no se presenta como el prompt ejecutado en la tanda ni como sustitución retroactiva.

## Ejemplo compacto resuelto — V21-01

Se conserva la ficha del chico: no se inventa una nueva premisa, pose, expresión, ropa ni representación ocular. Los identificadores C1–C8 son anclas de trazabilidad del informe; no requieren etiquetas visibles en la imagen. Se incluye un contrato autosuficiente, no referencias a archivos que el generador no pueda leer.

```text
C1 SUBJECT AND ACTING
Create one clean, vector-like basic Doodle illustration of a boy with short tousled hair, a plain T-shirt, plain trousers and simple oversized sneakers. He is an aspiring little gentleman offering a grand bow, desperately trying to remain dignified while his own crossed oversized shoes spoil his composure. Communicate that comic contrast through the body and face, with visual charm, spontaneous expressive simplicity, selective exaggeration, recognizable anatomy and a readable silhouette; do not deform every feature or add detail merely to signal humor.

C2 POSE AND EXPRESSION
Three-quarter view: a ceremonious forward bow, one hand politely against his chest and the other arm slightly backward for balance. Knees bend unevenly; one oversized sneaker crosses awkwardly in front of the other. Torso and hips counter-tilt as he tries to recover balance. Keep two arms, two legs and the face clearly readable. Show embarrassed determination, not joy: a tight small closed mouth, one eyebrow trying to look composed and the other lifted in concern. Pupils look down toward his own crossed shoes.

C3 FRAMING
Square 1:1 canvas, one centered full-body subject with generous white margins. Keep all required hair, hands, fingers, clothing and shoe extremities inside the canvas; no intentional crop. Preserve the resolved pose, expression and coherent proportions.

C4 BASIC STRUCTURE
Use simple recognizable shapes, essential contours and very few necessary clothing, shoe and finger details. Use one uniform readable width for all external and internal structural strokes. Avoid tiny features, complex anatomy and dense repeated patterns. Keep required white regions and details legible and sufficiently separated; complexity is reduced, not character acting.

C5 STROKE, MARK, REGION AND EYES
STROKE defines body/clothing boundaries, outer eye contours, eyebrows, the closed-mouth line and essential finger divisions. REGION has a closed structural boundary and white independently colorable interior: sclera, face, hair shape, T-shirt, trousers and sneakers. The two eyes have closed magenta outer contours and clearly white sclera. Iris rings are not represented. Only the two pupils are authorized MARK: compact solid magenta dots without independently colorable interiors, separate from the eye contours and positioned to look toward the shoes. Do not fill a whole anatomical eye, add iris rings, hollow these intentional pupils or add unlisted solid marks. Explicit REGION requirements always remain hollow. MARK permission does not permit large filled surfaces; it does not change the uniform width of structural strokes.

C6 INK AND SURFACES
Use opaque #FF00FF (RGB 255,0,255) for every structural stroke and the two pupil marks; #FFFFFF for the background and every regional interior. No black, gray or other drawing color. White interiors apply to REGION, not the authorized compact MARK. Mouth cavities, tongue, visible teeth, hair masses, clothing, footwear and any other extended surface must remain outlined and white, never solid magenta. This case has a closed mouth; do not introduce a cavity. No color fills, solid dark areas, extended magenta patches, shadows, shading, hatching, gradients, textures or translucent marks.

C7 LINE INTEGRITY
Use smooth continuous strokes without accidental gaps, duplicate contours, overlapping scribbles or dense merged patches. Close all regional boundaries; intentional eyebrows, folds and the closed-mouth line may remain open. Preserve separation between each pupil and adjacent strokes and clear white space within and between required regions. Correct accidental filled or merged regions while preserving intentional pupil marks.

C8 BACKGROUND AND OUTPUT
Keep the background empty white: no ground line, cast shadow, props, scenery, sweat marks, decorative expression symbols, motion marks, text, labels or watermarks. Return only the illustration, without explanations or a visible checklist.
```

Longitud de este ejemplo: **3.977 caracteres**, frente a 9.782 del prompt efectivo V21-01 (**59,3 % menos texto**). Es una medición de esta redacción, no un objetivo ni una promesa de ahorro de tokens, coste o tiempo. La reducción no prueba equivalencia de comportamiento del generador.

## Trazabilidad de obligaciones del ejemplo

| ID de requisito | Fuente aplicable | Cláusula compacta | Qué conserva / comprobación posterior |
|---|---|---|---|
| A01 | Ficha V21-01: sujeto, personalidad, intención y premisa | C1 | Mismo personaje y contraste cómico; juicio artístico separado |
| A02 | Ficha V21-01: pose y expresión | C2 | Mismos gestos, peso, pies cruzados, mirada y boca; comparación visual con ficha |
| A03 | Perfil: identidad, actuación y moderación | C1, C2, C4 | Espontaneidad, personalidad, anatomía reconocible y exageración selectiva; no confundir detalles con humor |
| T01 | Común: proporción, encuadre, márgenes y conservación | C3 | 1:1, cuerpo entero y extremos protegidos; medir y observar sin inventar margen universal |
| T02 | Variante básica y sección artística básica | C4 | Grosor estructural uniforme, detalle esencial y regiones legibles; no incluye avanzada |
| T03 | Enmienda: STROKE/MARK/REGION | C5 | Función de cada clase, blancos regionales, lista cerrada de dos MARK; no reclasificar fallos a posteriori |
| T04 | Ficha ocular V21-01 y enmienda ojo/pupila | C5 | Contorno y esclerótica distintos de pupila; sin iris porque no se representa; no rellenar ojo completo |
| T05 | Enmienda: intención y tamaño/posición de pupila | C2, C5 | Mirada definida y carácter compacto; no altera grosor básico; no impone diámetro universal |
| T06 | Enmienda: coloración independiente | C5, C6 | Toda región explícitamente necesaria conserva blanco y frontera; los MARK no prometen superficie coloreable |
| T07 | Común: color, blanco y opacidad | C6 | Valores RGB solicitados, alcance a toda tinta, sin colores adicionales; medir sin normalizar |
| T08 | Común y enmienda: boca, lengua, dientes y superficies extensas | C6 | Permiso de pupilas no rellena otras superficies; boca cerrada del brief sin añadir cavidad |
| T09 | Común: cierres y líneas intencionales abiertas | C5, C7 | Cierres pertinentes y excepciones funcionales explícitas; revisar continuidad localizada |
| T10 | Común: suavidad, duplicados y separación | C4, C7 | Sin parches fusionados; pupilas y regiones legibles; inspección a escala de uso y detalles |
| T11 | Común: ausencia de rellenos/sombras/efectos | C6 | Lista completa con excepción restringida de MARK, no permiso general de relleno |
| T12 | Composición y detalle de ficha | C8 | Fondo vacío, sin símbolos, props, sudor, texto o guías de movimiento |
| T13 | Común: entrega gráfica y comprobación final | C7, C8 | Corregir incoherencias durante la construcción gráfica; devolver solo ilustración. No autoriza una segunda llamada ni retoque posterior |
| P01 | Perfil: prioridad y selección de decisiones abiertas | Ficha antes de C1–C8 | Se conserva en la resolución del agente; el generador recibe el resultado ya elegido, no instrucciones para volver a elegir |
| P02 | Enmienda: extracción y animación por separado | Informe de validación, fuera del prompt | No se elimina: es obligación de prueba posterior, no un contenido dibujable. Sin prueba, NO VERIFICADO |

Dot eyes no son aplicables al caso 1: no se añade su rama como alternativa. En un caso de dot eyes, la cláusula ocular se sustituiría por su representación intencional sin estructuras añadidas; en el caso 3 se exigirían las regiones separadas de esclerótica, iris y pupila sin MARK. Esto es especialización de condiciones, no retirada de obligaciones. La variante avanzada tendría su propia cláusula activa de tres grosores; no se enviaría junto con la básica.

## Límites y decisión propuesta

La trazabilidad anterior es una revisión documental del especialista, no una prueba formal de equivalencia ni un validador productivo. Las métricas se obtuvieron de los archivos actuales; no se midieron tokens exactos ni facturación. No se inspeccionaron imágenes como parte de este análisis de prompts y no se atribuyen aquí sus aciertos o defectos a la longitud.

No se ejecutó el ejemplo compacto. No se evaluó extracción, coloreado ni animación. No se construyó un compilador ni se cambiaron instrucciones instaladas. Para decidir una futura adopción sería necesario autorizar una comparación delimitada, conservar las fichas y contratos, y evaluar por separado cumplimiento técnico y comunicación artística; esa comparación no está ejecutada ni se inicia desde este informe.


## Addendum: arquitectura de composicion y fuentes vigentes

La propuesta se amplia en [prompt-architecture-proposal.md](prompt-architecture-proposal.md): skill independiente propuesto, nucleo comun y adaptador para capacidades reales, contraste de PrompTessor con fuentes oficiales consultadas el 3 de diciembre de 2026, parametros fuera del prompt cuando la superficie los expone, edicion localizada y referencias futuras con roles. Incluye un bloque artistico concreto para aprobacion futura, sin alterar Doodle instalado.

Los [ejemplos adicionales](prompt-examples-proposal.json) conservan tres fichas V2.1 y distinguen el caballito de mar reconstruido por el usuario de un prompt efectivo original. Cada ejemplo lleva matriz de obligaciones. [Registro de fuentes y capacidades](prompt-sources.json). La reduccion de texto original conserva su alcance documental; no se ha probado equivalencia generativa ni se han efectuado nuevas generaciones.
