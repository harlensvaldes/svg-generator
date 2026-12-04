# Contrato operativo de calidad · candidata 0.2.0-rc.2

Consolidación de QUALITY-CONTRACT-DESIGN-001, actualizada para FINAL-INTEGRATION-001: evaluar boceto y extracción estática, separando la solicitud RGB del criterio de aceptación. No desarrollar ni certificar colorista, animador o motor. Los prompts siguen solicitando colores exactos.

## Obligaciones y dictámenes

Clasifica cada regla por fuente/versión, clase, obligatoriedad, ámbito y método de prueba:

| Clase | Decisión |
|---|---|
| Invariante técnico obligatorio | Integridad/trazabilidad de fuente, extracción utilizable cuando es requerida y reproducibilidad del procesamiento. Incumplir bloquea aceptar ese alcance; ausencia de prueba lo deja pendiente |
| Requisito explícito del usuario | Vincula aunque sea estilístico: expresión, variante, formato, detalle o superficie. No se dispensa porque el sujeto sea reconocible |
| Preferencia gráfica | Orienta el juicio sin imponer una única solución. Si el usuario la exige, registrar también el requisito explícito |
| Recomendación técnica | Considerar su razón y consecuencia; no rechazar automáticamente por desviación |
| Criterio diagnóstico | Métrica/señal que orienta inspección. No imponer umbrales universales ni convertirlo por sí solo en defecto |

El contrato gráfico aplicable puede declarar reglas obligatorias de entrega: no las rebajes a preferencias por falta de daño funcional demostrado. Separa su NO CONFORME de la aptitud estática observada. Si la obligatoriedad no puede resolverse documentalmente, registra el conflicto y pide decisión; no cambies el contrato.

La técnica básica exige simplificación legible y el tratamiento de grosor indicado por su contrato; avanzada exige detalle significativo, jerarquía y separación. Se solicita al generador tinta #FF00FF y blanco #FFFFFF; la falta de RGB exacto no bloquea por sí sola si la evidencia acredita la finalidad evaluada. Si el usuario exige RGB exacto, es vinculante. Exigir identificación de tinta y fondo, conservación de detalles, continuidad, superficies separadas, ausencia de rellenos indebidos y cavidades huecas. No importar permisos C1 ni establecer tolerancias cromáticas universales. Una inspección visual no certifica RGB exacto y la máscara por sí sola no acredita fidelidad ni editabilidad.

La [política obligatoria de visibilidad y extractabilidad](stroke-visibility-policy.md) exige trazos estructurales visibles y robustos, jerarquía perceptible en avanzada y máscara oficial funcional antes de aceptación definitiva para producción. En color, aplicar el contrato cromático del modo activo: conservar separación entre tinta y rellenos legítimos. Sin prueba oficial, la aceptación es PROVISIONAL; una extracción alternativa solo aporta diagnóstico. No exigir igualdad de cada píxel, pero sí conservación de información artística estructural relevante.

## Referencia S/C/A

| Perfil arquitectónico | Alcance de esta versión |
|---|---|
| S — SVG estático | Evaluar utilidad/legibilidad a escala y fidelidad local; comprobar extracción y render cuando existan herramientas. Sin prueba requerida, S NO VERIFICADO; informar por separado el juicio del original |
| C — Coloreado y superficies editables | Identificar interiores ausentes, comunicación entre superficies requeridas y riesgos de protección. No ejecutar pintura/exportación E2E ni declarar C apto |
| A — Animación | Identificar riesgos de fragmentación, orden, saltos y trazos gruesos/cortos. No importar, reproducir ni certificar VideoScribe; A no verificado |

Los perfiles pueden combinarse arquitectónicamente. En esta versión una petición que exija C/A completo queda fuera del alcance verificable; informar esa limitación sin rechazar el boceto estático por no demostrar una finalidad que no se pidió. Una región que el usuario exige independiente sigue siendo requisito del boceto: comprobar su condición estática no certifica el posterior coloreado.

## Autonomía y conservación

El validador recomienda. El agente puede resolver correcciones ordinarias con su autorización y presupuesto existentes, sin pedir aprobación cada vez; este skill nunca ejecuta nuevas generaciones por iniciativa propia. Recomendar regenerar solo ante necesidad funcional concreta y autorización aplicable del agente, no por una desviación normativa no vinculante. Al agotar presupuesto, cambiar alcance o necesitar excepciones, solicitar decisión humana. No convertir una recomendación en permiso de ejecución.

Conservar original byte a byte; derivados aparte con hash, operación y relación al padre. Corregir la etapa responsable y conservar la atribución observada. Ante pérdida relevante de máscara, intentar calibración con controles oficiales existentes; si no basta, recomendar una nueva generación correctiva trazable dentro del presupuesto, sin ocultar el fallo anterior ni alterar motor o baselines. Agotado el presupuesto con pérdidas relevantes, declarar NO CONFORME o producción PARCIAL. Reutilizar pruebas cuyos hashes/configuración/dependencias coincidan; revalidar lo invalidado por una corrección. Repetir procesamiento determinista con iguales entradas y configuración debe reproducir el resultado: separar hashes estables de metadatos variables mediante comparación canónica definida previamente, nunca tolerancias elegidas después. No exigir reproducibilidad artística al generador ni idéntico razonamiento entre agentes.
