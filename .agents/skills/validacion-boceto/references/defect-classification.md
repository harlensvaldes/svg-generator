# Incidencias y recomendación

Registra un ID por evento físico y enlaza todas las reglas afectadas sin duplicar el daño. Campos: fuente/localización, requisito y obligatoriedad, hecho CONFIRMADO/DISPUTADO/INDETERMINADO, origen ORIGINAL/EXTRACCIÓN/INDETERMINADO, efecto estático, riesgos C/A, evidencia, clase y comprobación pendiente. La certeza del hecho puede diferir de la certeza de su consecuencia.

| Clase | Criterio operativo | Recomendación ordinaria |
|---|---|---|
| CRÍTICO | Uso estático obligatorio impedido: archivo inutilizable, pérdida esencial o extracción indispensable fallida demostrada | Bloquear aceptación; corregir si es viable, rechazar candidato si no lo es dentro del alcance autorizado |
| MAYOR | Deterioro significativo de fidelidad, lectura o requisito funcional: expresión esencial cambiada, rasgo ilegible, fusión relevante | Corregir y revalidar antes de aceptar ese alcance |
| MENOR | Efecto pequeño localizado a escala de uso, finalidad conservada | Aceptar con observaciones si no hay obligación incumplida |
| NORMATIVO | Regla incumplida sin impacto funcional significativo demostrado en el ámbito inspeccionado | Registrar no conformidad; comprobar si la regla es vinculante. No rechazar funcionalmente por la etiqueta sola |
| INDETERMINADO | Evidencia insuficiente sobre el hecho o su impacto | Identificar prueba faltante; mantener pendiente el alcance obligatorio afectado |

NORMATIVO no es una gravedad numérica; INDETERMINADO expresa incertidumbre. No conviertas la falta de prueba en CRÍTICO. No conviertas una hipótesis de pintura o animación en defecto observado del boceto. La ausencia estática de un interior explícitamente requerido sí puede impedir satisfacer el brief, aunque C E2E quede sin verificar.

**Aclaración de alcance funcional:** incumplir una obligación gráfica puede bloquear la entrega, pero no demuestra por sí mismo daño funcional significativo. Para clasificar **MAYOR**, identifica la consecuencia observada con su evidencia/localización, la finalidad afectada y por qué importa a la escala de uso declarada. La obligatoriedad de la regla no sustituye esa justificación. Si no se demuestra perjuicio funcional significativo, conserva la no conformidad y el bloqueo de entrega que proceda sin elevar automáticamente la gravedad; si falta evidencia del impacto, registra la incertidumbre.

Dos agentes pueden discrepar razonablemente sobre la importancia de una consecuencia. Conserva sus juicios, finalidades, escalas y evidencias sin exigir identidad artística ni consenso por mayoría. Esta aclaración no reclasifica resultados anteriores.

## Árbol de decisión

1. Si falta evidencia obligatoria, calidad de ese alcance NO VERIFICADA y recomendación pendiente. Si falta máscara oficial directa, delegar al operador responsable y mantener aceptación para producción PROVISIONAL; no convertir la espera en ACEPTAR. SOLICITAR DECISIÓN HUMANA cuando falte intención/autoridad o la prueba necesaria tampoco pueda completarse por el operador con herramientas y presupuesto disponibles. Completa mientras tanto las pruebas independientes posibles.
2. Si hay invariante técnico, requisito explícito o regla contractual obligatoria incumplidos: CORREGIR; RECHAZAR candidato si no hay solución viable autorizada. Que el sujeto siga reconocible no elimina el incumplimiento, incluso si es normativo o visualmente pequeño.
3. Si hay CRÍTICO/MAYOR confirmado en el alcance obligatorio: bloquear aceptación y recomendar reparación delimitada, o rechazo si no es viable. Varios menores pueden constituir deterioro mayor del conjunto: demostrar su efecto acumulado, sin cuota ni media compensatoria.
4. Si no quedan bloqueos y solo hay menores o desviaciones no vinculantes: ACEPTAR CON OBSERVACIONES. Si todas las obligaciones están verificadas y satisfechas sin observaciones relevantes: ACEPTAR, limitado al boceto/extracción examinados. La aceptación definitiva para producción requiere además máscara oficial funcional que conserve estructura relevante y separación cromática según la [política de visibilidad](stroke-visibility-policy.md).

Conformidad gráfica: CONFORME/NO CONFORME/INDETERMINADA frente al contrato identificado. Calidad funcional estática: APTO/APTO CON OBSERVACIONES/NO APTO/NO VERIFICADO. Informar original y extracción separadamente; no emitir aptitud S completa sin SVG renderizado y pruebas requeridas. NO CONFORME puede coexistir con APTO funcional, pero no permite entregar como conforme una obligación incumplida.

## Corrección y autoridad

Propón la mínima intervención suficiente sobre la etapa responsable, con región, resultado esperado, pruebas afectadas y presupuesto autorizado. Las correcciones ordinarias ya autorizadas no requieren aprobación individual. Este validador no invoca generadores ni modifica fuentes o motor; devuelve la propuesta al agente responsable. No ofrece como remedio obligatorio uniformar interpretaciones válidas entre modelos.

Ante pérdidas relevantes de máscara, recomendar primero calibración oficial documentada sin contaminación significativa de rellenos; si fracasa, regeneración correctiva con trazos más robustos dentro del presupuesto. Agotado este con pérdidas relevantes, conservar NO APTO en el alcance fallido y declarar imagen NO CONFORME o producción PARCIAL; no aceptar como simple observación ni iniciar ciclos ilimitados.

Solicitar decisión humana para cambiar finalidad/contrato, resolver requisitos incompatibles, autorizar excepciones o exceder presupuesto. Si el Owner cambia alcance o acepta riesgo, conserva el dictamen previo y registra la decisión aparte; no transforma NO APTO/NO VERIFICADO en APTO. Una obligación retirada requiere un brief nuevo. No sobrescribas dictámenes C0/C1 o históricos.
