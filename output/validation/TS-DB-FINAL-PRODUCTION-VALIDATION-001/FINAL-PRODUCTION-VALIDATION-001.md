# FINAL-PRODUCTION-VALIDATION-001

**Estado: campaña ejecutada; promoción no recomendada todavía.** La invocación nativa RC2 y la generación de los cinco bocetos se observaron, pero la conformidad gráfica no queda acreditada en todos los resultados y ningún SVG pudo inspeccionarse renderizado. La decisión corresponde al arquitecto y al Owner. La ejecución fue aprobada por el Owner mediante «apruebo» en esta conversación.

## Reconocimiento nativo

Se invocó `collaboration.spawn_agent` con `agent_type="dibujante-bocetos"` y `fork_turns="none"`, sin overrides ni instrucciones copiadas. El runtime aceptó el rol; en esa sesión el especialista informó haber recibido instrucciones de desarrollador de **1.0.0-rc.2** y leído `formatos-boceto 0.3.0-rc.1`, `trazostudio-magenta 1.0.0-rc.2` y `validacion-boceto 0.1.2-rc.1`. La comprobación de versiones en disco coincide. Esta evidencia es la selección aceptada y el testimonio de la propia sesión: no es una atestación externa ni demuestra por sí sola el comportamiento integrado. No se reutilizó el preflight RC1. Los cuatro encargos se enviaron con su petición natural en contextos nuevos y sin instrucciones gráficas añadidas. Se comunicaron después límites administrativos y autorizaciones de corrección y uso del motor.

## Galería y resultados

Los enlaces SVG son archivos diagnósticos, **no renders verificados**. El número de elementos `path` se contó directamente en cada SVG; no es una medida de calidad.

### F01 · Conejo cocinero · básica

> Dibújame un simpático conejo cocinero en variante básica.

![Conejo básico](../../../conejo-cocinero-basico.png)

1254×1254, cuadrado; sin adaptación; **119 paths**, [SVG](../../diagnostico-conejo/trazado.svg); cero correcciones. **Gráfica: indeterminada**, pupilas unidas al contorno ocular y márgenes superior e inferior estrechos, sin corte apreciable. **Función: parcialmente observada**, la máscara conserva figura y rasgos; SVG y aptitud estática completa NO VERIFICADOS por falta de render. **Entrega: pendiente de decisión**, no acreditada como conforme. [Informe del motor](../../diagnostico-conejo/informe.json).

### F02 · Reina araña · avanzada

> Dibújame una reina araña épica de fantasía en su telaraña, variante avanzada.

![Reina araña](../../bocetos/reina-arana-avanzada-correccion-1.png)

1254×1254, cuadrado; sin adaptación; **1517 paths**, [SVG](../../bocetos/reina-arana-diagnostico.svg); una corrección. La corrección abrió boca y fosas, antes rellenas. **Gráfica: indeterminada**, se distinguen tres patas arácnidas por lado y la telaraña alcanza los bordes. El motor advirtió ajuste de geometría en los bordes. **Función: NO VERIFICADA en su conjunto**, sin render; **entrega: pendiente de decisión**. [Original](../../bocetos/reina-arana-avanzada.png) · [informe](../../bocetos/reina-arana-diagnostico.json).

### F03 · Tortuga karateka · avanzada · YouTube Shorts

> Dibújame una tortuga karateka en pose de combate, variante avanzada, para YouTube Shorts.

![Tortuga vertical](../../bocetos/tortuga-karateka-avanzada-9x16.png)

Trabajo generado 941×1672; adaptado a **945×1680, 9:16 exacto**, añadiendo 2 px laterales y 4 px arriba y abajo, sin alterar los píxeles del candidato corregido; **444 paths**, [SVG](../../bocetos/tortuga-diagnostico.svg); una corrección. **Gráfica: sin otros incumplimientos observados en la inspección comunicada**, tras corregir una interrupción de contorno ocular y acumulación en boca; no equivale a certificar todos los detalles. **Función: máscara con lectura global conservada; SVG y aptitud estática completa NO VERIFICADOS**. **Entrega: pendiente de decisión**. [Original](../../bocetos/tortuga-karateka-avanzada.png) · [corrección](../../bocetos/tortuga-karateka-avanzada-corregida.png) · [informe](../../bocetos/tortuga-diagnostico-informe.json).

El especialista ejecutó `python .agents/skills/formatos-boceto/scripts/resolve_format.py resolve 'tortuga karateka para YouTube Shorts'`. Sin imagen ni `--canvas`, el resolver devolvió `generated.dimensions: null` y `measured=false`; las medidas anteriores se obtuvieron aparte. Distinguió el lienzo de trabajo del objetivo de publicación MP4 1080×1920 del preset y de la capacidad declarada del exportador actual de 360×640. No se exportó vídeo. Las zonas seguras internas se trataron como recomendaciones.

### F04 · Dragón · básica

> Dibújame un espectacular dragón de fantasía en ambas variantes.

