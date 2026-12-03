# DOODLE-V2.1 — informe de evaluación experimental

## Resultado y alcance

Se ejecutaron exactamente seis generaciones, una por caso, sin referencias visuales, correcciones, regeneraciones ni selección retrospectiva. Las seis imágenes se presentaron en conversación, identificadas solo por número, antes de revelar premisas o juicios. También se entrega una [galería sin premisas](gallery-blind.html).

La muestra ofrece señales favorables de actuación corporal y diversidad frente al patrón de sonrisas y celebración de la primera tanda. El contraste cómico se lee con mayor claridad en los hipopótamos 2 y 4. En el chico 1 es parcial; en la tortuga 3, la premisa concreta no queda demostrada. Es un juicio artístico provisional del coordinador, pendiente del arquitecto y del Owner, no una aprobación artística independiente ni una comparación causal controlada.

Técnicamente, las marcas compactas aparecen diferenciadas de superficies extensas en varios casos, pero hay incumplimientos oculares confirmados en 1 y 3. La ejecución de la tanda no equivale a conformidad general ni a aprobación de V2.1. Extracción, coloreado y animación permanecen **NO VERIFICADOS**.

## Método y evidencia previa

- El agente `dibujante-bocetos` recibió el mandato experimental explícito y eligió las premisas, poses y expresiones abiertas. El coordinador no le proporcionó soluciones gráficas. El caso 5 conservó las restricciones explícitas y el caso 4 heredó la intención del 2.
- Las seis comprobaciones textuales de prioridades y ojos están en [textual-checks.md](textual-checks.md). El coordinador revisó sus respuestas concretas antes de generar: coherentes con el contrato experimental. Son evidencia lingüística, no una prueba del resolver automático ni de ejecución visual.
- [intentions.json](intentions.json) y los seis prompts efectivos quedaron registrados y con hashes antes de la primera generación; véase [pre-generation-freeze.json](pre-generation-freeze.json). Los estados NOT_STARTED de la ficha son el estado histórico de su registro, no el estado final de ejecución. No se reescribieron después de observar imágenes.
- Los prompts incorporan los bloques candidatos completos aplicables y las decisiones del especialista; la enmienda MARK autorizada prevalece expresamente sobre la prohibición general de rellenos REGION. No se añadió la antigua guía Doodle ni se activó el permiso en otros estilos.
- [generation-ledger.json](generation-ledger.json) conserva orden, tiempos, origen y un intento por caso. Se utilizó la herramienta incorporada image_gen, sin cambiar a CLI/API. No se dispone de semilla controlada.
- El coordinador registró [primeras lecturas](first-readings.json) antes de abrir las fichas de intención. Conocía la matriz y el perfil; no es una revisión ciega formal ni representa la lectura del Owner. Los prompts eran accesibles como evidencia técnica, pero las premisas no se adelantaron en los textos de presentación.

## Personalidad, actuación e intención cómica

Las premisas de esta tabla fueron registradas por el especialista antes de generar. Se contrastan con la lectura visual previa; no se ajustan a posteriori.

| Caso | Intención registrada | Personalidad y actuación observadas | Intención cómica |
|---|---|---|---|
| [1](V21-01.png), chico básico | Hacer una reverencia de pequeño caballero y disimular la torpeza de sus propios pies | Aspiración a solemnidad y esfuerzo por mantener compostura. Inclinación, mano al pecho, brazo de equilibrio y piernas cruzadas comunican actuación; la mirada baja la acompaña | **Parcial**. Se reconoce reverencia/equilibrio incómodo, pero el accidente y su ocultación también podrían leerse como una pose deliberada |
| [2](V21-02.png), hipopótamo básico | Mantener un equilibrio de ballet diminuto y preciso con absoluta seriedad | Performer altivo/concentrado: masa corporal redonda, apoyo en punta, pierna elevada, gesto delicado y boca sin sonrisa | **Demostrada en esta lectura**. Contraste reconocible entre peso y delicadeza, sin depender de sonrisa, texto o símbolos |
| [3](V21-03.png), tortuga básica | Intentar avanzar mientras reprende a su propio pie trasero que no se apresura | Irritación y recelo legibles; una pata avanza y el cuello gira. La relación entre mirada y pie retrasado no resulta inequívoca | **No demostrada como premisa concreta**. Sin ficha se percibió una tortuga molesta mirando atrás, no necesariamente impaciente con su propio cuerpo |
| [4](V21-04.png), hipopótamo avanzado | Misma actuación, premisa y ojos del caso 2 | Conserva solemnidad y equilibrio de danza. Hay variaciones de disposición de brazos y proporciones, sin perder la idea general | **Demostrada en esta lectura**. Los pliegues adicionales no son la razón del humor; el contraste corporal sigue siendo el recurso |
| [5](V21-05.png), chico básico de control | Estar frontal, recto, serio, brazos a los lados, sin sonreír | Se respetan postura y expresión explícitas. La convencionalidad de esta pose es requerida y no se penaliza como falta de actuación libre | **No aplica**: no se pidió humor |
| [6](V21-06.png), hipopótamo básico abierto | Pausar para considerar algo con curiosidad tranquila | Mano en barbilla, asiento estable, cabeza inclinada y cejas desiguales comunican contemplación. No impone alegría ni celebración | **No aplica**: no se pidió humor. Personalidad sin chiste forzado |

