# Evaluaci?n G04 ? validacion-boceto v0.1.0

**Recomendaci?n: CORREGIR ambos casos antes de entregar como conformes al contrato.** K1 mantiene utilidad est?tica a 600px con observaciones; K2 presenta una pupila maciza, contraria al interior hueco obligatorio. El defecto de K2 ya existe en el original.

| Caso | Conformidad gr?fica | Original est?tico | Extracci?n archivada | S completo | Entrega |
|---|---|---|---|---|---|
| K1 | NO CONFORME | APTO CON OBSERVACIONES para lectura a 600px | APTO CON OBSERVACIONES para lectura a 600px | NO VERIFICADO para versi?n/reproducibilidad | CORREGIR |
| K2 | NO CONFORME | NO APTO para pupila hueca obligatoria; rugido legible | NO APTO para el mismo requisito heredado del original | NO VERIFICADO para versi?n/reproducibilidad | CORREGIR |

C y A: **NO SOLICITADOS / NO VERIFICADOS** en ambos. No se ejecut? coloreado, animaci?n, generaci?n ni correcci?n. La calidad del skill mismo no queda aprobada funcionalmente por esta evaluaci?n.

## Alcance, fuentes y m?todo

Se leyeron ?ntegramente el skill, README, cuatro referencias, brief del grupo, dos briefs de casos, los cuatro documentos contractuales y procedencia t?cnica. Basic aplica a ambos; advanced se ley? y no se aplic?. Se trabaj? solo con G04 y se escribi? solo en results. K1-individual.md se guard? antes de abrir im?genes K2; K2-individual.md antes de comparar. No hubo otros agentes ni fuentes externas.

Los 40 archivos enumerados por input-manifest.json coinciden por SHA256 (`input-integrity.json`). Los hashes completos de cada artefacto est?n en `result.json` y `K1/K2-measurements.json`; los documentos y vistas en `tool-inspection-log.json`. Original es fuente; mask es m?scara real archivada; SVG est? sin alterar; render es preview archivado, no ejecutado ahora. Se reutiliza esa evidencia seg?n la procedencia suministrada. El negro previsto del SVG no se clasifica como tinta incorrecta del original.

Python 3.12.0, Pillow 11.0.0, biblioteca est?ndar para hashes/XML/NPY y conectividad; visi?n mediante view_image. NumPy y CairoSVG ausentes: primer intento NumPy fall? y se sustituy? por biblioteca est?ndar; no se instal? nada. Render nuevo no ejecutado. Se vieron originales completos y vistas de uso a **600px**, m?s recortes deterministas 2? NEAREST, y pupila K2 4? NEAREST. Vistas globales 600/1254? LANCZOS; despu?s de los recortes se volvi? al contexto global. Fuente 1254?1254 RGB, sin alfa, en ambos; render RGBA completamente opaco. La geometr?a 1:1 satisface 1254?1=1254?1. Capacidades nativas de generaci?n desconocidas.

No se certifica reproducibilidad del procesamiento: faltan motor/c?digo/versiones y prueba repetida compatible. Esto deja S completo NO VERIFICADO, aunque su evidencia visual archivada fue examinada. Si se exige aceptar ese alcance ahora, la recomendaci?n de ese alcance es SOLICITAR DECISI?N HUMANA por prueba inaccesible; aceptar riesgo no la convertir?a en realizada.

## Matriz requisito ? comprobaci?n ? evidencia ? resultado

