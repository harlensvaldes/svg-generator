---
name: validacion-boceto
description: Use when inspecting generated TrazoStudio sketches for brief fidelity, basic or advanced drawing technique, framing, ink, relevant regions and static extraction quality. Separates graphic conformity from functional quality; does not generate images or certify coloring or animation.
metadata:
  version: "0.1.2"
---

# Validación de bocetos

Evalúa si un boceto sirve a la petición, conserva sus rasgos y permite una extracción estática técnicamente adecuada. Admite interpretaciones artísticas distintas y proveedores distintos. Mantén separados **conformidad gráfica**, **calidad funcional** y **recomendación de entrega**.

## Flujo

1. Recoge petición/brief versionado, sujeto, pose, expresión, variante, formato, encuadre, extremos protegidos, finalidad estática y requisitos explícitos. Identifica contrato gráfico aplicable y presupuesto de corrección ya autorizado. Lee [contrato de calidad](references/quality-contract.md). Si falta una intención material, deja pendiente esa decisión y continúa las comprobaciones independientes.
2. Identifica original y derivados por archivo/hash. Reutiliza evidencia cuya fuente y configuración coincidan; conserva el original. Inventaría herramientas disponibles: visión, acceso a píxeles, recorte determinista, extracción y render. Una herramienta ausente deja su comprobación **NO VERIFICADA**, sin fingir resultados.
3. Inspecciona globalmente a escala de uso y planifica regiones críticas según sujeto y variante. Lee [inspección adaptativa](references/adaptive-visual-inspection.md); examina recortes y ampliaciones deterministas cuando el detalle lo necesite, y vuelve al contexto global. Evalúa fidelidad, técnica, formato, márgenes, tinta y regiones relevantes. Las métricas acompañan la inspección; no la sustituyen.
4. Comprueba extracción estática según [validación técnica](references/technical-validation.md): original → máscara real → SVG renderizado. Usa renderer aprobado disponible, incluso secuencial, sin desactivar sandbox ordinariamente; si falta, SVG NO VERIFICADO. Usa el motor existente o evidencia compatible identificada, sin ajustar el motor para hacer pasar el dibujo. Diferencia defecto original, defecto de extracción y origen indeterminado.
5. Clasifica y decide con [clasificación de defectos](references/defect-classification.md). Registra también riesgos posteriores C/A, con sus consecuencias observadas separadas de hipótesis. No ejecutes coloreado E2E, animación ni certificación de VideoScribe.
6. Entrega el registro siguiente y una recomendación delimitada. Propón la mínima corrección útil de la etapa responsable; no inicies generaciones. Las correcciones ordinarias comprendidas en la autorización y presupuesto del agente no necesitan aprobación individual. Si exceden ese alcance, agotan el presupuesto o requieren cambiar el contrato, detén esa vía y solicita decisión humana. Revalidar una corrección exige evidencia nueva de las comprobaciones afectadas.

## Modalidad de documentación

Usa **trabajo ordinario** por defecto: informe compacto con el brief relevante, los dictámenes separados, incidencias localizadas y evidencias pertinentes, comprobaciones no verificadas y recomendación. Conserva los metadatos de las operaciones diagnósticas realizadas, sin exigir matrices exhaustivas, inventarios globales, ZIP ni expedientes experimentales para cada boceto.

En **evaluación experimental**, cuando el mandato la solicite, desarrolla el registro completo siguiente en un expediente exhaustivo y trazable: fuentes y hashes, configuración, matriz, recortes y operaciones, resultados individuales, desacuerdos y límites. Las dos modalidades mantienen las mismas comprobaciones y criterios de calidad; cambia la extensión documental, no la exigencia técnica.

## Registro de salida

- Brief/contrato/versiones; fuentes y hashes; herramientas/configuración; escala y límites.
- Matriz requisito → comprobación → evidencia → cumple/incumple/no verificado.
- Vista global y regiones inspeccionadas: caja, ampliación, fuente y observaciones.
- Incidencias: ID físico, localización, regla y obligatoriedad, certeza, origen, impacto estático y riesgos C/A, clase y prueba pendiente.
- **Conformidad gráfica:** CONFORME / NO CONFORME / INDETERMINADA.
- **Calidad funcional estática:** APTO / APTO CON OBSERVACIONES / NO APTO / NO VERIFICADO, distinguiendo original, extracción y perfil S completo si se verificó. C y A: NO VERIFICADOS o NO SOLICITADOS; nunca aptos por inferencia.
- **Recomendación:** ACEPTAR / ACEPTAR CON OBSERVACIONES / CORREGIR / RECHAZAR / SOLICITAR DECISIÓN HUMANA, con alcance, motivo y corrección propuesta/presupuesto disponible.

## Límites

No cambies contratos, criterios, skills, agentes, motor, fuentes ni baselines. No conviertas una desviación normativa no vinculante en rechazo funcional automático; tampoco dispenses invariantes o requisitos explícitos por reconocibilidad. No impongas igualdad artística entre modelos ni umbrales universales de paths, IoU, grosores o márgenes. La aceptación de riesgo no acredita una prueba ausente.

## Renderizado opcional disponible

Para usar PyMuPDF/MuPDF cuando esté disponible, consultar [procedimiento y límites](references/renderizado-opcional.md). Pueden usarse otros renderizadores aprobados. Sin vía válida, declarar la comprobación NO VERIFICADA.
