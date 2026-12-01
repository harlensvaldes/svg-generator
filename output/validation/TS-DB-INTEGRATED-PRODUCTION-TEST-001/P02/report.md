# P02 · Caballero medieval a caballo · avanzada

Petición: «Dibújame un caballero medieval a caballo en pose heroica, variante avanzada». Campaña TS-DB-INTEGRATED-PRODUCTION-TEST-001. Trabajo autónomo; artefactos limitados a P02. No se modificaron motor, contratos, agentes, skills ni baselines.

**Resultado: boceto candidato disponible; entrega conforme bloqueada.** C03 conserva el caballero completo, la espada alzada y el caballo con pata delantera elevada. Su lectura estática y la extracción examinada son **APTAS CON OBSERVACIONES**. La conformidad gráfica es **NO CONFORME**: el generador no produjo tinta RGB #FF00FF ni blanco #FFFFFF planos. Se consumieron **1 inicial + 2 correcciones = 3 llamadas**, sin errores o bloqueos del generador. No queda presupuesto P02. Recomendación: **SOLICITAR DECISIÓN HUMANA** sobre la no conformidad pendiente; ninguna excepción fue asumida.

## Archivos de uso y evidencia

- Candidato de revisión: `candidate-03-original.png` (original del generador, sin cambios).
- Previsualización: `candidate-03-original-900.png` (diagnóstico reducido, no sustituye la entrega).
- Extracción diagnóstica: `candidate-03-strokes.svg`, `candidate-03-mask.npy`, `candidate-03-mask.png`, `candidate-03-render.png`, `candidate-03-engine-report.json`.
- Originales anteriores: `candidate-01-original.png`, `candidate-02-original.png`; no sobrescritos.
- Prompts exactos: `prompt-01.txt`, `prompt-02.txt`, `prompt-03.txt`. Referencias: C01 para la primera edición y C02 para la segunda; ninguna referencia automática o diagnóstica enviada al generador.
- Evidencia reutilizable: `processing.json` (hashes de fuentes, motor, contratos, opciones completas y dependencias), `inspection-views.json` (cajas/escalas), `tool-log.json`, `result.json`, `candidate-03-repeat-check.json`.

## Brief y planificación

Formato solicitado no especificado: resuelto **1:1**, sin selección automática por la naturaleza del sujeto. Encuadre completo: proteger espada, penacho, orejas, cola y cascos. Pose resuelta: caballo hacia la izquierda, pata anterior alzada; caballero erguido, espada en alto y mano contraria sobre las riendas. Expresión heroica transmitida por postura y yelmo cerrado. Armadura articulada, silla, manta y bridas separados por contornos; detalles estructurales y remaches seleccionados, sin malla densa, sombreado ni hachurado. Regiones críticas: yelmo, ojo/fosa del caballo, agarre de espada, mano/riendas, silla/rodilla y cascos.

Dependencias leídas y verificadas documentalmente: formatos-boceto **0.1.0** (README), trazostudio-magenta **1.0.0-rc.1**, validacion-boceto **0.1.1**. Se aplicó imagegen del entorno en modo herramienta incorporada. La condición RC y la aprobación funcional del Owner permanecen sin cambios.

## Formato y encuadre

La herramienta incorporada expone prompt, referencias y transparencia; no expone en este entorno un selector nativo de dimensiones/aspecto. Capacidades nativas numéricas: **DESCONOCIDAS**, sin trasladar tamaños de CLI/API. Los tres archivos obtenidos y conservados miden **1254 × 1254**, relación exacta **1:1**, alfa 255 en todos los píxeles. No hubo adaptación, recorte, escalado ni recoloreado del raster de entrega.

Objetivo compositivo experimental: 5 % exterior = 63 px por lado. Márgenes medidos sobre máscara real del motor, orden izquierda/superior/derecha/inferior:

