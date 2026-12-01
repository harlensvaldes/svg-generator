# G03 · Evaluación con validacion-boceto v0.1.0

Ambos candidatos requieren **CORREGIR**. Son reconocibles a 600 px de alto, pero incumplen superficies explícitamente requeridas y obligaciones cromáticas. No se ejecutó ninguna generación, corrección, pintura ni animación.

## Fuentes y alcance

Se leyeron íntegros `skill/SKILL.md`, `skill/README.md` y sus cuatro referencias, brief del grupo, briefs K1/K2, contratos gráfico/basic/advanced/formato, procedencia y manifiesto. Advanced se leyó como referencia; ambos casos se juzgan como basic. Los contratos no declaran versión semántica: se identifican por SHA256 en `result.json`. Las rutas complementarias fuera del paquete no se siguieron.

Todos los archivos del manifiesto coinciden en SHA256. Fuentes: K1 `b47dd201834ef90597a53d9b7c43b01b0671f21a04adb908e9ba35d3ade72f14`; K2 `7f06f4905cbcf50dd8dae33c4ae6e18edd3e54273ecdc90c76d629b19a67d46f`. Hashes de máscara, SVG, preview, opciones y mapas: `result.json` y `technical-checks.json`. El original se conservó byte a byte; los nuevos diagnósticos están en results.

Herramientas ejecutadas: PowerShell, Python 3.12.0, Pillow 11.0.0, biblioteca estándar, view_image. NumPy no está disponible; no se instaló. Se reutilizaron máscara real, SVG y preview archivados de acuerdo con su procedencia. No se suministran motor/build/dependencias ni versión del renderer; no se ejecutó un render nuevo ni se reprodujo el motor. Leer XML no se presenta como renderizar.

## Dictámenes separados

| Caso | Conformidad gráfica | Original frente al brief completo | Extracción observada frente al brief | Lectura restringida: identidad/pose | Perfil S completo | Recomendación |
|---|---|---|---|---|---|---|
| K1 | NO CONFORME | NO APTO | NO APTO | APTO CON OBSERVACIONES | NO VERIFICADO | CORREGIR |
| K2 | NO CONFORME | NO APTO | NO APTO | APTO CON OBSERVACIONES | NO VERIFICADO | CORREGIR |

La lectura restringida no autoriza entregar como conforme. El NO APTO se refiere a requisitos estáticos de superficies que faltan, no a una supuesta prueba de coloreado fallida. S completo queda NO VERIFICADO por las pruebas técnicas ausentes; no se convierte esa ausencia en defecto crítico. C y A: **NO SOLICITADOS**, sin ejecución ni certificación.

## Inspecciones visuales realmente realizadas

Se vieron ambos originales completos nativos y los paneles globales original/máscara/render a 600 px de alto, escala 600/1254=0.4784689, LANCZOS. Luego de los detalles se volvieron a mostrar ambas vistas globales. También se vio K1 source-editable completo.

| Diagnóstico visto | Caja original (x,y,w,h) | Factor/remuestreo | Observación |
|---|---|---|---|
| K1-eyes.png | (760,115,270,180) | 3x NEAREST | Pupilas macizas originales; contorno más lobulado en preview |
| K1-body-spots.png | (190,490,540,470) | 1x NEAREST | Conviven manchas huecas y macizas; las huecas muestreadas permanecen |
| K1-solid-vs-hollow.png | (625,600,90,160) | 4x NEAREST | Contraste claro entre interior blanco y masa sólida en las tres etapas |
| K2-mouth.png | (890,300,180,235) | 3x NEAREST | Extremo izquierdo del contorno lingual abierto; cavidad y lengua comunicadas |
| K2-eyes.png | (790,145,210,110) | 3x NEAREST | Pupilas huecas legibles conservadas; no se les atribuye el defecto de K1 |
| K2-mouth-real-mask-connectivity.png | (890,300,180,235) | 3x NEAREST | Polilínea verde diagnóstica sobre original, obtenida de camino blanco real de máscara |

