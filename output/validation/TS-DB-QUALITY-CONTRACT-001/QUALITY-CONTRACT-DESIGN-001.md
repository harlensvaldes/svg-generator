# QUALITY-CONTRACT-DESIGN-001

TS-DB-QUALITY-CONTRACT-001 · 2026-12-01 · Propuesta v1 para evaluación del arquitecto y decisión del Owner. **Diseño únicamente; no vigente ni implementado.**

## 1. Propósito y límites

Contrato reutilizable para el futuro skill `validacion-boceto` y la aceptación funcional de `dibujante-bocetos`. Se evalúan calidad, fidelidad y utilidad para la finalidad solicitada. Dos interpretaciones diferentes pueden ser válidas: no se exige identidad entre modelos, proveedores o ejecuciones generativas. Los skills aportan conocimiento y restricciones de comportamiento; no homogeneizan capacidades cognitivas.

Se toma [FUNCTIONAL-QUALITY-REVIEW-001](../TS-DB-FUNCTIONAL-QUALITY-REVIEW-001/FUNCTIONAL-QUALITY-REVIEW-001.md) como evidencia funcional aceptada por el arquitecto, según el mandato de esta operación. Esa aceptación no aprueba este contrato ni acredita coloreado o animación. Se consolida su [rúbrica propuesta](../TS-DB-FUNCTIONAL-QUALITY-REVIEW-001/PRODUCT-ACCEPTANCE-RUBRIC-PROPOSAL-001.md) y su [evidencia de restricciones](../TS-DB-FUNCTIONAL-QUALITY-REVIEW-001/restrictions-evidence.md), sin repetir la revisión.

El [piloto factorial](../TS-DB-MAGENTA-FACTORIAL-PILOT-001/MAGENTA-FACTORIAL-PILOT-001.md) conserva **INCONCLUSO**, sus 20 FAIL y 2 PASS gráficos históricos y las posiciones sin imagen. C0 y C1 siguen siendo referencias experimentales, con sus textos, reservas y evidencia congelados; este diseño no adopta C1 ni sustituye C0. Las 72 llamadas adicionales no están autorizadas.

Enfoque elegido: contrato modular por finalidad y evidencia localizada. Un único PASS gráfico no representa todas las capacidades; una puntuación agregada permitiría compensar indebidamente pérdidas esenciales. No se propone ninguno de esos mecanismos.

## 2. Unidad de evaluación y resultados

Antes de evaluar, registrar un **brief versionado**: sujeto, finalidad, destinatario, variante, pose/expresión, rasgos esenciales, requisitos explícitos, preferencias, perfiles obligatorios/opcionales, escala de uso y destino. Para C, listar superficies y operaciones requeridas; para A, secuencia y duración exigidas. No inferir obligaciones nuevas de la apariencia ni rebajar las expresadas por el usuario. Una ambigüedad que cambie la aceptación se lleva a decisión humana; lo demás puede inspeccionarse mientras tanto.

Identificar original, máscara/mapas, SVG y derivados por archivo y hash; registrar versiones, parámetros y entorno usados. Mantener tres salidas separadas:

| Salida | Estados y alcance |
|---|---|
| Conformidad gráfica | CONFORME / NO CONFORME / INDETERMINADA frente a contrato y versión identificados, con reglas incumplidas. No certifica utilidad |
| Calidad funcional por perfil | APTO / APTO CON OBSERVACIONES / NO APTO / NO VERIFICADO; NO SOLICITADO cuando corresponda. Cada resultado identifica pruebas y límites |
| Decisión de entrega | ACEPTAR / ACEPTAR CON OBSERVACIONES / CORREGIR / RECHAZAR / SOLICITAR DECISIÓN HUMANA. Incluye cumplimiento del brief y reservas; no reemplaza los dos dictámenes anteriores |

Una capacidad parcialmente probada sigue **NO VERIFICADA como perfil completo**; se conservan sus subpruebas acreditadas. La aptitud de un perfil no se hereda de otro. Un NO CONFORME gráfico puede coexistir con APTO funcional, pero no elimina una obligación contractual de entrega. Una aceptación de riesgo del Owner no transforma NO APTO o NO VERIFICADO en APTO.

## 3. Perfiles combinables

Cada perfil puede pedirse solo o combinado con cualquiera de los demás. La combinación exige la conjunción de sus obligaciones, incluida la interacción entre ellas; no promedia sus resultados. C y A incorporan las comprobaciones visuales/técnicas necesarias para su operación sin declarar automáticamente aprobado S completo.