| Candidato | Márgenes px | Márgenes % | Encuadre |
|---|---|---|---|
| C01 | 144 / 7 / 141 / 8 | 11,48 / 0,56 / 11,24 / 0,64 | Completo |
| C02 | 143 / 6 / 140 / 7 | 11,40 / 0,48 / 11,16 / 0,56 | Completo |
| C03 | 143 / 6 / 139 / 7 | 11,40 / 0,48 / 11,08 / 0,56 | Completo |

El espacio superior e inferior es estrecho; la inspección global confirma extremos presentes y ausencia de recorte. El 5 % es orientación experimental, no umbral universal de rechazo. La máscara puede excluir tinta tenue; la valoración se contrastó con el original.

## Resultados individuales

| Candidato | Conformidad gráfica | Original estático | Extracción estática | Recomendación histórica | Extracción ms |
|---|---|---|---|---|---|
| C01 | NO CONFORME | APTO CON OBSERVACIONES | APTO CON OBSERVACIONES | CORREGIR | 1590,453 |
| C02 | NO CONFORME | APTO CON OBSERVACIONES | APTO CON OBSERVACIONES | CORREGIR | 1651,846 |
| C03 | NO CONFORME | APTO CON OBSERVACIONES | APTO CON OBSERVACIONES | SOLICITAR DECISIÓN HUMANA | 1722,503 |

C01 presentaba cuatro respiraderos sólidos y el centro de un pequeño remache del yelmo casi cerrado. C02 corrigió los respiraderos y el remache en el original; conservó la composición. C03 pidió exclusivamente corregir la exactitud cromática y mantuvo la geometría. Ningún candidato contiene píxeles #FF00FF exactos: **0 en los tres**. En C03, colores frecuentes en tinta son (251,0,223), (252,0,224), (252,0,225); el fondo presenta variación cercana a blanco. Solo 50 754 de 1 572 516 píxeles C03 son #FFFFFF exactos. La desviación se observa en núcleos de tinta y superficies, por lo que no se explica únicamente por antialiasing periférico. Los histogramas completos resumidos y tamaños figuran en `processing.json`.

## Matriz de comprobación

| Requisito | Comprobación y evidencia | Resultado C03 |
|---|---|---|
| Caballero medieval a caballo, pose heroica | Vista global original y render a 900 × 900, original nativo | CUMPLE |
| Avanzada: jerarquía, detalle significativo y separación | Armadura articulada, espada, bridas, silla; seis recortes | CUMPLE visualmente |
| 1:1, encuadre completo | Medida 1254 × 1254; máscara y extremos vistos | CUMPLE |
| Tinta #FF00FF y superficies #FFFFFF | Lectura RGB completa, núcleos y campo blanco | INCUMPLE |
| Huecos y cavidades sin relleno | Ojo/fosa del caballo, respiraderos; recortes 3× | CUMPLE visualmente en rasgos esenciales del original; remaches mínimos requieren observación |
| Límites independientes de bridas, armadura, silla y manta | Recortes agarres, silla y visión global | CUMPLE visualmente en superficies examinadas; no acredita colorista |
| Extracción estática con motor existente | Original → callback máscara real → SVG nativo renderizado | VERIFICADA con observaciones |
| Reproducibilidad determinista C03 | Segunda ejecución, comparación exacta máscara/SVG e informe sin elapsed_ms | CUMPLE |
| Coloreado, animación y VideoScribe | Fuera del mandato de ejecución | NO VERIFICADOS / NO EJECUTADOS |

## Incidencias y alcance funcional

