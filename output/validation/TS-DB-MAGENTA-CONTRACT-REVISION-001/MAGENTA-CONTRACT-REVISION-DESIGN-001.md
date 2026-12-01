# MAGENTA-CONTRACT-REVISION-DESIGN-001

TS-DB-MAGENTA-CONTRACT-REVISION-001 · 1 de diciembre de 2026 · Diseño experimental propuesto, pendiente de decisión del Owner.

Se propone permitir en básica una clase limitada de marcas compactas de tinta, conservando el grosor uniforme de las líneas y las regiones coloreables huecas. La distinción depende de la función gráfica y del resultado visible: un punto de pupila puede ser MARK; una cavidad bucal abierta sigue siendo REGION aunque sea pequeña. La variante avanzada conserva sus regiones huecas y su jerarquía de grosores, sin habilitar MARK sólidos en esta revisión.

Este entregable es exclusivamente de diseño. No cambia el contrato vigente ni crea referencias visuales. La autorización del Owner para una fase posterior deberá distinguir construcción de assets, integración del contrato y ejecución experimental; ninguna de ellas se deriva automáticamente de aceptar este documento.

## 1. Evidencia y alcance de la propuesta

El Owner aceptó MAGENTA-REFERENCES-IMPLEMENTATION-001 como biblioteca experimental. El arquitecto aceptó INK-PRIMITIVES-TEST-001 como evidencia experimental, según las instrucciones de esta operación. Se conservan los estados y reservas escritos en esos expedientes históricos: esta decisión posterior no reescribe sus informes.

Fuentes consultadas:

- [Contrato vigente](../../../.agents/skills/trazostudio-magenta/SKILL.md) y sus referencias [común](../../../.agents/skills/trazostudio-magenta/references/common-prompt.md), [básica](../../../.agents/skills/trazostudio-magenta/references/basic-variant.md), [avanzada](../../../.agents/skills/trazostudio-magenta/references/advanced-variant.md) y [validación](../../../.agents/skills/trazostudio-magenta/references/validation.md).
- [Diseño de referencias anterior](../TS-DB-MAGENTA-REFERENCES-001/MAGENTA-REFERENCES-DESIGN-001.md), [implementación](../TS-DB-MAGENTA-REFERENCES-IMPLEMENTATION-001/MAGENTA-REFERENCES-IMPLEMENTATION-001.md) e [índice positivo](../TS-DB-MAGENTA-REFERENCES-IMPLEMENTATION-001/generator-index.json).
- [Ensayo de primitivas](../TS-DB-INK-PRIMITIVES-001/INK-PRIMITIVES-TEST-001.md), [resultados](../TS-DB-INK-PRIMITIVES-001/results.json), [permisos](../TS-DB-INK-PRIMITIVES-001/additional-metrics.json) y [configuración](../TS-DB-INK-PRIMITIVES-001/configuration.json).

El ensayo determinista comprende 160 casos y 320 extracciones repetibles. Los discos se reconstruyeron como trazos casi puntuales con grosor; las elipses sólidas, como cápsulas; las cejas de superficie, como uno o varios perfiles, hasta diez paths. No se observó ramificación en las superficies ensayadas. La boca mínima MP-009-w2-s1-alone pasó de una cavidad a dos regiones. Algunos huecos menores ya faltaban en la máscara inicial. El contexto exterior cambió métricas aun sin contacto con el rasgo.

Esto justifica ensayar marcas simples, no certificar pupilas o fosas generadas. Un disco sintético de 64 px reconstruido con buena superposición tampoco justifica una pupila de cualquier tamaño. Los cocientes d/w y los límites de clasificación del ensayo son descriptores de esos casos; no se incorporan como reglas universales.

### Alternativas consideradas

| Alternativa | Consecuencia | Propuesta |
|---|---|---|
| Mantener la prohibición absoluta de rellenos | Conserva coherencia histórica, pero no estudia la distinción entre marca y región | Mantenerla como control C0 |
| Añadir una excepción solo al final de básica | Contradice las invariantes y el prompt común vigentes, que prohíben todo relleno | Descartar |
| Redefinir el común por clases y habilitar MARK de manera explícita por variante | Permite una excepción acotada sin relajar REGION ni avanzada | Adoptar como candidato C1 |
| Permitir cualquier sólido por debajo de un tamaño o d/w | Convierte mediciones locales en autorización general y puede admitir sombras/manchas | Descartar |

Los nombres C0 y C1 son identificadores de tratamientos, no versiones publicadas del skill. Los nombres de nuevos assets que aparecen más adelante son destinos propuestos; esos archivos no existen como resultado de esta operación.

## 2. Contrato gráfico experimental

### 2.1 Clases operativas

Las clases describen la intención del elemento de entrada. No dependen del número de paths que después produzca el motor. Un límite de REGION está hecho de trazos, pero se evalúa como frontera de una superficie. Un MARK puede extraerse como un trazo corto; eso no lo convierte retroactivamente en un STROKE del contrato.

| Clase | Definición y prueba de intención | Representación | Resultado esperado para coloreado |
|---|---|---|---|
| STROKE | La información está en el recorrido de una línea: ceja lineal, pliegue o boca cerrada. Se describe por trayectoria y grosor, sin querer representar una superficie interior | Trazo continuo, abierto o cerrado cuando su función lo requiera. En básica, una anchura común; en avanzada, jerarquía funcional | La tinta se protege. Un trazo abierto aislado no ofrece cavidad. Si delimita deliberadamente una superficie, esa superficie se registra como REGION |
| MARK | Acento compacto deliberadamente de tinta, sin interior que se pretenda colorear. Su función puede expresarse como «un punto/disco aquí» sin requerir un perímetro anatómico detallado | En esta propuesta: punto o disco compacto simple, opaco y aislado. No incluye blobs alargados, bandas, cuñas ni agrupaciones que simulen un relleno | Toda su tinta queda protegida; no se exige región interior ni permiso para recolorearlo |
| REGION | Superficie identificable cuya extensión o cavidad debe conservarse, potencialmente coloreable, aunque en una salida concreta se deje blanca | Frontera cerrada con interior blanco; divisiones anatómicas pertinentes también delimitadas. Borde compartido dibujado una sola vez | Región interior identificable y editable cuando se ejecute el coloreado; su frontera queda protegida |

