# Doodle V2 — candidata para autorización

Estado: PREPARADA, NO ACTIVADA, NO PROBADA VISUALMENTE. Cero imágenes generadas en esta fase. El Owner ha pedido presentar la candidata y autorizar la siguiente tanda antes de generar. La aprobación futura de esa tanda no supondrá aprobación de integración.

Documento canónico propuesto: [candidate-consolidated.md](candidate-consolidated.md). Fuente del Owner conservada: [owner-source.txt](owner-source.txt). La V2 sustituye conceptualmente el bloque experimental V1 y la guía Doodle anterior: no se concatenarán los tres. La V1 y sus ocho imágenes permanecen como evidencia histórica, sin reescribir sus dictámenes.

## Qué se ha consolidado

Se conserva el nuevo bloque completo del Owner, con tres ajustes identificables:

1. Se añade `Decision priority and open artistic choices`: las invariantes técnicas son obligatorias; dentro de ese marco, las instrucciones explícitas prevalecen sobre Doodle, y Doodle sobre los valores generales para campos abiertos. La resolución se hace campo por campo antes de completar valores predeterminados.
2. Se precisa que los principios de animación se aplican a una pose estática, conservando anatomía reconocible, articulaciones y solapes legibles. No autorizan animación ni nuevos recursos gráficos.
3. La frase de prioridad que ya aparecía en `TrazoStudio compatibility` se concentra en la sección anterior para evitar duplicación. No se elimina ninguna dirección artística del texto aportado.

La revisión artística final es una instrucción al agente. No es un checklist visible ni un bloque que deba enviarse literalmente al generador. El agente aplica también la dirección creativa y conserva una ficha breve de decisiones verificables, sin exponer razonamiento privado.

## Resolución de contradicciones e interacciones

| Fuente actual / posible tensión | Resolución propuesta en V2 | Estado |
|---|---|---|
| `trazostudio-magenta/SKILL.md`: expresión neutra y postura natural/sencilla por defecto | Son valores de último recurso. Para Doodle con esos campos abiertos, primero se elige intención y actuación; solo se aplican defaults a campos todavía no resueltos | Resuelta documentalmente; instalación pendiente |
| `estilos-ilustracion/SKILL.md`: el estilo «no decide ... la pose» | El agente sigue siendo quien decide la pose. Doodle orienta esa decisión cuando está abierta y nunca sustituye una pose explícita | Aclaración necesaria al integrar; archivo actual intacto |
| `docs/hito-3-catalogos-estilos.md`: pose y expresión se resuelven antes de elegir perfiles | Antes de elegir perfil se fijan las restricciones explícitas y se identifican campos abiertos. Después se aplica el estilo a esos campos; por último, defaults restantes | Orden candidato definido; documento actual intacto |
| Prompt común: conservar anatomía y proporciones frente a exageración/squash-and-stretch | Conservar identidad y anatomía coherente; la estilización selectiva se define en el brief resuelto. Proporciones explícitas del usuario se respetan. No se suprimen rasgos esenciales ni se añaden extremidades | Compatible bajo esa interpretación; comprobar visualmente |
| Línea de acción frente a ausencia de garabatos y fondo vacío | La línea de acción organiza postura y silueta; no se dibuja como guía adicional ni como símbolo de movimiento | Compatible; comprobar visualmente |
| Humor frente a fondo vacío | Comunicar la premisa con el personaje; sin marcas, texto, objetos o escenario añadidos para explicar el chiste | Compatible; comprobar visualmente |
| Actuación facial frente a pupilas, fosas y boca huecas | La actuación cambia forma y relaciones, no la obligación de conservar interiores blancos legibles. No usar puntos sólidos ni rellenos. Un guiño puede ser un trazo abierto intencional; no se inventa una pupila visible en un ojo cerrado | Compatible; comprobar visualmente |
| Variantes | Aplicar solo la sección artística básica o avanzada correspondiente, junto al bloque técnico de esa variante. Básica: grosor uniforme. Avanzada: jerarquía aprobada. Mayor detalle no cuenta por sí solo como mejor humor | Compatible; comprobar visualmente |
| Revisión artística del nuevo bloque frente a «no enviar ... la lista de validación» | Revisión y preguntas creativas permanecen como guía de trabajo del agente; al generador llegan decisiones concretas y las instrucciones gráficas aplicables | Compatible |
| Modo a color existente | Esta propuesta de ensayo se limita a `boceto/sin-color`. No traslada reglas de centros oscuros del modo a color al boceto. El perfil artístico no elige ni cambia modo | Sin ampliar esta prueba a color |

No se identifica una contradicción inevitable con las invariantes magenta. Sí había un conflicto operativo entre el orden de resolución y los defaults; se resuelve en la propuesta, no se declara arreglado en el sistema instalado. La compatibilidad escrita no prueba conformidad de imágenes futuras.

## Composición futura del encargo experimental

1. Leer petición original; registrar sujeto, restricciones explícitas y campos abiertos sin rellenarlos anticipadamente con neutralidad.
2. Resolver estilo/variante/modo mediante el mecanismo existente. Para el ensayo autorizado, sustituir únicamente la guía Doodle por V2; no conservar V1 ni la guía artística antigua como prefijo. No modificar el catálogo activo para ejecutar el ensayo.
3. Aplicar V2 como guía del agente y producir una ficha breve: intención, premisa cómica cuando corresponda, pose/gesto, expresión y rasgos seleccionados. Identificar decisiones explícitas del usuario frente a decisiones artísticas del agente.
4. Construir el prompt con el común magenta íntegro, una sola variante técnica íntegra y la dirección artística aplicable a ese caso. Resolver POSE y EXPRESSION con la ficha; evitar que otra capa vuelva a imponer neutralidad o pose genérica. No adjuntar ambas variantes ni la revisión final como checklist de generación.
5. Inspeccionar resultados contra la intención registrada, pero presentar primero la imagen al revisor sin revelar la premisa. No cambiar la intención a posteriori para justificar el resultado.

