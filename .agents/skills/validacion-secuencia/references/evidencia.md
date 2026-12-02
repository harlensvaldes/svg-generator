# Protocolo de evidencia

| Dimensión | Evidencia necesaria | Límite |
|---|---|---|
| Técnica documental | Snapshots D0/Df coherentes, pin compatible y reglas de trazos-deterministas; registro de inversiones cuando aplique. | documentVerdict puede pasar sin acreditar contexto global. |
| Contexto del proyecto | Ambos .trazo guardados con fuente/capas/configuración suficientes y consistentes según las reglas. | Un PASS de transición no certifica por sí solo validez completa, reapertura o arte. |
| Artística | Progresión vista y eventos vinculados al encargo; IDs y efecto observado de los hallazgos. | Captura final o desplazamientos mínimos no prueban naturalidad. |
| Persistencia | Archivo realmente descargado, carga completa por Abrir proyecto y comparación del restaurado; decisiones y contexto pertinente comprobados. | Parsear JSON o modificar una copia con restore no es reapertura real. |

No regenerar ni simular D0 cuando falta. Si se usa sourceStrokes como referencia de extracción, exigir correspondencia por IDs, geometría y apariencia con el caso y declarar esa procedencia; el recuento solo no basta. Mantener el original recibido fuera del límite de versiones internas.

El registro de inversiones se crea a partir de capturas reales antes/después llamando al servicio existente, no a un script nuevo de comparación. Si hay deshacer/rehacer, usar sus acciones y estados observados; si una captura es de otro D0, no ajustar la huella para aceptarla. Si no se acreditó una dirección alterada, conservar el resultado INDETERMINADO o FAIL que emita el módulo.

Ejemplos de lectura de dictámenes, no de competencia ejecutada:

- Fixture con mismos IDs y geometría, dos grupos solapados y orden completo: puede dar PASS técnico. Sin reproducción, arte INDETERMINADO; sin Abrir proyecto, persistencia INDETERMINADA.
- Curva visualmente idéntica reescrita con distinto texto d sin inversión acreditada: conservar el diagnóstico del módulo; no introducir tolerancia de proximidad.
- Proyecto histórico al que el primer guardado añade flatColor: conservar comparación inicial FAIL y una segunda referencia explícita para la intervención. El segundo PASS no reclasifica el primero.
- Se afirma «reabierto» pero solo hay JSON: pedir la evidencia de carga real o declarar persistencia INDETERMINADA. No fabricar una captura ni una prueba de navegador para completar el informe.

El consumidor puede recibir la nota natural o el contrato JSON; en ambos casos se conserva la separación tripartita y la diferencia entre observado, calculado y atribuido. No hace falta copiar todo el inventario en cada revisión.
