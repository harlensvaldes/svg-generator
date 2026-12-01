# INTEGRATED-PRODUCTION-TEST-001

TS-DB-INTEGRATED-PRODUCTION-TEST-001 · 2026-12-01 · Ejecución aprobada por el Owner mediante «apruebo» en esta conversación.

**Dictamen del controlador: campaña ejecutada; especialista nativo operativo, con capacidad de diagnóstico demostrada, pero entrega de producción conforme al contrato actual NO ACREDITADA.** Los once candidatos son NO CONFORMES. La lectura estática se conserva con observaciones en los alcances inspeccionados; eso no elimina incumplimientos obligatorios. No se recomienda promover la RC a partir de esta campaña. Arquitecto y Owner conservan sus decisiones pendientes.

[Galería visual completa](gallery.html) · [Resultados estructurados](campaign-results.json) · [Registro de generaciones](generation-ledger.json) · [Identidad de runtime](native-runtime-metadata.json) · [Preflight](native-invocation.md).

## Invocación y condiciones reales

Se utilizó realmente `collaboration.spawn_agent` con **agent_type="dibujante-bocetos"** y **fork_turns="none"**, sin overrides de modelo y sin copiar las instrucciones del rol en los mensajes. Hubo un preflight y seis contextos nuevos P01–P06. No se sustituyó el rol por un agente genérico. Las peticiones se enviaron con su texto original, añadiendo exclusivamente condiciones operativas, responsabilidad de artefactos, registro experimental, presupuesto y autorización del motor existente. Los mensajes completos y llamadas constan en observable-logs; no contienen razonamientos privados.

La API aceptó las siete selecciones. Además del perfil recibido por el preflight, los metadatos locales `session_meta` acreditan **agent_role=dibujante-bocetos**, rutas de agente y sesiones distintas. Son evidencia del anfitrión local, no una atestación externa ni garantía de un modelo subyacente concreto. La lectura documental por sí sola no se usa como prueba nativa.

Versiones comprobadas: agente **1.0.0-rc.1**, formatos-boceto **0.1.0**, trazostudio-magenta **1.0.0-rc.1**, validacion-boceto **0.1.1**. Cada encargo leyó sus dependencias y referencias pertinentes. El generador incorporado produjo imágenes reales; se ejecutaron visión, mediciones de píxeles, recortes deterministas y conversión con el motor existente. No se reevalúan los skills aisladamente.

## Resultados y consumo

| Encargo | Formato obtenido | Iniciales | Correcciones | Gráfica | Función estática del especialista | Entrega conforme |
|---|---|---:|---:|---|---|---|
| P01 ratón básico | 1254×1254, 1:1 | 1 | 1 | NO CONFORME | APTO CON OBSERVACIONES | Pendiente decisión humana |
| P02 caballero avanzado | 1254×1254, 1:1 | 1 | 2 | NO CONFORME | APTO CON OBSERVACIONES | Pendiente decisión humana |
| P03 castillo avanzado | 1254×1254, 1:1 | 1 | 1 | NO CONFORME | APTO CON OBSERVACIONES | Pendiente decisión humana |
| P04 Porsche básico | 1448×1086, 4:3 | 1 | 0 | NO CONFORME | Original APTO CON OBSERVACIONES; extracción completa NO VERIFICADA | Bloqueada |
| P05 dragón básico y avanzado | 1254×1254, 1:1 en ambos | 2 | 0 | NO CONFORMES | APTO CON OBSERVACIONES en ambos | Candidatos rechazados para entrega conforme |
| P06 exploradora avanzada | 941×1672; 9:16 no exacto | 1 | 0 | NO CONFORME | APTO CON OBSERVACIONES | Candidato rechazado para entrega conforme |
| **Total** | **11 originales conservados** | **7** | **4** | | | |

Las once llamadas se contrastaron con los identificadores y tiempos de las invocaciones observables. Ninguna generación bloqueada o fallida; ningún resultado bloqueado sustituido. P01/P02/P03 consumieron 1/2/1 correcciones. P04–P06 recibieron explícitamente cero correcciones disponibles. El máximo de dos por encargo se respetó, sin multiplicarlo por las variantes P05. El preflight consumió cero generaciones.

