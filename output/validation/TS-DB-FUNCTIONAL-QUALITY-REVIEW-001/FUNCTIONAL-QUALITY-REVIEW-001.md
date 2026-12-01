# FUNCTIONAL-QUALITY-REVIEW-001

Revisión de producto · 1 de diciembre de 2026 · Pendiente de evaluación del Owner.

Los motivos de FAIL gráfico del piloto no equivalen, en este conjunto, a una pérdida general de utilidad del SVG estático. La mayoría describen reglas de representación —pupilas sólidas, cejas o variación de grosor— que no impiden reconocer y leer los personajes inspeccionados. Existen cambios locales de extracción y consecuencias reales para algunas regiones destinadas a coloreado. Estas conclusiones no aprueban retrospectivamente los resultados, no demuestran causalidad universal y no certifican otros usos.

**Se conservan los 20 FAIL y los 2 PASS históricos C0/C1, así como el dictamen INCONCLUSO del piloto.** FP-06 y FP-12 son los controles con PASS histórico; no se les asignan motivos de FAIL inexistentes. La nueva rúbrica es una propuesta que requiere aprobación del Owner antes de utilizarse en futuras evaluaciones.

## Lectura del expediente

- [Galería humana](gallery.html): 22 pares original/preview existente del SVG, 43 motivos localizados, recortes diagnósticos y consecuencias en siete dimensiones. Permite filtrar por sujeto, gravedad propuesta y dictamen histórico. Las cajas son aproximadas, no máscaras.
- [Inventario CSV](inventory.csv) y [JSON completo](inventory.json): cada motivo, opinión histórica literal, fuente, desacuerdo, consecuencia y gravedad propuesta.
- [Matriz de impacto funcional](functional-impact-matrix.csv): arte, extracción, legibilidad, rasgos esenciales, regiones, protección y animación por motivo.
- [Índice de los 22 casos](owner-case-index.csv) y [síntesis individual](case-synopsis.md).
- [Restricciones: evidencia y límites](restrictions-evidence.md).
- [Propuesta de rúbrica orientada al producto](PRODUCT-ACCEPTANCE-RUBRIC-PROPOSAL-001.md).
- [Mediciones técnicas](existing-technical-measurements.json), [revisiones por sujeto](reviews/) y [verificación del expediente](verification.json).

## Alcance y método

Se han utilizado exclusivamente las 22 imágenes originales y sus SVG del expediente TS-DB-MAGENTA-FACTORIAL-PILOT-001, junto con sus previews, máscaras, mapas y evaluaciones ya archivados. FP-17 y FP-19 no produjeron imagen y no se sustituyen. No se han generado, corregido, recoloreado ni reextraído dibujos; tampoco se ha vuelto a ejecutar segmentación o protección. Los nuevos PNG de este expediente son miniaturas, recortes y hojas de contacto de esa evidencia.

Tres revisores en contextos separados inspeccionaron los ocho leones, ocho druidas y seis dálmatas, respectivamente. Cubrieron todos los motivos históricos y los dos controles. Se contrastaron originales, previews asociados a los SVG, estructura SVG e información técnica existente. La consolidación incluye inspección de las tres hojas de contacto y lectura cruzada de los casos de especial interés. Una revisión adicional del documento de rúbrica comprobó su separación de finalidades y su carácter no retrospectivo; no es una aprobación del Owner.

Es una revisión informada por la historia, **no una nueva evaluación ciega**. Los revisores conocían los motivos que debían investigar. La expresión «independiente» describe contextos de trabajo separados respecto de los dictámenes originales y entre sujetos; no significa dos nuevas opiniones independientes de cada imagen ni validación humana externa. La valoración artística es cualitativa y queda expuesta al juicio del Owner mediante la galería.

Los renders utilizados son los previews archivados asociados a los SVG, comprobados por trazabilidad de archivos. No se ha realizado un nuevo render en un segundo visor ni prueba de importación. La inspección permite juzgar esos renders y los SVG leídos, sin certificar todos los visores o tamaños de uso. No se fija una escala de producto futura que el Owner no haya acordado.

## Incumplimientos históricos y gravedad propuesta