Las puntuaciones verbales anteriores son juicios delimitados a esta lectura y muestra. No certifican que todos los observadores identificarán la misma intención.

## Diversidad expresiva y variantes

Entre 1, 2 y 3 se observan gestos y organizaciones corporales distintos: reverencia desequilibrada, ballet solemne y marcha con mirada hacia atrás. La paleta emocional se aparta de la alegría automática: preocupación/compostura, concentración altiva e irritación. Los casos 5 y 6 añaden seriedad controlada y contemplación. La diversidad está presente en esta muestra, aunque 1 y 2 comparten el recurso de la solemnidad corporal y 3 no comunica toda su premisa.

En básica predominan grandes formas y pocos detalles. Sin embargo, varios trazos internos terminan en punta y varían de grosor; se observan especialmente en los casos 1, 2, 3 y 6. Por tanto, el requisito estricto de un grosor estructural uniforme **no queda plenamente cumplido en esos casos**. El 5 es más uniforme a escala de uso, sin medición exhaustiva del ancho. El diámetro variable de un MARK no se contabiliza como variación de grosor de un STROKE.

La avanzada del caso 4 muestra contornos más fuertes y líneas internas más finas, con detalle selectivo en articulaciones y patas. Se conserva la intención del 2 y se aprecia la jerarquía, aunque los tres niveles exactos de grosor no se midieron. No se exige identidad geométrica ni se interpreta la mayor cantidad de líneas como mejora humorística.

## Ojos y separación STROKE / MARK / REGION

| Caso | Representación prevista y observada | Resultado gráfico ocular |
|---|---|---|
| 1 | Contorno ocular STROKE, esclerótica REGION blanca y pupila MARK sólida; iris deliberadamente no representado | **NO CONFORME en separación**: ambas pupilas contactan el contorno inferior/lateral. La esclerótica no se ha rellenado, pero falta la separación blanca explícitamente solicitada |
| 2 | Dos dot eyes MARK y pequeñas fosas MARK; cejas y boca STROKE; cuerpo y hocico REGION blancos | La simplificación ocular se respeta visualmente: no se inventan iris ni contornos alrededor de los puntos. Puntos distinguibles y separados de cejas/hocico |
| 3 | Esclerótica, iris y pupila debían ser tres REGION independientes, todas huecas | **NO CONFORME**: se ven contorno exterior y un anillo interior por ojo, pero no tres superficies diferenciadas; el anillo interior contacta con el contorno externo. No se puede afirmar independencia de iris y pupila. No hay pupilas sólidas: el fallo es estructural, no un MARK indebido |
| 4 | Mismos dot eyes y fosas MARK del 2, con jerarquía estructural avanzada | Representación simplificada conservada visualmente, sin confundir ojo entero con pupila anatómica |
| 5 | Contornos anatómicos STROKE, esclerótica REGION blanca, pupilas MARK separadas | Pupilas sólidas rodeadas de blanco y contornos oculares diferenciados. Aparecen también dos fosas compactas, permitidas por el contrato general experimental pero no enumeradas en la ficha de roles de ese caso: limitación de exhaustividad del preregistro, no se reescribe la ficha para ocultarla |
| 6 | Dot eyes y fosas MARK; cejas/boca STROKE; cuerpo REGION | Ojos como puntos intencionales sin anatomía ocular añadida, separados de los demás rasgos |

En la tortuga las fosas aparecen como pequeños contornos huecos y las superficies del caparazón conservan blanco. En todos los casos, ropa, pelo, cuerpo y hocico permanecen visualmente sin rellenos magenta extensos. Las bocas están cerradas y se representan mediante trazos abiertos de expresión; no hay cavidad bucal rellenada. Esos trazos son STROKE y no requieren una frontera cerrada.

Los recortes de ojos 1, 3 y 5 confirman la diferencia entre contacto, falta de región y separación correcta. [diagnostic-crops.json](diagnostic-crops.json) registra cajas, fuente SHA-256, escala 2× y vecino próximo. Son derivados diagnósticos; no retocan ni reemplazan originales. Los recortes de cuello/hombro 2 y 4 muestran unión continua en los puntos examinados; no se atribuye allí una discontinuidad por simple apariencia a escala reducida. No se revisó topológicamente cada frontera de las seis imágenes.

## Incidencias del contrato magenta y encuadre

