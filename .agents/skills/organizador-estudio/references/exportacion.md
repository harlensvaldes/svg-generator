# Entrega editable y límites de exportación

La responsabilidad audiovisual de 1.0.0-rc.1 se retira de este skill en 2.0.0-rc.2. No produce GIF/MP4 ni ZIP de capas, no ajusta color, mano, resolución o exportadores. Una petición de esos productos se deriva a un flujo separado; conserva el proyecto organizado como entrada, sin certificar compatibilidad externa por su vista previa.

Entrega principal: .trazo organizado con nombre distinto del original de trabajo, acompañado de intención y decisiones relevantes, huellas D0/Df, registro de inversiones y límites pendientes. Usa Archivo → Guardar proyecto, recupera el archivo real, comprueba que existe y que contiene el Df esperado. El mensaje de descarga solo no basta.

La conformidad requiere resultados separados:

- **Integridad:** trazos-deterministas compara proyectos D0/Df, identidad, geometría, apariencia, inversiones, referencias, secuencia, orden y contexto protegido. Con documentos/capturas solos, usa documentVerdict sin elevarlo a PASS global. Conservar FAIL e INDETERMINADO y sus causas.
- **Arte:** reproducción observada y etapas justificadas para el encargo; un PASS técnico no acredita narrativa o naturalidad.
- **Persistencia:** abrir la copia realmente guardada en una pestaña/sesión aparte sin destruir la sesión vigente, esperar carga y comparar documento restaurado y decisiones organizativas. Leer JSON no prueba esa reapertura. Si no se puede demostrar, entregar como pendiente, conservar archivo y sesión y no afirmar misión completada.

Los FAIL históricos de flatColor se conservan con sus originales y referencias. La corrección actual TS-PROJECT-FLATCOLOR-PERSISTENCE-001 evita crear revisiones cromáticas injustificadas durante restauración; no elimina registros legítimos ni convierte un FAIL previo en PASS. En esta intervención comparar proyectos completos antes/después y al reabrir, incluido flatColor y sus referencias históricas. No aceptar una nueva diferencia protegida como migración, ignorarla, borrar campos, normalizar o cambiar la baseline silenciosamente. Un PASS documental no acredita contexto global.

Un cambio inesperado de fuente, capas, máscara, opciones, d o apariencia se comunica y bloquea conformidad técnica. La reserva conocida no autoriza ocultarlo. Si validacion-secuencia está instalado puede realizar esta revisión; si no, aplica los mismos servicios y evidencia sin instalar otro skill obligatorio.
