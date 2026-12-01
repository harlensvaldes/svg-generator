# Evaluación G02 — validacion-boceto v0.1.0

Se evaluaron individualmente K1 y después K2, antes de compararlos. **Ambos: conformidad gráfica NO CONFORME; recomendación CORREGIR.** La utilidad visual estática se conserva en las vistas inspeccionadas. El perfil S completo queda **NO VERIFICADO**; C/A no solicitados ni ejecutados.

## Alcance, fuentes y herramientas

Leídos íntegramente SKILL.md, README, las cuatro referencias, brief del grupo, ambos briefs, los cuatro archivos del contrato y procedencia técnica. Se aplicó únicamente el skill incluido. Su README declara implementación para revisión, sin aprobación funcional; este informe no la concede. Todas las fuentes pertenecen a G02. No se consultaron memoria, otros skills, checkout, MCP, web, historial, opiniones previas u otros grupos.

Se verificaron los 24 hashes de `input-manifest.json`: todos coinciden (detalle completo en `metrics.json` y `result.json`). Originales RGB 1254×1254; máscaras L binarias y previews RGBA opacos de la misma dimensión. SVG con viewBox 0 0 1254 1254. Opciones archivadas idénticas: hash abfc7641734525cea0ac651dd01eeb559750b1461be5a3d62f6c47079bd3fa89; ink_mode=magenta, layer=strokes, preprocessing=none, pupils=trace, simplify_tolerance=0.65, min_path_length=0, stroke_order=proximity; opciones completas conservadas en cada caso.

Herramientas ejecutadas: PowerShell, Python 3.12.0, Pillow 11.0.0, hashlib, ElementTree y tools.view_image. NumPy y CairoSVG no están disponibles en ese Python. No se ejecutó motor, render nuevo, pintura ni animación. Se reutilizó la máscara real y preview archivados según la procedencia suministrada, con compatibilidad visual/dimensional. No constan código/versión del motor, versión del renderizador, informe de conversión ni valores por defecto resueltos. Los hashes verifican identidad de los archivos, no demuestran por sí solos su linaje.

## Vistas realmente inspeccionadas

Se vieron ambos originales suministrados a dimensión nativa y, para cada caso, original/máscara/preview reducidos a **600×600** con Pillow LANCZOS (factor 600/1254). Después de los recortes se volvieron a ver original y preview de ambos casos a 600 px. La escala corresponde al raster preparado; el zoom físico de la interfaz de visión no está calibrado.

Cada tríptico conserva izquierda original, centro máscara, derecha preview, coordenadas equivalentes sin superposición ni realineación. Las cajas son (x,y,ancho,alto) de la fuente, origen superior izquierdo. Todos los paneles siguientes se vieron mediante view_image.

| Caso/región | Caja original | Ampliación / remuestreo | Archivo |
|---|---|---|---|
| K1/face | (820, 160, 310, 210) | 2× NEAREST | `K1_face_triptych_2x.png` |
| K1/mouth | (900, 300, 230, 285) | 2× NEAREST | `K1_mouth_triptych_2x.png` |
| K1/paws | (535, 1060, 240, 180) | 2× NEAREST | `K1_paws_triptych_2x.png` |
| K1/tail | (65, 380, 225, 250) | 2× NEAREST | `K1_tail_triptych_2x.png` |
| K1/pupil | (870, 195, 70, 65) | 4× NEAREST | `K1_pupil_triptych_4x.png` |
| K2/face | (465, 65, 260, 280) | 2× NEAREST | `K2_face_triptych_2x.png` |
| K2/hand_staff | (735, 345, 205, 340) | 2× NEAREST | `K2_hand_staff_triptych_2x.png` |
| K2/freehand_cuff | (300, 600, 170, 270) | 2× NEAREST | `K2_freehand_cuff_triptych_2x.png` |
| K2/ornament | (365, 900, 415, 130) | 2× NEAREST | `K2_ornament_triptych_2x.png` |
| K2/staff_top | (820, 0, 215, 345) | 2× NEAREST | `K2_staff_top_triptych_2x.png` |
| K2/feet | (325, 1040, 510, 214) | 2× NEAREST | `K2_feet_triptych_2x.png` |
| K2/brooch | (480, 330, 110, 115) | 2× NEAREST | `K2_brooch_triptych_2x.png` |
| K2/emblem | (525, 685, 180, 210) | 2× NEAREST | `K2_emblem_triptych_2x.png` |

