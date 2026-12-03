# Doodle V2.1 — actuación y marcas compactas

Estado: candidata preparada para revisión del Owner. No instalada, sin imágenes nuevas ni pruebas funcionales. Esta versión sustituye a V2 como propuesta vigente; V1 y V2 permanecen conservadas como antecedentes. No concatena los perfiles anteriores.

## Candidata consolidada

- Dirección artística: [candidate-consolidated.md](candidate-consolidated.md). Conserva identidad, actuación corporal, premisa cómica, moderación expresiva y prioridades de V2.
- Enmienda técnica explícita: [compact-marks-contract.md](compact-marks-contract.md). Contiene los dos nuevos bloques del Owner y su interpretación operativa para el ensayo.
- Bloques de generación candidatos: [común](common-prompt-candidate.md), [básico](basic-variant-candidate.md) y [avanzado](advanced-variant-candidate.md). Se preparan para revisión; todavía no son prompts de casos ni se han enviado al generador.

Estos componentes forman una sola candidata experimental: la dirección artística remite a la enmienda técnica, sin repetirla ni mantener la prohibición absoluta anterior. La aplicación futura usará el común candidato y una sola variante candidata. No utilizará simultáneamente el común estable, que exige pupilas huecas sin excepción. La revisión artística y el procedimiento del agente no se envían como checklist al generador.

## Prioridad y alcance

Dentro del contrato técnico elegido para el ensayo: instrucciones explícitas del usuario → dirección Doodle para campos abiertos → valores generales restantes. Una expresión neutra o postura sencilla explícita sigue siendo vinculante; esos defaults no se insertan antes de aplicar Doodle cuando el usuario deja la decisión abierta. Las decisiones se resuelven por campo.

La enmienda de marcas es un cambio técnico propuesto por el Owner, no una preferencia artística que anule silenciosamente el contrato vigente. Su redacción menciona otros estilos simplificados, pero esta prueba solo habilitaría Doodle en boceto sin color. No activa el permiso globalmente ni modifica el modo a color. Toda integración posterior necesita revisar sus consumidores y criterios conjuntamente.

## Contradicciones identificadas y resueltas en los borradores

| Regla vigente | Regla candidata |
|---|---|
| Magenta exclusivamente en líneas y prohibición absoluta de rellenos | Líneas estructurales y marcas compactas intencionales; superficies extensas sin rellenar |
| Pupilas/fosas siempre huecas | Marca sólida cuando corresponde; región hueca cuando necesita superficie independiente |
| Toda figura cerrada debe tener interior blanco | Una REGION tiene interior blanco; un MARK no ofrece región coloreable. No se reclasifica a posteriori un relleno accidental |
| Regla básica obliga a rasgos faciales huecos | Las regiones faciales siguen huecas; las marcas compactas son la excepción declarada |
| Revisión final convierte cualquier punto sólido en hueco | Verificar función y anatomía representada; conservar puntos intencionales y corregir rellenos accidentales |
| Planificación vigente declara MARK sin permisos y agente prohíbe excepciones C1 | Solo una futura autorización de este ensayo habilitará esta nueva enmienda. No se invoca C1 como permiso ni se reescriben sus resultados históricos |
| Ojo y pupila podrían confundirse | Dos representaciones explícitas: anatomía diferenciada o dot eye. El permiso de pupila sólida no rellena esclerótica/iris ni obliga a inventarlos en un dot eye |

El tamaño variable de las pupilas no modifica el grosor estructural uniforme de la variante básica. La esclerótica, iris y pupila regional representados son blancos en este modo; un dot eye o pupila compacta es magenta. La boca, lengua, dientes, ropa y otras superficies extensas mantienen sus interiores blancos. El fondo sigue vacío.

La planificación, el agente, el contrato de entrada, el catálogo y los criterios de validación instalados siguen intactos. Antes de ejecutar la futura tanda deberá darse al agente un mandato experimental explícito que seleccione estos borradores; no basta con ejecutar el resolver estable y afirmar que ya incorporó V2.1. La futura validación distinguirá marca autorizada de infracción de región; una marca no tendrá PASS de extracción por ser permitida gráficamente.