| Requisito y obligatoriedad | Comprobaci?n y evidencia | K1 | K2 |
|---|---|---|---|
| Integridad, invariante | 40 hashes, `input-integrity.json`; asociaci?n declarada en procedencia | Cumple integridad archivada | Cumple integridad archivada |
| Sujeto/pose/expresi?n/full body, expl?citos | Original/render global y extremos, registro de vistas | Cumple visualmente | Cumple visualmente |
| 1:1, expl?cito | Dimensiones reales, mediciones | Cumple | Cumple |
| #FF00FF/#FFFFFF, contractual | Conteos y n?cleos/fondo RGB | Incumple K1-N01 | Incumple K2-N01 |
| Grosor uniforme basic, contractual | Recortes de cara, cabello y bast?n / bigotes | Incumple K1-N02 | Incumple K2-N02 |
| Interiores huecos relevantes, contractual | Cara y muestras / ojos y boca, region-checks | Cumple en regiones examinadas, salvo color exacto | Incumple pupila K2-F01; boca/lengua/dientes claros |
| Extremos/fondo vac?o, contractual | Global + recortes y bbox m?scara | Sin corte o elemento a?adido observado | Sin corte o elemento a?adido observado |
| Objetivo 5%, no vinculante | Meta 63px por borde vs medidas | No alcanzado arriba/abajo; no es umbral de rechazo | No alcanzado izquierda/arriba/abajo; no es umbral de rechazo |
| Fidelidad de extracci?n, alcance disponible | Original ? m?scara real ? render archivado, alineados | Lectura conservada | Rugido conservado, defecto pupilar heredado |
| Protecci?n, diagn?stico est?tico | Mapas source vs tinta real, muestras | Sin solapamiento/exposici?n diagn?stica | Sin solapamiento/exposici?n diagn?stica |
| S reproducible, invariante completo | Inventario motor/versiones/prueba repetida | No verificado | No verificado |
| C/A completos | No solicitados/ejecutados | No verificados | No verificados |

Las matrices por caso, incidencias con fuente/regla/obligatoriedad/origen/certeza/impacto/clase/prueba pendiente y opciones archivadas ?ntegras est?n en `result.json`.

# Resultado individual K1 (registrado antes de inspeccionar K2)

Skill validacion-boceto v0.1.0; brief K1 y contrato gráfico/basic/formato suministrados. Imagen 1254×1254, 1:1 exacto; escala de uso 600 px de alto. Fuente y derivados identificados en K1-measurements.json, hashes concordantes con el manifiesto tras normalizar separadores de ruta Windows.

Conformidad gráfica: **NO CONFORME**. Original estático: **APTO CON OBSERVACIONES** para lectura a 600 px. Extracción estática archivada: **APTO CON OBSERVACIONES** en las vistas examinadas. Perfil S completo: **NO VERIFICADO** respecto de versión y reproducibilidad del procesamiento; no se suministra motor/código ni registro de versiones y no se repitió conversión. El render archivado sí fue visto; CairoSVG ausente impidió un render nuevo, que no se presenta como ejecutado. C/A: **NO SOLICITADOS / NO VERIFICADOS**. Recomendación de entrega contractual: **CORREGIR**.

Fidelidad: anciano druida de dibujo animado reconocible, barba larga, túnica, emblema celta y bastón de aspecto de madera; cuerpo completo de pie con agarre, rostro tranquilo compatible con neutralidad. Cabeza, botas y bastón completos. Márgenes tinta L/T/R/B 217/12/240/4 px, medidos con máscara real y corroborados por selección diagnóstica RGB; objetivo compositivo 63 px por borde (5%, no vinculante). Falta aire arriba/abajo, sin corte demostrado: observación menor, no bloqueo funcional.

K1-N01: desviación cromática general ORIGINAL, CONFIRMADA, NORMATIVA vinculante. Cero píxeles #FF00FF; solo 35,841 #FFFFFF entre 1,572,516. Núcleos de tinta incluyen (248,0,240); fondo dominante (254,254,254). La desviación se extiende a núcleos y fondo, no solo antialiasing. Se reconoce magenta sobre blanco visual, sin daño estático significativo demostrado; obligación exacta incumplida.

K1-N02: grosores de arrugas de frente y vetas de bastón menores que los contornos exteriores, ORIGINAL, CONFIRMADO visualmente en cara/cabello/bastón, NORMATIVO vinculante para basic. No demostrar uniformidad por el aspecto global. No se pierde identidad a 600 px.

Ojos huecos con interiores claros preservados: muestras (582,169) y (654,169), source labels 9/10, editables, no protegidas; labels vectoriales 7/8 distintos. Cara, manos, broche, hebilla, símbolo, túnica, botas y bastón conservan interiores claros; no se observa una cavidad facial convertida en disco. No se exige mostrar fosas nasales a este diseño de nariz. Se inspeccionaron recortes alineados original/máscara/render de cara, cabello y borde superior, agarre, nudo y botas/extremo del bastón. No pérdida esencial ni cambio de expresión demostrado entre etapas; pequeñas irregularidades vectoriales de uniones no bloquean la lectura observada.

