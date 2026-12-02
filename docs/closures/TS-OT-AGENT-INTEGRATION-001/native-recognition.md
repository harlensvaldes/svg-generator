# Inicialización nativa compacta

## Superficie y evidencia

La llamada directa desde la conversación ya iniciada devolvió `unknown agent_type 'organizador-trazos'`. Se conserva ese resultado: el registro en disco no bastó para que ese selector abierto reconociera el nombre. No se sustituyó el rol por un agente genérico.

Se inició una sesión **nueva y efímera de Codex CLI 0.171.0-alpha.13.2**, con sandbox de solo lectura y configuración normal del entorno. No se fijó otro modelo/proveedor ni se amplió el sandbox. La petición no incluía números de versión esperados ni el texto del perfil; exigía seleccionar nativamente el nombre y detener esa vía si no existía. El proceso terminó con código 0.

El recibo del llamador de esa sesión confirma selección de `organizador-trazos` con contexto nuevo (`fork_turns=none`), sin sustitución por default. Antes de leer archivos, el especialista comunicó haber recibido ADAPTADOR NATIVO y núcleo 1.0.0-rc.1, las tres referencias de skills en sus versiones exactas y rc.3/contrato1/documento v2. Después leyó instrucciones, referencias e instalación, verificó 13/16/13 entradas SHA y ejecutó la identidad del módulo: rc.3, contrato1, EditorDocument matches=true.

El flujo JSONL de CLI expone mensajes del llamador y eventos de espera, no la carga completa de la llamada spawn ni la telemetría interna del selector. El dato de recepción antes de leer disco es testimonio del especialista, conservado como tal; no se presenta como telemetría independiente del prompt inyectado. **La instalación no se acredita solo por esa autodeclaración**: se contrasta con configuración TOML parseada, núcleo incluido en el adaptador, hashes externos de 52 archivos y correspondencia literal de los 45 archivos de skills con los ZIP previamente aceptados. La nueva sesión y su recibo acreditan reconocimiento a ese alcance; no garantizan recarga de la conversación anterior ni otros proveedores.

Los registros originales CLI, su petición y stderr se conservan localmente en artifacts/evidence/TS-OT-AGENT-INTEGRATION-001. El expediente entregado incluye recibo textual y resumen con hashes; omite logs crudos que contienen rutas privadas o identificadores internos de sesión. El stderr incluye avisos de plugins y de un skill global ajeno con frontmatter ausente; no se modificaron ni se confundieron con fallos del nuevo perfil. La prueba del rol y la verificación externa finalizaron correctamente.

## Herramientas y límites comprobados

El especialista utilizó exec_command/PowerShell y Node para leer y verificar. Identificó herramientas de visión de archivos, CUA, Playwright, Node REPL y grafo en su catálogo, sin usarlas para operar un dibujo. No hay un conector dedicado de mutación de TrazoStudio. El proceso padre comprobó además acceso real a Playwright (solo inventario de pestañas, about:blank) y HTTP200 de la instancia local, que sirve el script del inspector. Esto acredita disponibilidad, no un proyecto cargado ni la ejecución de todas las operaciones UI por el especialista.

No se prueba en esta inicialización visión artística efectiva, selección de trazos en Studio, manipulación de zonas, reproducción ni guardado/reapertura de un proyecto. Son capacidades de herramientas ya existentes a utilizar en un encargo posterior, no una nueva campaña ejecutada aquí.

## Comprensión del alcance

El especialista resolvió por escrito una ilustración ya extraída con apertura deliberada por un detalle y un recorrido posiblemente redundante. Admitió el inicio deliberado según intención, sin convertirlo en una regla universal; no consideró demostrada ni corrigió la redundancia. Con un PASS técnico y JSON leído, mantuvo PASS solo en el alcance acreditado y arte/persistencia INDETERMINADOS, sin conformidad global. Declaró que no abrió proyectos, editó archivos, generó contenido, ejecutó Git ni invocó otros agentes. La conservación externa de la baseline confirma ausencia de cambios fuera del registro autorizado.

El resultado es integración e inicialización candidata. No demuestra competencia profesional, ausencia de redundancias geométricas en D0, mejora artística o compatibilidad universal. Esas evaluaciones siguen pendientes del arquitecto/Owner y de futuros encargos autorizados.