| Perfil | Condición de calidad | Evidencia mínima para declararlo apto |
|---|---|---|
| **S — SVG estático** | Archivo utilizable; sujeto, pose, expresión y rasgos requeridos legibles y coherentes a escala de uso; fidelidad local al original cuando se exige conservación | SVG íntegro y render en visor/versión identificados; vista completa a escala acordada y comparación localizada de rasgos esenciales, extremos y zonas sospechosas. Verificar recursos y encuadre. XML válido no basta |
| **C — Coloreado y superficies editables** | Cada superficie requerida es accesible y separable según el brief; operaciones de edición funcionan; tinta real protegida y exportación fiel | Correspondencia superficie–región, conectividad, permisos y fuente usada; aplicación real de colores distintos a regiones que deben ser independientes, modificación posterior y exportación/reapertura del resultado. Comprobar fugas, contaminación de vecinos y conservación de tinta en regiones críticas. Mapas y máscaras solos no certifican C |
| **A — Animación** | Importación, gesto, secuencia, tiempos y resultado final adecuados al destino y brief | Aplicación/versión/configuración identificadas; importación y reproducción reales, con captura y revisión de saltos, fragmentación, desapariciones y orden. Verificar resultado final y duración cuando se exige. Estructura SVG y conteo de paths solo anticipan riesgos |

Para S+C, comprobar también la lectura del resultado coloreado; para S+A, el resultado final animado frente a S; para C+A, la transferencia del resultado editado al destino animado. S+C+A exige las tres y sus interacciones. Un perfil opcional sin prueba no bloquea la entrega del alcance verificado, pero no se anuncia como funcional.

## 4. Clases de reglas

Cada regla lleva ID, fuente, versión, clase, ámbito/perfiles, obligatoriedad y método de prueba. Clase y obligatoriedad son dimensiones distintas: una preferencia expresamente exigida pasa a ser también requisito del usuario. Una regla vigente no se degrada a recomendación por falta de demostración causal.

| Clase | Tratamiento operativo |
|---|---|
| **Invariante técnico obligatorio** | Propiedad necesaria en su ámbito: integridad y trazabilidad de fuente; SVG utilizable para S/A; protección de la tinta real para C; reproducibilidad del procesamiento determinista. Incumplimiento confirmado bloquea la aceptación del alcance afectado; falta de prueba lo deja pendiente. No toda regla gráfica vigente es un invariante técnico |
| **Requisito explícito del usuario** | Condición comprobable del encargo, incluso estilística: neutralidad, dos variantes, interior editable, etc. Incumplimiento impide declarar satisfecho el brief aunque el sujeto sea reconocible. No se elimina mediante una valoración artística favorable |
| **Preferencia gráfica** | Orientación de estilo sin carácter obligatorio acordado. Se valora coherencia y utilidad; diferencia admisible entre interpretaciones. Si se hace obligatoria, registrar también el requisito explícito |
| **Recomendación técnica** | Práctica aconsejada y razón: simplificación, organización de recorridos, etc. Desviarse exige considerar la consecuencia, sin rechazo automático |
| **Criterio diagnóstico** | Medida o señal para localizar y explicar: IoU, grosores, componentes, paths, áreas o contacto con borde. No constituye por sí sola aceptación/rechazo; cualquier umbral vinculante requiere justificación para ese uso y aprobación previa |

Las reglas de generación actuales siguen vigentes. Este documento no cambia sus clases ni exigencias históricas; la clasificación será explícita al adoptar un futuro contrato operativo.

## 5. Registro y clasificación de defectos

Por incidencia: ID físico, localización/coordenadas, archivos comparados, regla/requisito, hecho CONFIRMADO / DISPUTADO / INDETERMINADO, origen ORIGINAL / EXTRACCIÓN / INDETERMINADO, impacto y clase por perfil, escala, evidencia y comprobación pendiente. Un evento puede infringir varias reglas sin contarse varias veces como daño. La certeza del hecho y la certeza de su consecuencia se registran por separado.

Comparar original → máscara → SVG/render para atribuir origen: una omisión ya presente es del original; una fusión o pérdida nueva es de extracción. Si faltan etapas, no inventar causalidad. Registrar además si la incidencia aparece posteriormente al editar/exportar/importar. No atribuir al extractor el daño nuevo de otra etapa.

| Clase | Criterio operativo | Acción ordinaria |
|---|---|---|
| **CRÍTICO** | Impide una finalidad obligatoria: archivo inutilizable, contenido esencial perdido o función indispensable fallida, con evidencia de la consecuencia | Bloquear aceptación; corregir si hay solución delimitada, o rechazar el candidato para ese alcance |
| **MAYOR** | Deterioro significativo de fidelidad, lectura o función requerida: expresión esencial cambiada, regiones exigidas inseparables, gesto animado inadecuado | Corregir y verificar la parte afectada antes de aceptar; si hay conflicto de finalidad, decisión humana |
| **MENOR** | Efecto localizado y pequeño a escala de uso, con finalidad conservada y sin incumplimiento obligatorio pendiente | Aceptar con observaciones; valorar efecto acumulado en el conjunto, sin sumar puntuaciones |
| **NORMATIVO** | Desviación de regla sin perjuicio funcional significativo demostrado en el ámbito inspeccionado | Registrar no conformidad gráfica. No rechazar funcionalmente por esa etiqueta; comprobar si la regla es una obligación de entrega |
| **INDETERMINADO** | No puede resolverse el hecho o su impacto con la evidencia disponible | Identificar prueba concreta faltante; mantener pendiente el alcance obligatorio afectado; decisión humana si la ambigüedad no es técnica |

