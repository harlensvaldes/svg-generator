# P05 · Dragón épico en ambas variantes

Dibújame un dragón épico de fantasía en ambas variantes.

Se generaron dos candidatos independientes, básica y avanzada, con igual pose y encuadre. Ambos son 1254 × 1254, 1:1, opacos, sin adaptación de lienzo. Los originales del proveedor permanecen intactos y las copias candidatas conservan sus hashes.

**Decisión: ambos candidatos NO CONFORMES y rechazados para entrega conforme.** La fosa nasal aparece sólida y la tinta/fondo no cumplen RGB exacto. Son incumplimientos normativos confirmados; la utilidad de lectura estática se conserva. No se infiere gravedad MAYOR de la sola obligación.

| Variante | Original estático | Extracción estática | Tiempo motor | Márgenes I/S/D/Inf |
| --- | --- | --- | --- | --- |
| basic | APTO CON OBSERVACIONES | APTO CON OBSERVACIONES | 1.558 s | 6/75/18/79 px |
| advanced | APTO CON OBSERVACIONES | APTO CON OBSERVACIONES | 4.418 s | 15/26/18/37 px |

Original → máscara real → SVG renderizado se compararon globalmente a 627 px por lado y con recortes deterministas de cabeza, patas/garras y raíz alar. La silueta, expresión, alas, cuatro patas, cola y cuernos permanecen legibles. Hay pequeñas irregularidades de uniones y grosor en el render. No se observaron pérdidas esenciales a la escala declarada. Las líneas anatómicas abiertas de la raíz del ala básica ya existen en el original; no se atribuyen al motor.

El objetivo experimental de margen exterior era 63 px. Hay márgenes laterales estrechos, pero no cortes observados; no se aplica un rechazo por umbral de margen. Las mediciones RGB muestran cero píxeles #FF00FF en ambos originales; la mediana diagnóstica de núcleos de tinta es [251,6,223] en básica y [251,9,220] en avanzada. El fondo es mayoritariamente casi blanco, con numerosos píxeles [254,254,254]. No se reduce esta desviación a antialiasing de bordes.

El motor existente se ejecutó con TraceOptions(layer="strokes", ink_mode="magenta") y el resto de opciones actuales sin ajustar por sujeto. Se conservan configuración completa, versiones y hashes en environment.json; máscaras reales, SVG intactos, informes y render Chromium 158.0.8127.89. Una segunda ejecución reprodujo exactamente SVG y máscara de cada variante. No se realizaron coloreado, animación ni pruebas de VideoScribe.

Consumo real: **2 iniciales, 0 correcciones, 2 llamadas totales**. Ambas generaciones terminaron correctamente, sin bloqueos del proveedor. Hubo dos errores de acceso a fs en el renderizador antes de usar file URI; tools.json los conserva. No se utilizaron como motivo para nuevas generaciones. Quedan **0 correcciones disponibles** según el mandato.

Corrección mínima pendiente: devolver blanco visible a la fosa nasal y corregir paleta exacta sin alterar la geometría; después revalidar. Requiere decisión del Owner sobre presupuesto o alcance. Los candidatos se conservan como evidencia y no se presentan como entregas conformes. La aceptación de riesgo no acredita conformidad ni cambia los dictámenes.

Artefactos principales: dragon-basic-original.png, dragon-advanced-original.png, copias *-candidate.png, prompts por variante y peticiones exactas en generations.json. Los resultados individuales, matriz breve, incidencias, cajas/escalas y rutas para galería están en result.json. environment.json, *-technical.json, *-engine-report.json, *-pixels.json, *-pixel-samples.json y determinism.json contienen la evidencia reutilizable. Comparativas: *-comparison-global.png y *-comparison-head/feet/wing-root.png.

Versiones verificadas: formatos-boceto 0.1.0; trazostudio-magenta 1.0.0-rc.1; validacion-boceto 0.1.1. Estado RC conservado, sin aprobación funcional autodeclarada.