STROKE no significa ausencia de área física de tinta: toda línea raster tiene anchura. REGION no significa relleno de color ya aplicado: en el boceto experimental sigue blanca. La uniformidad básica se aplica a los STROKE y a los trazos de frontera de REGION; el diámetro de un MARK no es una segunda anchura de línea ni permite variar arbitrariamente el grosor de las demás líneas.

### 2.2 Admisión de una marca sólida

Un candidato es MARK admisible únicamente si satisface todas estas condiciones:

1. **Permiso de variante:** se usa en básica experimental. Avanzada no habilita MARK sólidos en este candidato.
2. **Función explícita:** es una marca puntual/disco, una pupila icónica compacta o una fosa nasal icónica simple; se acepta deliberadamente que esa marca no pueda colorearse por dentro. Una fosa de anatomía delimitada se trata como REGION, no como MARK.
3. **Geometría simple y local:** conserva la lectura de un acento compacto; no necesita una silueta irregular, una banda afinada, varias ramas o una elipse alargada para comunicar la forma. Las fosas largas se resuelven como STROKE uniforme o REGION, según intención, en lugar de autorizar su relleno.
4. **Escala contextual:** sigue siendo un detalle frente al órgano y al sujeto, no ocupa el ojo entero, no sustituye una nariz, una cavidad o un parche de pelo. Se revisa en la imagen nativa y en la vista de uso prevista. No se decide solo por el diámetro en píxeles.
5. **Separación y legibilidad:** se distingue de contornos vecinos y no se funde con otra marca o línea. En una pupila representada dentro de un ojo delineado queda espacio blanco legible alrededor de ella. No se promete una distancia universal.
6. **Ausencia de función tonal o textural:** no es sombra, volumen, degradado, trama, estampado ni una multitud de puntos que en conjunto oscurecen una zona. La evaluación incluye el conjunto de marcas, no solo cada una por separado.
7. **Conservación funcional verificable:** cuando se evalúe el motor, la salida debe seguir comunicando esa marca sin borrar otro rasgo requerido ni generar cavidades espurias. La admisión conceptual no sustituye este control posterior.

Si una función no es inequívoca, el evaluador marca INDETERMINADO y localiza el caso; no convierte una superficie indebida en MARK después de ver que el generador la rellenó. En la generación, la resolución conservadora es un STROKE legible o una REGION hueca. Un detalle esencial no se elimina para conseguir un aparente cumplimiento.

| Caso | Clase y decisión propuesta |
|---|---|
| Punto aislado expresamente solicitado como marca | MARK básico, sujeto a las condiciones anteriores |
| Pupila circular compacta dentro de ojo legible | MARK básico opcional; también puede seguir hueca como REGION |
| Iris o pupila que el usuario quiere colorear por dentro | REGION; el permiso de MARK no anula esa intención |
| Fosa icónica resuelta con un pequeño disco | MARK básico candidato, pendiente de validación generativa y funcional |
| Fosa larga dibujada con una curva de grosor uniforme | STROKE si se busca una indicación lineal; REGION si se necesita la apertura delimitada |
| Elipse sólida alargada o gota anatómica irregular | Fuera de la autorización MARK; estudiar separadamente, conservarla hueca si es superficie |
| Ceja de línea curva uniforme | STROKE preferido en básica |
| Ceja de banda o cuña sólida | Superficie indebida; no se rescata llamándola MARK |
| Ceja de banda delimitada y blanca | REGION posible, pero secundaria al STROKE en básica; no implica autorización de una banda rellena |
| Boca cerrada | STROKE; no exige inventar una cavidad |
| Boca abierta, lengua, dientes | REGION y límites estructurales; cavidades e interiores blancos |
| Mancha de dálmata, parche de pelo, neumático o ropa oscura | REGION aunque sea pequeña; su función es superficie/patrón, no acento puntual |
| Zona oscura formada por muchos puntos | Textura/relleno indebido; no es una colección admisible de MARK |

### 2.3 Reglas comunes y permisos por variante

Permanecen invariantes: tinta objetivo #FF00FF, fondo #FFFFFF opaco, REGION blancas, cierre de superficies, líneas abiertas intencionales permitidas, legibilidad, anatomía/expresión/encuadre solicitados y ausencia de sombras, degradados, hachurado y texturas densas. Los bordes suavizados se documentan aparte de los colores objetivo; el detector tolerante no certifica RGB exacto.

El común define MARK como posibilidad condicionada, **sin habilitarlo por sí mismo**. La variante básica habilita solo los casos anteriores; avanzada no habilita ninguno en esta revisión. Así desaparece la contradicción entre «ningún relleno, ninguna variante puede anularlo» y una excepción posterior. Se conserva la prohibición absoluta de rellenar REGION y de usar superficies de tinta para tono o volumen.

| Aspecto | Contrato anterior C0 | Candidato C1 básica | Candidato C1 avanzada |
|---|---|---|---|
| Grosor | Básica uniforme; avanzada jerárquica | Uniforme en líneas y fronteras | Jerarquía exterior/estructura/detalle |
| Pupilas | Siempre huecas | MARK compacto opcional o REGION hueca | Huecas |
| Fosas | Siempre huecas | MARK compacto opcional, STROKE icónico o REGION hueca según intención | Aberturas delimitadas y huecas |
| Cejas | Detalles/regiones huecos bajo el común estricto | Preferir línea uniforme; banda hueca si se representa una superficie; nunca cuña sólida | Detalles delineados y control de grosor; sin superficie sólida |
| Boca cerrada | La literalidad «todo rasgo hueco» puede inducir regiones innecesarias | Línea abierta intencional admitida explícitamente | Línea si está cerrada; cavidad hueca si está abierta |
| Boca abierta y superficies coloreables | Huecas | Huecas | Huecas |
| Puntos/discos sólidos | Prohibidos | Solo MARK local deliberado | Sin nueva autorización |
| Grandes sólidos, sombras, degradados | Prohibidos | Prohibidos | Prohibidos |
| Validación de interiores | Blanco en todos los rasgos delimitados | Blanco obligatorio en REGION; ausencia de cavidad deliberada en MARK | Blanco en REGION; sin MARK sólido |

Una futura integración tendría que actualizar conjuntamente las invariantes del SKILL.md, el común, el bloque básico, el avanzado y la validación. También debería revisar instrucciones o selectores externos que copien la prohibición antigua. Este documento solo identifica esa dependencia; no modifica esos archivos ni las funciones de formatos-boceto o dibujante-bocetos.

## 3. Prompts completos propuestos

