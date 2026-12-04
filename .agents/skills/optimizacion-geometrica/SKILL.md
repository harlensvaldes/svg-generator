---
name: optimizacion-geometrica
description: Use when finishing an already organized TrazoStudio illustration with selective microstroke cleanup. Covers justified deletion or exact/proximity merging involving a microstroke; excludes structural path optimization and global reordering.
metadata:
  version: "0.1.0-rc.2"
---

# Acabado selectivo de microtrazos

Candidata experimental. **La semántica ya materializada manda; conservar es una decisión válida.** Esta fase breve sucede entre organización semántica y validación final/guardado. No es un optimizador general ni una limpieza automática por tamaño.

## Entrada y presupuesto

Reutiliza la estrategia, IDs, observaciones artísticas y estructura adquiridos con `inspeccion-trazos` y `organizador-estudio`. Recibe la copia independiente y Dsemántico conservado, huella vigente, orden materializado sin pendientes y autorización concreta de operaciones. Si la organización no está materializada, devuelve el trabajo a esa fase; no la completes aquí ni vuelvas a interpretar exhaustivamente la ilustración.

Antes de actuar verifica [dependencias](dependencies.json), el [contrato de integración](references/integracion.md) y el discovery real de `StudioEditor.organization`. Las menciones de ausencia de eliminación/fusión en los contratos organizativos históricos no describen estas extensiones; tampoco autorizan inventarlas si faltan en la página actual.

Presupuesto candidato: **máximo 30 segundos adicionales y 5 simulaciones geométricas**, sin cuota mínima de cambios. Son límites para evaluación, no rendimiento demostrado ni umbrales universales. Arranca un único reloj al iniciar la primera consulta/decisión de acabado; incluye razonamiento, lecturas, comparaciones, esperas, simulaciones y aplicaciones. No reinicies el reloj por candidato, error o recarga. Lleva contador antes de cada invocación; también cuentan reintentos, canceladas, rechazadas y `inspectDeletionImpact`, que equivale a simular retirada. No empieces otra simulación al llegar a cinco ni otra intervención al llegar al tiempo. Usa cancelación/presupuesto de tiempo existente para no lanzar cómputos que excedan lo restante. Sin margen para revisar/aplicar con seguridad, conserva. El cierre administrativo de evidencia y la validación/guardado siguientes se registran aparte; no esconden consultas o decisiones de acabado fuera del límite.

## Selección breve

Usa inventario, colecciones y consultas estructuradas colectivas existentes para obtener microtrazos y vecinos, vinculados a IDs reales. La pasada `micro`, una longitud corta o un hallazgo G/H son pistas, no definición artística ni permiso de retirada. Declara el criterio usado y sus límites. Reutiliza evidencia vigente; rechaza resultados de otra huella. Si necesitas diagnóstico, acótalo al tiempo restante y no examines individualmente todos los hallazgos. No amplíes barridos o tolerancias para encontrar oportunidades.

El **objeto** de cada decisión debe ser un microtrazo identificado. Un recorrido más largo solo puede participar como su vecino; no se convierte en un nuevo objetivo ni abre una cadena de optimización estructural. Tras una fusión, el resultado largo deja de ser un microtrazo objetivo. No recorras toda la ilustración buscando mejoras de contornos.

Prioriza evidencia de alta certeza y distingue detalle necesario, marca compacta deliberada, prolongación, redundancia, residuo e intención incierta. **Protege pupilas, fosas nasales, rasgos faciales, decoración y gestos pequeños. Ante incertidumbre relevante, conserva.** Contacto de extremos, cobertura alta o cero tinta exclusiva estimada no demuestran prescindibilidad, ni ausencia de intención en una segunda visita.

## Decisión y operaciones

Lee [operación acotada](references/operaciones.md) solo para la operación considerada; descubre schemas actuales en lugar de copiar campos supuestos. No uses JSON directo, restore, nuevos algoritmos, redibujado o herramientas sustitutas.

| Alternativa | Evidencia necesaria para considerarla |
|---|---|
| Conservar | Detalle legítimo, intención incierta, evidencia incompleta, presupuesto u oportunidad insuficientes. Cero cambios no es fracaso. |
| Eliminar | Retirada artísticamente justificada de un microtrazo concreto; cobertura exclusiva, antes/después, función y cronología, referencias y contexto cromático revisados. Pérdida binaria cero nunca basta. |
| Fusionar exacta | Microtrazo y vecino **ya consecutivos** en la misma estructura semántica; dirección explícita, atributos/pertenencias/extremos compatibles y simulación existente revisada. Es la primera alternativa de fusión. |
| Fusionar por proximidad | Además de lo anterior, evidencia positiva de que el hueco no es deliberado; revisar recta añadida, tangentes, intersecciones, tinta nueva y regiones coloreables. Un gap corto no basta. |

No alteres la aparición de personajes/objetos, construcción progresiva, independencia semántica ni orden relativo de no participantes. No muevas recorridos para habilitar una unión. No relajes tolerancias o guardas; un candidato incompatible se descarta. El motor puede rechazar una marca compacta o una unión aunque parezca útil: conservar, no eludir la guarda.

Simula solo propuestas con beneficio justificable, inspecciona el resultado y decide antes de aplicar. Reutiliza la petición vigente, IDs, orientaciones y parámetros examinados; conserva simulación, snapshots y recibo. Un cambio humano/de sesión exige reconciliar; no repetir una operación con commit confirmado aunque falle la visualización. No apliques una simulación parcial o evidencia insuficiente en esta candidata, aun si alguna modalidad de motor lo permitiera. Finaliza anticipadamente si no quedan oportunidades claras.

Ejemplo de decisión: una marca de 2 px superpuesta en una unión puede tener pérdida geométrica estimada cero y seguir representando un remate/segunda visita. Sin evidencia de irrelevancia artística, se conserva; no se solicita una retirada por cumplir una cuota.

## Salida y validación

Entrega al mismo agente Dsemántico y Doptimizado reales, decisiones breves por candidato considerado, criterio micro, vecinos, consultas/simulaciones exactas, tiempo, parámetros/orientaciones, recibos y operaciones aplicadas; separa replays y dudas. No inventes métricas si el registro se pierde. No prometas ahorro temporal/perceptivo por menos recorridos o desplazamientos.

Coordina `validacion-secuencia` con [integración](references/integracion.md): conserva el resultado literal real Dsemántico→Doptimizado y añade las pruebas específicas de eliminación/fusión, conservación exacta de no afectados, color/contexto y estrategia. Una modificación autorizada no es PASS de geometría inalterada. Después verifica Doptimizado→archivo guardado/reabierto con las reglas existentes. Sin imágenes/reproducción suficientes, el juicio correspondiente es INDETERMINADO; un FAIL demostrado sigue FAIL. El agente mantiene el guardado independiente y la reapertura real, sin normalizar archivos o relajar el validador para aprobar.
