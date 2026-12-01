# AGENT-INTEGRATION-001

TS-DB-AGENT-INTEGRATION-001 · 2026-12-01 · Ejecución aprobada por el Owner en esta conversación.

**Integración documental instalada:** `dibujante-bocetos` **1.0.0-rc.1**, con sus tres skills existentes. Se instala magenta **1.0.0-rc.1**, sin promoverlo a versión definitiva ni modificar obligaciones gráficas. **No se declara aprobación funcional del agente.** No hubo invocación nativa, inferencia de prueba, generación de imágenes ni comprobación ejecutada del motor.

## Definición íntegra y contrato operativo

La definición canónica completa está en [.codex/agents/dibujante-bocetos.toml](../../../.codex/agents/dibujante-bocetos.toml); su [copia distribuible](candidate/.codex/agents/dibujante-bocetos.toml) es idéntica por SHA-256. El contrato operativo reside íntegramente en `developer_instructions`, no en una infraestructura nueva. La versión aparece en comentario, instrucciones y manifiesto de dependencias, sin campos TOML no acreditados.

Se mantiene el registro relativo preexistente en [.codex/config.toml](../../../.codex/config.toml), sin cambiarlo ni fijar modelo, proveedor o esfuerzo de razonamiento. Esa conservación y el parseo TOML prueban consistencia documental, no que un cliente ya iniciado haya recargado el perfil o lo haya seleccionado efectivamente.

| Tramo del contrato | Responsabilidad integrada |
|---|---|
| Interpretar y resolver | Petición, finalidad, requisitos, formato/encuadre, variante y capacidades reales; formato por defecto y prioridades de formatos-boceto |
| Planificar | Rasgos esenciales, complejidad por sujeto/variante y regiones críticas anticipadas; decisiones ordinarias del especialista, sin lista anatómica universal |
| Especializar y generar | Prompt adaptado al sujeto con bloques normativos íntegros; herramienta autorizada, sin proveedor fijo ni referencias visuales automáticas |
| Inspeccionar | Mirada real global y a escala de uso; recortes/ampliaciones deterministas cuando hagan falta; píxeles y métricas como apoyo |
| Evaluar | Conformidad gráfica, calidad funcional y entrega separadas; MAYOR justificado por consecuencia/finalidad/escala, diversidad e incertidumbre preservadas |
| Comprobar técnicamente | Motor existente/evidencia compatible cuando corresponda; original→máscara real→SVG renderizado inspeccionado; origen de defectos y límites explícitos |
| Decidir y corregir | Aceptar, observar, corregir, rechazar o consultar; mínimo remedio, presupuesto autorizado y máximo dos intentos adicionales sin multiplicarlo por variantes |
| Entregar | Boceto, archivos claros y observaciones compactas; documentación experimental solo por mandato explícito. No termina en un mero prompt cuando puede entregar la imagen autorizada |

Los skills aportan conocimiento y control de conducta. La identidad profesional y el juicio del agente incluyen razonamiento e interpretación artística; no se busca obtener dibujos o procesos cognitivos idénticos entre modelos.

## Dependencias, versiones y compatibilidad

El [manifiesto completo](candidate/DEPENDENCIES.json) registra archivos y SHA-256; [SHA256SUMS](candidate/SHA256SUMS) cubre el paquete candidato.