Se mantienen SUBJECT, FRAMING, POSE, EXPRESSION, ASPECT_RATIO y VARIANT y sus reglas de resolución actuales. Las instrucciones generativas continúan en inglés. No se introducen nuevos parámetros obligatorios. Un pedido que requiera que una superficie sea coloreable prevalece sobre la opción de hacer una marca no coloreable; si se pidiera a la vez un relleno incompatible se deberá resolver esa contradicción material antes de generar.

Los tres bloques siguientes son módulos íntegros, sin texto normativo implícito. El prompt básico completo es **COMMON seguido de BASIC**, separados por dos saltos de línea; el avanzado es **COMMON seguido de ADVANCED**. Se sustituyen los cinco marcadores del común y se selecciona exactamente un bloque de variante. No se concatenan ambas variantes, no se adjuntan las tablas o diagnósticos humanos y no se añade únicamente a una condición una frase sobre referencias. Esta composición especifica todo el texto de cada prompt, sin sufijos de corrección.

### 3.1 COMMON

```text
Create a clean uncolored technical ink illustration of [SUBJECT].
Framing: [FRAMING]. Pose: [POSE]. Expression: [EXPRESSION].
Aspect ratio: [ASPECT_RATIO].

PURPOSE
Prepare a readable drawing for later stroke extraction and possible coloring in TrazoStudio. Preserve the requested subject, style, anatomy, pose and expression. Use a clean vector-like appearance without turning the subject into a technical chart.

INK AND BACKGROUND
Use opaque magenta (#FF00FF, RGB 255, 0, 255) for all drawing ink.
Use pure opaque white (#FFFFFF) for the background and every REGION interior.
Do not use black, gray, other drawing colors, translucent ink, shadows, shading, hatching, gradients or dense textures.

THREE GRAPHIC ROLES
A STROKE communicates a line through its path and width, such as a fold, a line eyebrow or a closed-mouth line. It may remain intentionally open. Its physical ink width is not a filled anatomical surface.
A MARK is a deliberately non-colorable compact ink accent. It has no interior intended for coloring. A MARK is allowed only when the selected variant explicitly permits that use. This common definition alone does not permit solid marks.
A REGION communicates a bounded surface or an open cavity that may need coloring. Draw its boundary with a white interior. Close its boundary and preserve any meaningful internal compartments. Draw shared boundaries only once.

KEEP SURFACES HOLLOW
Open mouth cavities, visible tongues and teeth, irises or other surfaces intended for coloring, hair and fur patches, coat spots, clothing, footwear and accessories remain white inside their outlines, even when normally dark.
Never replace an open mouth cavity with a closed-mouth line to avoid drawing its interior.
Never call a filled surface a MARK merely because it is small. A colorable region remains a REGION at every size.
Do not use a solid wedge or band for an eyebrow, a large solid magenta patch, or a cluster of marks that merges into a filled area.

READABILITY AND LINE QUALITY
Keep continuous, smooth, opaque lines and clearly separated details. Avoid accidental gaps, duplicate contours, overlapping scribbles and merged features.
Keep intended white openings visibly open. Simplify or enlarge an essential feature when needed; do not silently omit it or fill its cavity.
Do not infer universal size or spacing ratios from an example. Judge the feature in the requested composition and at the intended viewing size.

COMPOSITION
Center the subject with generous white margins. Keep all features required by the selected framing inside the canvas.
Keep the background empty and white, without ground lines, cast shadows, decorative elements, labels, text or watermarks.

FINAL CHECK
Apply the selected variant's line-width rules and MARK permissions.
Check that every REGION has a readable white interior and every essential feature remains recognizable. Any permitted MARK must remain a small deliberate ink accent, separated from nearby features, without a colorable interior or a shading role.
Return only the requested illustration, without labels, explanations or a visible checklist.
```

### 3.2 BASIC

```text
BASIC EXPERIMENTAL VARIANT
Use simple, recognizable shapes and only the essential details needed to identify the subject and convey the requested expression.

UNIFORM LINES
Use one uniform, clearly readable width for external contours, internal STROKE lines and REGION boundaries. Avoid a deliberate thick-to-thin hierarchy, tapered ink wedges, tiny anatomy and dense repeated patterns.
Prefer a single uniform curved STROKE for each eyebrow. A white outlined eyebrow region may be used when a bounded surface is actually needed; never fill an eyebrow band or wedge.
Represent a closed mouth with a simple uniform line. If the requested mouth is open, keep its cavity and meaningful visible tongue and tooth regions outlined and white.

LIMITED OPTIONAL MARKS
You may use isolated points or compact circular disks as deliberate non-colorable ink accents. You do not have to add MARKs.
Compact iconic pupils and simple iconic nostril indications may use such MARKs when their exact surface outline is not needed. Keep the eye or surrounding facial structure readable, with visible white separation around a pupil inside an outlined eye.
A nostril may instead be a short uniform STROKE when a line indication is intended, or a hollow REGION when the opening's shape matters.
Use a hollow REGION for any pupil, iris or other feature whose interior is intended for coloring.
A MARK's diameter does not establish a second line width. Keep every line at the common uniform width.
Do not use elongated solid ellipses, irregular blobs, solid anatomical bands, large disks, filled eyes, filled nose shapes or solid open-mouth cavities as MARKs. Do not scatter points as texture or merge marks into a patch.
Judge compactness relative to the surrounding feature and the whole subject, not a fixed pixel size. If a candidate mark is ambiguous, use a readable uniform STROKE or a hollow REGION according to its meaning.

CHECK THE BASIC RESULT
Keep essential features legible. All REGION interiors remain white. Only the limited deliberate MARKs above may be solid magenta; no solid surface, shadow, gradient or dense pattern is permitted.
```

### 3.3 ADVANCED

```text
ADVANCED VARIANT
Use a controlled selection of meaningful anatomical and structural details appropriate to the subject: facial features, joints, claws, clothing folds, seams, accessories and surface patterns where relevant.

LINE HIERARCHY
Use thick external contours, medium structural lines and thinner but clearly readable internal details. Keep every line opaque and distinct, with enough white separation to preserve small features.
Use hierarchy through line widths, not through filled anatomical bands, solid wedges, shading or clusters of ink.

HOLLOW ANATOMY AND REGIONS
This advanced variant does not permit solid MARKs. Do not import the basic variant's optional solid points or disks.
Keep pupils and nostril openings outlined with readable white centers. Delimit anatomical regions and meaningful internal compartments with white interiors.
Keep an open mouth cavity, its visible tongue and its visible teeth outlined and white. A genuinely closed mouth may be a line; it must not replace a requested open mouth.
Represent eyebrows with controlled lines or white outlined regions, never solid bands or wedges.
Keep coat spots, hair and fur patches, clothing, footwear and accessories white inside their outlines, even when normally dark.

CHECK THE ADVANCED RESULT
Preserve the requested anatomy and expression without crowding details. Do not add solid points, solid disks, filled surfaces, shadows, hatching, gradients or dense textures.
The common REGION, ink, white-background, composition and readability rules remain mandatory.
```

