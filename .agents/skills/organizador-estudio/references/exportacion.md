# Entrega editable y límites de exportación

La responsabilidad audiovisual de 1.0.0-rc.1 se retira de este skill en 2.0.0-rc.1. No produce GIF/MP4 ni ZIP de capas, no ajusta color, mano, resolución o exportadores. Una petición de esos productos se deriva a un flujo separado; conserva el proyecto organizado como entrada, sin certificar compatibilidad externa por su vista previa.

Entrega principal: .trazo organizado con nombre distinto del original de trabajo, acompañado de intención y decisiones relevantes, huellas D0/Df, registro de inversiones y límites pendientes. Usa Archivo → Guardar proyecto, recupera el archivo real, comprueba que existe y que contiene el Df esperado. El mensaje de descarga solo no basta.

La conformidad requiere resultados separados:

- **Integridad:** trazos-deterministas compara proyectos D0/Df, identidad, geometría, apariencia, inversiones, referencias, secuencia, orden y contexto protegido. Con documentos/capturas solos, usa documentVerdict sin elevarlo a PASS global. Conservar FAIL e INDETERMINADO y sus causas.
- **Arte:** reproducción observada y etapas justificadas para el encargo; un PASS técnico no acredita narrativa o naturalidad.
- **Persistencia:** abrir la copia realmente guardada en una pestaña/sesión aparte sin destruir la sesión vigente, esperar carga y comparar documento restaurado y decisiones organizativas. Leer JSON no prueba esa reapertura. Si no se puede demostrar, entregar como pendiente, conservar archivo y sesión y no afirmar misión completada.

Reserva histórica flatColor: al primer guardado actual de un proyecto antiguo puede aparecer una sección antes ausente. Conservar original recibido, primer guardado y comparación que muestra FAIL de contexto. Puede usarse ese primer guardado como D0 explícito de la intervención y contrastar el archivo limpio final contra él, pero se informa además la transición anterior y su FAIL. No normalizar, borrar campos, cambiar la baseline silenciosamente ni etiquetar cualquier cambio protegido como migración aceptable.

Un cambio inesperado de fuente, capas, máscara, opciones, d o apariencia se comunica y bloquea conformidad técnica. La reserva conocida no autoriza ocultarlo. Si validacion-secuencia está instalado puede realizar esta revisión; si no, aplica los mismos servicios y evidencia sin instalar otro skill obligatorio.