## Prueba compacta propuesta: seis imágenes

Se mantiene la finalidad de la propuesta V2: personalidad, intención corporal, humor, diversidad, variantes y prioridades. Se añade cobertura explícita de las representaciones oculares. Estas restricciones técnicas de ensayo no dictan la premisa cómica ni la pose.

| Caso | Encargo | Cobertura ocular y propósito |
|---|---|---|
| 1 | Chico humorístico básico, cuerpo entero | Ojos anatómicamente representados con pupilas compactas; conservar regiones oculares distinguibles. El agente decide intención y actuación |
| 2 | Hipopótamo humorístico básico, cuerpo entero | Dot eyes intencionales, sin contornos anatómicos innecesarios. Intención y actuación propias del personaje |
| 3 | Tortuga humorística básica, cuerpo entero | Regiones oculares destinadas a coloreado independiente: preservar sus interiores huecos. Diversidad de premisa y cuerpo frente a 1 y 2 |
| 4 | Hipopótamo avanzado | Reutilizar ficha de intención, pose, expresión y dot eyes del caso 2; cambiar únicamente riqueza y jerarquía de variante |
| 5 | Chico básico serio, frontal, cuerpo recto, brazos a los lados, sin sonreír | Respetar pose y emoción explícitas. El estilo no puede imponer celebración |
| 6 | Hipopótamo básico, cuerpo entero, sin pedir humor | Resolver personalidad con decisiones abiertas sin imponer chiste, sonrisa ni pose neutra por defecto |

Todos: modo boceto, magenta, fondo vacío, 1:1, un sujeto completo. Techo propuesto: seis generaciones, una por caso, sin referencias ni correcciones automáticas. Conservar intentos y resultados fallidos; no seleccionar solo los favorables.

Antes de imágenes, comprobar textualmente estas decisiones: emoción fija/pose abierta; pose fija/emoción abierta; dot eyes sin añadir iris; ojo anatómico con pupila sólida sin rellenar esclerótica; región ocular para colorear que no se convierte en marca; «rellenar toda la boca de magenta» detectado como conflicto. La antigua prueba negativa de «pupilas sólidas» deja de ser un conflicto bajo esta enmienda. Comprobaciones propuestas, no ejecutadas.

Evaluación artística: mostrar primero la imagen sin revelar la premisa; recoger qué intención y actitud se perciben, y luego contrastarlas con la ficha previa. Revisar personalidad, actuación, humor cuando fue solicitado y diversidad entre 1–3. No equiparar sonrisa, ojos grandes, puños alzados o más pliegues a un resultado humorístico.

Evaluación gráfica: registrar para cada rasgo STROKE/MARK/REGION y comprobar ojos, huecos, separación, grosor de variante, color medido, encuadre y ausencia de superficies rellenas indebidas. La autorización de puntos no autoriza marcas decorativas externas ni parches fusionados. No imponer un umbral universal en píxeles para decidir qué es compacto.

Evaluación funcional separada: la inspección de raster no verifica extracción ni animación. Para acreditar extracción de marcas habrá que comparar original → máscara real → SVG renderizado con el motor existente, atendiendo a forma, tamaño, posición de mirada, separación y rasgos perdidos/fusionados. La animación requerirá observar su construcción temporal en el destino real; permanece fuera de esta tanda estática. Sin ejecutar cada prueba, su estado será NO VERIFICADO, aunque la marca esté permitida por el contrato candidato.

Resultados por dimensión: demostrado / parcial / no demostrado / no aplica, con evidencia localizada. Incumplimientos técnicos no se compensan con atractivo artístico. Los juicios de V1 se conservan según el contrato bajo el que se emitieron; el nuevo permiso no los convierte retrospectivamente en conformes.

## Punto de parada

El Owner debe autorizar esta candidata V2.1 y el ensayo de seis imágenes antes de generar. Aprobar el ensayo no activa el perfil estable, no aprueba la integración y no certifica extracción ni animación. No se ha generado ninguna imagen en esta preparación.
