---
name: composicion-prompt-imagen
description: Use when resolved artistic decisions and technical requirements need translation into a self-contained image-generator prompt with an external obligation record.
metadata:
  version: 0.1.0-rc.1
---

# Composición de prompts de imagen

Traduce decisiones resueltas; el dibujante conserva personalidad, intención, premisa cómica, actuación, pose, expresión, estilo y composición. No inventes decisiones faltantes ni concatenes skills. Este candidato no integra ni activa otros skills.

1. Lee el [contrato](references/contract.md). Identifica cada obligación, origen, condición y decisión artística. Si hay contradicciones o faltan decisiones relevantes, devuelve NEEDS_RESOLUTION con los campos precisos; no las resuelvas cambiando el arte.
2. Selecciona únicamente condiciones activas. Una autorización experimental histórica permite reconstrucción documental, no ejecución futura ni activación global. Ante marcas sin autorización aplicable, bloquea la preparación ejecutable; no conviertas pupilas a regiones por tu cuenta.
3. Redacta cláusulas visuales: entregable, personalidad pertinente, rasgos, actuación, composición, estilo/variante, representación concreta, invariantes y restricciones necesarias. Fusiona obligaciones semánticamente iguales manteniendo sus identificadores en el registro. No hay longitud universal.
4. Expresa los ojos una sola vez: contornos/regiones o puntos según la decisión, dirección de mirada y separación. La clasificación STROKE/MARK/REGION queda fuera del prompt; traduce sus consecuencias visibles. No añadas todas las ramas posibles del contrato.
5. Usa el [adaptador](references/image-gen.md) para construir solo un payload documental. Consulta las [referencias](references/professional.md) sin importar parámetros de otra API. No llames al generador por invocar este skill.
6. Recorre cada obligación hacia sus cláusulas y cada cláusula hacia sus fuentes. Una obligación activa sin representación o una adición sin fuente impide DOCUMENTARY_READY. Registra omisiones y capacidades no verificadas fuera del prompt. Revisa ejemplos en examples/records.json.

La cobertura documental no prueba equivalencia generativa, calidad artística ni extracción, coloreado o animación. No cambies proveedor, motor, organizador ni skills instalados. Entrega prompt, payload y registro separados; cualquier generación requiere alcance autorizado propio.