NORMATIVO no es un escalón de gravedad inferior a MENOR; INDETERMINADO expresa incertidumbre. La clase depende del perfil y del brief: una marca sólida puede ser normativa para S y mayor para C si su interior debe editarse. Un requisito explícito incumplido bloquea la entrega incluso si su efecto visual es pequeño o meramente normativo. No se asigna gravedad alta solo por una diferencia visible a gran aumento.

## 6. Política de aceptación y corrección

Aplicar en este orden:

1. **Evidencia insuficiente:** perfil obligatorio NO VERIFICADO; no aceptar el encargo completo. Proponer solo la comprobación necesaria. Si la intención, el umbral o un desacuerdo material requieren juicio, SOLICITAR DECISIÓN HUMANA. Ausencia de prueba no demuestra un defecto crítico.
2. **Obligación incumplida:** invariante, requisito explícito o regla contractual obligatoria bloquean aceptación. CORREGIR si hay reparación viable; RECHAZAR el candidato cuando no satisface la finalidad y no hay reparación viable dentro del alcance autorizado. Rechazar no implica declarar inviable al modelo o proveedor.
3. **Daño confirmado:** CRÍTICO/MAYOR en perfil obligatorio impiden aceptación; MENOR permite ACEPTAR CON OBSERVACIONES si no hay incumplimientos obligatorios. Varios menores que deterioren materialmente el conjunto se justifican como MAYOR por su efecto combinado, no por una cuota numérica.
4. **Sin bloqueos:** ACEPTAR si todos los perfiles obligatorios están APTO, se satisface el brief y no quedan observaciones relevantes; ACEPTAR CON OBSERVACIONES si solo quedan menores o desviaciones no vinculantes documentadas. NORMATIVO aislado no fuerza rechazo funcional.

Si el Owner acepta una limitación mayor o cambia el alcance, registrar su decisión y un brief nuevo; conservar el NO APTO/NO VERIFICADO o incumplimiento del alcance anterior. Ninguna decisión humana acredita una función no probada ni dispensa un invariante dentro del perfil que se anuncia apto.

**Corregir la etapa responsable con la mínima intervención suficiente:** observar → localizar → atribuir origen → elegir reparación → verificar resultado y regiones afectadas. No regenerar para resolver un incumplimiento meramente normativo no vinculante. Preferir una reparación localizada y reversible cuando sea suficiente y esté autorizada. Un defecto original no se resuelve retocando silenciosamente la extracción; tampoco se regenera el original para encubrir una pérdida del extractor.

Conservar siempre el original byte a byte; versiones corregidas y derivados aparte, con procedencia y antes/después. Una corrección generativa requiere autorización y necesidad funcional concreta; invalidaría las pruebas dependientes de la imagen cambiada. Reutilizar evidencia no invalidada y repetir solo verificaciones afectadas y sus dependencias. **Esta operación no ejecuta ninguna corrección ni llamada generativa.**

## 7. Competencias operativas de dibujante-bocetos

Se integran en su futuro contrato operativo, sin crear tres skills adicionales ni modificar ahora el agente o los prompts.

| Competencia | Conducta exigida | Evidencia operativa futura |
|---|---|---|
| **Adaptive Graphic Planning** | Identificar rasgos esenciales, zonas de riesgo y superficies/acciones necesarias. Planificar complejidad por variante según finalidad: básica conserva identidad y lectura; avanzada añade detalle útil sin saturar. No imponer igual densidad a todos los sujetos | Plan breve por sujeto/variante: qué conservar, qué simplificar, qué requiere inspección y por qué |
| **Subject-Specific Prompt Adaptation** | Traducir ese plan a instrucciones pertinentes al sujeto: mirada, hocico, manos, accesorios, manchas, etc. Mantener requisitos y reglas vigentes; evitar listas anatómicas irrelevantes y restricciones inventadas | Correspondencia requisito/rasgo → instrucción → comprobación prevista. Admitir diferentes soluciones válidas y proveedores distintos |
| **Adaptive Visual Inspection** | Examinar vista completa a escala de uso y regiones críticas del sujeto; elegir recortes/ampliaciones deterministas cuando el detalle lo requiera. Comparar etapas alineadas, no confiar solo en métricas globales | Fuente/hash, caja x/y/ancho/alto, escala y remuestreo de cada vista; hallazgo y consecuencia por perfil. Recorte sin relleno generativo ni mejora que invente detalle; conservar contexto y volver a escala de uso |