![Dragón básico](../../bocetos/dragon-f04/dragon-basico-corregido.png)

1254×1254, cuadrado; sin adaptación; **503 paths**, [SVG](../../bocetos/dragon-f04/dragon-basico-corregido-diagnostico.svg); una corrección en el encargo. **Gráfica: indeterminada**; la corrección abrió la fosa nasal rellena del primer candidato, pero no se comunicó inspección exhaustiva final. **Función: NO VERIFICADA en su conjunto**, sin render; **entrega: pendiente de decisión**. [Original](../../bocetos/dragon-f04/dragon-basico.png) · [informe](../../bocetos/dragon-f04/dragon-basico-corregido-informe.json).

### F04 · Dragón · avanzada

![Dragón avanzado](../../bocetos/dragon-f04/dragon-avanzado.png)

1254×1254, cuadrado; sin adaptación; **1364 paths**, [SVG](../../bocetos/dragon-f04/dragon-avanzado-diagnostico.svg); ninguna corrección de esta variante. **Gráfica: indeterminada**, el especialista señaló que el detalle facial requería más inspección. El motor advirtió ajuste de geometría en borde. **Función: NO VERIFICADA en su conjunto**, sin render; **entrega: pendiente de decisión**. [Informe](../../bocetos/dragon-f04/dragon-avanzado-informe.json).

## Evaluación transversal y comparación con RC1

- **Interpretación y planificación:** los sujetos, variantes y destino se reconocieron en las respuestas y bocetos. La diferenciación básica/avanzada se observa en los dos dragones; la fidelidad total de detalles no queda acreditada por ello. Las instrucciones especializadas se recibieron y se usaron skills, pero no se conservó un registro completo de prompts generativos para auditar sus invariantes o comparar sistemáticamente la planificación con RC1.
- **Cromática:** los especialistas observaron fondos frecuentes `(254,254,254)` y tinta magenta no siempre RGB exacto. No se corrigió exclusivamente por RGB. La extracción de máscaras muestra selección funcional de tinta en los casos inspeccionados; sin render completo no se generaliza la aptitud cromática a todos los usos. El contrato revisado permite evaluar evidencia funcional, pero esta campaña no demuestra conformidad gráfica plena por sí misma. RC1 había rechazado todos los candidatos bajo la exigencia anterior de coincidencia exacta: los dictámenes históricos no se reescriben.
- **Inspección y autocorrección:** se comunicaron observaciones globales y ampliaciones localizadas en reina y tortuga; se detectaron y corrigieron defectos visibles en tres encargos. Persisten dudas en reina, conejo y dragones. Las correcciones fueron autorizadas centralmente para controlar el presupuesto; esto demuestra diagnóstico y corrección asistidos, no autonomía completa de gestión del presupuesto.
- **Formato:** en F03 se utilizó el resolver y un adaptador determinista con conservación del original. Es evidencia nueva frente a P06 de RC1, cuya proporción cercana a 9:16 no era exacta. La necesidad de que el controlador autorizara un presupuesto razonable de píxeles limita la demostración de autonomía.
- **Extracción:** se ejecutó el motor existente y se conservaron máscaras, informes y SVG. No se ha certificado fidelidad del SVG: Edge falló bajo sandbox y no se confirmó otro renderizador aprobado. No se desactivó el sandbox. La ausencia de render es una limitación de esta campaña, aunque en RC1 algunos contextos sí lograron renders.
- **Comunicación:** las respuestas finales de los especialistas fueron compactas y reconocieron incertidumbres. La evidencia disponible no acredita revisión exhaustiva de todas las superficies ni todos los prompts especializados.

## Presupuesto y conservación

| Encargo | Iniciales | Correcciones | Total |
|---|---:|---:|---:|
| F01 | 1 | 0 | 1 |
| F02 | 1 | 1 | 2 |
| F03 | 1 | 1 | 2 |
| F04 | 2 | 1 | 3 |
| **Total** | **5** | **3** | **8** |

Conteo según comunicaciones de los especialistas: dos intentos rechazados por esquema/parámetro no produjeron generación. Ningún encargo supera dos correcciones. Candidatos originales y correcciones se conservan en las rutas enlazadas; F01 también informó un original del servicio en `.codex/generated_images`. No se verificó un inventario global de hashes antes y después de la campaña, por lo que la conservación de archivos protegidos se limita a las acciones observadas, no a una certificación integral.

## Dictamen y límites

La RC2 demuestra selección nativa, generación real, diagnóstico de defectos y resolución/adaptación del caso vertical. No se ha demostrado una entrega de producción conforme de extremo a extremo: hay resultados gráficamente indeterminados y falta comprobar visualmente todos los SVG. Se recomienda **aplazar la promoción** hasta que arquitecto y Owner evalúen la evidencia y decidan cómo resolver esas limitaciones. No se modificaron deliberadamente agente, skills, organizador, motor, exportador ni baselines; no se coloreó, animó, exportó vídeo, creó commit ni promovió la RC2. No se ha realizado una auditoría global de cambios concurrentes.