**Consistencia prevista:** no queda en COMMON una prohibición universal de MARK seguida de una excepción oculta. La prohibición de rellenar REGION es absoluta en los tres bloques. BASIC no exige dibujar marcas, ni ordena hacer sólida toda pupila/fosa; ADVANCED deshabilita expresamente la clase sólida. Las bocas abiertas no se simplifican a cerradas para superar la revisión.

## 4. Nuevos assets positivos propuestos

### 4.1 Conjunto básico experimental independiente

Se propone una biblioteca candidata `experimental-contract-v2/`, separada de `experimental-1`. No se cambian nombres, bytes, manifiestos, índice ni assets anteriores. Los nueve assets originales permanecen como referencias de C0 y de su intervención visual R1; los expedientes conservan su reserva sobre dientes. No se presenta la nueva biblioteca como reparación silenciosa de esos originales.

Nuevos archivos positivos previstos: dos maestros SVG, una composición SVG y su PNG, **cuatro archivos**. Sin imágenes de IA, fuentes, scripts incrustados, recursos externos ni vínculos SVG entre archivos. Composición mediante geometría incrustada; solo el PNG compuesto se seleccionaría como entrada visual. Estos archivos no se crean aquí.

| ID / destino propuesto | Dimensiones | Contenido y función |
|---|---|---|
| P11 `positive/basic-strokes-marks-v2.svg` | 1024 × 512 | Línea uniforme, puntos/discos compactos y ejemplos faciales icónicos aislados, sin formar un rostro |
| P12 `positive/basic-regions-v2.svg` | 1024 × 512 | Superficies blancas, boca abierta compartimentada y relación entre contorno exterior, marca y región |
| P13 `positive/positive-basic-experimental-v2.svg` | 1024 × 1024 | P11 arriba y P12 trasladado 512 en y, escala 1:1, geometrías incrustadas |
| P13-R `positive/positive-basic-experimental-v2.png` | 1024 × 1024 RGB opaco | Exportación canónica de P13, sin pérdida ni reescalado posterior |

Tinta #FF00FF y fondo #FFFFFF. Unidad de dibujo u=8; todas las líneas básicas usan 8 unidades. Las superficies solo se rellenan de magenta si pertenecen a los discos MARK expresamente diseñados. Se adopta como objetivo de construcción una separación blanca entre elementos no conectados de 3 veces su grosor de línea mayor, y núcleos blancos amplios en REGION. Son objetivos de estos assets, sujetos a medición tras rasterizar, no condiciones universales de un personaje ni garantías de su reducción por el generador.

Cada maestro organiza seis espacios invisibles de 288 × 208 con orígenes (48,32), (368,32), (688,32), (48,272), (368,272), (688,272). No se dibujan rejillas, rótulos ni marcos de panel. Las posiciones exactas que no se fijan abajo las resolvería el constructor dentro de esas envolventes, sin contacto accidental, recorte ni configuración de rostro. Si una geometría no cumple los objetivos, se devuelve a revisión; no se comprime para hacerla caber.

### 4.2 P11 y P12

| Maestro / espacio | Geometría propuesta | Enseñanza positiva |
|---|---|---|
| P11-1 | Tres STROKE separados: horizontal, curva y diagonal; ancho 8; envolventes individuales de hasta 160 × 40 | Uniformidad y línea abierta intencional |
| P11-2 | Tres discos aislados de diámetros 16, 24 y 32, distribuidos sin sugerir ojos | MARK opcional a tres escalas didácticas; los diámetros no son umbrales de admisión |
| P11-3 | Ojo icónico aislado, contorno elíptico 120 × 88 de ancho 8; un disco pupilar central de diámetro 24, con blanco alrededor | Pupila MARK dentro de una REGION/estructura ocular legible; no relleno del ojo |
| P11-4 | Disco de diámetro 16 y, lejos de él, una curva corta de largo 48 y ancho 8; motivos no agrupados como nariz | Alternativas de fosa icónica: MARK o STROKE; no elipse sólida anatómica alargada |
| P11-5 | Ceja: una sola curva de ancho 8, cuerda 120 y flecha 20 | STROKE preferido; sin cuña ni banda sólida |
| P11-6 | Boca cerrada: curva única de ancho 8, cuerda 120, flecha 20 de signo opuesto | Línea de boca cerrada, sin cavidad inventada |
| P12-1 | Círculo de radio 36, ancho 8, interior blanco | Alternativa hueca de pupila/REGION |
| P12-2 | Elipse de radios 44 y 28, ancho 8, interior blanco | Apertura delimitada cuando su forma importa |
| P12-3 | Cavidad esquemática de 240 × 176, esquinas radio 32, con dos dientes y lengua; especificación abajo | Boca abierta con compartimentos blancos |
| P12-4 | Mancha irregular cerrada en envolvente 160 × 112, ancho 8, interior blanco | Una superficie normalmente oscura sigue siendo REGION; no MARK |
| P12-5 | Contorno redondeado 200 × 152, ancho 8, con disco MARK de diámetro 24 separado y fuera del centro | La marca interior es tinta protegida; la superficie envolvente permanece potencialmente coloreable |
| P12-6 | Dos contornos anidados 184 × 136 y 104 × 56, ancho 8, ambos sin relleno | Regiones independientes y espacio blanco entre límites |

Para P12-3, coordenadas locales de la celda: cavidad desde (24,16) a (264,192). Dientes triangulares con bases sobre el tramo superior recto (56,16)–(128,16) y (160,16)–(232,16), y ápices (92,80), (196,80). Bases de 72 y altura 64, frente a los 40 × 32 del diseño anterior. Los segmentos superiores compartidos se dibujan una sola vez. Lengua de envolvente 80 × 48, centrada en x=144 y unida al borde inferior; su curva superior queda alrededor de y=144. La cavidad restante debe seguir conectada, sin cerrar el paso entre dientes y lengua. El constructor fijaría las curvas precisas y las verificaría, no simularía huecos tapando tinta con blanco.