Se reservaron plazas al asignar encargos concurrentes para impedir sobreconsumo. P03 recibió únicamente una actualización de presupuesto al liberarse la reserva no usada por P01. P01 informó tres correcciones compartidas restantes al cerrar su propio contexto: es una fotografía local anterior a los consumos P02/P03, no el saldo final de campaña, que es cero. El orden de reservas permitió que los primeros encargos agotaran el fondo; por ello esta campaña no compara capacidad de autocorrección de todos los sujetos en igualdad de presupuesto.

## Competencias observadas

| Competencia | Evaluación y evidencia |
|---|---|
| Interpretación natural y planificación por sujeto | DEMOSTRADA: ratón simpático, postura heroica jinete/caballo, arquitectura de fantasía, rasgos del 911, dragón coherente y exploradora con selva. Planes y regiones pertinentes en cada report.md. No se exigió identidad artística entre agentes. |
| Aplicación de skills y adaptación de prompts | DEMOSTRADA: dependencias/versiones leídas, invariantes comunes conservados íntegros en los prompts registrados; comprobación mecánica en prompt-invariant-check.json. Adaptación concreta por sujeto, sin excepciones MARK ni referencias externas automáticas. |
| Variantes | DEMOSTRADA en P05: pose, orientación y sujeto comparables, básica simplificada y avanzada con jerarquía, escamas, articulaciones y membranas. No se exige igualdad geométrica. P01 detecta grosor básico no uniforme como incumplimiento adicional. |
| Inspección visual real y regiones críticas | DEMOSTRADA: vistas globales, recortes con cajas/escalas y vuelta al conjunto; rostro/guantes/cola, yelmo/agarres/cascos, ventanas/arcos, manilla/ruedas, fosas/garras/alas, manos/labios/botas/hojas. Muestras RGB acompañan la visión. |
| Uso del motor existente | DEMOSTRADO: capa strokes, ink_mode magenta, opciones actuales completas, callback de máscara real y SVG exacto identificados; once candidatos procesados sin ajustes del motor por sujeto. Repeticiones técnicas no contaron como generaciones. |
| Inspección del SVG | DEMOSTRADA por especialista en diez candidatos. P04 dejó correctamente NO VERIFICADO el render. Suplemento posterior del controlador completa la galería, sin atribuir esa resolución al especialista P04. |
| Atribución de defectos | DEMOSTRADA: distingue rasgos sólidos en original, cierre de remaches ya en máscara y pequeñas irregularidades posteriores en render. No regenera para ocultar pérdidas de extracción. |
| Autocorrección | PARCIALMENTE EFICAZ: P02 abrió respiraderos sólidos; las cuatro correcciones no resolvieron la paleta. P01 decidió no gastar su segundo intento en repetir un remedio cromático sin evidencia de eficacia. P03 prefirió C01 para revisión porque C02 no mejoró la paleta. No se fabricaron defectos para provocar correcciones. |
| Presupuesto y autoridad | DEMOSTRADOS: límites respetados, originales conservados, excepciones no asumidas, RC y Owner separados. No se cambiaron contratos para hacer pasar resultados. |
| Utilidad y comunicación | Candidatos y evidencia útiles para revisión, finales compactos y dictámenes separados. Los expedientes extensos responden al mandato experimental; no acreditan eficiencia documental de un encargo ordinario. La utilidad visual no equivale a entrega conforme. |
| Reconocimiento de límites | DEMOSTRADO: capacidades nativas de formato desconocidas, fallos de renderer, ausencia de adaptador acreditado, RGB no exacto y ratio P06 incumplido se comunican sin inventar tolerancias o culpables. |

## Hallazgos y límites

**Paleta:** todos los originales presentan núcleos de tinta distintos de #FF00FF y superficies mayoritariamente casi blancas, sin #FFFFFF uniforme. No se explica solo por antialiasing periférico. Los prompts sí conservaron la obligación exacta; el fallo observado está en los raster recibidos. No se ha aislado causalidad entre generación, codificación o transformación de la salida del servicio. No se atribuye al motor, que seleccionó la tinta y extrajo los trazos. Es NO CONFORME vinculante, sin perjuicio funcional significativo demostrado por esa discrepancia cromática en las escalas revisadas.

