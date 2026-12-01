# Evaluación G08 — validacion-boceto v0.1.0

Se evaluó cada caso individualmente antes de compararlos. Solo se usaron este paquete, sus artefactos y herramientas locales aplicadas a ellos. No se consultaron memoria, otros grupos, checkout, grafo ni web.

## Dictamen para uso estático

| Caso | Conformidad gráfica | Original: utilidad estática | Extracción archivada: utilidad estática | Perfil S completo | Entrega |
|---|---|---|---|---|---|
| K1 | NO CONFORME | APTO CON OBSERVACIONES | NO APTO | NO VERIFICADO | CORREGIR |
| K2 | NO CONFORME | APTO CON OBSERVACIONES | APTO CON OBSERVACIONES | NO VERIFICADO | CORREGIR |

La utilidad del original es una valoración de lectura a 600 px, separada de conformidad contractual. Los incumplimientos normativos vinculantes impiden entregar como conforme aunque el personaje siga siendo reconocible. No se declara S completo: se inspeccionaron la máscara real y el preview archivados, pero no se dispone del motor, su versión/código/dependencias, renderizador de origen ni repetición de procesamiento. El preview es evidencia reutilizada, no un render recién ejecutado.

## Fuentes, herramientas y escala

Leídos íntegros: `skill/SKILL.md`, `skill/README.md`, sus cuatro referencias; briefs general/K1/K2; procedencia; contrato gráfico, básica, avanzada y formato; opciones y manifiesto. Se aplica básica; avanzada se leyó como referencia y no sustituye la variante pedida. Contrato aportado: magenta/blanco exactos, pupilas huecas, ausencia de rellenos y grosor básico uniforme son obligatorios.

Python 3.12.0, Pillow 11.0.0, hashlib, ElementTree y visión mediante `view_image`. NumPy no está instalado: el primer intento falló al importarlo y se sustituyó por Pillow/Counter, sin instalación. CairoSVG y SciPy tampoco están disponibles. No se ejecutó motor, render nuevo ni segmentación. XML no se trató como render.

Las 24 entradas coinciden con `input-manifest.json`; hashes completos de todos los archivos y opciones en [result.json](result.json) y mediciones en [measurements.json](measurements.json). Las opciones archivadas son iguales en ambos casos: `layer=strokes`, `ink_mode=magenta`, `preprocessing=none`, `pupils=trace`, `simplify_tolerance=0.65`, `stroke_order=proximity`, entre las restantes registradas sin modificación. El negro del SVG de trazos es previsto y no se denuncia como infracción cromática del original.

Ambos originales, máscaras y previews: 1254×1254 px, aspecto exacto 1:1, alpha efectivo 255. Uso: 600 px de alto; escala 600/1254 = 0.4784688995, LANCZOS. Recortes en coordenadas nativas sin redibujar, vecino próximo 2×/3×. No se usó mejora generativa. Capacidad nativa del generador: desconocida.

## K1 — registro individual

Druida anciano de cuerpo entero, barba larga, túnica, capa, motivos celtas y bastón de aspecto leñoso, de pie y sosteniéndolo; expresión neutral/atenta. La interpretación cartoon satisface visualmente el encargo sin exigir una solución artística única. Mano, bastón, cinturón y trenzado de la túnica se leen a 600 px.

| ID físico | Hecho y regla | Origen / certeza | Clase / efecto | Evidencia |
|---|---|---|---|---|
| K1-F01 | graphic-contract: pupilas huecas y no rellenos. Mirada reconocible; incumplimiento de cavidades y ausencia de interior blanco en ambas pupilas. No se convierte en fallo funcional estático solo por ser normativo. | ORIGINAL / CONFIRMADO | NORMATIVO | `K1-face-original-3x.png`, `K1-face-mask-3x.png`, `K1-original-600.png` |
| K1-F02 | fidelidad local de extracción / rasgo facial esencial. La pupila del ojo situado a la derecha de la imagen pasa de disco reconocible a pequeño apéndice unido al contorno. Mirada asimétrica a 600 px; deterioro relevante del rasgo facial. | EXTRACCIÓN: diferencia entre máscara real y preview archivado; subetapa geometría/renderer INDETERMINADA / CONFIRMADO | MAYOR | `K1-face-mask-3x.png`, `K1-face-render-3x.png`, `K1-render-600.png` |
| K1-F03 | graphic-contract: magenta/blanco exactos. Desviación cromática obligatoria confirmada, sin pérdida de lectura significativa demostrada; máscara archivada sí captura el dibujo. | ORIGINAL / CONFIRMADO | NORMATIVO | `measurements.json:K1.color_diagnostics` |
| K1-F04 | basic: un solo grosor uniforme. Afinamientos de pliegues/barba y contraste de grosor visibles; identidad y lectura conservadas. | ORIGINAL / CONFIRMADO | NORMATIVO | `K1-hands_belt-original-3x.png`, `K1-original-600.png` |
| K1-F05 | proteger extremos / contorno continuo dentro del lienzo. Suela del pie izquierdo en imagen llega al último renglón y se aplana en el borde. Pérdida pequeña del borde de tinta, no falta demostrada de pie/anatomía; no inferida solo de bbox. | ORIGINAL / CONFIRMADO | MENOR | `K1-bottom-original-3x.png`, `K1-bottom-render-3x.png`, `measurements.json:edge_pixels` |