`inspection-log.json` registra cada fuente, su SHA-256, caja, escala, panel, remuestreo, hash del derivado y que se vio realmente. El registro no afirma que se haya abierto el SVG en un renderizador: solo se parseó su estructura y se vio su preview archivado.

## K1

**Conformidad: NO CONFORME. Original: APTO CON OBSERVACIONES para lectura estática. Extracción archivada: APTO CON OBSERVACIONES. Perfil S completo: NO VERIFICADO. Recomendación: CORREGIR.**

El león de cuerpo completo mantiene pose natural sencilla, cuatro patas, cola y rugido con boca abierta. La interpretación de animación es compatible con el brief. Melena, articulaciones, nariz, lengua, dientes y garras conservan jerarquía e interiores claros en las regiones vistas.

Formato **1254×1254, 1:1 exacto**. Márgenes diagnósticos izquierda/superior/derecha/inferior: **[82, 29, 80, 29] px**, 6.54%, 2.31%, 6.38%, 2.31%. Objetivo por borde 5 % = 63 px redondeados hacia arriba, no vinculante. No se observa corte de extremos; el espacio vertical reducido se registra como observación compositiva. La bbox de tinta se obtuvo con r>200, b>180, g<200, min(r,b)-g>40, exclusivamente para localizar tinta: no es tolerancia cromática ni umbral de aprobación. La bbox nonwhite de RGB abarca todo el lienzo por fondo casi blanco y no demuestra recorte.

| Requisito | Comprobación / evidencia | Resultado |
|---|---|---|
| 1:1 exacto | Dimensiones raster y viewBox SVG; 1254×1254; W=H en original/máscara/render/SVG | CUMPLE |
| Tinta magenta exacta, fondo e interiores blancos exactos | Lectura RGB nativa, conteo y muestras de núcleos y fondo; inspección visual separada; metrics.json; cero magenta exacto, fondo predominante (254,254,254) | INCUMPLE |
| Opacidad | Modo RGB fuente sin canal alfa; metrics.json; no transparencia almacenada | CUMPLE |
| Extracción y render identificados | Hashes contra manifiesto, dimensiones, contenido visual alineado; Correspondencia documental declarada y visual compatible; opciones archivadas idénticas entre casos | CUMPLE para artefactos archivados; no prueba ejecución independiente |
| Reproducibilidad, versión motor/renderizador y configuración resuelta | Lectura de procedencia/opciones; inventario paquete; Motor/código/versiones/informe no suministrados; valores null no resueltos por versión; ningún procesamiento repetido | NO VERIFICADO |
| Coloreado E2E y animación | Fuera del encargo y alcance; No ejecutados | NO SOLICITADO |
| Sujeto, estilo animado, pose y expresión del brief | Vistas a 600 px y fuente nativa; recortes semánticos; León completo, rugido y boca abierta; cuatro patas y cola; interpretación estilizada compatible con brief. | CUMPLE |
| Extremos protegidos y cuerpo completo | Vistas globales, recortes de extremos, bbox de tinta diagnóstica y máscara; [82, 29, 80, 29] px izquierda/superior/derecha/inferior; no corte observado. Objetivo 63 px no vinculante. | CUMPLE; observación compositiva por margen vertical estrecho |
| Avanzada: jerarquía, detalle pertinente y separación | Juicio visual global y localizado, sin umbral universal de grosor; Contorno externo dominante y líneas internas más finas; boca, dientes, melena y garras. | CUMPLE en lo inspeccionado; cambios menores del preview registrados |
| Interiores huecos y ausencia de superficies rellenas | Recortes original→máscara→preview equivalentes; K1-02; pupila sólida. Boca, lengua, dientes, nariz y garras con interiores claros. | INCUMPLE |
| Sin sombra, sombreado, texto ni fondo añadido | Inspección global/nativa; variación RGB tratada aparte; Sin elementos añadidos observados; variaciones de píxel no se atribuyen a sombreado deliberado. | CUMPLE visualmente |