Se preservan 43 registros de motivos, agrupados en 42 incidencias físicas alegadas. FP-07-D01 (fidelidad artística) y FP-07-D02 (manchas) describen el mismo evento: ambos registros se conservan y se cuenta una sola vez. Las múltiples opiniones A/B/C y los dos ojos no se suman como incidencias independientes. El inventario incluye las alegaciones disputadas; no son 42 defectos confirmados.

| Clasificación propuesta para lectura estática inspeccionada | Incidencias agrupadas |
|---|---:|
| CRÍTICO: impide la finalidad | 0 |
| MAYOR: deterioro significativo | 0 |
| MENOR: efecto localizado observado | 9 |
| NORMATIVO: regla incumplida sin perjuicio funcional significativo demostrado en ese ámbito | 32 |
| INDETERMINADO: falta evidencia para resolver el hecho o su impacto | 1 |

De los 42 grupos, 29 tienen el hecho confirmado, 12 conservan una disputa y 1 sigue indeterminado. Esas dos dimensiones son distintas: asignar NORMATIVO al alcance estático de una alegación no confirma su premisa. En particular, los desacuerdos ceja lineal/banda y algunas interpretaciones de pupilas permanecen visibles.

Estos números clasifican **los motivos históricos**, no todos los defectos posibles de los SVG. Los cambios posteriores a máscara se registran por imagen y en los impactos, separados del incumplimiento original. No se calcula una nueva tasa de aceptación de las 22 imágenes. Tampoco se utiliza «cero mayores» para afirmar perfección, funcionalidad del colorista o compatibilidad dinámica.

La gravedad cambia con la finalidad requerida. Las fichas contienen además una clasificación **condicional** para una superficie que deba ser coloreable: 18 MAYOR, 12 MENOR, 9 NORMATIVO y 3 INDETERMINADO entre los mismos 42 grupos. No son 18 fallos de pintura observados: expresan qué ocurriría si se exigiera editar esas superficies con los mapas actuales. No se ha probado que todas deban editarse ni se ha ejecutado el flujo E2E.

## Consecuencias observadas que explican la discrepancia

**Pupilas y fosas sólidas.** La indicación oscura conserva mirada u hocico en numerosos casos aun cuando incumple C0 o la variante avanzada de C1. FP-02-D02 y FP-03-D02 muestran dos fosas compactas sin blanco: el hocico sigue legible; sus centros no ofrecen regiones editables. FP-14/15 contienen pupilas admitidas históricamente por C1 básico pero prohibidas por C0; el FAIL C1 global se debe al grosor, no se extiende artificialmente a esas pupilas. FP-21-D03 conserva la incertidumbre sobre la fosa lejana, en vez de resolverla a favor o en contra del resultado.

**Grosor y cejas.** En los druidas básicos y leones básicos inspeccionados, las líneas de diferente grosor conservan contornos, detalles y lectura. No se ha demostrado aquí que la uniformidad estricta sea necesaria para el motor o para ese render estático. Sigue siendo un requisito contractual y puede ser un requisito de estilo importante en un encargo. Siete grupos de cejas de león conservan la discusión histórica entre acento lineal afilado y banda sólida. La imagen no permite atribuir intención de superficie editable por sí sola.

**Rasgos omitidos y expresión.** En FP-05/07/08/20 faltan dos indicaciones inequívocas de fosa según el requisito histórico. Se propone MENOR para la lectura estática general porque el hocico sigue reconocible; no se niega la omisión. FP-18 sonríe y muestra lengua frente a la neutralidad pedida: la desviación expresiva es visible y se clasifica MENOR en este alcance. Si el brief de producto hace obligatoria la neutralidad, esa finalidad necesita una valoración específica; el expediente no flexibiliza automáticamente el brief.

**Manchas del dálmata FP-07.** Diez manchas sólidas mezclan el estilo hueco con peso visual sólido, sin destruir el reconocimiento del dálmata. Se propone MENOR para S. Las muestras de manchas son tinta protegida sin interior editable antes y después de extraer: si se exige colorearlas independientemente, falta esa capacidad en los mapas actuales y la propuesta es MAYOR para esa operación. El buen aspecto del SVG no elimina esta limitación.

**Boca FP-24.** La lengua es reconocible pese a una discontinuidad de su límite superior izquierdo: MENOR estático. Lengua y cavidad reciben la misma etiqueta topológica en muestras (960,380) y (965,450): original r000024, reconstruido r000022. No hay separación por regiones entre esas dos muestras. Se propone MAYOR condicional si deben recibir colores distintos; la consecuencia topológica se observa, mientras que la operación de coloreado permanece sin probar.