| Dependencia | Versión comprobada | Clasificación y límite |
|---|---|---|
| formatos-boceto | **0.1.0**, declarada en README; no se añade metadata nueva | Obligatoria documental; experimental y sin cambios |
| trazostudio-magenta | **1.0.0-rc.1**, metadata | Obligatoria documental, instalada desde la candidata aceptada; permanece RC |
| validacion-boceto | **0.1.1**, metadata | Obligatoria documental; idéntica al snapshot de consolidación y sin cambios |
| imagegen o equivalente compatible | Implementación de entorno; versión semántica no expuesta, no inventada | Herramienta necesaria para generar; nombre/proveedor concretos opcionales. Se observó `image_gen__imagegen` en el catálogo, **sin invocarlo**; presencia no acredita permisos efectivos, salida o calidad |
| Visión/píxeles/hashes/recortes | Capacidades disponibles según entorno | Necesarias para las comprobaciones prometidas; no se sustituyen por declaraciones |
| Motor existente y renderizador/evidencia compatible | Opcionales según encargo; no incluidos | Necesarios para afirmar extracción comprobada. Ausencia: NO VERIFICADO; no ampliación de especialidad |
| Assets positivos/referencias | Opcionales; no incluidos | Solo autorizados/suministrados; sin carga automática, diagnósticos humanos o permisos MARK de C1 |

Compatibilidad documental revisada: formatos resuelve geometría, magenta conserva contrato y variantes, validación separa los dictámenes y la gravedad de la obligatoriedad. Las restricciones específicas de boceto prevalecen frente a añadidos genéricos de una guía gráfica; el uso de cada herramienta conserva sus permisos y modos reales. No se introduce fallback CLI/API automático ni una dependencia obligatoria de un proveedor.

## Instalación, ajustes y conservación

Antes de escribir se inventariaron archivos y se copiaron las dependencias y configuración anteriores a [before/](before/). Se contrastaron los siete archivos de la candidata magenta con el manifiesto del expediente SKILLS-CONSOLIDATION-001, y validación con su snapshot aceptado.

Se instala la candidata completa. Se ajustan únicamente el anuncio de estado instalado/RC en `SKILL.md` y README de magenta, y un enlace complementario del README que cambia al salir del expediente de propuesta. [Diff contra la candidata aprobada](installation-adjustments.diff). No se altera su versión RC, flujo, clasificación o bloque gráfico. El común, básica y avanzada siguen idénticos por SHA-256 a la candidata y al magenta previo; las cinco invariantes son textualmente iguales.

| Archivo activo afectado | Cambio |
|---|---|
| `.codex/agents/dibujante-bocetos.toml` | Sustituye el perfil breve por la definición profesional 1.0.0-rc.1 y contrato operativo integrado |
| `.agents/skills/trazostudio-magenta/SKILL.md` | Instala el entrypoint RC y ajusta solo el anuncio de instalación respecto de la candidata |
| `.agents/skills/trazostudio-magenta/references/validation.md` | Instala la validación consolidada ya aprobada documentalmente |
| `.agents/skills/trazostudio-magenta/README.md` | Archivo nuevo de la candidata con estado/enlace ajustados |
| `.agents/skills/trazostudio-magenta/references/graphic-planning.md` | Archivo nuevo de la candidata aprobada, sin cambios de contenido |

Los otros tres archivos de magenta se copian conservando bytes; formatos, validación, registro del rol y motor no cambian. [Inventario antes/después y huellas](change-inventory.json). No se crea otro skill, rol, instalador ni adaptador de producción.

Incidencia de instalación: la copia inicial por shell encontró permisos de solo lectura en `.agents`; el preestado ya estaba guardado. Se completó la copia y la escritura del perfil mediante elevaciones acotadas autorizadas por la revisión automática, dentro de la aprobación del Owner, sin borrar archivos. No hubo rechazo de aprobación automática ni ampliación del alcance.

## Autoridad, límites y portabilidad

El agente puede decidir y corregir ordinariamente dentro de autorización y presupuesto existentes, sin pedir aprobación por cada corrección. No puede cambiar contratos, invariantes o requisitos, inventar presupuesto, eludir bloqueos del proveedor, regenerar para ocultar pérdidas de extracción ni aprobarse funcionalmente. Debe detener la vía que exceda autoridad/presupuesto y consultar solo decisiones materiales.

Su misión termina en el boceto. No colorea, anima, certifica VideoScribe, desarrolla el motor ni transforma el SVG diagnóstico en una especialidad de exportación. Preparar superficies independientes, huecos, separación y tinta conservada no prueba coloreado posterior. Originales y candidatos se preservan por separado y las pruebas afectadas por cambios se revalidan.

