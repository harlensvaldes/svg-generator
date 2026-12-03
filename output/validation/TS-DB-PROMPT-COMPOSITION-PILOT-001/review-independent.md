# Revisión independiente — TS-DB-PROMPT-COMPOSITION-PILOT-001

Revisor: agente `/root/revision_independiente`, distinto del dibujante y del ejecutor. Inspección directa con `view_image` de los cinco originales y de los tres antecedentes V2.1, más revisión de fichas, prompts, payloads, obligaciones y congelaciones. Es revisión separada, **no ciega**: el contexto heredado contenía las premisas y las imágenes. Ninguna generación, corrección ni modificación de históricos durante esta revisión.

**Recomendación: conservar el skill como candidato experimental; no integrar todavía de forma estable.** Hay evidencia favorable de composición específica y autonomía creativa, pero conservación visual parcial y fallos oculares. Cinco muestras únicas no permiten estimar fiabilidad ni atribuir causalmente cada diferencia a la condensación.

## Lectura artística por dimensión

| Caso | Personalidad | Originalidad respecto del conjunto | Actuación corporal | Intención cómica | Fidelidad a ficha |
|---|---|---|---|---|---|
| V21-02 | Solemnidad y autosuficiencia legibles | Conserva concepto histórico; no se exige novedad | Equilibrio sobre un pie, vientre voluminoso y brazos asimétricos legibles | Contraste masa/delicadeza reconocible | Alta en pose general; mirada al pie elevado no resulta inequívoca |
| V21-03 | Irritación legible en cejas y boca | Conserva concepto histórico | Cuatro patas, avance y cuello curvo presentes | La relación entre enfado y propio pie rezagado queda menos clara que el simple gesto de enfado | Parcial: dirección ocular poco precisa y regiones oculares exigidas incumplidas |
| V21-05 | Seriedad reservada clara | Pose convencional impuesta, no defecto creativo | Frontalidad, brazos bajos y pies sin cruzar conservados | No solicitada; no se introduce sonrisa o chiste | Buena en actitud y postura; ojos contienen anillos adicionales |
| A | Timidez/preocupación legibles | Nueva tensión entre rostro retraído y brazos expansivos; no copia ballet/reverencia | Se distinguen seis brazos externos y dos hacia mejillas; gesto de esconderse visible | Contraste corporal sugerente; sin contexto los externos también pueden leerse como despliegue, no necesariamente saludo | Buena idea global; abanico muy bilateral reduce asimetría y variación deliberada; contactos oculares |
| B | Irritación/exasperación claras | Acción de rascarse diferente de antecedentes | Aleta elevada, otra en costado y pies separados legibles; torsión y vista posterior ambiguas | Esfuerzo incómodo sugerido, pero el objetivo de picor inalcanzable depende en parte del brief | Parcial: silueta puede leerse de frente; aleta elevada grande y alcance fallido no inequívoco |

Diversidad expresiva favorable: solemnidad, enfado, seriedad, timidez y exasperación, sin sustituir todo por sonrisas. A y B tienen decisiones escritas autónomas anteriores a las llamadas. La autonomía queda demostrada en las fichas y en propuestas distintas; la comunicación visual completa de cada premisa no queda demostrada por ello. Originalidad aquí es relativa al conjunto inspeccionado, no una afirmación de novedad universal.

## Ojos y contrato gráfico

| Caso | Representación ocular observada | Otras observaciones técnicas |
|---|---|---|
| V21-02 | Dos ojos punto y dos fosas compactas, sin anatomía ocular añadida; coherente con permiso específico | Sin superficies extensas rellenas ni decoración; algunas terminaciones y espesores varían. Encuadre completo con margen vertical estrecho |
| V21-03 | Pupilas sólidas visibles donde se exigían pupilas blancas; no se conservan tres regiones diferenciadas esclerótica/iris/pupila | **No conforme** para la obligación ocular; no es una reinterpretación autorizada como MARK. Cuerpo/caparazón blancos y fondo vacío |
| V21-05 | Escleróticas blancas y pupilas sólidas; aparecen contornos internos alrededor de las pupilas, pese a “no iris rings” | Superficies amplias blancas; margen superior/inferior estrecho. Mejora respecto del antecedente al no añadir dos fosas nasales sólidas |
| A | Pupilas sólidas en contacto con bordes oculares; blanca separación insuficiente | Ventosas blancas, sin fondo decorativo; no se certifica cierre de cada región ni conectividad de ocho brazos mediante visión global |
| B | Pupilas sólidas contactan contornos oculares; escleróticas no completamente rellenas | Superficies de plumaje blancas, jerarquía de trazo avanzada visible y sin sombreado. Relación aleta/cuerpo y perspectiva requieren atención artística |