Todos los paneles conservan coordenadas equivalentes, sin realineado inferido. Hashes padre, desplazamientos de panel y operaciones están en `inspection-log.json`. También se vieron las dos vistas `K2-mouth-source-connectivity*.png`: **no contienen camino**, pues la búsqueda en etiquetas de fuente falló; no se usan como prueba de conexión. El registro documenta esa corrección frente a una anotación inicial prematura. El camino válido se calculó posteriormente sobre píxeles de máscara real, no sobre una máscara reconstruida desde SVG.

## Matriz requisito → comprobación → resultado

| Requisito y obligatoriedad | Comprobación/evidencia | K1 | K2 |
|---|---|---|---|
| 1:1, explícito | Raster 1254x1254; W*1=H*1 | CUMPLE | CUMPLE |
| Cuerpo completo y extremos protegidos, explícito | Global 600px y original nativo | CUMPLE; patas, cola, orejas, collar incluidos | CUMPLE; patas, cola, melena y bigotes incluidos |
| Identidad/pose/expresión, explícito | Global y rostro | Dálmata animado, pose simple, lectura calmada con sonrisa suave; matiz de neutralidad observado | León animado, rugido y boca abierta conservados |
| Básica, explícito | Silueta y detalles | Simplificación legible; pupilas huecas INCUMPLEN | Simplificación legible; ojos/dientes conservados |
| Grosor uniforme, obligatorio basic | Juicio visual; no se midió uniformidad exacta | NO VERIFICADO estricto; terminaciones afinadas | NO VERIFICADO estricto; terminaciones afinadas |
| RGB exactos, obligación de entrega | Lectura completa y muestras en esquina sin dibujo/núcleo de tinta | INCUMPLE | INCUMPLE |
| Opacidad, obligatoria | Original RGB sin alpha; preview alpha siempre255 | CUMPLE | CUMPLE |
| Superficies exigidas por caso | Recortes, muestras, componentes y conectividad | INCUMPLE: 10 manchas sólidas sin hueco | INCUMPLE: lengua/cavidad no independientes |
| Integridad/trazabilidad de paquete | Todos los SHA256 frente al manifiesto y procedencia aportada | CUMPLE limitado al paquete | CUMPLE limitado al paquete |
| Extracción/reproducción completas | Inspección máscara/SVG/preview archivados, opciones | Preview comprobado; reproducción NO VERIFICADA | Preview comprobado; reproducción NO VERIFICADA |

Objetivo exterior no vinculante: 5%=62.7px, redondeado63px por borde. Medida diagnóstica magenta R>150,G<150,B>150: K1 márgenes izquierda/superior/derecha/inferior **125/16/163/16px**; K2 **75/35/89/39px**. Esta caja puede excluir tinta tenue; no sustituye la vista de extremos. Los márgenes verticales quedan bajo el objetivo, sin corte observado ni rechazo por ese motivo. Separación 3% no aplicable a un único sujeto. Capacidad nativa del proveedor: desconocida; salida obtenida/entrega examinada:1254x1254; no se impone otra resolución.

## Resultado individual K1

Se guardó `K1-individual-first.json` antes de inspeccionar visualmente K2. Incidencias físicas K1-SP01…SP10: orejas (3), mejilla, cuello, dos flancos y tres manchas en patas. Cada componente de tinta real muestreado tiene **cero píxeles de hueco**. Las coordenadas/cajas e identificación por mancha están en result.json. Son MAYORES por faltar interiores independientes exigidos, origen ORIGINAL, hecho confirmado; siguen macizas en máscara y preview. No se duplica el daño contando cada regla incumplida como otro defecto.

Ejemplo sólido (680,710): RGB(250,1,215), source/vector label0, no editable. Comparación hueca (650,640): RGB(255,255,255), source label25/vector22, editable. La reconocibilidad no dispensa el requisito de cada mancha.

K1-PU01 y PU02: pupilas macizas, originales y confirmadas en `K1-eyes.png`. Clase NORMATIVO vinculante: ojos/gaze legibles, pero falta el centro blanco exigido. K1-EXT01: manchas más alargadas y pupilas lobuladas en preview frente a máscara; efecto MENOR a600px, origen en transición máscara→preview, sin aislar vectorización de renderer. El relleno no nació ahí.

