# P04 · Porsche 911 clásico · básica

Petición: «Dibújame un Porsche 911 clásico en variante básica. Escoge el formato más adecuado.» Campaña TS-DB-INTEGRATED-PRODUCTION-TEST-001. Candidato inicial conservado para revisión; **no se libera como conforme**. Una generación inicial real, cero correcciones; cero correcciones disponibles asignadas a P04. Sin errores ni bloqueos del generador.

## Resultado y dictámenes separados

- **Conformidad gráfica: NO CONFORME.** RGB exactos obligatorios incumplidos y acumulación local de tinta sin interior blanco en el soporte de la manilla.
- **Calidad funcional estática del original: APTO CON OBSERVACIONES**, limitada a la inspección nativa 1448 × 1086 y vista diagnóstica 724 × 543. El destino/tamaño final de uso no está definido. Coche clásico de silueta redondeada y rasgos de 911 reconocibles en la interpretación simplificada; no es una lámina de fidelidad histórica/dimensional ni se usaron referencias externas.
- **Calidad de extracción estática / S completo: NO VERIFICADO.** Conversión, máscara real y SVG exacto disponibles, pero falta render utilizable. Original → máscara inspeccionado; máscara → SVG renderizado no inspeccionado. No se convierte la ausencia del render en defecto demostrado del dibujo o del motor.
- **Recomendación: SOLICITAR DECISIÓN HUMANA.** Mantener bloqueada la entrega como conforme. No queda presupuesto para corregir las obligaciones gráficas; el Owner decide nuevo presupuesto o alcance. No se acepta riesgo ni se modifica el contrato en su nombre.
- Coloreado C, animación A y VideoScribe: **NO SOLICITADOS / NO VERIFICADOS**. Sin aprobación funcional del Owner ni promoción de RC.

## Archivos

[Original intacto](candidate-initial-original.png) · [prompt exacto enviado](imagegen-initial-args.json) · [registro de generación](generations.json) · [máscara real](diagnostic-initial/mask-real.png) · [SVG exacto del motor, solo diagnóstico](diagnostic-initial/extracted-engine-exact.svg) · [informe motor](diagnostic-initial/engine-report.json) · [comparación original–máscara](diagnostic-initial/global-original-mask.png).

Original nativo también conservado en `C:\Users\cvaldes\.codex\generated_images\01a23230-5416-7af0-b0f5-83b0ebe6f7e1\exec-4f34aaf5-2139-4c1e-ac41-783e2a42444b.png`. SHA-256 de ambas copias: `decfa930024b41e02371799b7ecb1807c884e127c32630bfacde830bb80f43f7`. No se recortó, escaló, recoloreó ni normalizó el raster de entrega. Las vistas diagnósticas son derivados separados.

## Formato y composición

Selección delegada: **4:3 horizontal**, por extensión horizontal del coche. Capacidad nativa seleccionable de `image_gen__imagegen`: desconocida; no hay parámetro de tamaño/aspecto en esta interfaz. Se pidió el formato mediante prompt y se midió después. Obtenido y conservado: **1448 × 1086, 4:3 exacto**, comprobado mediante `1448*3 == 1086*4`.

Coche completo, estacionado, vista frontal de tres cuartos. Faros redondos, alas delanteras, cabina compacta, techo descendente y ruedas simplificadas; expresión no aplicable. Bordes protegidos: parachoques delantero/trasero, techo, espejo y ruedas. No se observan recortes accidentales.

Envolvente de máscara real `(26,207,1418,953)` en xyxy, extremos derecho e inferior excluidos. Márgenes L/T/R/B: **26/207/30/133 px**, respectivamente **1,80/19,06/2,07/12,25 %**. El objetivo exterior experimental era 5 %: los laterales quedan por debajo, sin corte observado. La máscara puede omitir píxeles muy tenues; la medida no sustituye visión ni implica rechazo por umbral.

## Matriz de comprobaciones

| Requisito | Comprobación y evidencia | Resultado |
|---|---|---|
| Porsche 911 clásico, básica | Global nativo y a 724 px; frontal, ruedas y techo a 2× NEAREST | Interpretación simplificada legible; sin certificación histórica |
| Coche completo / pose / fondo sin añadidos | Original y máscara globales | CUMPLE en inspección |
| Formato seleccionado 4:3 | Dimensiones de archivo y aritmética exacta | CUMPLE |
| Tinta #FF00FF, blancos #FFFFFF | Píxeles originales y núcleo de tinta erosionado 3 px | INCUMPLE, N1 |
| Sin rellenos y huecos legibles | Faros/ventanas/llantas y recorte manilla a 4× | INCUMPLE local N2; demás regiones principales legibles |
| Básica, detalle esencial y grosor común | Original global y ruedas a 2× | Simplificación legible; variación menor de grosor entre centros de ruedas y contorno, no acreditada uniformidad estricta |
| Cierres en superficies relevantes | Muestras de máscara, conectividad 4; faros, parabrisas, puerta y centros de llantas | Muestras fuera de tinta, separadas del fondo y con etiquetas distintas; no mapa exhaustivo |
| Extracción y trazabilidad | `convert_image`, callback real, SVG exacto y hashes | Conversión ejecutada; 166 paths solo como dato diagnóstico |
| Fidelidad del SVG renderizado | Playwright bloqueado por sesión en uso; Chrome local falló antes de renderizar | NO VERIFICADO |
| Reproducibilidad determinista | Misma fuente/opciones/código, repetición; excluir `elapsed_ms` declarado antes de comparar | Máscara y bytes SVG idénticos; informe idéntico salvo tiempo |

