# Propuesta documental: composición de prompts de imagen

Consulta de fuentes: **3 de diciembre de 2026**. Estado: propuesta revisable, no instalada ni ejecutada. Complementa [prompt-analysis.md](prompt-analysis.md); no altera los seis prompts efectivos ni sus resultados.

## Conclusión propuesta

Tiene sentido un skill acotado `composicion-prompt-imagen` que traduzca una ficha visual ya resuelta y un contrato técnico en un prompt autosuficiente, con un adaptador para la superficie realmente disponible. No debe convertirse en otro director artístico, un nuevo agente obligatorio ni un concatenador de skills. Su valor sería resolver precedencia, especializar condiciones, detectar pérdidas y separar texto visual de parámetros reales.

La personalidad se define antes de reducirla a geometría. El dibujante decide la intención y su actuación cuando el encargo está abierto; el compositor conserva esa decisión y la expresa mediante señales visibles. «Sofisticado y demasiado seguro de sí mismo» por sí solo puede quedar abstracto; la inclinación, mirada, peso y gesto elegidos por el dibujante lo hacen dibujable. Una receta geométrica sin esa intención puede producir una pose correcta pero vacía. Esta es una propuesta propia basada en el problema local, no una ley universal del proveedor.

## Contraste de fuentes

**Recomendación externa.** PrompTessor propone organizar el resultado, sujeto, composición y restricciones; en edición separa cambios de preservación, asigna funciones a referencias y distingue parámetros API de contenido visual. Su artículo está fechado el 9 de septiembre de 2026 y se centra en GPT Image 2.5. No es evidencia de qué modelo usa esta sesión ni una garantía de seguimiento de instrucciones. [Artículo aportado por el usuario](https://promptessor.com/blog/gpt-image-2-5-prompting-guide).

**Documentación oficial vigente.** La guía consultada ya contiene secciones 2.6. Aconseja describir detalles visibles y acciones, admite distintos formatos de prompt sin sintaxis especial obligatoria, distingue cambio/preservación y funciones de referencias. También advierte que la conservación exacta de píxeles requiere una operación adicional, no solo pedirla. [OpenAI: image prompting](https://developers.openai.com/api/docs/guides/image-prompting).

**Adaptación propia.** Para TrazoStudio no se trasladan los ejemplos de iluminación, materiales o transformación fotográfica: el contrato magenta excluye esos acabados. Se adopta la claridad de intención, representación y preservación; no un catálogo de secciones que deban aparecer siempre. Ninguna de las dos fuentes demuestra que acortar por sí solo mejore nuestros seis casos.

## Modelo documentado, modelo disponible y herramienta de esta sesión

La disponibilidad en el catálogo público no prueba habilitación en una cuenta ni identifica el backend de la herramienta incorporada.

| Familia documentada | Diferencia relevante comprobada | Consecuencia para esta propuesta |
|---|---|---|
| GPT-Image-2.6 Flare | Generación/edición orientada a iteración rápida; la ficha se etiqueta Latest | Es una opción de API documentada, no una selección efectuada aquí. [Ficha oficial](https://developers.openai.com/api/docs/models/gpt-image-2.6-flare) |
| GPT-Image-2.6 Sunburst | Generación/edición para trabajo visual detallado; ficha Latest | No inferir que se está usando por solicitar más detalle. [Ficha oficial](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst) |
| GPT-Image-2.5 Flare / Sunburst | Flare se presenta para generación cotidiana rápida; Sunburst para precisión de edición. Sus fichas enumeran calidad hasta `max` | El artículo externo sigue siendo una referencia de esa generación; no identifica automáticamente la más reciente. [Flare](https://developers.openai.com/api/docs/models/gpt-image-2.5-flare), [Sunburst](https://developers.openai.com/api/docs/models/gpt-image-2.5-sunburst) |
| GPT-Image-2 | La ficha consultada lo marca Deprecated | No proponer una migración hacia él basándose en documentación local anterior. No se ha comprobado disponibilidad de cuenta. [Ficha oficial](https://developers.openai.com/api/docs/models/gpt-image-2) |

La guía de generación mantiene un overview centrado en 2.5 y una sección específica 2.6. Esta última documenta `complexity` separado de `quality`, edición con anotaciones y salidas SVG/GIF; las capacidades son de APIs y modelos concretos. No son controles demostrados de esta herramienta ni certificación de la extracción o animación de TrazoStudio. [OpenAI: image generation](https://developers.openai.com/api/docs/guides/image-generation).

La superficie observada en esta sesión es:

```text
image_gen__imagegen({
  prompt: string,
  transparent_background?: boolean,
  referenced_image_paths?: string[] | null,
  num_last_images_to_include?: number | null
}) -> { image_url, output_hint? }
```

No expone `model`, `quality`, `complexity`, `size`, `n`, `seed`, `output_format`, `mask` o `markup`. El modelo interno queda **no identificado**. Escribir esos nombres en el prompt no los convierte en parámetros ni prueba que se aplicaron. Tampoco se deduce el backend por marketing, latencia, aspecto de una imagen o nombres en un artículo.

| Decisión | Adaptador de la herramienta actual | Adaptador API futuro, solo si se autoriza |
|---|---|---|
| Fondo transparente | `transparent_background`; en boceto blanco se usa `false` y se pide blanco en texto | Campo real soportado por endpoint/modelo, no una promesa textual |
| Proporción y dimensiones | Pedir intención geométrica en el prompt y medir salida; no hay `size` expuesto | Usar `size` soportado y verificar resultado |
| Modelo/calidad/complexity | No seleccionables aquí; no inventar valores | Configurar fuera del prompt según documentación del modelo elegido |
| Cantidad | Controlar llamadas autorizadas; no existe `n` en esta firma | `n` solo si lo expone ese endpoint y el presupuesto lo permite |
| Referencias | Archivos locales o imágenes recientes, nunca ambos mecanismos simultáneamente; no inventar asociaciones | IDs/archivos admitidos por la API con roles documentados |
| Edición regional | Descripción localizada y preservación; no máscara formal expuesta | Solo usar máscara/anotación si está admitida y autorizada |
| Formato de archivo | No hay parámetro expuesto; inspeccionar salida | Seleccionar formato soportado; no confundir SVG generado con extracción fiel del motor |

El tiempo de espera de la herramienta es orquestación, no una instrucción artística. Un adaptador no cambia de proveedor, activa una API, instala dependencias ni elige otro modelo como solución silenciosa a un fallo.

## Contrato del skill propuesto

**Activación:** componer o revisar un prompt efectivo a partir de un brief de imagen, restricciones y capacidades reales. No se activa para decidir automáticamente el estilo, cambiar el sujeto, generar sin permiso o auditar todo el proyecto.

**Entrada:** petición explícita, ficha artística resuelta, contrato técnico versionado, variante/modo activos, encuadre, referencias autorizadas con función y presupuesto de acciones. Distinguir valor impuesto, decisión del dibujante y campo todavía abierto. Si falta una decisión artística ordinaria, devolverla al dibujante; no fijar una plantilla de poses desde el compositor.

**Núcleo independiente de proveedor:** conserva personalidad → intención → señales visibles; resuelve condiciones y elimina repeticiones semánticas sin perder requisitos. Produce un mapa requisito→cláusula y una lista de capacidades no verificadas. No necesita copiar los textos completos de cada skill al generador ni introducir una sintaxis mágica.

**Adaptador:** recibe un conjunto de capacidades observado, no una identidad supuesta del modelo. Separa `prompt` de argumentos realmente soportados; el resto se comunica como intención o limitación. Una implementación futura necesitaría verificar cada adaptador de forma independiente.

**Salida:** prompt efectivo autosuficiente, argumentos disponibles, referencias con roles, trazabilidad y límite de acciones. El registro contiene hashes/procedencia; el generador recibe únicamente la descripción pertinente y las obligaciones aplicables, sin expediente, razonamiento privado ni checklist de aprobación.

**Prioridad:** contrato técnico seleccionado y requisitos explícitos; el perfil artístico resuelve campos abiertos; defaults generales al final. Para V2.1, el permiso específico de MARK no lo anula una prohibición general de rellenos REGION. Solo se incluye la variante activa y una representación ocular coherente por rasgo. La ficha fija la clasificación antes de generar, sin reclasificar una mancha fallida después.

## Edición localizada y futuras referencias

Una edición futura debe declarar objetivo de cambio, localización, rasgos que se preservan, referencia padre y presupuesto. Por ejemplo, ajustar la dirección de pupilas no autoriza cambiar cara, pose, grosor o encuadre. El prompt puede pedir conservación; la comprobación visual y, cuando corresponda, de píxeles sigue siendo necesaria. No se propone ninguna edición de los originales de esta evaluación.

Las referencias futuras pueden cumplir funciones de identidad del personaje, actuación corporal, composición o lenguaje de línea. Deben indicar qué se transfiere y qué no, con permiso y procedencia. No se usarán automáticamente fotos para convertirlas en Doodle, ni se copiarán pose o carácter de una referencia como receta universal. Tampoco se adjuntarán láminas diagnósticas como referencias positivas por defecto. Un boceto de referencia no autoriza importar su color o textura contra el contrato magenta.

## Ejemplos y comprobación de pérdidas

Los ejemplos condensados de [prompts literales y matrices](prompt-examples-proposal.md) (tambi?n [JSON](prompt-examples-proposal.json)) son **propuestas no ejecutadas**. Cada campo `prompt` es autosuficiente; el núcleo técnico se materializa en cada uno y no depende de que el generador lea este informe. Las fichas existentes de V21-02, V21-03 y V21-05 se conservan; V21-01 mantiene el ejemplo anterior de [prompt-analysis.md](prompt-analysis.md). No existe un límite universal de caracteres.

| Ejemplo | Decisiones conservadas | Obligaciones no perdidas | Rama omitida por no aplicar | Límite |
|---|---|---|---|---|
| V21-01 | Chico que intenta conservar dignidad durante reverencia torpe; misma pose y mirada | Pupilas MARK, esclerótica REGION, sin iris, básica uniforme, contrato completo C1–C8 | Dot eyes y avanzada | Matriz detallada ya incluida en análisis |
| V21-02 | Hipopótamo solemne en equilibrio de ballet, cuatro miembros, barriga contrapesando | Dot eyes y dos fosas como únicos MARK; resto REGION blanco; básica uniforme | Ojo anatómico/iris | No se evalúa si el prompt corto reproduce la actuación |
| V21-03 | Tortuga impaciente mirando su pie trasero, mismas cuatro patas y cuello | Esclerótica/iris/pupila como regiones independientes; ningún MARK; básica uniforme | Permiso de puntos en ese caso | No se sacrifica complejidad ocular exigida para ahorrar texto |
| V21-05 | Chico serio frontal recto con brazos a los lados, sin sonrisa | Contornos anatómicos, pupilas MARK, regiones blancas, básica uniforme | Humor y pose dinámica por defecto | Convencionalidad de pose explícita no cuenta como fallo |
| Caballito de mar | Sobreconfianza sofisticada, actuación de comediante; rasgos concretos aportados | Pupila sólida distinta del ojo, boca/lengua/cuerpo blancos, jerarquía avanzada, encuadre | Básica y dot eyes | Reconstrucción aportada por usuario; NO prompt efectivo original ni caso V2.1 ejecutado |

En los tres nuevos ejemplos V2.1, la ficha completa se conserva en `source_intention`; el texto efectivo preserva su pose, expresión y detalle sin reinterpretarlos. La matriz por ejemplo del JSON localiza obligación cromática, representación ocular, STROKE/MARK/REGION, variante, prohibiciones, cierres, composición y actuación. Es una revisión semántica documental, no una prueba formal ni generativa de ausencia de pérdidas.

## Caballito de mar: personalidad antes de geometría

Este material es una **reconstrucción del usuario**, no evidencia del prompt original que produjo una imagen. Su carácter es la sobreconfianza sofisticada de un comediante: pecho orgulloso, ojos entrecerrados y asimetría aportan actitud; hocico largo, barriga, una aleta en cintura, otra teatral, cola espiral y línea de acción en S concretan esa intención. La jerarquía avanzada y los interiores blancos permanecen requisitos técnicos.

El ejemplo se ordena así en el JSON: carácter e intención, actuación visible, rasgos distintivos, representación ocular, variante y contrato. Ni la pose, ni la personalidad, ni el hocico largo se convierten en reglas del perfil Doodle. Otro personaje requiere decisiones propias del dibujante. La relación personalidad→geometría es una organización del brief; no una garantía de humor.

## Cambio artístico Doodle propuesto para aprobación futura

El siguiente bloque es una propuesta de sustitución de la dirección creativa/actuación pertinente, no otro añadido acumulativo ni una edición del perfil instalado. El permiso de marcas compactas sigue limitado al contrato experimental autorizado; no queda promovido por esta propuesta artística.

```text
CHARACTER CONCEPTION AND ACTING
When the brief leaves artistic decisions open, establish who this character is, what it wants to communicate, and what it is trying to do before choosing the geometry of the pose.

Translate that intention into visible acting: weight, balance, gesture, silhouette, gaze and the relationship between head and body. Choose only the anatomical exaggerations that make this particular character's intention clearer. The viewer should be able to infer an attitude or action from the body, not merely from a facial label.

When humor is requested, choose a concrete comic tension appropriate to the subject and communicate it through acting. Do not substitute a generic smile, large eyes or raised arms for a comic idea. When humor is not requested, develop appropriate personality without forcing a joke.

Each subject requires its own decisions. Do not reuse one character's personality, posture, viewpoint, line of action, eye shape or accessories as a universal Doodle recipe. Preserve explicit user instructions, including a neutral face or a restrained pose. Basic reduces structural detail, not communicative intention; advanced adds meaningful richness without replacing acting with decoration.

Keep all choices within the selected technical contract. Review whether the intended action and attitude can actually be read in the resulting image; a written intention alone does not demonstrate successful character acting.
```

## Estado y validación pendiente

Se consultaron ambas fuentes pedidas y fichas oficiales actuales. No se ha creado ni instalado `SKILL.md`, adaptador o compilador; no se ha cambiado modelo ni superficie de ejecución. No hubo generaciones, correcciones, normalización, edición de originales, commits o push en este trabajo documental.

Antes de una implementación futura deben aprobarse el alcance del skill y el contrato de salida. Después, una prueba delimitada tendría que verificar conservación de obligaciones y calidad observable; reducir caracteres no basta. Mantener separados resultado artístico, conformidad gráfica, extracción, coloreado y animación. Ningún ejemplo aquí acredita equivalencia generativa, conservación píxel a píxel ni funcionalidad técnica de marcas.


Fuentes fechadas y evidencia breve por afirmaci?n: [prompt-sources.md](prompt-sources.md). La comprobaci?n de p?rdidas, correcci?n documental detectada y equivalencias pendientes figuran al final de [los ejemplos](prompt-examples-proposal.md).