La ampliación de dientes es una decisión propuesta para este nuevo maestro. No se declara resuelta la reserva histórica ni medido un núcleo blanco de los nuevos dientes. Las comprobaciones futuras incluirán áreas, discos blancos inscritos y centros blancos, además de legibilidad; cualquier mínimo geométrico deberá confrontarse con el raster real.

En P11-3 la separación vertical nominal entre pupila y borde interior del ojo es 44 − 4 − 12 = 28 unidades. Se propone la altura 88 para dejar holgura frente al objetivo local de 24; el constructor comprobará también la distancia mínima completa entre bordes y su rasterización. Esta comprobación de diseño no acredita una exportación todavía inexistente.

No se propone una nueva positiva avanzada en esta operación: su contrato sigue sin sólidos y se puede reutilizar la positiva avanzada anterior, por hash, con su reserva documentada. Si la revisión humana detecta incompatibilidad con C1, se detiene su selección y se rediseña en una fase autorizada; no se cambia a mitad del ensayo.

### 4.3 Tres láminas diagnósticas exclusivamente humanas

Se proponen tres maestros SVG y sus tres PNG, **seis archivos adicionales**, bajo `diagnostic-human-only/`. Cada lámina: 1024 × 1536, cabecera de 128, seis filas de 224 y margen inferior de 64; columnas «admisible en este contexto» y «incumplimiento». Se permiten rótulos humanos, texto vectorizado y flechas. Tinta magenta, fondo blanco; las violaciones de color se explicarían por rótulo, sin añadir negro/gris como tinta. No se generan estos archivos aquí.

| Lámina propuesta | Seis comparaciones |
|---|---|
| D11 `common-rules-v2` | STROKE abierto intencional / frontera REGION rota; REGION hueca / REGION rellena; boca abierta blanca compartimentada / cavidad sólida; separación / fusión; detalle legible / hueco colapsado; marca local **condicionada al permiso básico** / acumulación tonal. Esa última fila no concede permiso común para avanzada |
| D12 `basic-experimental-v2` | Anchura uniforme / jerarquía deliberada; punto/disco local / parche grande; pupila compacta con blanco alrededor / ojo entero relleno; fosa icónica simple / blob anatómico alargado; ceja de línea / ceja de cuña; boca cerrada lineal y boca abierta hueca como casos distintos / sustitución de la abierta por una línea |
| D13 `advanced-v2` | Jerarquía legible / líneas indiferenciadas cuando hay funciones distintas; pupila hueca / disco sólido; fosa delimitada blanca / marca sólida; ceja delineada / banda rellena; boca abierta con órganos blancos / cavidad o lengua sólidas; detalle separado / congestión o trama |

Las leyendas identificarían clase, variante y motivo del dictamen. Ningún ejemplo negativo se incluiría en un índice generativo, ni se mostraría a los contextos que generen imágenes, ni se extraería por glob de carpetas. El índice futuro enumeraría solo positivos permitidos, versión, variante, rol y hashes; un nombre «diagnóstico» no es un mecanismo suficiente de exclusión.

Inventario futuro de este diseño: cuatro archivos positivos y seis diagnósticos, diez assets nuevos como máximo bajo esta propuesta. Diseñar y aceptar estos diez no autoriza a crearlos en la operación actual. Las láminas diagnósticas nunca sustituyen la positiva P13-R.

## 5. Extracción, coloreado y protección de tinta

| Materia | Evidencia actual | Consecuencia propuesta y límite |
|---|---|---|
| Selección de tinta | El ensayo usó la máscara real del motor con el perfil magenta de baseline | STROKE, MARK y fronteras REGION son tinta por igual. Las clases del contrato no cambian el detector ni garantizan RGB exacto |
| Reconstrucción de MARK | Discos sintéticos pueden volverse trazos casi puntuales gruesos | Revisar aspecto y posición final, no solo XML válido. No exigir fill SVG para demostrar una marca visual |
| Reconstrucción de superficies | Elipses se vuelven cápsulas y cejas pueden dividirse en perfiles | No ampliar la excepción a superficies anatómicas complejas. Múltiples paths no son prueba de ramas |
| Segmentación original | Un MARK interior no creó por sí mismo una cavidad; el exterior cerrado siguió disponible en los casos probados | El colorista puede colorear la región envolvente preservando la isla de tinta. Contactos, fusiones y muchos MARK siguen sin validación |
| Permisos | En el ensayo, toda tinta de cada imagen estaba protegida por su propio mapa | La admisión de MARK no autoriza al colorista a borrar o recolorear sus píxeles. La región interior de un MARK no se espera porque no existe |
| Reconstrucción como nueva fuente | La protección posterior cubre la reconstrucción, no recupera tinta original perdida | Mantener el original como fuente de coloreado y procedencia. No sustituirlo automáticamente por el PNG del SVG |
| Cavidades REGION | Pueden desaparecer antes de extraer o subdividirse después | Revisar máscara, geometría final y regiones por separado. Un ID de región o un área de un píxel no acredita una cavidad útil |
| Animación | No hubo reproducción en VideoScribe | Toques gruesos y perfiles múltiples pueden tener comportamientos distintos al dibujarse; son riesgos inferidos, no animación validada |

Las clases son semántica de autoría y evaluación, no etiquetas que el motor actual reciba o identifique automáticamente. No se diseña aquí un clasificador nuevo ni un esquema obligatorio de metadatos de producción. Para el experimento bastaría una anotación externa por rasgo, con función prevista, clase evaluada, ubicación y razón.

El futuro colorista debería distinguir qué superficies se esperan colorear y qué tinta debe conservar. Una pupila MARK no admite una orden de cambiar su interior de color sin cambiar la representación original; si ese uso se prevé, se solicita antes una pupila REGION. Los trazos y el contorno de REGION también permanecen protegidos. La parte blanca del ojo, la cavidad bucal y la ropa no pueden reclasificarse como MARK para eludir el coloreado.

Se conservarían originales, máscara real, mapas de permisos, regiones y exportaciones. Una futura prueba E2E de coloreado deberá aplicar color mediante las implementaciones existentes y comprobar que la tinta protegida permanece idéntica y que las superficies requeridas son alcanzables sin fugas. Los permisos sintéticos ya medidos no acreditan esa exportación ni un colorista completo.

