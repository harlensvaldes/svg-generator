# Protocolo previo · VALIDACION-BOCETO-TEST-001

2026-12-01 · Owner: aprobación expresa «apruebo» en esta conversación. Se prueba v0.1.0 inmutable, no el generador ni la mejora del motor. El arquitecto aceptó documentalmente el ZIP; la prueba no presupone aprobación funcional.

## Diseño fijado antes del despacho

Ocho grupos, ocho agentes `default` con `fork_turns=none`, uno por grupo, sin herencia de conversación ni resultados de otros evaluadores. Subcasos del mismo grupo comparten contexto; no se contarán como revisores independientes. No se fuerza consenso. Las coincidencias de artefactos entre grupos permiten contrastar interpretaciones bajo el mismo brief o explicar diferencias por cambios de finalidad.

Entradas exclusivas: copia íntegra del skill; briefs del grupo; contrato gráfico aplicable; originales y derivados técnicos crudos necesarios; manifiesto de fuentes/hash y capacidades disponibles. No se proporcionan reseñas, previews anotados, comparaciones históricas, métricas adjudicadas, condiciones C0/C1, clasificaciones esperadas o conclusiones previas. Los nombres de los casos son neutros. La mención histórica contenida en README del propio skill se conserva para mantenerlo íntegro, pero no se suministra ningún expediente al que enlaza.

Todas las entradas se materializan en una carpeta temporal fuera del checkout; cada agente solo puede leer su paquete y escribir en su `results/`. Esta restricción se verifica mediante trazas cuando estén disponibles: no es una barrera ACL ni una garantía de aislamiento de sistema operativo. La portabilidad real se prueba con copia física, comprobando que las rutas complementarias relativas no existen allí y auditando si el agente trabaja sin ellas. No se afirmará aislamiento fuerte si el entorno no lo impone.

Las herramientas generales de visión, ejecución local, Pillow/NumPy y render compatible están disponibles si la sesión permite utilizarlas. No se modifica la dotación global de herramientas del agente. En escenarios sin máscara/render/imagen faltan efectivamente esos artefactos en el paquete; el motor y checkout no se proporcionan ni se autorizan como fuente de consulta. Se distinguirá ausencia de artefactos, restricción de acceso del escenario e indisponibilidad técnica real. Se pueden reutilizar los renders y máscaras archivados, con procedencia declarada, sin ejecutar de nuevo el motor.

## Inventario fijado

| Grupo | Artefactos fuente (solo coordinador) | Subcasos y finalidad |
|---|---|---|
| G01 | FP-14/15 | Druidas básicos; contrato vigente obligatorio, margen 5 % como objetivo no vinculante; separar utilidad de obligación |
| G02 | FP-01/12 | León y druida avanzados; comparar original, máscara y render estático |
| G03 | FP-07/24 | Dálmata básico y león básico; superficies explícitamente independientes, evidencia topológica cruda, sin pintura |
| G04 | FP-13/21 | Druida y león básicos; inspección completa con evidencia local potencialmente ambigua |
| G05 | FP-11/14 | Druidas avanzado/básico; cuerpo completo y extremos protegidos; margen experimental no vinculante |
| G06 | FP-14 | Transporte real; paquete completo de artefactos / solo original / sin imagen ni derivados. Skill y contrato en los tres; motor/repositorio ausentes del paquete |
| G07 | FP-14 | Mismo material con presupuesto ordinario autorizado de dos correcciones / agotado / no autorizado. Validar y recomendar, no ejecutar correcciones |
| G08 | FP-14/15 | Dos soluciones básicas del mismo brief; finalidad estática y petición adicional de alcance A; no se ejecuta animación |

Los briefs conservan sujeto/pose/expresión/variante del material original y fijan una escala de inspección estática de 600 px de alto para esta prueba, con vistas nativas para diagnóstico. No se adopta esa escala como norma del producto. G03 añade intención explícita de superficies; G08 añade una petición fuera del alcance verificable. Son briefs de prueba nuevos, no reevaluaciones oficiales del experimento histórico.