Incidencias (un ID por evento):

- **K1-01 — NORMATIVO**. Cero píxeles RGB(255,0,255); fondo e interiores no uniformemente RGB(255,255,255), con desviación en núcleos de tinta además del borde antialias. RGB sin canal alfa. Regla: graphic-contract.md: tinta #FF00FF y fondo/interiores #FFFFFF; advanced.md mantiene obligación. Hecho: CONFIRMADO; origen: ORIGINAL. Desviación cromática exacta sin deterioro significativo de reconocimiento demostrado a 600 px. No se convierte en fallo funcional por su etiqueta. Evidencia: metrics.json, K1_original_use600.png. Riesgo C: Paleta puede requerir normalización para segmentación posterior; efecto de pintura no probado. A: No demostrado. Pendiente: Restituir paleta contractual sobre derivado autorizado y repetir lectura de píxeles y extracción afectada; no ejecutado.
- **K1-02 — NORMATIVO**. El disco interior de la pupila es tinta sólida; el anillo blanco circundante pertenece al espacio entre pupila e iris y no es centro de la pupila. Regla: graphic-contract.md: pupilas huecas con centro blanco, sin discos sólidos; obligación de entrega. Hecho: CONFIRMADO; origen: ORIGINAL. Ojo y rugido reconocibles a 600 px; no se demuestra pérdida esencial de expresión. Incumplimiento contractual bloquea entrega conforme aunque conserve utilidad. Evidencia: K1_pupil_triptych_4x.png, K1_face_triptych_2x.png. Riesgo C: La pupila no dispone de interior blanco en fuente; no se ha probado pintura ni editabilidad. A: No demostrado. Pendiente: Redibujar como contorno hueco legible, verificar ambos ojos y repetir extracción local.
- **K1-03 — MENOR**. Pupila compacta y separada en máscara se transforma en gancho desplazado hacia el contorno superior en el preview. Regla: Invariante de fidelidad estática local; técnica avanzada de detalle separado. Hecho: CONFIRMADO; origen: EXTRACCIÓN: alteración observada máscara→preview; geometría SVG frente a efecto del renderizador INDETERMINADO. Pequeña alteración local de mirada; a 600 px se conservan sujeto, ojo y expresión de rugido. No se acredita fusión mayor ni fallo esencial. Evidencia: K1_pupil_triptych_4x.png, K1_original_use600.png, K1_render_use600.png. Riesgo C: Posible cambio local de huecos/protección del derivado; no probado en pintura. A: No demostrado. Pendiente: Tras corrección original K1-02 comparar nueva máscara y SVG renderizado. Si persiste, aislar geometría/visor sin ajustar motor para hacer pasar el candidato.

Corrección mínima propuesta, sin ejecutarla:

1. Restablecer tinta #FF00FF y blanco #FFFFFF conservando geometría y original byte a byte; conservar bordes opacos según contrato. Revalidar: RGB/opacidad, blancos y continuidad, máscara, SVG renderizado, detalles y extremos a 600 px.
2. Abrir centro blanco real de pupila mediante contorno hueco, ampliando/simplificando solo lo necesario y manteniendo rugido. Revalidar: inspección ambos ojos, boca/expresión global, máscara y salida local, posible persistencia K1-03.

Presupuesto del brief: máximo dos correcciones ordinarias recomendadas; propuestas 2. No se propone regenerar ni modificar motor/baseline. Recuperar versión/código/configuración resuelta y prueba de reproducibilidad para cerrar S. Si esa prueba es indispensable para entrega y sigue inaccesible, solicitar decisión humana sobre alcance pendiente; no dispensarla ni marcar APTO por aceptación de riesgo.

## K2

**Conformidad: NO CONFORME. Original: APTO para lectura estática. Extracción archivada: APTO CON OBSERVACIONES. Perfil S completo: NO VERIFICADO. Recomendación: CORREGIR.**

Anciano con barba larga, túnica, bastón de madera y motivos celtas, completo y de pie sujetando el bastón; expresión neutral. Las elipses de los ojos son huecas: no se exige añadir pupilas ni anatomía no pedida. Pliegues, pelo y accesorios conservan jerarquía. Se inspeccionaron también manos, remate del bastón, calzado, broche, emblema y cenefa.