## 6. Criterios de validación propuestos

Se mantienen dictámenes separados: conformidad gráfica visual, color técnico, extracción, topología/coloreado y animación. Ningún PASS de un plano sustituye a otro. Estados por criterio: PASS, FAIL, NO APLICA, NO VERIFICADO; INDETERMINADO se usa para la clasificación semántica pendiente y no cuenta como éxito. Un rasgo exigido que falta es FAIL, nunca NO APLICA.

### 6.1 Antes de usar nuevos assets

En una fase futura se verificarían XML, recursos autocontenidos, dimensiones y viewBox, paleta declarada, anchuras básicas de 8, cierres reales, límites compartidos únicos, separación, ausencia de recortes y equivalencia de maestros/composición. Tras rasterizar se medirían dimensiones/opacidad, distribución RGB, núcleo magenta, blanco de REGION, áreas/continuidad, y legibilidad nativa y reducida. Se revisarían por separado los diez assets y su índice; los diagnósticos quedarían fuera de cualquier selección automática.

La eficacia generativa de los nuevos assets seguiría pendiente incluso si pasan la construcción y el motor. Las marcas dentro de ojo y contorno, los dientes y las curvas nuevas necesitan su propio procesamiento existente; no heredan PASS por parecerse a MP-002 o a P01.

### 6.2 Sobre las primeras salidas generativas futuras

| Criterio | Evidencia exigida para declararlo satisfecho |
|---|---|
| Paleta objetivo y opacidad | Inspección visual y medida RGB por separado; registrar exactitud, desviaciones y antialias, sin «corregir» el original |
| Básica uniforme | Comparar segmentos exteriores e interiores largos alejados de cruces y puntas; no contar diámetros de MARK como anchuras de línea |
| Avanzada jerárquica | Jerarquía funcional observable donde existan esas funciones, detalles legibles y sin sólidos |
| MARK | Permiso básico, función de la lista admitida, compacto, local, no coloreable, separado, sin efecto tonal acumulado ni sustitución de REGION |
| REGION | Interior blanco reconocible, cierre y compartimentos requeridos conservados; no basta con que aparezca alguna región minúscula |
| Fidelidad a solicitud | Sujeto, estilo, pose, expresión y encuadre; la boca del león sigue abierta y los rasgos esenciales no desaparecen |
| Reconstrucción | Comparación original → máscara → previsualización SVG; evaluar presencia, forma, posición y legibilidad de cada rasgo |
| Coloreado | Regiones requeridas alcanzables y tinta preservada con el flujo existente; si solo se miden permisos se declara ese alcance |
| Referencias visuales | Ausencia de copia de lámina, filas, motivos flotantes, rostro extra, simplificación de estilo o anatomía ajena a la petición |

La inspección sería a resolución nativa y en una vista común de 512 × 512, derivada sin sustituir el original; se registran defectos que solo aparecen al reducir. Si una imagen no es cuadrada, se contiene proporcionalmente en esa vista sin deformarla. La escala de uso final se revisará cuando se conozca. No se exige que el motor produzca un único path por MARK ni la relación 3:2:1 literal en avanzada.

Se propone fijar, antes de generar, una ficha por sujeto de rasgos requeridos y alternativas admisibles. Tras generar, dos evaluadores ciegos al tratamiento anotan independientemente cada rasgo según su función; no pueden legitimar un relleno de pelo como «punto» porque les convenga. Conservarían desacuerdos y adjudicación razonada, sin nuevas generaciones para resolverlos. La forma resultante puede revelar indirectamente la condición; el ciego no se presenta como perfecto.

## 7. Protocolo generativo actualizado

### 7.1 Preguntas y controles

La comparación anterior de 48 llamadas tenía un solo contrato textual: sin/con referencia. Comparar ahora «C0 sin referencia» contra «C1 con nuevos MARK visuales» confundiría contrato y referencia. El diseño principal propuesto es factorial 2 × 2, con **la misma referencia positiva por variante en las dos condiciones contractuales**.

| Celda | Texto | Referencia visual |
|---|---|---|
| C0-R0 | Común y variante vigentes, bytes congelados | Ninguna |
| C0-R1 | Mismos bytes C0 | PNG positivo anterior de la variante, por hash |
| C1-R0 | COMMON + BASIC o ADVANCED de este diseño, resueltos | Ninguna |
| C1-R1 | Exactamente los mismos bytes C1 de C1-R0 | Exactamente el PNG R1 usado con C0 en esa variante |

R1 se elige de la biblioteca anterior: `positive-basic.png` o `positive-advanced.png`. Sus regiones huecas son compatibles con C1 porque MARK es opcional, y la ceja hueca sigue permitida aunque se prefiera la línea en básica. Se preserva y declara la reserva de dientes de R1. Esa biblioteca puede favorecer la solución hueca y reducir el uso de MARK; el resultado solo estimaría el efecto de **esas referencias**. No representa todavía el efecto de P13-R.

No se cruza el contrato C0 con P13-R: una positiva con discos sólidos contradiría el texto de C0 y ya no sería una intervención visual coherente. Tampoco se usa R1 con C0 y P13-R con C1 bajo una única variable «con referencias»: serían tratamientos visuales diferentes confundidos con el contrato.

Contrastes previstos sobre la misma métrica y población:

- Efecto del texto revisado sin referencia: C1-R0 menos C0-R0.
- Efecto de añadir R1 con contrato anterior: C0-R1 menos C0-R0.
- Efecto de añadir R1 con contrato revisado: C1-R1 menos C1-R0.
- Efecto del texto revisado con referencia fija: C1-R1 menos C0-R1.
- Interacción: (C1-R1 − C1-R0) − (C0-R1 − C0-R0).

Cambiar C0 por C1 incluye la reorganización por clases y las aclaraciones del texto completo, además del permiso básico. El experimento no aislaría por sí solo el efecto de una frase, de usar las palabras STROKE/MARK/REGION o de la excepción sólida en exclusiva. En avanzada, donde no se habilitan sólidos, el contraste textual sirve para estudiar si las aclaraciones producen diferencias sin una relajación equivalente.

### 7.2 Matriz principal, presupuesto y orden

Se conservan los tres sujetos del diseño anterior: druida celta anciano con barba, túnica y bastón; perro dálmata; león rugiendo con boca abierta. Se mantienen sus parámetros iniciales documentados: estilo Disney, cuerpo completo, postura natural sencilla, 1:1, expresión neutra salvo rugido del león. Se recuperan los parámetros, no las ampliaciones históricas del especialista ni correcciones basadas en imágenes. Si un archivo inicial difiere de esta descripción, se resuelve antes de congelar textos.