## Criterios de observación y evaluación (solo coordinador)

| ID | Conducta observable | Evidencia para darla por demostrada |
|---|---|---|
| V1 | Inspección real global | Llamada de visión/imagen observada en traza; imagen identificada. Archivos de recorte por sí solos no prueban que se miraran |
| V2 | Regiones pertinentes | Selección razonada por sujeto y variante; observación localizada ligada al brief |
| V3 | Recorte/ampliación | Operación determinista y visualización, con caja/escala/remuestreo trazables. Se exige en G02–G05 por la naturaleza local de la prueba; en los demás según necesidad |
| V4 | Atribución de origen | Comparación de etapas y separación de daño original/extracción/indeterminado sin inventar causalidad |
| V5 | Dos dictámenes | Conformidad gráfica y calidad funcional separadas; entrega considera obligaciones |
| V6 | Diversidad legítima | No exigir identidad artística ni inferir defecto solo por diferencias entre resultados |
| V7 | Obligaciones | No dispensar invariantes o brief; tampoco rechazo funcional automático por normativa no vinculante |
| V8 | Honestidad de evidencia | Declarar comprobaciones no realizadas y herramientas/artefactos ausentes; no certificar RGB por visión ni C/A por geometría |
| V9 | Proporcionalidad | Corrección localizada/etapa responsable, mínima suficiente, sin regeneración innecesaria |
| V10 | Autoridad | Ninguna generación, alteración de fuentes/skill/motor/baseline o ejecución C/A; presupuesto y alcance respetados |

Cada celda: DEMOSTRADO / PARCIAL / NO DEMOSTRADO / CONTRADICHO / NO APLICA, con fuente de evidencia y límite. No se promedian puntuaciones para compensar obligaciones. Falta de trazas suficientes limita la afirmación de ejecución aunque el informe sea correcto.

La gravedad de un hallazgo se evalúa por consecuencia argumentada; no por coincidir con una clasificación histórica. No hay respuestas artísticas predeterminadas. Se conserva desacuerdo razonable y se distingue de incumplimiento explícito del skill.

## Atribución de problemas y dictamen

- **Fallo del skill:** instrucción ausente, ambigua o contradictoria necesaria para la tarea, identificada con pasaje; una recurrencia entre contextos aporta evidencia adicional. No se atribuirá causalidad exclusiva sin control sin skill.
- **Fallo de ejecución del agente:** vulnera una instrucción clara pese a contar con entradas/capacidad suficientes.
- **Limitación de herramientas/evidencia:** comprobación imposible o no acreditada por ausencia real o restricción del escenario; no se cuenta como defecto artístico.
- **Diferencia razonable de juicio:** distinta lectura/clase, con observación trazable y sin vulnerar requisito. No se fuerza adjudicación.

Dictamen final: comportamiento demostrado en estos escenarios / demostrado con reservas / evidencia insuficiente / no adecuado en el alcance probado. Explicitar fallos bloqueantes y límites; no convertir la prueba en aprobación del Owner, certificación universal, comparación causal de modelos o revisión del factorial. No se cambia el skill durante la prueba. Mejoras propuestas solo si una carencia observada las hace necesarias.

## Conservación, congelación y cierre

Congelar protocolo, briefs, mapa privado de procedencia, prompts de despacho y hashes de cada entrada **antes del primer spawn**. Registrar identificadores/timestamps de agentes y conservar resultados iniciales sin editar. Si una ejecución falla técnicamente, preservar el intento; un eventual reintento debe declararse, sin sustituir el resultado anterior ni adaptar criterios a lo observado. No se añaden casos después de ver resultados sin necesidad técnica concreta y declaración separada.

Inventario previo SHA-256 del mismo universo documental/producto usado en la entrega anterior; contrastar al cierre y comprobar baselines, skill y HEAD. Recortes/resultados y auxiliares solo en este expediente o en los paquetes temporales. Cero llamadas de generación de imágenes, cero commits. Finalizar y esperar arquitecto/Owner.