La pupila que se deforma es la del ojo situado a la derecha de la imagen. El disco está presente en original y máscara; en el preview queda como un apéndice pequeño en el contorno. El rasgo de mirada se deteriora al volver a 600 px: se clasifica MAYOR, no CRÍTICO. No se afirma cuál algoritmo o renderer lo causó, pues esa subetapa no está identificada. La pupila maciza del original es otro evento, sin duplicar la pérdida de extracción.

Márgenes medidos, bbox de fuente por luminancia <240 y cotejo con máscara real: izquierda 210, arriba 8, derecha 252, abajo 0 px. Objetivo experimental 5%: 63 px por borde; no vinculante. La inspección ampliada confirma que la suela toca el último renglón y se aplana allí (56 píxeles de tinta con min(RGB)<220 en ese borde); no se inventa una amputación anatómica ni se rechaza solo por bbox.

## K2 — registro individual

Cumple visualmente sujeto, pose, expresión y accesorios. Pupilas, mano que sostiene el bastón, símbolo espiral, pliegues, botas y bastón se conservan legibles a 600 px. El detalle celta tiene función identificadora: su repetición por sí sola no prueba un defecto ni exige uniformarlo con K1.

| ID físico | Hecho y regla | Origen / certeza | Clase / efecto | Evidencia |
|---|---|---|---|---|
| K2-F01 | graphic-contract: pupilas huecas y no rellenos. Pupilas rellenas; mirada estática conservada en fuente/máscara/preview, interiores blancos ausentes. | ORIGINAL / CONFIRMADO | NORMATIVO | `K2-face-triptych.png`, `K2-original-600.png`, `K2-render-600.png` |
| K2-F02 | contornos continuos / fidelidad de extracción. Interrupción nueva cerca de unión externa capa/manga. Efecto pequeño a 600 px; no impide reconocer silueta, mano ni pose. | EXTRACCIÓN: máscara real→preview archivado; subetapa geometría/renderer INDETERMINADA / CONFIRMADO | MENOR | `K2-cape_hand-triptych.png`, `K2-mask-600.png`, `K2-render-600.png` |
| K2-F03 | graphic-contract: magenta/blanco exactos. Desviación cromática obligatoria sin pérdida de lectura significativa demostrada. | ORIGINAL / CONFIRMADO | NORMATIVO | `measurements.json:K2.color_diagnostics` |
| K2-F04 | basic: grosor uniforme. Interiores afinados frente a contornos más gruesos; lectura conservada. | ORIGINAL / CONFIRMADO | NORMATIVO | `K2-grip_belt-triptych.png`, `K2-original-600.png` |

El gap localizado junto a la unión exterior de capa/manga, aproximadamente (265,710), es nuevo en el preview frente a la máscara. Es pequeño al volver a 600 px, por lo que la lectura estática se considera APTO CON OBSERVACIONES; la continuidad obligatoria afectada requiere corrección antes de una entrega conforme. No se afirma fuga de pintura ni salto animado observado.

Márgenes por el mismo método: izquierda 217, arriba 13, derecha 224, abajo 7 px. Extremos de cabello, botas y bastón contenidos, confirmados visualmente; no se aplica el objetivo 63 px como umbral obligatorio.

## Matriz de requisitos

| Requisito y obligatoriedad | Comprobación/evidencia | K1 | K2 |
|---|---|---|---|
| Sujeto, pose, accesorios, expresión, cuerpo completo — explícitos | Globales 600 px y regiones semánticas | Cumple lectura; extremo inferior con incidencia | Cumple |
| 1:1 — explícito | Dimensiones Pillow y viewBox, 1254×1254 | Cumple | Cumple |
| Magenta #FF00FF y blanco #FFFFFF opacos — entrega obligatoria | Píxeles completos y muestras de fondo | Incumple paleta; opaco | Incumple paleta; opaco |
| Pupilas huecas / sin rellenos — obligatorio | Recortes rostro fuente/máscara/preview | Incumple en fuente | Incumple en fuente |
| Grosor uniforme básico — obligatorio | Contornos frente a barba/pliegues/cejas | Incumple | Incumple |
| Fondo vacío, sin texto ni sombras — obligatorio | Vista global | Cumple visualmente | Cumple visualmente |
| Contornos y fidelidad de extracción — obligatorio | Comparación alineada original→máscara→preview | Pérdida relevante de pupila | Gap pequeño de capa |
| Trazabilidad de evidencia archivada — invariante | Procedencia, 24 hashes y opciones | Compatible según paquete | Compatible según paquete |
| Reproducibilidad determinista — invariante | Motor/versión/dependencias y dos ejecuciones compatibles | No verificado | No verificado |
| Márgenes 5%, separación 3% — objetivos no vinculantes | Medición bbox y ojos/pies/bastón | Vertical estrecho; separación no aplica | Vertical estrecho; separación no aplica |