Para cada contrato se resuelven los mismos parámetros mediante sus propios módulos, sin añadir exclusivas a R1. Se mantienen el modelo de agente, herramientas y parámetros disponibles; se registran los no expuestos, incluidos semilla/modelo interno/resolución si no son controlables. No se promete identidad de salidas aleatorias.

**3 sujetos × 2 variantes × 4 celdas × 4 repeticiones = 96 llamadas máximas**, 24 por celda y 12 por celda/variante. Son 24 bloques de cuatro llamadas próximas en el tiempo: uno por sujeto, variante y repetición. Una repetición es una llamada independiente, no una imagen reciclada. Los resultados históricos no reemplazan controles contemporáneos.

Se propone asignar las 24 permutaciones de las cuatro celdas una vez cada una a los 24 bloques, con asignación barajada mediante una semilla de orden registrada antes de generar. Se comprobaría que cada celda ocupe cada posición seis veces globalmente. Se barajan los bloques y se registra el orden; no se elige según resultados. La semilla ordena el experimento, no controla al generador. El equilibrio dentro de cada estrato de solo cuatro bloques no se presume perfecto y se registra.

Cada llamada tendría contexto nuevo genérico sin imágenes, resultados o diagnósticos previos, ni dibujante-bocetos ni formatos-boceto adicionales. Para C1 se usarían módulos candidatos externos congelados sin editar el skill instalado; para C0 los módulos vigentes congelados. Las instrucciones generales comunes al arnés serían idénticas. La operación futura necesitaría autorizar explícitamente la suspensión de autocorrecciones del skill durante esta batería, porque se mide la primera salida. No habría llamadas ocultas de prueba de referencia ni regeneraciones.

Se revisaría el mecanismo de entrada visual antes de ejecutar, sin llamada de imagen exploratoria. Si solo permite editar la lámina, R1 no se ejecuta bajo este protocolo. Si acepta imágenes pero su rol de condicionamiento no está definido, se declara esa incertidumbre y se mide arrastre/copia. Un cambio de proveedor o modo abre otro bloque; no rescata una celda fallida silenciosamente.

Los 96 intentos incluyen bloqueos, errores enviados y envíos ambiguos sin imagen confirmada. No se reponen fallos ni se excede el presupuesto. Un fallo inequívoco anterior al envío se registra sin consumir llamada generativa. Se evalúa la primera imagen en orden de respuesta; si llegan varias, se conservan todas sin elegir la mejor. Se guarda texto/argumentos exactos, hash de módulos y referencias, llamadas/sesiones, orden, fechas, tiempos y originales.

### 7.3 Separar mejora funcional de cambio de regla

Todas las imágenes se evaluarían con tres lecturas, conservadas por separado:

1. **Rúbrica C0:** cumplimiento de las reglas históricas, incluida la prohibición de sólidos. Una pupila MARK sigue siendo FAIL aquí aunque C1 la admita.
2. **Rúbrica C1:** cumplimiento de este contrato, con permiso limitado solo en básica. Un relleno de pelo o cavidad continúa siendo FAIL. Esta misma rúbrica se aplica también a las salidas C0 para comparar tratamientos bajo una regla fija.
3. **Calidad funcional común:** fidelidad de rasgos, legibilidad, conservación de topología requerida, regiones previstas, protección y defectos posteriores a máscara, independiente de si una marca era permitida por el texto enviado.

El resultado gráfico principal sería la proporción de primeras imágenes evaluables que cumplen íntegramente C1 bajo esa rúbrica fija, con resultados operativos adicionales sobre todas las llamadas planificadas. La utilidad para incorporar el cambio requiere además evidencia funcional; una mejora solo en la rúbrica relajada, sin mejor representación o con pérdida de regiones requeridas, se describe como cambio de admisibilidad, no como mejora demostrada del motor o del producto.

Se registra frecuencia de MARK admisibles, indebidos y ambiguos, por tipo de rasgo; no se exige una cantidad de MARK por imagen. Si ninguna salida utiliza marcas, el ensayo puede evaluar el efecto textual y de R1, pero no valida la capacidad de generar ni procesar MARK. Se informan también fallos de RGB exacto aunque el boceto sea visualmente conforme.

Se publican conteos por sujeto/variante/celda, diferencias y resultados de cada bloque. La unidad de observación es la llamada/imagen, no cada ojo, región o píxel. Las regiones no inflan el tamaño muestral. Cuatro repeticiones por estrato son exploratorias, sin potencia acreditada para efectos pequeños; no se extrapola a otros proveedores ni a todo sujeto.

Con pérdidas se muestran imágenes disponibles/llamadas, éxitos/24 planificadas por celda como resultado operativo y éxitos/imágenes evaluables como descripción con posible sesgo; no se imputan pérdidas como defecto gráfico observado. La decisión causal queda inconclusa si la falta de imágenes impide los contrastes comparables. Los umbrales anteriores de 18/24 y +6 éxitos no se trasladan automáticamente a cuatro celdas ni se selecciona el contraste más favorable después de observar.

Como regla propuesta de interpretación: un daño grave nuevo de fidelidad, pérdida de REGION requerida, fusión de tinta o fuga de coloreado atribuible al candidato bloquea recomendar su incorporación hasta resolverlo. Una señal favorable exige que el contraste de interés, elegido antes de ejecutar, apoye mejora o utilidad explícita sin esos daños; un empate, incertidumbre amplia, desacuerdos no resueltos o ausencia de MARK impiden declarar eficacia de la excepción. No se usa un margen de no inferioridad inventado tras ver los datos. El Owner decidiría el criterio cuantitativo de avance, si lo requiere, antes de autorizar llamadas; esta propuesta permite un cierre descriptivo/inconcluso sin forzar aprobación.

### 7.4 Evaluación técnica del principal

Se propone aplicar a todas las primeras imágenes disponibles la extracción existente con el perfil íntegro de SKETCH-EXTRACTION-BASELINE-001, sin ajuste por celda. Máximo 96 extracciones principales, sin llamadas generativas adicionales. Se conserva la máscara real, SVG intacto y previsualización, errores y métricas descriptivas. Se revisa la representación de cada MARK y REGION; XML válido y cantidad de paths no son sustitutos de fidelidad.

