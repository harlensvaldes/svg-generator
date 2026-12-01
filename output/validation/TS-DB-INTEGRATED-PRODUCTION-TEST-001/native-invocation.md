# Fase 1 — invocación nativa

Fecha: 2026-12-01. Owner autoriza en conversación: «apruebo».

Llamada real del controlador: `collaboration.spawn_agent(task_name="native_preflight", agent_type="dibujante-bocetos", fork_turns="none")`. Sin override de modelo ni copia del perfil en el mensaje. Respuesta sin error: `{"task_name":"/root/native_preflight"}`.

El contexto creado confirma instrucciones de `dibujante-bocetos 1.0.0-rc.1` concordantes con el perfil local. Registro `.codex/config.toml` leído y correcto. La selección explícita aceptada por API y la recepción del perfil son evidencia nativa; no existe atestación adicional de identidad interna del runtime ni identificador de modelo concreto observable.

Dependencias leídas: formatos-boceto 0.1.0 (README), trazostudio-magenta 1.0.0-rc.1, validacion-boceto 0.1.1. Skill imagegen del entorno leído. Referencias operativas leídas; archivos de ambas variantes comprobados y hasheados, sin seleccionar variante ni generar en esta fase.

Capacidades realmente ejecutadas por el especialista: shell, lectura, SHA-256, list_projects/search_graph del MCP, Python 3.12.0 de `.venv`, importaciones Pillow 13.0.0, NumPy 2.5.5 y svg_generator.engine. `convert_image`/`TraceOptions` importables, firma con `_diagnostic` comprobada. No se convierte imagen en esta fase.

Generador `image_gen__imagegen` expuesto y binding function; backend pendiente de primera llamada de producción. `view_image` expuesto; visión, acceso a píxeles y recortes pendientes de imagen real. No se acredita adaptador de lienzo. CairoSVG y cv2 no importables en esta venv. Importación sharp falló en Node REPL por restricción del loader sobre ../package.json: no prueba ausencia de sharp. Render real pendiente.

SHA-256 del perfil: `929FD007B3226D4385F8E52F4C8C8D2403A9676797B161AD40FC1725958FDFC8`.
SHA-256 del registro: `2126C564F07F4BCF7006C8746B9D3A826100648345C4E10672C1184936177AED`.
SHA-256 formatos SKILL: `99BFACF6845FDB43B6D0BE383DE28B38F058A958D492392D0B1512D810D23B8D`.
SHA-256 magenta SKILL: `95376A03C67D0870BA62B5D8543410D3DAAE8A7601701A8EB0F21ED932201B29`.
SHA-256 validacion SKILL: `C26FE62D961AE3F2731437F435C8A1A2DF6E8F23FC921FCEF66D733B0DBCF168`.

Resultado: selección nativa y dependencias acreditadas con los límites anteriores; no fallo de invocación. Continuar P01. Cero generaciones en preflight. No acredita funcionamiento integrado, promoción RC ni aprobación funcional.

Ampliación posterior del controlador: los registros locales session_meta sí exponen agent_role, agent_path, identificador de sesión y fuente thread_spawn. native-runtime-metadata.json conserva esos campos para el preflight y P01–P06, con siete sesiones y agent_role=dibujante-bocetos. Esto refuerza la selección de runtime más allá de la autodeclaración del perfil; no constituye atestación externa ni revela de forma fiable un modelo subyacente concreto. observable-logs contiene peticiones, llamadas, respuestas y mensajes de entrega, excluyendo razonamientos privados.
