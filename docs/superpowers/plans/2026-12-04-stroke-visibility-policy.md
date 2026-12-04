# Integración de la política de visibilidad y extractabilidad

Fecha: 4 de diciembre de 2026. Mandato: integrar la política obligatoria aportada por el Owner en las cuatro skills indicadas. Estado: implementación documental y comprobaciones de integración completadas.

## Distribución de responsabilidades

| Skill | Integración |
| --- | --- |
| `estilos-ilustracion` | Principales gruesos y dominantes, secundarios robustos y detalles finos legibles; jerarquía perceptible en avanzada y terminaciones afinadas compatibles |
| `trazostudio-magenta` | Invariante de visibilidad/opacidad/contraste, bloques de generación reforzados e inspección antes de aceptación |
| `composicion-prompt-imagen` | Siete exigencias visuales explícitas y conservación semántica durante condensación, con condiciones por variante y trazabilidad |
| `validacion-boceto` | Máscara oficial obligatoria para producción, delegación al operador si falta acceso, calibración, regeneración y criterio de aceptación |

La referencia operativa común está en [política de visibilidad](../../../.agents/skills/validacion-boceto/references/stroke-visibility-policy.md); el compositor mantiene las [cláusulas al generador](../../../.agents/skills/composicion-prompt-imagen/references/stroke-visibility.md).

## Decisiones conservadas

- Básica mantiene grosor uniforme. La finura relativa y la jerarquía de grosores corresponden a avanzada; visibilidad, continuidad, opacidad y contraste obligan a ambas.
- La aprobación artística no acredita extractabilidad. Sin evidencia de máscara oficial, aceptación para producción PROVISIONAL y comprobación funcional NO VERIFICADA; delegar al operador responsable con fuente, contrato y regiones críticas.
- Comparar original/máscara globalmente y en contornos, expresión, ojos/pupilas, dedos, pliegues, accesorios, textos, extremos y ornamentos presentes. No exigir igualdad perfecta de píxeles ni tolerar pérdidas relevantes.
- Recuperar primero mediante controles oficiales reales del detector activo. Registrar configuraciones y resultados, conservando separación tinta/rellenos. No aceptar contaminación significativa ni modificar motor o baselines.
- Si la calibración razonable falla, el responsable regenera con trazos más robustos dentro del presupuesto, conservando composición, personalidad y estilo. El validador recomienda. En magenta se mantiene el techo existente de dos intentos adicionales, o un límite autorizado menor.
- Agotado el presupuesto con pérdidas relevantes, declarar NO CONFORME o producción PARCIAL. No iniciar ciclos ilimitados ni convertir comprobaciones ausentes en aptitud.
- Se matizaron las restricciones previas sobre ajuste por sujeto y regeneración para permitir esta recuperación trazable. Los originales y la atribución por etapa se conservan.

## Integridad y seguimiento

El árbol ya contenía cambios de integración de imagen maestra, ejemplos y producciones. Se conservaron. La comprobación de dependencias previa devolvió `ok: true`; se actualizaron únicamente los hashes de los archivos afectados y se añadieron las dos referencias nuevas al lock del candidato. Las versiones y estados candidatos se mantienen.

La revisión se limita a instrucciones y su integración. No se generaron ilustraciones, ejecutaron máscaras ni certificaron imágenes existentes. Las evidencias históricas no se reescribieron ni se presentan como validación de la nueva política.

## Comprobaciones

- Suite existente `test_dibujante_candidate_integration.py`: 17 pruebas correctas.
- Enlaces locales de archivos afectados: sin destinos ausentes.
- Revisión semántica: cubiertos los requisitos del mandato, la compatibilidad con básica, el estado provisional, la separación cromática y los límites de corrección.
- Validador `quick_validate.py`: las cuatro skills válidas, ejecutado con `.venv` y UTF-8. El primer intento con Python general falló por ausencia de PyYAML; se resolvió usando la dependencia ya disponible en el entorno del proyecto.
- `candidate_integration.py dependencies`: `ok: true`, sin divergencias antes y después de la integración.
- Archivos afectados: sin espacios finales; revisión de diferencias con CRLF reconocido. La revisión global detecta espacios finales previos en los ejemplos históricos `V21-01.prompt.txt` y `V21-03.prompt.txt`, que esta tarea no modifica.
- La aceptación real de futuras imágenes queda sujeta a inspección artística y máscara oficial por encargo; estas comprobaciones documentales no acreditan calidad generativa ni extractabilidad de una imagen.