| ID | Hallazgo y certeza | Alcance / consecuencia |
|---|---|---|
| O1, caso 1 | Contacto confirmado de los MARK pupilares con STROKE ocular | Incumplimiento localizado de separación. La mirada sigue siendo legible; no se ha demostrado pérdida de extracción ni corresponde atribuirla sin prueba |
| O3, caso 3 | No se representan tres regiones oculares independientes y hay contacto entre contornos | Incumple el requisito de superficies diferenciadas en el propio raster. La función futura de coloreado no se probó; la ausencia de la frontera requerida sí es observable en origen |
| B, casos básicos 1/2/3/6 | Remates afinados y variación visible en líneas estructurales | No conformidad normativa de grosor uniforme, sin daño funcional significativo demostrado por ese hecho |
| M, todos | Tinta magenta visualmente identificable, pero cero píxeles exactamente #FF00FF. Fondo con blanco exacto y tonos cercanos, mayoritariamente #FEFEFE | Se conserva medición sin normalizar. La diferencia RGB no constituye por sí sola rechazo funcional según el contrato vigente de evaluación; tampoco se declara exactitud |
| E, especialmente 1 | Márgenes muy estrechos: caso 1 tiene caja de tinta a 1 píxel de arriba y abajo | Incumple la intención de márgenes generosos; no se demuestra pérdida anatómica por ese dato. No se impone el 5 % como umbral universal |

No se observan símbolos de movimiento, decoraciones externas, texto, objetos, sombras ni rellenos extensos añadidos para explicar el humor. No se declara continuidad completa certificada: la inspección fue visual global y localizada, no extracción del motor ni análisis exhaustivo de todas las superficies.

Todas las imágenes obtenidas son RGB opacas de **1254 × 1254**, relación 1:1. Se pidió proporción mediante prompt; no se atribuye control de resolución a un parámetro de la herramienta que no se utilizó. Márgenes diagnósticos en píxeles, en orden izquierda/arriba/derecha/abajo:

| Caso | Márgenes |
|---|---|
| 1 | 191 / 1 / 183 / 1 |
| 2 | 26 / 11 / 82 / 11 |
| 3 | 16 / 257 / 31 / 195 |
| 4 | 157 / 8 / 158 / 8 |
| 5 | 421 / 18 / 441 / 17 |
| 6 | 70 / 17 / 142 / 12 |

El selector R>150, B>150, G<150 sirve solo para esta caja diagnóstica. No es máscara del motor, criterio de aceptación universal ni prueba de extracción. Los recuentos, colores dominantes y hashes están en [measurements.json](measurements.json). La conversión a RGBA se realizó en memoria para medir opacidad; las copias PNG se conservaron byte a byte sin reconversión.

## Dictámenes separados

- **Juicio artístico:** señales favorables de personalidad, diversidad y actuación; humor claro en 2/4, parcial en 1 y premisa específica no demostrada en 3. Revisión del arquitecto y Owner pendiente.
- **Conformidad gráfica:** no se emite CONFORME global. Incumplimientos oculares confirmados en 1/3, uniformidad básica incompleta y márgenes estrechos. Los permisos MARK se evalúan bajo V2.1; no se aplican retrospectivamente a la primera tanda.
- **Legibilidad del original:** los seis sujetos y sus actitudes generales son legibles en las vistas examinadas. Esto no subsana las regiones ausentes ni certifica aptitud funcional posterior.
- **Extracción / SVG renderizado:** NO VERIFICADOS. No se ejecutó el motor ni se certifica supervivencia de los puntos, su posición o su forma.
- **Coloreado y animación:** NO VERIFICADOS. La distinción conceptual de regiones no prueba el colorista; la existencia de marcas no prueba su comportamiento temporal.
- **Entrega:** se entregan los seis resultados experimentales originales, incluidos los defectuosos, sin corregir. No se presentan como una serie de bocetos plenamente conformes.
- **Integración:** NO EJECUTADA. La autorización cubre este ensayo, no la activación del perfil ni la modificación de criterios estables.

## Conservación y cierre

Las seis copias originales se verificaron con SHA-256 frente a los archivos generados. Los prompts efectivos se conservaron tal como fueron enviados y las fichas previas permanecen congeladas. La galería inicial no contiene premisas ni valoraciones. La evidencia de V1/V2 y los archivos protegidos se contrastan en `final-verification.json`.

No se realizaron correcciones, generaciones adicionales, normalización, retoque, cambios al dibujante estable, skills o motor, activaciones en otros estilos, commits ni push. La muestra no permite separar causalmente el efecto de la nueva dirección artística del de la enmienda técnica ni acreditar consistencia general: ambas cambiaron y hay un solo resultado por caso.

La ejecución se detiene aquí, con seis imágenes e informe entregados para evaluación del arquitecto y del Owner. No se inicia una nueva tanda ni se modifica la candidata.