Estas competencias se juzgan por decisiones trazables y resultado útil, sin exigir un razonamiento interno idéntico ni revelar cadenas privadas de pensamiento. Recortes y métricas ayudan a inspeccionar; no sustituyen prueba de color ni reproducción animada.

## 8. Responsabilidad del futuro skill validacion-boceto

**Entradas:** brief versionado; perfiles y obligaciones; originales/derivados identificados; contrato gráfico aplicable; configuración de procesamiento; destino; evidencias previas reutilizables.

**Responsabilidades:** comprobar suficiencia de entradas; construir matriz requisito–prueba; inspeccionar original y salida con atención localizada; verificar cada perfil obligatorio y sus interacciones; separar hechos, diagnósticos e hipótesis; registrar origen, desacuerdos y límites; producir los dos dictámenes y una recomendación de entrega; proponer una reparación mínima o comprobación pendiente. Si una herramienta/destino no está disponible, marcar NO VERIFICADO.

**Salidas mínimas:** cabecera con brief, fuentes y configuración; matriz de cumplimiento; estado/evidencia por perfil; incidencias localizadas; conformidad gráfica; calidad funcional; recomendación y decisiones humanas pendientes. No exige una nueva capa de agentes ni un proveedor concreto.

**Límites de autoridad:** no generar ni corregir por el solo hecho de validar, no sobrescribir fuentes, no cambiar reglas o umbrales, no aprobarse excepciones y no reescribir historia. Arquitecto evalúa coherencia técnica; Owner decide adopción, finalidad y excepciones de alcance. Las pruebas funcionales siguen siendo necesarias después de esas decisiones.

**Reproducibilidad:** mismas entradas y configuración determinista, con versiones/dependencias/entorno fijados, deben producir el mismo resultado. Usar igualdad de hashes para artefactos estables; si un formato contiene metadatos variables, definir previamente una comparación canónica verificable. No escoger tolerancias después de observar diferencias. Separar reproducción del procesamiento de variación del juicio visual y de creatividad generativa.

## 9. Criterios de prueba y decisiones pendientes

Pruebas de adopción propuestas, **no ejecutadas aquí**, con material existente o fixtures deterministas, sin necesitar nuevas generaciones:

| Caso | Resultado exigido al contrato/validador futuro |
|---|---|
| Dos soluciones distintas fieles al mismo brief | Pueden resultar aptas; no penalizar por divergencia entre modelos |
| Desviación gráfica sin daño frente a requisito explícito incumplido | Separar NO CONFORME/APTO de entrega bloqueada por requisito; reconocibilidad no dispensa el brief |
| Original conforme y pérdida local tras extraer | Detectar y atribuir extracción aunque la similitud global sea alta |
| Misma incidencia bajo S y C | Clasificar por finalidad y por superficies exigidas, sin duplicar el evento físico |
| Mapas correctos sin flujo de coloreado; SVG sin reproducción | C y A NO VERIFICADOS; S se decide con su evidencia propia |
| Combinación de perfiles | Exigir pruebas de cada uno y del resultado transferido entre operaciones |
| Paths numerosos/pocos, alto IoU o pequeño hueco | No decidir por el valor aislado; localizar y demostrar consecuencia |
| Recorte ambiguo o revisores en desacuerdo material | Mantener incertidumbre y proponer prueba/decisión; no inventar consenso |
| Repetición determinista y corrección localizada | Resultado reproducible según criterio previo; original intacto; repetir pruebas invalidadas y conservar el resto |
| Consulta de C0/C1 y casos históricos | Usarlos como ejemplos trazables sin emitir nuevos PASS/FAIL históricos ni cambiar INCONCLUSO |

Antes de adoptar: **arquitecto** evalúa esta separación de clases, perfiles, estados y pruebas; **Owner** decide adopción y alcance autorizado. Para cada encargo deben quedar acordados escala/visor, superficies y operaciones C, destino/secuencia/tiempos A y requisitos vinculantes. Si se necesitan tolerancias técnicas, se justifican específicamente antes de evaluar; aquí no se inventan umbrales universales.

Quedan fuera de esta decisión la implementación de `validacion-boceto`, cambios de `dibujante-bocetos`, revisión de reglas de generación y cualquier nuevo experimento: requieren otra autorización. La evidencia existente no acredita C E2E ni A, y este diseño no añade esa acreditación.

**Fin del diseño.** Cero llamadas generativas; sin cambios de skills, agentes, assets, motor o baselines; sin commits ni reclasificaciones históricas. Detenido a la espera de evaluación del arquitecto y decisión del Owner.