Los cinco se perciben magenta sobre blanco, pero las mediciones del ejecutor en `measurements.json` registran ausencia de #FF00FF exacto y blanco dominante próximo a #FFFFFF. Es desviación cromática medida, no prueba de inaptitud funcional. Los márgenes mínimos medidos son estrechos (16–32 px en 1254 × 1254): no hay recorte, pero “generosos” no queda satisfecho de forma convincente. No afirmar cumplimiento técnico íntegro.

La inspección visual identifica fallos locales; no demuestra cierre topológico exhaustivo. **Extracción estática, coloreado y animación: NO VERIFICADOS por esta revisión.** Contactos de pupila-contorno y regiones ausentes pueden dificultar separación posterior; esa consecuencia es riesgo, no resultado de una prueba funcional realizada.

## Comparación histórica

- **Hipopótamo:** composición y actitud muy próximas; intercambia la disposición de brazos respecto del antecedente, con la misma función expresiva. No es pérdida por sí misma. Persisten ojos punto, masa redonda y concentración. Sin prueba de superioridad artística del prompt breve.
- **Tortuga:** conserva postura general, cabeza irritada y escasas divisiones del caparazón. El antecedente mostraba centros oculares huecos, aunque tampoco acredita por sí solo las tres regiones requeridas; el piloto introduce centros sólidos. Es una regresión concreta respecto a interiores huecos, no prueba de que todo el antecedente fuese conforme.
- **Chico:** conserva seriedad y postura frontal. Pelo y nariz cambian sin exigir identidad geométrica. Desaparecen las dos fosas sólidas del antecedente, pero aparecen anillos internos alrededor de las pupilas. Resultado mixto, no mejora técnica uniforme.

## Composición documental y trazabilidad

Comprobado por script de lectura: los cinco payloads del ledger coinciden exactamente con los payloads registrados; sus únicas claves son `prompt` y `transparent_background`, este último `false`. Las cláusulas concatenadas coinciden con el texto enviado. No se inventan modelo, calidad, semilla, resolución ni formato. Una entrada por caso y `attempt: 1`; el historial de llamadas heredado también contiene exactamente cinco generaciones.

Todos los enlaces de obligaciones a cláusulas existentes son válidos. Las tres congelaciones de casos históricos y los cuatro archivos congelados A/B conservan sus hashes. Las fichas y los prompts preceden a las generaciones según la secuencia observada. Las obligaciones documentales conservan decisiones artísticas, variante, encuadre, tinta, regiones y condiciones. La cláusula técnica de V21-03 está correctamente especializada: no sugiere marcas autorizadas y prohíbe expresamente puntos/rellenos. Su fallo en la imagen ocurre pese a la instrucción explícita.

La cobertura sigue siendo de granularidad desigual: varios invariantes se agrupan en una obligación `technical`, lo cual reduce la precisión de un control automático de pérdidas. Hay redundancias menores: “no clothing” repetido en V21-02, simplicidad/detalle en sujeto y variante, perspectiva de B en actuación y encuadre, número de brazos de A en sujeto/actuación/variante. Son refuerzos o duplicaciones locales; no invalidan la autosuficiencia, pero la deduplicación aún no es completa. No modificar retrospectivamente estos prompts ya ejecutados.

La trazabilidad documental es favorable con estas reservas. No equivale a conservación generativa: los fallos oculares son evidencia explícita de esa diferencia. El menor número de caracteres no interviene en el juicio artístico.

## Decisión recomendada

Aceptar esta campaña como evidencia exploratoria íntegra, con resultados mixtos. Mantener separación dibujante/compositor y el candidato experimental. Antes de proponer integración estable, resolver con alcance futuro autorizado la representación ocular y separación pupila-contorno, los márgenes y la traducción de actuaciones espaciales difíciles; mejorar granularidad del registro técnico. No se propone corregir ni regenerar dentro de esta campaña agotada. La evaluación del arquitecto y Owner sigue pendiente; ningún juicio aquí activa globalmente las marcas.
