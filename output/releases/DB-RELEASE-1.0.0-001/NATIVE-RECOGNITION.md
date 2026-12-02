# Reconocimiento nativo · sesión nueva

Se invocó el rol nativo `dibujante-bocetos` con contexto nuevo (`fork_turns=none`), sin copiar instrucciones del perfil ni indicar en la petición el número de versión esperado. La tarea autorizó solo lectura y pidió distinguir instrucciones recibidas de contenido en disco, informando la primera antes de leer archivos.

El runtime aceptó el rol y el especialista comunicó que recibió explícitamente en instrucciones de desarrollador: dibujante-bocetos 1.0.0, formatos-boceto 0.3.0, trazostudio-magenta 1.0.0 y validacion-boceto 0.1.2. Después contrastó el perfil, configuración y tres SKILL.md; las versiones coincidían. La configuración apunta a agents/dibujante-bocetos.toml. Se comprobó que los bytes del perfil no cambiaron tras esta prueba.

Alcance: recepción efectiva del perfil especializado y testimonio de la sesión nueva en este entorno. No hay telemetría independiente del mecanismo interno del selector. No se realizó generación, extracción ni evaluación artística. No se reutiliza el reconocimiento previo de RC2 como evidencia de 1.0.0. Resultado detallado sin datos internos de sesión: native-recognition.json.