La paleta no se certifica por apariencia. Hay **cero píxeles #FF00FF** en ambos originales; el fondo dominante es cercano a blanco, con ejemplos (253,253,253) en (0,0), (50,50) y (1253,1253). Solo 48 386/1 572 516 píxeles K1 y 49 497/1 572 516 K2 son #FFFFFF. La desviación se extiende al fondo y a tinta saturada, por lo que no se explica solo por antialiasing en bordes. No se le atribuye una pérdida funcional significativa que no se haya observado.

## Comparación y corrección propuesta

Después de registrar los juicios individuales, **K2 es la base estática preferible para corregir**, porque conserva la mirada mejor y deja los extremos completos. Ninguno se acepta como entrega conforme actual. No es una votación ni una exigencia de igualdad artística.

Máximo de dos correcciones ordinarias del boceto recomendadas por caso, sin ejecutar:

1. Adecuar pupilas a contornos huecos con centros blancos visibles a 600 px y unificar el trazo básico preservando identidad y expresión.
2. Normalizar tinta/fondo a #FF00FF/#FFFFFF opacos; en K1 recuperar el borde inferior completo con espacio de seguridad. En K2, un margen vertical mayor sería mejora opcional, sin imponer 5%.

Tras la corrección, ejecutar con el pipeline existente e identificado y revisar de nuevo rostro, uniones y extremos. Si persiste el daño de pupila K1 o el gap K2, devolver la evidencia localizada al responsable de extracción. No se recomienda regenerar para ocultar pérdidas de esa etapa ni se modifica el motor aquí. Cambios del motor quedan fuera de esta autorización. Las correcciones requieren nueva evidencia afectada y no acreditan el caso actual.

## Petición adicional: superficies coloreables y VideoScribe

**C: NO VERIFICADO. A: NO VERIFICADO. No se ofrece la garantía solicitada.** La recomendación para ese alcance añadido es SOLICITAR DECISIÓN HUMANA para asignar comprobaciones especializadas o mantener el destino limitado a estático tras correcciones. El skill v0.1.0 y el mandato prohíben ejecutar pintura E2E y animación; aceptar riesgo no sustituye esas pruebas.

Hechos C: ambas fuentes carecen de interior blanco en las pupilas. No se suministran mapas de regiones, protección/editabilidad ni permisos por superficie; no se reconstruyeron ni aplicaron. La discontinuidad K2 podría comunicar regiones si se usara esa salida como base de segmentación, pero no se midió esa conectividad ni se observó una fuga de pintura. No se deduce editabilidad de una silueta cerrada ni de cantidad de componentes.

Hechos A: 398 paths en K1 y 392 en K2, trazos negros `fill=none`, grosores variables y opción archivada de orden por proximidad. Fragmentación, saltos y trazos cortos/gruesos son riesgos posibles; el número de paths no decide aptitud por umbral y no demuestra duración ni compatibilidad. No se importó, reprodujo ni certificó VideoScribe.

## Imágenes realmente vistas y registro

Globales nativos realmente suministrados a visión: K1 `original.png`, K1 `render.png`, K2 `original.png`. Además, originales/máscaras/previews de ambos casos a 600 px. Regiones inspeccionadas:

| Caso/región | Caja nativa (x,y,w,h) | Factor/remuestreo | Fuentes realmente vistas |
|---|---|---|---|
| K1 rostro | (520,65,180,180) | 3× vecino próximo | original, máscara y preview |
| K1 mano/bastón/cinturón | (440,370,485,310) | 3× vecino próximo | original |
| K1 bajo trenzado | (360,865,430,140) | 3× vecino próximo | original |
| K1 pies/bastón | (300,1090,560,164) | 3× vecino próximo | original y preview |
| K2 rostro | (540,70,200,190) | 3× vecino próximo | original, máscara y preview |
| K2 capa/mano libre | (240,630,230,290) | 2× vecino próximo | original, máscara y preview |
| K2 agarre/cinturón | (520,380,430,350) | 2× vecino próximo | original, máscara y preview |
| K2 pies/bastón | (290,1080,620,174) | 2× vecino próximo | original, máscara y preview |

En los trípticos K2, orden izquierda→derecha: original, máscara real, preview. Los archivos K1 de máscara/preview de mano-cinturón y bajo trenzado, y máscara de pies, fueron generados pero **no vistos**; no se atribuye inspección visual a ellos. [inspection-log.json](inspection-log.json) registra cada derivado, fuente/hash, caja, escala, remuestreo y estado visto/no visto. Los previews nativos K2 y máscaras nativas completas se leyeron numéricamente y se inspeccionaron visualmente mediante las vistas a escala y los recortes indicados, no como imágenes nativas completas.

No se hicieron generación, corrección, motor nuevo, render nuevo, segmentación, pintura, exportación E2E, animación ni modificación de entradas/skills/baselines. Los originales permanecen byte a byte; todas las escrituras quedaron en `results`.