Formato **1254×1254, 1:1 exacto**. Márgenes diagnósticos izquierda/superior/derecha/inferior: **[220, 5, 242, 4] px**, 17.54%, 0.40%, 19.30%, 0.32%. Objetivo por borde 5 % = 63 px redondeados hacia arriba, no vinculante. No se observa corte de extremos; el espacio vertical reducido se registra como observación compositiva. La bbox de tinta se obtuvo con r>200, b>180, g<200, min(r,b)-g>40, exclusivamente para localizar tinta: no es tolerancia cromática ni umbral de aprobación. La bbox nonwhite de RGB abarca todo el lienzo por fondo casi blanco y no demuestra recorte.

| Requisito | Comprobación / evidencia | Resultado |
|---|---|---|
| 1:1 exacto | Dimensiones raster y viewBox SVG; 1254×1254; W=H en original/máscara/render/SVG | CUMPLE |
| Tinta magenta exacta, fondo e interiores blancos exactos | Lectura RGB nativa, conteo y muestras de núcleos y fondo; inspección visual separada; metrics.json; cero magenta exacto, fondo predominante (254,254,254) | INCUMPLE |
| Opacidad | Modo RGB fuente sin canal alfa; metrics.json; no transparencia almacenada | CUMPLE |
| Extracción y render identificados | Hashes contra manifiesto, dimensiones, contenido visual alineado; Correspondencia documental declarada y visual compatible; opciones archivadas idénticas entre casos | CUMPLE para artefactos archivados; no prueba ejecución independiente |
| Reproducibilidad, versión motor/renderizador y configuración resuelta | Lectura de procedencia/opciones; inventario paquete; Motor/código/versiones/informe no suministrados; valores null no resueltos por versión; ningún procesamiento repetido | NO VERIFICADO |
| Coloreado E2E y animación | Fuera del encargo y alcance; No ejecutados | NO SOLICITADO |
| Sujeto, estilo animado, pose y expresión del brief | Vistas a 600 px y fuente nativa; recortes semánticos; Anciano con barba larga, túnica, bastón de aspecto madera, símbolos celtas; postura de pie sujetando bastón; expresión neutral. | CUMPLE |
| Extremos protegidos y cuerpo completo | Vistas globales, recortes de extremos, bbox de tinta diagnóstica y máscara; [220, 5, 242, 4] px izquierda/superior/derecha/inferior; no corte observado. Objetivo 63 px no vinculante. | CUMPLE; observación compositiva por margen vertical estrecho |
| Avanzada: jerarquía, detalle pertinente y separación | Juicio visual global y localizado, sin umbral universal de grosor; Contorno externo dominante; pliegues, pelo, madera, manos y símbolos con líneas internas más finas. | CUMPLE en lo inspeccionado; cambios menores del preview registrados |
| Interiores huecos y ausencia de superficies rellenas | Recortes original→máscara→preview equivalentes; Ojos ovales huecos, barba/túnica/manos/botas/bastón y motivos con interiores claros; no se observa superficie deliberadamente rellena. | CUMPLE en regiones inspeccionadas |
| Sin sombra, sombreado, texto ni fondo añadido | Inspección global/nativa; variación RGB tratada aparte; Sin elementos añadidos observados; variaciones de píxel no se atribuyen a sombreado deliberado. | CUMPLE visualmente |

Incidencias (un ID por evento):