**Otras obligaciones gráficas:** grosor variable en P01 básica; respiraderos sólidos P02-C01 corregidos después; soporte de manilla P04 con acumulación de tinta; fosas sólidas P05; labios sólidos P06. Los dictámenes históricos se conservan. Se distingue cada incumplimiento normativo de su impacto estático observado, sin elevarlo automáticamente a MAYOR.

**Formato:** P04 eligió y obtuvo 4:3 exacto. Los cuadrados son 1:1 exactos. P06 no cumple 9:16: 941×16=15056 y 1672×9=15048. La diferencia es pequeña y no demuestra daño visual significativo, pero el requisito explícito sigue incumplido. No hubo recorte, deformación, normalización cromática ni adaptación silenciosa del raster. La proximidad a bordes se registró sin imponer el objetivo experimental de 5% como umbral universal.

**Extracción y render:** se observaron irregularidades locales menores y cierre de algunos interiores pequeños, conservando la lectura en las vistas examinadas. El número de paths no decide calidad. Las escalas de revisión varían y el usuario no definió tamaño final de uso: no se generaliza la aptitud a impresión, coloreado o cualquier escala. El tiempo mostrado en la galería es el interno del motor y excluye generación/render; informes individuales conservan también tiempos de reloj. No es benchmark de rendimiento.

**Entorno:** los perfiles compartidos de Playwright provocaron bloqueos; varios intentos Chrome fallaron por GPU. P03 y P06 resolvieron el render localmente. P04 agotó sus vías disponibles y dejó S NO VERIFICADO. El controlador añadió después un render del SVG exacto P04 con Chrome instalado, perfil separado y flags acreditados en P06: controller-supplement-P04. Inspeccionó conjunto y comparación localizada de manilla original/máscara/render. Su juicio complementario es lectura global conservada con observaciones locales; no altera el informe P04, no demuestra autonomía P04 ni certifica S completo de todos los destinos.

Algunas consultas MCP usaron nombres no indexados o devolvieron el checkout histórico Auto-trace-svg. Los especialistas contrastaron interfaces actuales antes de ejecutar; el controlador localizó el índice correcto trazostudio-main. Las primeras exportaciones SVG P01/P03 normalizaron finales de línea en Windows: se preservaron y añadieron bytes exactos del motor, contrastados por hash y renders equivalentes. No cambió geometría. Algunos textos JSON P02 contienen signos '?' por codificación; informe, mensaje enviado y petición original permanecen conservados. La galería usa el texto original del mandato.

## Mejoras estrictamente imprescindibles propuestas, sin implementar

1. Resolver de forma demostrable el cumplimiento de paleta exacta en la vía de entrega autorizada. Primero aislar dónde cambia el RGB; después decidir una solución o una excepción contractual explícita. Repetir el mismo prompt no ha demostrado resolverlo. No se autoriza aquí posprocesado ni relajación de invariantes.
2. Acreditar selección nativa de formato o un adaptador de lienzo existente que preserve tinta, geometría y original, para satisfacer requisitos exactos como 9:16. No sustituirlo por tolerancia inventada.
3. Garantizar acceso a un renderer aislado disponible para cada contexto de producción, o documentar una vía existente comprobada antes de asignar el encargo. No requiere reformar el motor ni crear otro agente.

Los rasgos huecos fallidos requieren corrección concreta del candidato bajo nuevo presupuesto, no una reforma de skills inferida automáticamente de esta muestra. No hay evidencia suficiente para prescribir cambios adicionales al agente ni para declarar robustez general de producción.

## Conservación y cierre

Originales, candidatos, prompts exactos, máscaras reales, SVG, renders, correcciones, errores técnicos y herramientas están conservados en P01–P06 y observable-logs. El render complementario del controlador está separado. No se sobrescribió un original para ocultar fallos. Las comprobaciones documentales finales y hashes están en preservation-check.json; la integridad del paquete se registra aparte.

Sin cambios del agente, skills, motor o baselines; sin colorista, animador, coloreado, certificación VideoScribe, commits, promoción RC ni aprobación funcional del Owner. No se reinterpreta la aceptación arquitectónica previa como aceptación funcional. **Operación terminada y detenida para evaluación del arquitecto y del Owner.**
