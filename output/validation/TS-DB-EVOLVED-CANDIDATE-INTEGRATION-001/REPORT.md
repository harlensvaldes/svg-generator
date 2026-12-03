# TS-DB-EVOLVED-CANDIDATE-INTEGRATION-001

Versión instalada: **dibujante-bocetos 1.1.0-rc.1**, integrada operativamente y predeterminada en el proyecto principal de TrazoStudio. Sigue siendo candidata en evaluación; no se promueve a estable. Las condiciones obligatorias de integración se comprobaron; no fue necesario restaurar el proyecto principal.

## Uso habitual

Abrir una **nueva conversación de Codex en TrazoStudio** y escribir:

> Usa dibujante-bocetos para dibujar un cerdito Doodle gracioso.

No se requiere otra carpeta, lanzador, ruta ni identificador de activación. La configuración existente `.codex/config.toml` conserva el mismo nombre y ruta del adaptador; se actualizó el contenido de ese adaptador. No se garantiza recarga retroactiva del rol en conversaciones abiertas antes de instalar.

## Archivos y dependencias

Se modifican exactamente dos archivos existentes:

- `.codex/agents/dibujante-bocetos.toml`: perfil candidato integrado, con núcleo completo y resolución desde la raíz principal.
- `.agents/skills/estilos-ilustracion/catalogo.json`: dirección artística Doodle V2.1, catálogo candidato 0.1.0-doodle-v2.1-rc.1, referencias locales.

Se añaden 34 archivos: 26 del compositor aceptado en `.agents/skills/composicion-prompt-imagen/`, núcleo y lock en `agents/dibujante-bocetos/`, cuatro contratos/referencias en `docs/dibujante-bocetos/`, `scripts/candidate_integration.py` y las 17 pruebas en `tests/test_dibujante_candidate_integration.py`. Lista exacta, acción y hashes antes/después: [changes.json](changes.json).

Dependencias: formatos-boceto 0.3.0, trazostudio-magenta 1.0.0, validacion-boceto 0.1.2, estilos-ilustracion 0.1.0 con catálogo candidato Doodle, estilos-coloreado 0.1.0 y composicion-prompt-imagen 0.1.0-rc.1. Los cinco skills previamente presentes se reutilizaron, cambiando solo el catálogo indicado; el compositor se copió íntegro. Resolver de estilos y formatos sin modificaciones. Procedencia, compatibilidad y hashes quedan en `agents/dibujante-bocetos/dependencies.lock.json`.

La integración no altera el comportamiento aprobado del candidato: adapta rutas y alcance operativo del perfil; elimina la necesidad de cargar un entorno aislado. La prueba conservada del candidato puede reutilizarse; se ejecutan solamente las 17 pruebas existentes y controles de instalación. El paquete original permanece byte por byte como evidencia inmutable.

## Conservación, respaldo y rollback

Se inventarió la instalación real previa con ampliaciones Hito 3, sin confundirla con la distribución histórica pura 1.0.0. El [respaldo](backup-installed-before.zip) conserva 68 archivos; CRC y SHA-256 verificados. [prestate.json](prestate.json) registra rutas, versiones, hashes y estado; el estado Git y diff local previo se conservaron. Los resultados y expedientes históricos existentes no se borraron.

El organizador declara inspeccion-trazos, organizador-estudio y validacion-secuencia; no comparte los seis skills del dibujante. Su perfil, núcleo, dependencias y registro no cambiaron. Se verifican **353 archivos protegidos ajenos a la modificación** sin diferencias, además del candidato original. No se identificó regresión estructural/configurativa en otros agentes; no se afirma una prueba artística ni funcional nueva del organizador.

[Procedimiento de rollback](ROLLBACK.md): restaura únicamente los archivos afectados, comprobando hashes y deteniéndose ante modificaciones posteriores. Ensayo de instalación/restauración sobre copia, preservación de cambios ajenos y rechazo de conflictos: [rollback-rehearsal.json](rollback-rehearsal.json), [backup-verification.json](backup-verification.json). No se restaura todo el ZIP sobre el proyecto.

## Verificación y límites

**Invocación nativa comprobada** en nueva sesión Codex CLI, cwd del proyecto principal, sin override `-c`, lanzador ni carpeta candidata. El rol `dibujante-bocetos` se seleccionó con contexto nuevo, sin sustitución por default. Antes de leer disco declaró 1.1.0-rc.1 / DB-EVOLVED-RC1 y la raíz habitual. El proceso terminó con código 0. [Recibo](native-receipt.md), [comando exacto](native-command.json), [salida del proceso](native-exit.json).

El agente leyó núcleo, catálogos, contratos y compositor; comprobó las seis dependencias sin discrepancias; resolvió cerdito Doodle básico monocromo, zorro Toon básico a color (eligió color plano sin trasladar la decisión al Owner) y astronauta Anime avanzada cel-shading. Doodle sin permiso dejó MARK apagado; dot-eyes no autorizado fue rechazado. Preparó autónomamente una ficha y cinco cláusulas específicas para el cerdito; verificó en memoria un registro de 31 obligaciones con `check_record`, resultado `ok:true`. Un error inicial de importación se corrigió añadiendo scripts al sys.path solo dentro del proceso, sin editar código ni archivos. `image_gen__imagegen` fue identificado en inventario, sin invocarlo.

La recepción previa a lectura y las operaciones internas del subagente constan en su recibo transmitido por la sesión llamadora; no son telemetría interna independiente del prompt inyectado. Se contrastan con registro/TOML, igualdad del núcleo, hashes, pruebas y comandos de instalación. El payload conservado es **preparado, no ejecutado**. Una comprobación documental no demuestra nueva capacidad artística realizada.

[installed-verification.json](installed-verification.json): 17 pruebas pasan; seis rutas de resolución cubren los cuatro estilos, basic/advanced y tres modos, incluyendo 16:9 independiente. Todas mantienen MARK apagado sin autorización. Carga de seis dependencias sin discrepancias; núcleo igual al perfil TOML; registro habitual y otros agentes intactos. Se comprobó un prompt real ya preparado y su registro bajo rutas instaladas, sin regeneración.

La dirección Doodle está separada de MARK. El compositor conserva la autonomía del dibujante y traduce decisiones a cláusulas específicas. No acumula contrato monocromático y coloreado. Los ojos/regiones y separación entre tinta estructural y rellenos se seleccionan por contrato. Color genérico original puede resolverse a color-plano sin trasladar esa decisión ordinaria al Owner.

Los hashes y tests prueban integridad e integración documental, no calidad artística general. La separación cromática funcional, extracción, coloreado E2E y animación permanecen NO VERIFICADOS por esta operación; cada encargo real requiere validación artística/técnica. No se activó MARK globalmente, no se incorporó transformación fotográfica, no se generaron imágenes ni se modificaron motor u organizador. Sin commits ni push.

[Revisión independiente](review.md): instalación, backup, aislamiento de otros agentes y referencias conformes al alcance. Un defecto del mecanismo inicial de escritura frente a fallos parciales se corrigió mediante reemplazo atómico y se comprobó con fallo simulado; revisión posterior cerrada sin hallazgos pendientes. No se repitieron campañas artísticas.

## Comprobacion final de finales de linea

`git diff --check` interpreta como espacios finales los tres CRLF del perfil TOML. No hay espacios al final de esas lineas. `git -c core.whitespace=cr-at-eol diff --check` termina con codigo 0. No se modifican los bytes instalados y comprobados por la prueba nativa.
