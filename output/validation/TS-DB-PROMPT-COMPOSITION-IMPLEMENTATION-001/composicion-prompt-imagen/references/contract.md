# Contrato 0.1.0-rc.1

Entrada: objeto con id, source (referencia y SHA-256), user_requirements[], artistic_decisions (personality, intention, comic_premise nullable, acting, pose, expression, style, variant, composition, feature_representation), technical_invariants[], conditions[], authorization_scope y generator_capabilities.
Cada requisito/invariante lleva id único, texto, source_locator y condition (true/false/unresolved). Las decisiones abiertas relevantes producen NEEDS_RESOLUTION. No interpretar ausencia de humor como petición de chiste.

Salida: status DOCUMENTARY_READY o NEEDS_RESOLUTION; prompt (solo texto visual); payload (objeto del adaptador, nunca ejecución); clauses[{id,text,source_ids}]; obligations[{id,source_locator,text,condition,clause_ids,disposition,reason}]; omitted_restrictions[]; unverified_capabilities[]; conflicts[]. Disposition: represented, merged, inapplicable, agent_only o unresolved. Solo inapplicable y agent_only pueden carecer de cláusula con motivo explícito; unresolved impide preparación ejecutable. Conservar requisitos del usuario y decisiones artísticas originales fuera del prompt.

Comprobación bidireccional: todos los ids de cláusulas existen; todos los requisitos activos visuales tienen cláusula; toda cláusula tiene fuente; condiciones falsas justifican omisión; registrar consolidación de duplicados sin borrar sus fuentes. Comparar además significado, negaciones, cantidades, mirada, pose, excepciones y permisos. La cobertura de IDs es estructural, no certifica semántica. Documentar la revisión semántica por separado.

No borrar obligaciones de validación: agent_only las conserva fuera del texto del generador. No atribuir fidelidad generativa a una reducción de caracteres. No convertir instrucciones textuales de geometría/color en garantías del proveedor.