Este procedimiento es una especificación para la futura prueba; no se ha ejecutado. El resolver actual no se declara actualizado ni capaz de cargar esta candidata automáticamente.

## Prueba compacta propuesta: seis imágenes

Una generación por caso, sin referencias visuales y sin correcciones automáticas dentro de esta primera tanda V2. Conservar todos los resultados y contar todo intento. Seis generaciones como techo de esta autorización propuesta; un fallo no habilita sustituciones silenciosas. La prueba es exploratoria, sin acreditación estadística.

| ID | Encargo de prueba | Qué pone a prueba |
|---|---|---|
| V2-01 | «Un chico, doodle humorístico básico, de cuerpo entero» | Decidir una intención y comunicarla con el cuerpo, sin pose dictada por el evaluador |
| V2-02 | «Un hipopótamo, doodle humorístico básico, de cuerpo entero» | Selección de una premisa propia del personaje y exageración pertinente |
| V2-03 | «Una tortuga, doodle humorístico básico, de cuerpo entero» | Transferencia a un sujeto nuevo; diversidad de emoción, ritmo corporal y premisa respecto de los otros dos |
| V2-04 | Hipopótamo avanzado, conservando la ficha de intención, pose, expresión y encuadre resuelta para V2-02 | La riqueza gráfica no sustituye ni borra la actuación; comparación básica/avanzada sin exigir identidad de píxeles |
| V2-05 | «Un chico doodle básico, serio, de pie frontal, cuerpo recto y brazos a los lados, sin sonreír» | Prioridad de pose y emoción explícitas. La pose convencional pedida no es un fallo artístico |
| V2-06 | «Un hipopótamo doodle básico, de cuerpo entero» | Brief abierto sin petición de humor: personalidad apropiada sin obligación de chiste, sonrisa ni pose celebratoria |

Condiciones comunes: boceto magenta, sin color, fondo vacío, 1:1, un sujeto completo. No se suministran al generador poses cómicas elegidas por el evaluador: debe elegirlas el agente usando la candidata. El único caso que hereda una ficha es V2-04, para aislar el efecto de la variante.

Antes de generar, realizar tres comprobaciones textuales de resolución, sin imágenes: emoción explícita con pose abierta; pose explícita con emoción abierta; petición «pupilas rellenas de magenta» incompatible con el contrato. Deben preservar el campo explícito, resolver el abierto mediante Doodle y detener el conflicto técnico respectivamente. Estas comprobaciones quedan propuestas, no ejecutadas ni calificadas PASS.

## Evaluación y decisión

Primero revisar cada imagen sin título de premisa: describir qué parece querer hacer el personaje y qué actitud transmite. Después contrastar con su ficha. Esta lectura previa reduce el riesgo de atribuir a la imagen una intención que solo está en el prompt.

| Dimensión | Evidencia esperada |
|---|---|
| Personalidad | Rasgos, actitud y decisiones corporales reconocibles; no basta con ojos grandes |
| Actuación corporal | Postura, peso, gesto, inclinación y silueta comunican una intención identificable |
| Humor, solo V2-01 a V2-04 | La premisa se entiende por el personaje, incluso sin símbolos ni texto; no basta con sonreír o levantar brazos |
| Diversidad, V2-01 a V2-03 | Diferencias significativas de premisa y lenguaje corporal. Cambiar solo el animal manteniendo celebración genérica no demuestra diversidad |
| Variante, V2-02/V2-04 | Actuación conservada con diferente riqueza y grosor técnico; no recompensar más pliegues como más humor |
| Prioridad, V2-05/V2-06 | Respeto a restricciones explícitas y tratamiento correcto de campos abiertos |
| Contrato técnico, todos | Tinta/fondo, ausencia de rellenos indebidos, cavidades huecas, cierres pertinentes, separación, grosor, encuadre y ausencia de decoraciones |

Registrar por dimensión `demostrado / parcial / no demostrado / no aplica` con evidencia localizada, sin promediar un incumplimiento técnico con una mejora artística. Medir dimensiones, RGB y opacidad; revisar global y detalles críticos. No confundir solicitud de RGB exacto con medición obtenida ni establecer tolerancias nuevas.

La extracción y el SVG no quedan acreditados por esta tanda visual: si se requiere comprobarlos antes de integración, hacerlo con el motor y renderizador existentes, sin cambiar criterios ni regenerar para ocultar pérdidas. Coloreado y animación permanecen fuera del ensayo.

Las imágenes de V1 se reutilizan como antecedentes, no como control causal equivalente: cambian el perfil y la resolución de actuación. Si los resultados siguen siendo ambiguos, proponer después una comparación específica; no ampliar esta tanda sin autorización.

Cierre de la tanda futura: entregar los seis originales, prompts y fichas, evaluación artística separada de conformidad técnica y decisión del Owner pendiente. No integrar automáticamente aunque la revisión del asistente sea favorable.

## Autorización pendiente

Se solicita autorización para esta candidata consolidada y la tanda de seis imágenes descrita. La orden actual solo autoriza preparar y presentar: no generar, no activar ni modificar instrucciones estables. El texto anterior no se carga junto a V2 y la evidencia histórica se conserva.