**Barba FP-13.** Se confirma la discontinuidad junto a bigote/mejilla, pero no la afirmación de que desaparezca todo el compartimento de barba: los mapas conservan r000013, área 32.540 y bbox [487,190,707,529], y r000011, área 32.827 y bbox [486,192,708,529]. Es MENOR visual y la consecuencia de color alegada sigue indeterminada. Se mantiene la discrepancia histórica sin reescribirla.

**Extracción: no confundir incumplimiento con pérdida nueva.** Las masas sólidas y aberturas anteriores ya existen en el original; no son defectos creados por la extracción. Hay, además, alteraciones locales nuevas: por ejemplo, la pupila próxima de FP-01 se une al párpado formando un gancho. El informe técnico histórico distingue 18 conservaciones y 4 conservaciones parciales (FP-01/09/11/12), sin pérdidas globales; se mantiene ese registro. FP-12 es especialmente útil: tiene PASS gráfico histórico y aun así presenta alteraciones locales posteriores. La conformidad estricta no basta para garantizar fidelidad, y la no conformidad no prueba inutilidad.

## Regiones, protección y animación

En las 22 máscaras originales, todos los píxeles de tinta están incluidos en su propia protección. En los mapas originales y reconstruidos la intersección protegido/editable es cero. Son propiedades comprobadas de los archivos archivados; no acreditan una operación de aplicación/exportación de color.

La protección depende de la fuente: al cruzar la máscara original con el mapa editable reconstruido aparecen entre 5.274 y 13.104 píxeles por imagen en común. **Si se sustituyera la protección original por ese mapa reconstruido sobre la misma imagen original**, esos píxeles quedarían expuestos como editables. No se ha ejecutado esa sustitución ni se ha observado daño de pintura. La cifra no se atribuye causalmente a una pupila o a un defecto local y no es una nueva tolerancia de aceptación.

Los 31–199 componentes originales y 27–149 reconstruidos incluyen blancos diminutos y divisiones que no equivalen a superficies artísticas útiles. La disponibilidad se debe comprobar por superficie requerida, no por el total. La IoU archivada (0,9058–0,9379) y los 85–1.043 paths describen geometría global, sin certificar identidad local o calidad.

Para animación solo hay hipótesis: fragmentación, orden de paths, acentos muy cortos y gruesos o saltos de pluma podrían alterar gesto y tiempo. No se ha importado ni reproducido en VideoScribe. No se asigna a un número de paths una duración real ni una aprobación o rechazo dinámico. Coloreado E2E y animación permanecen **NO VERIFICADOS**.

## Restricciones justificadas y decisiones pendientes

La [tabla de restricciones](restrictions-evidence.md) identifica consecuencias locales demostradas: preservar rasgos requeridos, separar las superficies que deban recibir colores distintos, conservar sus interiores editables y usar protección vinculada a la fuente real. También documenta la necesidad de inspeccionar la salida, incluso cuando la entrada cumple.

No queda demostrada una necesidad universal, para el uso estático inspeccionado, de vaciar toda pupila/fosa o de imponer uniformidad estricta. La necesidad técnica de prohibiciones generales sobre grandes rellenos, sombras, degradados o fondos complejos no ha sido aislada en estas 22 imágenes. Eso no autoriza dichos recursos. La tolerancia cromática observada tampoco valida otros colores o rangos. Márgenes, grosores e IoU no se convierten en umbrales universales.

La rúbrica propuesta separa conformidad de entrada y calidad del producto por perfiles: **S** (SVG estático), **C** (superficies y coloreado) y **A** (animación). Exige declarar antes el brief, escala, rasgos y funciones obligatorias. Clasifica el daño observado en el perfil pertinente y mantiene pendientes las capacidades obligatorias sin prueba. No permite compensar la pérdida de un rasgo esencial mediante una media alta.

Corresponde al Owner decidir si aprueba esa rúbrica para futuras evaluaciones y qué perfiles exige a cada producto. Esta revisión no cambia el skill, los contratos, el motor o las baselines; no inicia generaciones, nuevos ensayos ni correcciones. La operación termina con esta propuesta y sus evidencias.