El [paquete candidato](candidate/README.md), distribuido también como [ZIP 1.0.0-rc.1](dibujante-bocetos-1.0.0-rc.1.zip), contiene el perfil y registro existentes más los **17 archivos de los tres skills**: **22 archivos** contando README, dependencias y manifiesto. Rutas relativas bajo una raíz común, sin rutas de equipo, motor, credenciales ni infraestructura de agentes nueva. El anfitrión suministra capacidades. Referencias históricas complementarias de los README pueden faltar fuera del checkout; no son necesarias para el flujo operativo. El enlace de magenta al validador hermano sí resuelve dentro del paquete.

No se garantiza carga nativa en otro anfitrión por tener archivos portables: debe aplicar el contrato a su mecanismo de roles y comprobarlo. Para otra configuración existente se debe fusionar el registro, nunca sobrescribir claves ajenas.

## Verificación y alcance real

[Verificación documental](verification.json) y [verificador reproducible](verify_integration.py): parseo TOML, registro/perfil, versiones, frontmatter de los tres skills, hashes contra fuentes y snapshots, referencias operativas, ausencia de rutas absolutas o pins de modelo/proveedor en el paquete, alcance de cambios, baselines y HEAD. El ZIP candidato se extrae y contrasta estáticamente por hashes y referencias; eso no invoca al agente ni constituye una prueba integrada de producción.

La revisión semántica corresponde al contrato y responsabilidades expuestos arriba: no exige una secuencia ceremonial, distingue capacidades ausentes, respeta documentación ordinaria y conserva criterios de aceptación. Los chequeos documentales no demuestran inferencia, generación, inspección real bajo el agente integrado, autocorrección o compatibilidad efectiva del proveedor/motor.

Resultado documental: **PASS**. De **10.379 archivos preexistentes**, **10.376** conservan sus bytes; solo cambian los tres archivos previstos y se añaden los dos archivos magenta autorizados. No hay otras modificaciones/adiciones en el universo comprobado. Las **52 entradas de baselines** y HEAD permanecen iguales. Frontmatter de los tres skills y TOML de registro/perfil válidos. ZIP candidato contrastado por CRC y SHA-256, incluido su manifiesto; [verificación estática fuera del checkout](portable-documentary-check.json) satisfactoria, sin inferencia del agente.

El universo de preservación es el declarado en el preestado: archivos de raíz y `.agents`, `.codex`, `docs`, `output`, `svg_generator`, `studio`, `tests`, `experiments`, `examples`, `Diseno-landing`; excluye metadatos Git, entorno virtual, worktrees, `.work`, `.playwright-mcp` y cachés del nivel raíz. No se afirma auditoría de todo el disco. Las huellas de las baselines y los expedientes históricos se conservan; no se promueven dictámenes ni se reclasifica el factorial INCONCLUSO.

## Pruebas posteriores y decisiones pendientes

[Propuesta compacta de pruebas integradas de producción](integrated-production-tests-proposal.md): identidad nativa, ambos estilos de un encargo, adaptación a otro sujeto, corrección proporcionada, comprobación SVG y límites/portabilidad. Presupuesto propuesto máximo de cinco llamadas de imagen, **no autorizado ni consumido aquí**. No iniciar pruebas hasta la decisión del Owner correspondiente.

Pendiente: evaluación documental del arquitecto; decisión del Owner sobre pruebas y presupuesto; prueba real de selección/inferencia del rol y flujo integrado; aceptación funcional posterior. El registro y el paquete no sustituyen esas decisiones.

**Operación finalizada y detenida.** Sin imágenes, experimentos nuevos, cambios del motor, colorista, animador, nuevos skills, baselines alteradas ni commits. `dibujante-bocetos` y magenta conservan **1.0.0-rc.1**; no se declara aprobación funcional.
