# P01 — Ratón cosmonauta simpático, básica

Candidato preferido para revisión: `candidate-02-original.png`, **1254 × 1254, 1:1**, sin adaptación de lienzo. Los dos originales del proveedor y sus copias permanecen intactos; `original-preservation.json` confirma igualdad byte a byte. El boceto se ha creado; **no se libera como gráficamente conforme**.

| Candidato | Conformidad gráfica | Original estático | Extracción estática | Recomendación | Extracción |
| --- | --- | --- | --- | --- | --- |
| 01, inicial | NO CONFORME | APTO CON OBSERVACIONES | APTO CON OBSERVACIONES | SOLICITAR DECISIÓN HUMANA | 931.628 ms |
| 02, corrección | NO CONFORME | APTO CON OBSERVACIONES | APTO CON OBSERVACIONES | SOLICITAR DECISIÓN HUMANA | 931.371 ms |

Alcance de aptitud: lectura estática del sujeto/gesto y fidelidad local en las vistas examinadas. No se convierte la aptitud estática en conformidad gráfica. No hubo bloqueos ni errores del proveedor. Consumo real: **1 inicial + 1 corrección = 2 llamadas**, 2 imágenes; quedan **3 correcciones compartidas**, con 1 posible corrección de P01 sin consumir. Una corrección dirigida volvió a producir el mismo desajuste cromático nativo; no repetí una edición equivalente sin evidencia de eficacia, no normalicé el raster ni cambié de proveedor/modo. El presupuesto no se declara agotado.

Brief y planificación: cuerpo completo, saludo sencillo, sonrisa cerrada, orejas redondas, hocico y cola, casco y traje sencillo, sin escenario. Simplificación básica con formas separadas, huecos grandes, sin rellenos. Pose y expresión fueron resueltas autónomamente. Sin referencias externas; la única imagen usada en la corrección fue el candidato 01 como objetivo de edición. No se suministró tamaño final de uso: se inspeccionó el raster nativo y una vista global a 627 px de lado, sin convertir esa escala en estándar de producto.

Contratos leídos y actuales: formatos-boceto 0.1.0, trazostudio-magenta 1.0.0-rc.1, validacion-boceto 0.1.1; referencias pertinentes registradas con hashes. imagegen se usó en modo integrado. La interfaz expuesta no incluye selector nativo de dimensiones/aspecto, por lo que su capacidad nativa previa era desconocida. El formato obtenido se midió; las dimensiones no se infieren del prompt.

| Requisito | Comprobación y evidencia | Resultado |
| --- | --- | --- |
| Ratón cosmonauta simpático | Originales, global-comparison; orejas, hocico, cola, traje, saludo y sonrisa | CUMPLE |
| Básica, simplificación | Vistas globales; detalle esencial sin decoraciones ni escenario | CUMPLE |
| Grosor común de básica | Rostro 2× y stroke-profiles; bigote superior 10 px frente a casco/panel 14 px en 02 | INCUMPLE, NORMATIVO |
| 1:1 predeterminado | measurements: 1254=1254 | CUMPLE |
| Cuerpo completo y extremos | Globales y bbox; no corte observado | CUMPLE |
| Margen experimental 5% | L/T/R/B de 01: 92/12/211/11 px; 02: 93/23/214/11 px | Objetivo no logrado arriba/abajo; observación, no umbral universal |
| Tinta #FF00FF y superficies #FFFFFF | Lectura de píxeles y núcleos erosionados | INCUMPLE, NORMATIVO |
| Pupilas/nariz huecas, sin masas sólidas | Rostro 2×, máscara real, muestras de conectividad | CUMPLE en geometría; blanco RGB exacto incumplido |
| Superficies relevantes separadas | Pupilas, nariz, panel, guante y banda de cola muestreados, surface-samples | CUMPLE en muestras; sin certificación C |
| Extracción y render | Motor 0.3.0, TraceOptions reales, máscara callback, SVG exacto y Chromium | Ejecutado; APTO CON OBSERVACIONES |
| Reproducibilidad seleccionada | Misma fuente/configuración: máscara igual, SVG bytes igual, informe igual salvo elapsed_ms preexcluido | Verificada en 02 |
| Coloreado, animación y VideoScribe | Fuera del mandato | NO SOLICITADOS / NO VERIFICADOS; NO CERTIFICADO |

