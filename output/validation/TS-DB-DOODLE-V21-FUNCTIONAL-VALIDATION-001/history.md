# Antecedentes reutilizados — STROKE / MARK / REGION

Recuperación documental para TS-DB-DOODLE-V21-FUNCTIONAL-VALIDATION-001, 3 de diciembre de 2026. No se repitieron experimentos históricos ni se modificaron sus archivos o dictámenes. Los resultados de esta nota son los que registran los expedientes citados; la comparación de hashes con el checkout actual sí se ejecutó en esta operación.

## Fuentes, resultados y límites

| Antecedente | Qué quedó demostrado o especificado | Dictamen histórico conservado | Qué se reutiliza para V2.1 / qué no acredita |
|---|---|---|---|
| [INK-PRIMITIVES-TEST-001](../TS-DB-INK-PRIMITIVES-001/INK-PRIMITIVES-TEST-001.md), [configuración](../TS-DB-INK-PRIMITIVES-001/configuration.json), [resultados](../TS-DB-INK-PRIMITIVES-001/results.json) | 160 casos sintéticos, 320 conversiones; máscara y SVG idénticos en 160/160 parejas. Diez primitivas, dos grosores de referencia, cuatro tamaños y dos contextos | Evaluación determinista terminada; recomendación técnica experimental. El propio informe dejó evaluación del arquitecto y Owner pendientes; un documento posterior registra aceptación arquitectónica de esa evidencia, sin reescribir el informe original | Reutilizar comportamiento y limitaciones de las primitivas, método diagnóstico y baseline. No extrapolar a contactos, solapamientos, seis personajes nuevos o animación |
| [MAGENTA-CONTRACT-REVISION-DESIGN-001](../TS-DB-MAGENTA-CONTRACT-REVISION-001/MAGENTA-CONTRACT-REVISION-DESIGN-001.md) | Define STROKE/MARK/REGION por función, no por el número de paths posteriores. Diseña C1 y una composición coherente de común/variantes | Diseño experimental; construcción, integración y ejecución son autorizaciones distintas. Cero imágenes generadas en esa operación | Reutilizar la distinción funcional y cautelas de evaluación. No convertir diseño aceptado en eficacia demostrada ni aplicar automáticamente su alcance de variantes a V2.1 |
| [MAGENTA-CONTRACT-IMPLEMENTATION-001](../TS-DB-MAGENTA-CONTRACT-IMPLEMENTATION-001/MAGENTA-CONTRACT-IMPLEMENTATION-001.md), [resultados](../TS-DB-MAGENTA-CONTRACT-IMPLEMENTATION-001/engine-results.json), [configuración](../TS-DB-MAGENTA-CONTRACT-IMPLEMENTATION-001/engine-configuration.json) | Paquete C1 independiente, diez assets nuevos y copias avanzadas históricas; tres entradas P11/P12/P13 procesadas dos veces, máscaras/SVG idénticos por pareja. Núcleos de seis MARK conservados y protegidos; regiones 1/10/11 antes y después | Construcción determinista y verificación técnica local completadas; **no aprobado funcionalmente**, eficacia generativa no evaluada, cero llamadas generativas y factorial no ejecutado en ese expediente | Reutilizar evidencia de coexistencia de puntos protegidos y superficies huecas en assets controlados. No prueba personajes completos, contactos arbitrarios, el nuevo caso avanzado ni reproducción temporal |
| [MAGENTA-FACTORIAL-PILOT-001](../TS-DB-MAGENTA-FACTORIAL-PILOT-001/MAGENTA-FACTORIAL-PILOT-001.md), [viabilidad](../TS-DB-MAGENTA-FACTORIAL-PILOT-001/viability.json), [revisión técnica](../TS-DB-MAGENTA-FACTORIAL-PILOT-001/reviews/technical-review.json) | 24 llamadas, 22 primeras imágenes y dos bloqueos; 22 extracciones. Revisión: 18 figuras con legibilidad global conservada, cuatro parciales. Se documentan cambios locales de ojos, fusiones, ganchos, deformación y pérdida de blancos | **INCONCLUSO**: faltaron las 24 primeras imágenes evaluables exigidas. No se acreditó superioridad de C1 ni eficacia de referencias. Los FAIL/PASS originales y discrepancias se mantienen | Reutilizar los modos de fallo y la necesidad de diagnóstico local. No usar métricas globales como garantía de cada ojo. Coloreado E2E y animación no ejecutados |