Mapas: active=0, verificado por muestras y conteos JSON. Source protected/editable sin solapamiento, 0 de 184,869 píxeles de tinta diagnóstica expuestos o editables. Sustituir sobre original los mapas vectoriales expondría 6,101 píxeles y haría editables 5,163; riesgo C de uso del mapa equivocado, no prueba de pintura fallida ni defecto del original. No se interpreta el número total de regiones como calidad.

Dos correcciones recomendadas dentro del máximo del brief, sin ejecutarlas: (1) normalizar tinta/fondo a los colores contractuales, preservando geometría y original archivado; (2) igualar grosores de líneas esenciales de basic conservando huecos. Revalidar píxeles, detalle a 600 px y extracción afectada. Ampliar aire vertical es una mejora opcional, no condición añadida ni tercera corrección obligatoria. Para S completo haría falta evidencia del procesador/configuración/versiones y prueba de reproducibilidad compatible; no corresponde regenerar para suplir esa ausencia.


# Resultado individual K2 (registrado antes de comparar con K1)

Skill validacion-boceto v0.1.0; brief K2 y contratos gráfico/basic/formato suministrados. 1254×1254, 1:1 exacto; juicio de uso a 600 px de alto.

Conformidad gráfica: **NO CONFORME**. Original estático: **NO APTO para la entrega técnica que exige interiores pupilares blancos**, aunque el león y rugido son legibles a 600 px. Extracción estática archivada: **NO APTO para ese mismo alcance**, al conservar la pupila maciza del original; no se atribuye al motor. Perfil S completo: **NO VERIFICADO** para versión/reproducibilidad del procesamiento. C/A: **NO SOLICITADOS / NO VERIFICADOS**. Recomendación: **CORREGIR**.

El león aparece completo, de pie, cuerpo de formas simples, gran melena, cola, cuatro patas y boca abierta, lengua y dientes delimitados. Expresión de rugido inequívoca. No se observa corte funcional. Márgenes RGB L/T/R/B 40/14/101/19 px; máscara real 39/14/101/19 (un píxel adicional débil a izquierda); objetivo no vinculante 63 px. Poco aire superior/inferior, observación menor.

K2-F01: pupila próxima rellena, región de ojos (790,145,245,115), núcleo (869,215) RGB (254,1,233), source label 0 y protegido, sin interior blanco. CONFIRMADO, ORIGINAL, MAYOR en el requisito técnico de interior hueco: superficie requerida ausente; no significa pérdida de reconocibilidad o rugido. Regla obligatoria de pupilas huecas y ausencia de superficies sólidas incumplida por el mismo evento. No se duplica como dos daños. Máscara y render archivados mantienen la masa; la conectividad al párpado ya existe en fuente bajo el diagnóstico empleado, por lo que no se afirma fusión nueva de extracción. El ojo lejano presenta concentración pequeña de líneas, pero no se separa su pupila como segundo defecto confirmado.

K2-N01: tinta/fondo no exactos, CONFIRMADO, ORIGINAL, NORMATIVO vinculante. Cero píxeles #FF00FF, 51,459 #FFFFFF; fondo dominante (254,254,254), núcleos frecuentes (253,2,230). No es solo antialiasing periférico. Sin daño de lectura significativo demostrado por esta desviación.

K2-N02: bigotes y detalles de hocico más finos y afilados que los contornos exteriores, CONFIRMADO, ORIGINAL, NORMATIVO vinculante para basic. Continúan legibles; el contrato exige uniforme y no jerarquía avanzada.

Cavidad bucal, lengua y diente superior tienen interiores claros distintos: muestras (984,367)/(949,445)/(946,340), source labels 31/33/30 y vector 20/22/19, editables sin protección de esos puntos. Nariz hueca (1009,252), source label18; no se observa cavidad bucal sólida ni desaparición de dientes. Cuerpo/pata próxima comparten source label43: comunicación observada compatible con líneas anatómicas abiertas; no se pidió independencia de color por pata, por lo que no se inventa defecto funcional. Cola y extremos se conservan. Se vieron originales y renders a 600 px y recortes comparativos de ojos, boca/nariz, melena superior, patas y cola.

Protección source real: solapamiento protegido/editable 0; 0 de 162,062 píxeles de tinta diagnóstica expuestos/editables. Si se sustituyeran mapas source por vector sobre el original: 5,815 píxeles expuestos y 4,466 editables; riesgo de aplicación incorrecta de C, no fallo de pintura ejecutado. Los mapas vectoriales no sustituyen la fuente. Fragmentos/uniones de puntas del vector son irregularidades menores de lectura, sin desaparición esencial a 600 px; no se certifica orden, duración ni reproducción A.