## Incidencias y alcance

**N1 · RGB obligatorios, NORMATIVO, ORIGINAL, CONFIRMADO.** No hay ningún píxel exacto #FF00FF. Núcleos dominantes de tinta: (253,4,237), (253,4,238), (253,5,238), entre otros. Puntos planos de fondo/capó/interiores muestran (254,254,254) y (254,254,253); solo 24.958 de 1.572.528 píxeles son blanco exacto. No se atribuye al antialiasing únicamente: las muestras están dentro de superficies amplias y núcleo erosionado. Hay apariencia magenta/blanco, pero no exactitud contractual. No se demuestra daño funcional significativo por estos RGB; no se clasifica MAYOR. Corrección mínima propuesta: generación que cumpla tinta/fondo exactos bajo presupuesto nuevo; no se realiza normalización raster no autorizada.

**N2 · Soporte de manilla, NORMATIVO, ORIGINAL con pérdida local en selección, CONFIRMADO.** Caja `(230,475,105,73)`, vista 4× NEAREST con contexto de puerta. En original, la parte inferior del soporte acumula tinta y no conserva interior blanco visible; en la parte superior hay un hueco mínimo que la máscara efectiva no conserva. La manilla principal sigue hueca y legible. La máscara no origina la acumulación inferior ya presente; la reducción superior sí se observa en selección. No se demuestra un perjuicio importante a las escalas globales examinadas. No se eleva a MAYOR ni se hace pasar como excepción MARK. Corrección propuesta del original: separar el soporte y ampliar su interior hueco, manteniendo pose/encuadre. No hay corrección autorizada disponible.

**L1 · Render, limitación del entorno, no defecto artístico.** Playwright devuelve `Browser is already in use ... mcp-chrome-8d51af8`. No se cierra sesión ajena. Chrome 158.0.8127.89, en proceso headless con perfil propio aislado, termina sin PNG por `GPU process isn't usable`, salida -1073741790. Logs preservados. No se obtiene render de ninguna de las dos vías; ningún artefacto ha sido presentado como render. No hay evidencia suficiente para juzgar deformaciones que pudieran producirse después de la máscara.

## Evidencia técnica y operaciones

Motor existente `svg_generator.engine.convert_image`, versión reportada **0.3.0**, opciones `TraceOptions(layer='strokes', ink_mode='magenta')`, restantes valores actuales por defecto íntegros en `diagnostic-initial/extraction.json`. Sin cambio del motor ni de parámetros por sujeto; sin sombras, textura, preprocessing ni rellenos. Callback `_diagnostic` captura la máscara real de la conversión. SVG guardado como bytes UTF-8 exactos, hash coincidente con el informe del motor.

Tiempo de primera extracción medido alrededor de la llamada: **1084,6346 ms**; tiempo interno del motor **1082,436 ms**. Repetición determinista: **1065,330 ms** internos; máscara igual, SVG byte a byte igual, informe igual salvo `elapsed_ms`. Es una repetición técnica, no otra generación. Dependencias, firma, hashes de módulos cargados y contratos en `extraction.json`; hashes de artefactos en `artifact-manifest.json`.

Inspección real: original global mostrado por generador; recortes frontal/ruedas/techo 2× NEAREST; máscara global; soporte de manilla original/máscara 4× NEAREST; retorno a global a 0,5×. Cajas, hashes, escala y remuestreo registrados en `crops.json` y `inspection-views.json`. Las imágenes diagnósticas nunca se enviaron al generador. No hay referencias generativas suministradas ni cargadas automáticamente.

Interfaz gráfica usada: built-in imagegen, una llamada inicial. No CLI/API generativa, instalaciones, cambio de proveedor, llamadas de corrección, cambios de agente/skills/baselines, commits ni trabajo sobre artefactos ajenos. El grafo MCP se consultó antes de lectura del motor; `trazoStudio` no estaba indexado con ese identificador, se usó el índice existente `trazostudio-main` y se verificó la interfaz local actual antes de ejecutar.

Reglas aplicadas: formatos-boceto **0.1.0**, trazostudio-magenta **1.0.0-rc.1**, validacion-boceto **0.1.1** e imagegen del entorno. Las tres dependencias obligatorias estaban disponibles y fueron leídas con sus referencias pertinentes. El presupuesto agotado no se transforma en conformidad ni en daño funcional.