Incidencias separadas:

- **P01-COLOR** — ORIGINAL, CONFIRMADO, NORMATIVO, vinculante. Ningún píxel #FF00FF en ninguno de los candidatos. En 02 el color más frecuente del núcleo de tinta es (252,2,230); el píxel de fondo (0,0) es (253,253,253), y solo 26 836 de 1 572 516 píxeles son blanco exacto. No son únicamente bordes suavizados. La lectura y la selección tolerante del motor funcionan en este caso; no se demuestra deterioro estático significativo por el color. Bloquea conformidad estricta sin convertirlo en MAYOR.
- **P01-WIDTH** — ORIGINAL, CONFIRMADO, NORMATIVO, vinculante a básica. Bigotes visiblemente más finos que casco/panel; los perfiles locales acompañan el juicio visual, sin imponer tolerancia universal. No se observa pérdida de expresión o identidad en las escalas examinadas.
- **P01-EXTRACT** — EXTRACCIÓN, CONFIRMADO, MENOR. El render introduce pequeños ángulos/ramificaciones en mejillas y mechón frente a máscara/original. Las pupilas y nariz mantienen interior; la sonrisa y la silueta siguen legibles. No se regeneró el dibujo para ocultar el cambio del motor.
- **P01-FRAME** — Observación compositiva: márgenes superior/inferior estrechos, extremos íntegros. No se utilizó el objetivo experimental de 5% como umbral de rechazo.

Evidencia: cada carpeta `candidate-XX-diagnostic` contiene máscara real PNG y NPY, informe íntegro del motor, configuración/dependencias y hashes, `extracted-engine-exact.svg`, render, mediciones, muestras y recortes alineados. Orden de láminas: original → máscara real → render. Recortes (x,y,w,h), 2× vecino próximo: rostro (390,290,460,270), cola/guante (80,735,380,335), guante elevado (810,500,240,310). Global 0.5× vecino próximo y retorno a global antes del dictamen.

Motor sin cambios: `convert_image`, capa strokes, ink_mode magenta y demás opciones por defecto reales, conservadas completas en extraction.json. Render Chromium **158.0.8127.89**, viewport 1254×1254, DPR1, raíz SVG (0,0,1254,1254), contexto aislado cerrado tras captura. El negro del SVG es la salida prevista del motor. El tiempo de extracción no incluye generación ni render. Los hashes permiten reutilizar esta evidencia bajo las mismas fuentes/configuración/dependencias.

Limitaciones y autocorrección diagnóstica: no se instalaron renderizadores. Los intentos CLI de Chrome no produjeron imagen (uno terminó -2147483645); el render se completó con el navegador existente mediante Playwright. La primera escritura de SVG diagnóstico traducía finales de línea en Windows; se conservó el archivo y se guardó otro con los bytes UTF-8 exactos, cuyo hash coincide con el informe del motor, sin cambiar geometría. Se renderizó esa versión exacta y la repetición final confirmó igualdad. La primera evidencia de comparación fallida de bytes también permanece conservada. Una muestra inicial de cola caía en el hueco exterior; la muestra final (117,900) corresponde a la banda interior, sin alterar imagen ni máscara.

Prompts exactos enviados: `prompt-initial-sent.txt`, `prompt-correction-01-sent.txt`. Registro: `generations.json`, `tool-operations.json`. Datos para galería: `gallery-data.json`, con cada resultado separado. Los SVG son diagnósticos; el boceto entregable es el raster. No se emitió aprobación funcional del Owner, promoción RC, coloreado, animación ni certificación VideoScribe. Para liberar bajo el contrato actual hace falta resolver las obligaciones gráficas; una eventual aceptación de riesgo del Owner conservaría estos dictámenes.