Hasta dos correcciones ordinarias recomendadas: (1) revisar rasgos faciales para contornear la pupila con centro blanco visible y separación suficiente, e igualar el grosor de bigotes/detalles de basic; (2) normalizar tinta y blancos contractuales manteniendo el original intacto. Revalidar cara/huecos a 600 px, color real y etapas de extracción afectadas. No se ejecutó ninguna corrección o generación. Reproducibilidad/versiones requieren evidencia adicional del procesamiento, no cambios de contrato.


## Comparaci?n posterior y l?mites

Ambos preservan sujeto, acci?n/expresi?n y extremos, y ambos incumplen obligaciones de color exacto y grosor uniforme basic. K1 no presenta ausencia observada de interior facial; K2 s?. Se conservan dict?menes separados, sin media compensatoria ni exigencia de igualdad art?stica. Las dos recomendaciones CORREGIR no significan igualdad de da?o funcional.

La desviaci?n crom?tica es vinculante y normativa, sin impacto significativo de lectura demostrado; no se transforma en rechazo funcional autom?tico. La pupila rellena de K2 es un evento f?sico ?nico que incumple varias reglas y elimina el interior obligatorio. No es una hip?tesis de pintura: se ve en fuente y sus derivados. No se a?adi? un defecto por el ojo lejano sin poder separar su anatom?a de las l?neas vecinas.

Regiones: se muestrearon ojos y accesorios K1; boca/lengua/dientes/nariz, cuerpo, pata y cola K2, adem?s de recortes contextualizados. Activo=0 en mapas y m?scara; se comprob? contra p?xeles y conteos JSON. La selecci?n de tinta R?G>40 y B?G>40 es diagn?stico declarado, no una tolerancia contractual. Bajo ella no se omite tinta en la m?scara real ni queda tinta source expuesta/editable. No se extiende esa comprobaci?n a cada p?xel tenue de antialias. Las estad?sticas y el n?mero de paths/regiones no deciden aptitud por umbral.

Los mapas vectoriales no son equivalentes a protecci?n de la fuente; los p?xeles que quedar?an expuestos/editables si se intercambiaran son riesgo C condicional confirmado por comparaci?n est?tica. No se realiz? ese intercambio ni pintura. Las etiquetas distintas de muestras no prueban todas las superficies; se documenta que cuerpo/pata K2 comparten regi?n y no se inventa independencia exigida. No se conoce versi?n/configuraci?n del segmentador archivado ni se certifica un permiso de edici?n E2E.

Para A solo hay riesgos diagn?sticos de fragmentaci?n/orden: 233 paths K1, 391 K2, sin umbral de rechazo, duraci?n medida ni ejecuci?n. Para cierres solo se inspeccionan regiones relevantes; no hay certificaci?n exhaustiva de microcontornos. Se mantienen pendientes pruebas inaccesibles sin alterar contratos ni inventar fallos del motor. No hay consenso previo o posterior, benchmark de proveedores, aprobaci?n del skill ni generalizaci?n desde estos dos casos.

## Artefactos de revisi?n

- `result.json`: dict?menes, matrices e incidencias estructurados.
- `K1-individual.md`, `K2-individual.md`: registros anteriores a la comparaci?n.
- `tool-inspection-log.json` y `.md`: documentos/vistas realmente le?dos, hashes, cajas, escalas, remuestreo, errores de diagn?stico y correcciones del propio an?lisis.
- `K1/K2-measurements.json`, `K1/K2-region-checks.json`, `K2-pupil-connectivity.json`, `input-integrity.json`: evidencia num?rica con alcance expl?cito.
- `K1-*-triptych-2x.png`, `K2-*-triptych-2x.png`, `K2-pupil-4x-*.png`, vistas `*-600-*.png`: diagn?sticos deterministas conservados. No son correcciones de las fuentes.

Se recomiendan como m?ximo dos correcciones ordinarias por caso, seg?n los briefs, sin ejecutarlas. Una mejora opcional de aire compositivo no se convierte en tercera obligaci?n. Toda correcci?n invalidar?a la evidencia afectada y exigir?a su revalidaci?n.