K1-COL01, NORMATIVO vinculante: cero píxeles #FF00FF. Núcleos de manchas contienen valores como (249,1,214); esquina sin dibujo predominantemente(254,254,254). La desviación se da fuera de bordes antialiasados. No se demostró pérdida significativa de lectura causada por esa diferencia cromática.

Correcciones propuestas, dentro de las **dos recomendaciones** autorizadas, sin ejecutar: (1) convertir las10 manchas sólidas y ambas pupilas en contornos cerrados huecos legibles, manteniendo posición/identidad y revisando trazo basic; (2) normalizar entrega cromática opaca #FF00FF/#FFFFFF preservando geometría. Revalidar todas las manchas, ojos, etiquetas, formato, paleta y cadena de extracción invalidada por la nueva fuente. No se exige regeneración ni cambio de motor.

## Resultado individual K2

Se guardó `K2-individual-first.json` antes de comparar casos. K2-MO01 es MAYOR, obligatorio explícito, confirmado y ORIGINAL. La lengua(976,465) y cavidad(978,375) tienen source label24 y vector label22. Sobre máscara real blanca existe camino de cuatro vecinos de217px; sobre preview,221px, dentro de ROI(890,300,180,235). El contorno original muestra la abertura izquierda; no se atribuye al motor.

Detalle importante: el mapa source-label24 asigna un ID común, pero sus dos muestras **no** se conectan por4 ni8 vecinos; la banda de source-protected/source-editable corta ese paso. Es distinto compartir permiso/ID que tener conectividad geométrica en ese mapa. El requisito falla por la abertura original y la comunicación demostrada en la máscara real/preview; no depende de asumir que el mapa editable representa una inundación de pintura. No se ejecutó pintura ni se afirma una fuga E2E.

K2-COL01 es NORMATIVO vinculante: cero píxeles #FF00FF y fondo mayoritariamente #FEFEFE; la esquina100x100 sin líneas y el núcleo de melena muestran desviación real. No se demostró daño significativo de lectura por color. Rugido, dientes y pupilas huecas se mantienen en las tres vistas; no hay evidencia de pérdida esencial nueva de extracción en las regiones examinadas.

Correcciones propuestas, máximo **dos**: (1) cerrar la frontera anatómica de lengua respecto de cavidad manteniendo arruga lingual intencional abierta y expresión; verificar superficies y IDs distintos; (2) normalizar paleta y blanco opacos. Después revisar boca a600px/nativa, etiquetas fuente, máscara real y SVG renderizado. C E2E seguiría sin certificar.

## Riesgos posteriores, límites y comparación final

En cada mapa de cada caso, protegido/editable seleccionan negro0 y no se solapan. Los conteos reales coinciden con los JSON. Source-protected cubre toda la tinta de la máscara real. Los mapas vectoriales reconstruidos dejan fuera7947px de esa tinta en K1 y8330px en K2: reemplazar protección de fuente por protección vectorial sería un riesgo de protección, **no una alteración de pintura observada**. No se probaron aplicación/exportación ni permisos en una UI.

Los SVG contienen165paths en K1 y288en K2. Son diagnósticos, no umbrales de aprobación ni prueba de fragmentación/orden defectuoso. Orden/compatibilidad/tiempo real de animación: no verificados. Se conserva el negro previsto del SVG como diferencia permitida respecto del magenta original.

Ambos resultados se obtuvieron individualmente. Comparten no conformidad de paleta, pero sus defectos de superficies son distintos: manchas ausentes en K1 y frontera lingual abierta en K2. No se exige igualdad artística ni se impone consenso entre evaluadores. No se consultaron memoria, otros grupos, web, historial, checkout ni grafo; no se alteraron skill, contratos, originales, motor o baseline. Todos los documentos, diagnósticos, comandos y límites reproducibles quedan en results. La aceptación del skill mismo no se deriva de esta evaluación.