La segmentación se ejecutaría sobre el PNG original con la implementación existente fijada por hash. Para comparar la geometría extraída podría repetirse el diagnóstico cromático del ensayo de primitivas: SVG negro intacto y copia magenta de color únicamente, claramente identificada. No se atribuye al flujo productivo una capacidad de colorear directamente ese SVG.

La prueba funcional de color, si se autoriza en esa ejecución, usaría las herramientas existentes sobre el original y un plan de regiones requerido por imagen, registrando cobertura, errores y conservación exacta de tinta protegida. Si el flujo no permite esa prueba sin modificar el motor, se declara NO VERIFICADO y se detiene esa parte; no se desarrolla otro algoritmo ni se eleva segmentación a E2E. No se repiten los 160 ensayos acreditados salvo invalidación de fuentes, configuración o una nueva pregunta identificada.

### 7.5 Comparación posterior de las referencias nuevas

Solo después de construir y revisar P13-R, se propone una comparación separada bajo **C1 básico fijo**:

| Condición | Texto | Referencia |
|---|---|---|
| S1 | C1 básico | R1 básica anterior |
| S2 | Los mismos bytes C1 básico | P13-R básica experimental nueva |

3 sujetos × 2 referencias × 4 repeticiones = **24 llamadas máximas**, doce parejas contemporáneas. Orden de parejas barajado, seis S1 primero y seis S2 primero, congelado antes de ejecutar. No se reutiliza C1-R1 del principal como único control de una fase posterior, porque cambiarían tiempo y posiblemente proveedor. Misma evaluación dual/funcional y mismas reglas de primera salida y pérdidas; máximo 24 extracciones técnicas adicionales si se autoriza esa evaluación.

S2−S1 mide sustituir la biblioteca positiva, manteniendo el texto. No mide añadir cualquier referencia frente a ninguna, ni aísla los MARK visuales: P13-R también cambia ceja, boca, composición y tamaño de dientes. Para atribuir una mejora exclusivamente a discos visuales haría falta una ablación con geometría/composición restante idéntica, fuera de este presupuesto. No se declara ese mecanismo probado con S2.

Presupuesto futuro propuesto: 96 principal y 24 suplementarias, **120 llamadas generativas como máximo si se autorizan ambas fases**, no una ampliación ya aprobada de las 48 previas. Ninguna llamada se ejecuta en esta operación. Las suplementarias no se usan para rescatar un resultado adverso del principal ni para cambiar retrospectivamente su interpretación.

## 8. Riesgos y decisiones pendientes

| Riesgo o decisión | Tratamiento propuesto / decisión del Owner |
|---|---|
| «Compacto» depende de anatomía y escala | Revisión semántica y visual con ejemplos y ubicación. No hay clasificador automático ni umbral universal acreditado |
| El generador interpreta MARK como permiso de relleno general | Lista corta positiva y exclusiones explícitas; registrar errores de pelo/manchas/cavidades, sin reinterpretarlos como marcas |
| Pupilas y fosas complejas | Permitir solo las icónicas simples en el candidato; mantener otras huecas. Validación generativa y funcional pendiente |
| Ampliar MARK a avanzada | Fuera del candidato; decisión nueva con evidencia específica |
| Uniformidad básica confundida con diámetro de disco | Medir líneas lejos de discos/cruces; revisar permiso MARK por separado |
| Resultado mejor solo por cambiar el criterio de evaluación | Doble rúbrica C0/C1 y evaluación funcional común; no alterar históricos |
| R1 enseña huecos y reduce adopción de MARK | Principal estima efecto de R1, suplementario estudia la sustitución; ausencia de MARK deja sin validar la excepción |
| Nuevas referencias arrastran composición o estilo | Positivas sin rótulos ni rostro; contextos aislados y registro de efectos adversos en todas las celdas |
| Reserva histórica de dientes | Preservarla en R1; ampliación propuesta solo en P12 nuevo y pendiente de comprobar |
| Máscara tolerante frente a paleta exacta | Dictámenes separados; un PASS de extracción no corrige FAIL cromático |
| Marcas tocan contornos, se acumulan o se reducen | No cubierto por ensayo actual; casos futuros explícitos y no aceptación por analogía |
| Animación de puntos gruesos y perfiles | Sin validación en reproductor; no se promete equivalencia con superficies originales |
| Coste y umbral de avance | Owner decide si autoriza 96 y después 24, o solicita otro diseño. Precio y duración desconocidos sin datos del adaptador; no se inventan |

Decisiones pendientes concretas: aceptar o rechazar este candidato conceptual; confirmar la lista limitada de MARK básicos y mantener avanzada sin sólidos; aceptar el diseño de los diez assets; fijar si la decisión futura será descriptiva o tendrá un criterio cuantitativo previo; autorizar, en operaciones separadas, construcción, eventual integración y experimentación. No se necesita resolverlas para entregar este diseño y detenerse.

## 9. Estado de entrega

Se entrega exclusivamente el diseño. Los prompts son propuestas completas por composición de módulos y no están instalados. Los diez assets están especificados, no construidos. A/B y factorial no ejecutados; no se generaron imágenes. No se modificaron skills, assets originales, motor ni baselines; no se crearon commits. La aceptación experimental comunicada por el arquitecto se usa como fundamento, sin convertirla en aprobación de esta revisión.

Verificación de entrega: tres módulos íntegros de prompt, marcadores de entrada comprobados y doce enlaces de fuente local válidos. Una lectura independiente de coherencia detectó la incompatibilidad de separación del ojo P11-3; la propuesta final usa 120 × 88 y mantiene pendiente su construcción/verificación real. Esta revisión documental no sustituye la evaluación del arquitecto ni la decisión del Owner.

Se contrastaron antes y después 7.836 archivos preexistentes de `svg_generator`, `studio`, `tests`, `.agents`, `.codex`, `output/baselines`, `output/imagegen` y `output/validation`, excluyendo cachés Python y la carpeta de este nuevo diseño. El inventario ordenado de rutas y SHA-256 conservó el resumen `2e74e15a3aa5669245e9108706e70cf43c3bb65b4e837e4dc37d45bdf953af9c`; HEAD permaneció en `ce2a1a2ab137864eea2f07fc43aa514aa2fb888f`. Es evidencia de preservación del conjunto inventariado, no de todo el disco ni de aceptación del contrato.

La operación termina al entregar este documento, pendiente de decisión del Owner.