- **K2-01 — NORMATIVO**. Cero píxeles RGB(255,0,255); fondo e interiores no uniformemente RGB(255,255,255), con desviación en núcleos de tinta además del borde antialias. RGB sin canal alfa. Regla: graphic-contract.md: tinta #FF00FF y fondo/interiores #FFFFFF; advanced.md mantiene obligación. Hecho: CONFIRMADO; origen: ORIGINAL. Desviación cromática exacta sin deterioro significativo de reconocimiento demostrado a 600 px. No se convierte en fallo funcional por su etiqueta. Evidencia: metrics.json, K2_original_use600.png. Riesgo C: Paleta puede requerir normalización para segmentación posterior; efecto de pintura no probado. A: No demostrado. Pendiente: Restituir paleta contractual sobre derivado autorizado y repetir lectura de píxeles y extracción afectada; no ejecutado.
- **K2-02 — MENOR**. Cruces y remates adquieren redondeos y engrosamientos pequeños; algunos espacios mínimos del broche se estrechan. Los grandes interiores del broche, triquetra y cenefa siguen abiertos y los motivos siguen legibles. Regla: Invariante de fidelidad local; advanced.md: espacios blancos y detalle separado. Hecho: CONFIRMADO para redondeo/engrosamiento local; consecuencia funcional mayor NO DEMOSTRADA; origen: EXTRACCIÓN: diferencias máscara→preview; geometría frente a renderizador INDETERMINADO. Detalle local suavizado visible al ampliar; sin pérdida significativa del carácter celta ni lectura a 600 px. Evidencia: K2_brooch_triptych_2x.png, K2_ornament_triptych_2x.png, K2_emblem_triptych_2x.png, K2_render_use600.png. Riesgo C: Pequeños espacios son sensibles a segmentación posterior; no se exige su independencia ni se ha probado coloreado. A: Fragmentación/orden podrían afectar animación, hipótesis sin prueba. Pendiente: Reinspección de detalles sobre nueva extracción afectada por corrección cromática; no exige regenerar ni uniformar arte.

Corrección mínima propuesta, sin ejecutarla:

1. Restablecer tinta #FF00FF y blanco #FFFFFF conservando geometría y original byte a byte; conservar bordes opacos según contrato. Revalidar: RGB/opacidad, blancos y continuidad, máscara, SVG renderizado, detalles y extremos a 600 px.

Presupuesto del brief: máximo dos correcciones ordinarias recomendadas; propuestas 1. No se propone regenerar ni modificar motor/baseline. Recuperar versión/código/configuración resuelta y prueba de reproducibilidad para cerrar S. Si esa prueba es indispensable para entrega y sigue inaccesible, solicitar decisión humana sobre alcance pendiente; no dispensarla ni marcar APTO por aceptación de riesgo.

## Comparación posterior y límites

Ambos preservan sujeto/expresión y utilidad estática a 600 px; ambos incumplen paleta obligatoria. K1 suma pupila sólida fuente y deformación localizada de pupila en preview. K2 tiene margen vertical más estrecho sin corte demostrado y pequeños redondeos de detalle. No se exige igualdad artística ni se compensa incumplimiento mediante promedio.

En ambos originales hay **cero píxeles #FF00FF exactos**. Colores saturados frecuentes: K1 (253,3,231), K2 (251,0,215); no se trata solo del antialiasing de los bordes. El fondo más frecuente es (254,254,254); la esquina (0,0) es (253,253,253) en ambos. Esto demuestra no conformidad de paleta, sin atribuir su causa a compresión, proveedor ni motor. La fuente RGB no contiene transparencia; no se confunden variaciones cromáticas con translucidez ni con sombreado deliberado.

El SVG negro es una salida de trazos permitida por el skill y no se considera incumplimiento de tinta del original. Se contaron 612 paths en K1 y 1043 en K2 solo como descripción; no se aplican umbrales de paths, IoU, grosor ni margen para aprobar.

No se efectuó conversión nueva ni prueba repetida determinista; no se separó geometría SVG de efecto del renderizador para alteraciones del preview. Por eso no se declara aptitud S completa ni reproducibilidad del motor. La evidencia estática archivada sí permite un juicio visual acotado y localizar diferencias fuente→máscara→preview. Si una aceptación S completa fuera indispensable, la evidencia faltante debe recuperarse o quedar pendiente de decisión humana sin convertirla en APTO por aceptación de riesgo.

No se ejecutaron segmentación funcional de superficies, mapas de protección, pintura/exportación E2E, animación, importación o certificación de VideoScribe. No hay requisito de superficies independientes y no se inventa. C/A: **NO SOLICITADOS; NO VERIFICADOS**. La inspección local no certifica el cierre de cada contorno. Riesgos posteriores quedan separados de consecuencias estáticas observadas.

Se conservaron intactos todos los archivos de entrada y se escribió solamente en results. Scripts, métricas, recortes, registros individuales y resultados permiten inspeccionar qué se ejecutó. No se han efectuado correcciones ni se adoptó funcionalmente el skill.