## Resultado por primitiva histórica

| Clase / primitiva | Resultado observado en el ensayo determinista | Riesgo pertinente para los seis originales |
|---|---|---|
| MARK: disco sólido, MP-002 | Un path casi puntual/cápsula. Para diámetro 64 px, eje central de aproximadamente 1 px y ancho 64 px; disco aproximado, sin fill vectorial ni hueco coloreable | Un punto visual puede ser un recorrido corto y grueso. Comprobar forma, tamaño, posición y presentación temporal; no inferir animación por su aspecto final |
| MARK: punto, MP-003 | Sobrevivió en todos los tamaños ensayados. Los diámetros 0,5–2 px son señales frágiles; algunos casos tienen IoU 0,5 | Supervivencia no implica legibilidad ni conservación anatómica. No universalizar un diámetro mínimo |
| MARK/superficie: elipse sólida, MP-004; fosa sólida, MP-008 | Se convierten en cápsulas o líneas gruesas de extremos redondos. Una fosa de diámetro de referencia 64 px produjo longitud 21,97 px y grosor 37,91 px | Una marca puede alargarse, redondearse o cambiar de borde. Medir cada fosa y no tratar cualquier sólido como un disco inocuo |
| STROKE: ceja uniforme, MP-005; boca de trazo, MP-010 | Se conservan como un path curvo, sin cavidad. La boca lineal no sustituye semánticamente una boca abierta | Reutilizable como distinción entre recorrido y región, no como permiso para eliminar anatomía |
| Superficie de ceja, MP-006 | Al crecer se divide en 2, 7 o 10 perfiles de anchos diferentes, con escalones y extremos cambiados. No se observó grafo ramificado en esos casos | Múltiples recorridos no equivalen a ramificación. Buscar redundancia/fragmentación y movimiento de mano, sin asumir la causa solo por contar paths |
| REGION: círculo hueco, MP-001; fosa hueca, MP-007 | Algunas cavidades mínimas ya faltaban en la máscara inicial. Huecos mayores se conservaron en la matriz; la dependencia incluye grosor absoluto y contexto | Distinguir pérdida raster/selección de pérdida vectorial. Los d/w del ensayo no son umbrales universales |
| REGION: boca hueca, MP-009 | Caso mínimo aislado MP-009-w2-s1-alone pasó de una cavidad a dos regiones pequeñas; dentro de un contorno exterior conservó una | El exterior puede modificar el resultado incluso sin contacto. No basta con SVG válido o IoU global alto |

Las dos condiciones sintéticas eran rasgo aislado o dentro de un círculo exterior de radio 108 px, sin contacto. Lienzo 256×256, w=2/4 px. Para puntos d/w=0,25/0,5/1/2; para el resto 2/4/8/16. No se ensayaron solapamientos, contactos, múltiples rasgos, fondos coloreados ni traslaciones subpíxel. Por tanto, las pupilas de V21-01 adheridas al ojo y los contornos oculares de V21-03 no están cubiertos por analogía directa.

## Clases y diferencia entre C1 histórico y V2.1

STROKE expresa un recorrido y un grosor. MARK es tinta compacta intencional sin interior destinado a coloreado. REGION es una superficie/cavidad identificable con frontera y, en boceto, interior blanco. Una frontera de REGION está formada por trazos; una marca extraída como un path corto no se reclasifica retroactivamente como STROKE para cambiar su obligación.

C1 histórico permitía puntos/discos compactos **solo en básica** y mantenía avanzada sin MARK sólidos. Su cláusula de escala contextual decía que el MARK no ocupa el ojo entero. V2.1 autoriza experimentalmente dot eyes completos cuando la representación es simplificada y también incluye un caso avanzado con marcas. Son ampliaciones expresas de V2.1, **no permisos ya acreditados por C1**. La aceptación artística actual tampoco aprueba funcionalmente esas ampliaciones.

## Configuración, fuentes y entorno

La configuración histórica completa se conserva en [history-evidence.json](history-evidence.json). Parámetros decisivos: `ink_mode=magenta`, `layer=strokes`, `pupils=trace`, `simplify_tolerance=0.65`, `max_pixels=16000000`, `preprocessing=none`, `min_path_length=0.0`, `stroke_order=proximity`; sin sombras, textura oscura suprimida ni anchura impuesta. Las opciones no deben ajustarse por sujeto para ocultar pérdidas.

