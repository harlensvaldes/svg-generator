# Registro por encargo

El agente, no un parser de lenguaje natural, prepara el registro del compositor. La integración usa sus campos existentes y añade `resolution` y `semantic_review` para controlar la nueva orquestación.

1. Ejecuta `scripts/candidate_integration.py resolve ...`; guarda `resolution` y `format_resolution` aparte o dentro del expediente. No edites sus flags. Este resultado no concede autorización generativa; consérvala como `authorization_scope` con la petición real del Owner y presupuesto.
2. Conserva `user_requirements` y `artistic_decisions` (personalidad, intención, premisa nullable, pose, actuación, expresión, estilo, variante, composición, rasgos, paleta si corresponde). El estilo o formato explícito no congelan decisiones abiertas ajenas.
3. Crea `clauses: [{id,text,source_ids}]` con instrucciones visuales ya resueltas y `obligations: [{id,text,source_locator,condition,clause_ids,disposition,reason}]`. Los IDs mínimos se devuelven en `required_obligations`; añade IDs atómicos por cada obligación concreta (p. ej. ojo/pupila separados, márgenes, extremidades, colores, fronteras tonales). Cada obligación visual activa debe figurar en una cláusula y cada cláusula tener fuente. Los requisitos de ejecución/auditoría permanecen `agent_only`, con razón. Las ramas inaplicables tienen `condition=false` y justificación. No agrupar todo el contrato en una etiqueta sin detallar sus obligaciones particulares.
4. `payload` para los originales verificados: `{prompt: <cláusulas separadas por dos LF>, transparent_background: false}`. No añadir referencias o parámetros no verificados. `conflicts` vacío solo cuando se hayan resuelto. `unverified_capabilities` declara modelo, RGB exacto, tamaño nativo, extracción y equivalencia cuando proceda.
5. Compara semánticamente ficha y prompt: negaciones, cantidades, ojos, pose, encuadre, paleta, excepciones. Registra `semantic_review: {status: "reviewed", notes: "hallazgos y resolución concreta"}`. Esta declaración no es prueba automática; el checker solo puede verificar estructura.
6. Ejecuta `python -B scripts/candidate_integration.py check <registro.json>`. Si falla, corrige el registro/prompt antes de la llamada, sin modificar una ficha ya congelada como justificación retrospectiva. Conserva exactamente los parámetros usados y originales. No equipares preparación documental a autorización, imagen generada o validación funcional.

## Conservación de las tres políticas de calidad

Leer [políticas obligatorias](quality-policies.md). Los mínimos `stroke-visibility` y `stroke-hierarchy` (solo avanzada) son obligaciones visuales: nunca `agent_only` ni apagadas por MARK. Desglosar además las siete exigencias de trazos y, en color, bases, sombras, luces, reflejos, fondos y demás efectos presentes fuera de la banda magenta. El checker comprueba cobertura y reciprocidad, no interpreta semánticamente el inglés: una declaración `reviewed` exige una comparación humana o del agente contra el texto efectivo.

Registrar como obligaciones operativas `agent_only`, con fuente y razón, la selección de máxima calidad y mayor resolución nativas soportadas, conservación del original, máscara oficial y presupuesto de calibración/regeneración. Distinguir capacidades expuestas, opciones seleccionadas y salida medida. Si no hay controles nativos, declararlos NO VERIFICADOS; no inventar parámetros del payload. Conservar aceptación PROVISIONAL si la máscara oficial está pendiente y señalar al operador responsable.

## Registro de una petición natural de marcas

Cuando el encargo solicita los rasgos descritos en modes.md, el agente pasa su frase literal a `mark_authorization` (`--mark-authorization` en CLI), enumera únicamente esos rasgos en `marks` (`--mark` por rasgo) y selecciona `eye_representation` (`--eye-representation`). Son campos internos preparados por el agente: no una segunda autorización que deba pedir al usuario. Mantener fuente y alcance del encargo en las obligaciones `mark-authorization` y `mark-features`, y distinguir ojo y pupila en las obligaciones visuales.

Ejemplos de traducción documental, sin ejecutar generaciones:

| Petición del encargo | eye_representation | marks | mark_authorization |
|---|---|---|---|
| «con pupilas sólidas» | compact-pupils | ["pupilas"] | frase literal del encargo |
| «con pupilas puntuales» | compact-pupils | ["pupilas"] | frase literal del encargo |
| «con ojos puntuales» | dot-eyes | ["ojos simplificados"] | frase literal del encargo |
| «con pecas como marcas compactas» | regions, si hay ojos representados | ["pecas"] | frase literal del encargo |
| «Doodle básico», sin petición de marcas | regions, si hay ojos representados | [] | null |

Conservar la solicitud original también en `user_requirements`. No editar flags del resultado para activar MARK, no trasladar permiso entre encargos ni considerar la mera validación estructural una prueba de interpretación semántica correcta.
