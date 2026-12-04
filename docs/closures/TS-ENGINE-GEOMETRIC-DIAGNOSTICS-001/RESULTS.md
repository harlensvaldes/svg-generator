# TS-ENGINE-GEOMETRIC-DIAGNOSTICS-001 — entrega funcional local

2026-12-04. Diseño y auditoría aprobados por el Owner. Extensión implementada en el toolkit e inspectores existentes; no hay un segundo inspector ni servicio externo. El estado es entrega técnica local para evaluación del arquitecto y Owner, sin promoción de paquetes históricos.

## Resultado utilizable

Abrir `Abrir visor de trazos.cmd`, cargar un proyecto y desplegar «Diagnóstico geométrico · solo lectura» en Detalle. En Studio aparece en el inspector de Trazos después de recargar la página. Ambos ofrecen filtros de categoría, selección de hallazgo, medidas y exportación del informe, vistas A/B/superposición/contexto/coincidencias-diferencias y ampliación modal. Selección/encuadre utilizan mecanismos existentes. Se añaden consultas locales a la fachada y órdenes a la CLI.

[Guía de uso y límites](../../geometric-diagnostics.md) · [auditoría aprobada](../../superpowers/specs/2026-12-04-geometric-diagnostics-inspector-audit.md).

## Diagnóstico del bar

Configuración inicial del núcleo: maxSamples=128, inkCells=2048, maxPairs=10000, axisTolerance=.25 px, proximity=3 px, resto de defaults en cada informe. Archivo original **1813 recorridos, 1536×1024, 7 zonas y 5 grupos**. Se conserva su secuencia manual y sus 970 asignaciones micro, que no se utilizan como prueba de defecto.

Se evaluaron **7303 pares candidatos de 1642578 potenciales**, tras 60922 comprobaciones del barrido. El análisis completo local de referencia tardó aproximadamente **34 segundos**, con 74 recorridos sujetos al límite de muestreo. Las ejecuciones definitivas se registran en `functional/real-summary.json` y `real-final.log`; tiempos variables de máquina, no un benchmark universal. La interfaz cede control y permite cancelación; su presupuesto es de 60 s. Completo significa ejecución del algoritmo configurado, no exhaustividad matemática del muestreo.

| Categoría | Hallazgos |
|---|---:|
| A: eje idéntico, misma dirección | 1 |
| B: eje idéntico, dirección inversa | 5 |
| C: contención numérica | 3 |
| D: solapamiento parcial numérico | 14 |
| E: coincidencia aproximada / cobertura de tinta | 153 |
| F: autosolapamiento detectado por el algoritmo | 0 |
| G: microtrazo aislado bajo los criterios | 5 |
| H: microtrazo próximo/conectado | 793 |

974 hallazgos; no son 974 defectos ni un número de trazos eliminables. H incluye al vecino para consultar ambos. Un mismo recorrido puede participar en distintos hallazgos.

El caso A es `stroke-1372 / stroke-1366`, grosores 1,828/1,5 px. Los B son `1449/1450`, `1258/1257`, `1087/1086`, `1653/1652`, `1346/1345` (prefijo stroke-). En todos estos pares los grosores difieren: identidad del eje **no** significa equivalencia visual ni temporal. No se retiró ni modificó ninguno.

## Otros casos

Maniquí: 138 trazos, 398 candidatos de 9453 potenciales; referencia completa en unos 3,2 s. Cabra: 166 trazos, 489 candidatos de 13695 potenciales, unos 3,3 s. Inventarios y originales íntegros.

Se compararon subconjuntos derivados en memoria de los SVG originales disponibles de V21-05 y V21-03 mediante el mismo núcleo. V21-05, `0061/0062`: cobertura de tinta A por B ~7,94%, B por A ~93,75%; áreas únicas ~221,33/1,27 px², cuadrícula de 2000 celdas (~0,398×0,400 px). Esto es coherente con el antecedente de gran solapamiento de tinta sin identidad de ejes; no reproduce ni sustituye su medición histórica 4x. V21-03, contorno 0058 frente a microtrazo 0059: intersección muestreada cero y tinta propia del microtrazo. No se atribuye intención ni causa cromática a partir del diagnóstico geométrico. El original del conejo sigue ausente de las rutas auditadas y no se reconstruyó.

## Verificación

- Suite completa actual: **332 Python aprobadas** (exit 0) y **371 JavaScript aprobadas, 1 omitida, 0 fallos**, de 372. Total **703 aprobadas**. El skip histórico es la cabra en su antigua ruta de Downloads, conservado; la ejecución suplementaria con la copia disponible pasó 2/2 durante auditoría.
- Oráculos A–H, subdivisión de rectas/cúbicas, arcos inversos, paralelos y cruces legítimos, grosores y extras visuales, marcas compactas, cobertura direccional, autosolapamiento contenido y falsos paralelos próximos, aislamiento no demostrado, límites, cancelación previa y resultados estables. El estado parcial nunca se promociona a completo.
- Prueba real de navegador en Chrome aislado: ambos inspectores cargaron el bar; diagnóstico acotado maxPairs=128 produjo **partial/configured-limit**, 128/7303 pares y 20 hallazgos (sin G no demostrados), unos 2,5 s. Se verificaron las cinco vistas, ampliación/cierre, selección/encuadre y descarga de informe. Cancelación observada en ~48 ms: partial/cancelled, sin completar pares.
- Las cuatro consultas de la fachada funcionaron. Reabrir el mismo original cambió la identidad de sesión y rechazó evidencia anterior. Se comprobó conservación de documento, historial, revisión y dirty, con selección de vista permitida. Cero errores de navegador. La sesión activa del Owner no se utilizó para estas pruebas.
- El script de evidencia confirma hashes de originales, mantiene informes fuera del documento y reabre copias separadas byte a byte. No modifica archivos del motor ni detectores, agentes permanentes o skills. No se hizo commit, push ni staging.

La revisión se distribuyó entre implementación geométrica, verificación funcional de navegador y un revisor final distinto de los implementadores. Detectó y corrigió atribución A/B, límite de celdas en cajas alargadas, preparación y barrido acotados, G no demostrado, selección de vecino H, medidas exactas incoherentes, aislamiento de la caché y schemas de discovery. También se corrigieron regresiones de codificación y estilos heredados en las etiquetas SVG antes de la verificación visual final. No se ocultan como si nunca hubieran ocurrido.

## Límites conservados

Coberturas y distancias no exactas están calificadas por método, resolución y límites; tinta es geométrica binaria y no considera composición/opacidad/tiempo. F no garantiza detección de todo retrazado curvo; ninguna ausencia de hallazgo certifica calidad artística. Hay límites de preparación y análisis para entradas grandes y densas; los omitidos y recuentos incompletos quedan explícitos. No hay corrección, eliminación, fusión, inversión, recorte, sustitución, optimización ni Drawing Units.

Evidencia local: `artifacts/evidence/TS-ENGINE-GEOMETRIC-DIAGNOSTICS-001/`: auditoría previa preservada, logs completos, informes reales, verificaciones y capturas en `functional/`, manifiesto final separado. La evaluación del arquitecto y Owner permanece pendiente; las comprobaciones técnicas no la sustituyen.