Se compararon los **21 archivos de `svg_generator`** inventariados en la configuración de INK-PRIMITIVES con el checkout actual: **21/21 coinciden por SHA-256**. Incluyen motor, trazado, modelos, ordenación, geometría, SVG y segmentación de regiones. Huellas de referencia principales:

- `engine.py`: `468620777b9fb3d0742304d95f97488b3451b2cb6a0514bbe46cda4910fe04a5`.
- `tracing.py`: `94f6ccf63e22beefb907fcffbcfe38e221261d4c7aaa91c38abe77f2540f7150`.
- `models.py`: `b592824797d52728178cd78bb50c717bc6508343db7f1af7ad4297f7b169cf24`.
- `flat_color_regions.py`: `2c1d61847ff323ae473679cb1ca985097efe890e474249bb0f302b4b56769afb`.

La implementación C1 y el ensayo de primitivas usaron las doce fuentes de SKETCH-EXTRACTION-BASELINE-001 coincidentes en su propia ejecución. Ambos registran Python 3.12.0, Pillow 13.0.0, numpy 2.5.5, scipy 1.18.1 y scikit-image 0.26.0. C1 registra rasterización SVG→canvas blanca, escala 1, Chromium 158.0.8127.89. La igualdad actual de archivos no demuestra igualdad de dependencias ni de renderizador: el entorno de la ejecución nueva debe registrarse por separado. No se ejecutó aquí código de extracción ni análisis de su implementación; solo se contrastaron bytes y documentación.

## Regiones y protección: qué significa la evidencia

En los 80 casos con exterior del ensayo de primitivas quedó una región envolvente. Sólidos y trazos abiertos eran islas de tinta protegida dentro de ella, sin cavidad interior propia. Los huecos legibles añadían una región independiente. Los permisos reales del segmentador mostraron toda la tinta protegida y cero solapamiento protegido/editable; esto no fue una exportación de pintura E2E.

En C1, P11/P12/P13 conservaron 1/10/11 regiones con IoU 0,9725/0,9720/0,9692 y recall 0,9892/0,9858/0,9872. Esos valores no implican identidad píxel a píxel: P13 perdió 551 píxeles de tinta; 329 píxeles originalmente de tinta quedarían editables si se adoptase su reconstrucción como nueva fuente. Se conserva el original como fuente de coloreado, sin sustituir sus mapas por los del SVG.

Las copias diagnósticas históricas negro→magenta cambiaron únicamente el color del SVG para permitir segmentar la geometría reconstruida. No constituyen prueba de que el flujo productivo pinte directamente un SVG negro. Sus originales y SVG negros se conservaron.

El factorial aporta un precedente explícito de atribución correcta: FP-24 tenía lengua y cavidad comunicadas ya en el original; no era un defecto creado por el extractor. Para V21-03, una frontera iris/pupila ausente en la entrada tampoco puede atribuirse al motor.

## Reutilización y comprobaciones nuevas necesarias

Se reutilizan los 160 ensayos y los assets deterministas como evidencia de mecanismos y límites; no se repiten porque los archivos del motor contrastados coinciden y la nueva pregunta no requiere rehacerlos. No se sustituyen por ellos las seis extracciones nuevas: las fuentes V2.1, escalas, relaciones anatómicas y contactos son distintas.

Sobre cada original V2.1 deben obtenerse máscara real, SVG intacto y render identificado; observar cada ojo/pupila/fosa; relacionar las marcas con sus recorridos reales; medir posición, forma/tamaño, separación, pérdidas/fusiones y posibles perfiles redundantes. Las regiones se evalúan según anatomía efectivamente presente, no según la ficha ideal. Los mapas, si se obtienen, acreditan geometría/permisos y no coloreado E2E.

**Ninguno de los tres antecedentes principales observó reproducción temporal.** La hipótesis de que un path de 1 px y ancho 64 px aparece como toque/mancha, o que diez perfiles generan movimientos de mano, estaba explícitamente formulada como inferencia geométrica. La reproducción actual solicitada debe aportar observación nueva; no puede marcarse verificada reutilizando esos párrafos. Tampoco se validó VideoScribe en estos antecedentes.

La evidencia histórica de render/segmentación es pertinente, pero su fecha, aprobación documental o hashes no convierten una marca en apta para animación. Los estados INCONCLUSO, no aprobado funcionalmente, reservas de dientes de las referencias históricas y límites de protección quedan preservados.