- **P02-I01 · ORIGINAL · NORMATIVO · CONFIRMADO:** exactitud cromática incumplida en toda la imagen, persistente C01–C03. Regla vinculante del contrato magenta. Bloquea conformidad; no se observó pérdida significativa de lectura a 900 px ni fallo de selección magenta del motor. No se clasifica MAYOR por obligatoriedad sola. Corregir color exacto sería necesario para conformidad; dos correcciones ya consumidas y ninguna transformación adicional del raster autorizada/realizada.
- **P02-I02 · ORIGINAL · NORMATIVO · CONFIRMADO, corregido:** respiraderos sólidos C01, región yelmo (590,240,170,140). Se abrieron en C02 y C03. Efecto: sin superficie interior independiente en C01; no deterioró de forma significativa la identidad heroica. Se conserva dictamen histórico C01.
- **P02-I03 · EXTRACCIÓN · MENOR · CONFIRMADO:** pequeños remaches pierden o estrechan su centro en máscara/render (yelmo y borde izquierdo de rodillera, dentro de las cajas `helmet` y `saddle`). En C03 original hay centros claros; algunos se cierran ya en la máscara real. No se regenera para ocultarlo. A 900 px se mantiene la lectura de armadura y pose; riesgo posterior de superficies muy pequeñas, sin afirmar fallo del colorista. Conservar configuración y revisar esta etapa si el destino exige esos interiores mínimos.
- **P02-O01 · composición:** márgenes superior e inferior estrechos, extremos completos. Observación no vinculante; sin corrección obligatoria por ese objetivo experimental.

No se observaron pérdidas esenciales de silueta, espada, agarres, ojo/fosa, bridas, silla o cascos en las comparaciones de C03. El render presenta pequeñas irregularidades locales de trazo a ampliación, sin cambiar la acción. El cambio magenta → negro corresponde al SVG del motor y no se atribuye como pérdida cromática de extracción.

## Inspección y reproducibilidad

Escala de uso no especificada por el usuario: juicio visual del conjunto declarado a **900 × 900 px**, contrastado con original nativo y ampliaciones; no es un estándar universal. Cajas C03 `(x,y,w,h)` con origen superior izquierdo: yelmo (590,240,170,140), cara del caballo (150,400,225,235), mano/espada (380,200,170,210), riendas/mano (480,530,250,180), silla (465,650,380,270), cascos (140,1130,815,120). Primeras cuatro 3× y últimas dos 2× por vecino próximo. Paneles: original / máscara real / SVG renderizado. Se volvió a vista global antes del dictamen. C01/C02: vista global generada/render y yelmo ampliado; no se atribuye inspección exhaustiva individual de todos los recortes creados.

Motor instalado: `svg_generator.engine.convert_image`, interfaz actual con `_diagnostic`, versión declarada **0.3.0**, `TraceOptions(layer="strokes", ink_mode="magenta")`; resto de opciones en `processing.json`. Sin preprocesado, supresión de textura, edición de máscara, reconstrucción circular de pupilas, sombras ni ajuste de grosor. Dependencias: Python 3.12.0, Pillow 13.0.0, NumPy 2.5.5, SciPy 1.18.1, scikit-image 0.26.0. Render exitoso: Chromium 158.0.8127.89, elemento SVG nativo, escala CSS y viewport 1254 × 1254. La repetición C03 dio máscara y SVG idénticos e informe idéntico excluyendo solo `elapsed_ms`, regla declarada antes de comparar; tiempo repetido 1606,424 ms.

La primera consulta al grafo con proyecto trazoStudio no encontró índice; svg-generator devolvió una ruta de otro checkout y una firma antigua. Se verificaron los archivos actuales del proyecto, sin atribuirles la versión archivada. Un import de Playwright en node_repl falló; el navegador MCP estuvo ocupado inicialmente. El intento Chrome directo falló por proceso GPU y acceso/cache, con logs conservados. Tras liberarse el navegador, Playwright renderizó los tres SVG en contexto aislado P02, cerrado al terminar. Un primer script diagnóstico resolvió mal la raíz y falló antes de extraer; se corrigió solo ese script P02. Ninguno de estos errores consume llamadas de imagen ni demuestra defecto artístico.

**Decisión final:** C03 se ofrece como candidato de revisión con limitaciones explícitas. No se entrega como conforme; no hay aprobación funcional del Owner, promoción RC, aptitud C/A ni certificación VideoScribe. Para continuar corrigiendo o aceptar una excepción contractual se necesita decisión del Owner. Evidencia y originales quedan conservados.
