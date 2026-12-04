# TS-ENGINE-STROKE-MERGE-PROXIMITY-001 — entrega funcional local

2026-12-04. [Uso humano, API y límites](../../stroke-merge-proximity.md) · [contratos y distribución](../../superpowers/plans/2026-12-04-proximity-stroke-merge.md).

## Herramienta entregada

La pestaña **Fusión** de la tarjeta arrastrable **Diagnóstico y edición** incorpora una modalidad explícita de proximidad. Permite separación máxima, tolerancia entre tangentes y tolerancia de la recta respecto a cada tangente, consulta de candidatos, inversiones explícitas, originales, recta naranja separada, resultado posterior, cobertura, raster, aplicación y recibo. Se mantiene la modalidad exacta predeterminada y sus dos políticas. Una separación cero permanece exacta y no añade L.

El mismo `kit.merge` preserva los segmentos orientados e inserta una sola recta entre coordenadas originales exactas. No mueve ni reconstruye curvas. Se mantienen ID del primero en secuencia, pertenencias compatibles, guardas de marcas compactas/bifurcaciones/referencias y conservación exacta de terceros. La fachada reutiliza los mismos métodos, schemas dinámicas, transactor, registro idempotente, guardas de sesión/revisión/huella, commit e historial. Simulación/recibo registran parámetros normalizados, modalidad real, orientaciones, recta, longitud y evidencia. No se crea otro sistema de fusión.

Las intersecciones de terceros se comprueban con cajas conservadoras, predicados de líneas y subdivisión de envolventes de control cúbicas. El presupuesto incluye recorridos examinados y predicados en toda la consulta. Cruce/contacto/solapamiento central o resultado indeterminado impiden preparar/aplicar. Arcos no descartables, incertidumbre numérica, profundidad o presupuesto insuficientes se califican expresamente. No existe bypass de cruces.

La comparación local del conector llama al comparador compartido mediante una entidad temporal externa: distingue tinta completa de la recta y tinta exclusiva frente a la unión de todo el dibujo original. La vista resaltada nunca entra en el raster anterior/posterior. Cobertura parcial/limitada produce áreas null; la simulación sigue siendo consultable y la aplicación de proximidad queda bloqueada. El comportamiento exacto anterior ante cobertura parcial permanece.

## Auditoría y casos reales

El bar conserva **1813 recorridos**. Las 1812 parejas adyacentes generan 7248 orientaciones examinadas. El radio de 1 px devuelve las **469 orientaciones anteriores**, correspondientes a **432 pares únicos**: **354 coincidentes y 115 con separación no nula**. Estas cifras no representan candidatos automáticamente compatibles. 451 orientaciones presentan diferencias de atributos y 177 guardas de marca compacta; las causas se solapan.

La consulta exacta estricta conserva cero elegibles; la política redonda explícita conserva los cinco exactos del hito anterior. Proximidad con 1 px y 30°/30° no admite ninguna conexión nueva en este archivo. No se relajaron sus guardas para fabricar un resultado positivo.

Se conservó una evaluación adicional explícita, predefinida en 3 px y 40°/65°, sin búsqueda de parámetros óptimos: **890 orientaciones, 638 pares únicos y un candidato de proximidad compatible**, 0614/0604, sin inversión. La consulta terminó completa con 1816 comprobaciones de intersección. El maniquí (138) y la cabra (166) completaron consultas auxiliares sin conexiones compatibles con el inicio 1 px/30°/30°.

| Caso | Resultado conservado |
|---|---|
| 1219 / 1223, ambas invertidas, separación 0,6353 px | Rechazo por ángulos y bifurcación; incluso con ángulos 180° se mantiene el rechazo por tercer extremo |
| 0614 / 0604, configuración explícita 3 px, 40°/65° | Simulación completa de una recta de 2,7413874224560217 px; no aplicada al bar |
| 0081 / 0082, política exacta redonda explícita | Exacta, cero segmentos añadidos y cero diferencias raster locales |
| 0081 / 0082, modalidad solicitada proximidad, política redonda explícita | Modalidad real exacta; cero segmentos añadidos y cero diferencias raster locales |

IDs con prefijo `stroke-`. El candidato 0614/0604 añade hipotéticamente `M 979.5 393.5 L 976.842 394.171`, grosor 1,5 px, ángulos de conector **61,8058° / 30,7289°**. Longitud de participantes 8,8402 → 11,5816 px. Tinta completa del conector estimada **5,8872 px²**, exclusiva **1,8464 px²**, ya cubierta **4,0408 px²**. La comparación global estima 1,8480 px² añadidos; utiliza otra cuadrícula y encuadre, por eso no se identifica numéricamente con el cálculo local.

El raster nativo del caso exploratorio registra **271 píxeles RGBA distintos** en sus vistas locales. Este cambio es esperado y declarado; no se interpreta como igualdad ni mejora artística. La UI real permitió ajustar, simular y ampliar el segmento naranja conservando documento, selección, revisión, dirty e historial. El bar solo se consultó/simuló; **no se aplicó ninguna conexión a sus recorridos**, ni siquiera sobre su copia, al no inferir si esa abertura era deliberada.

Mediciones locales finales: consulta exacta estricta 213,4 ms; redonda 188,5 ms; proximidad inicial 185,7 ms; exploratoria 325,5 ms; auxiliares 6,9–8,6 ms. Simulación exploratoria 384 ms y sintética 10 ms en la medición del comparador, con parámetros completos registrados. Son una pasada en este equipo, no cotas universales ni tiempos totales de interacción/guardado.

## Aplicación demostrada y persistencia

Se aplicó mediante los botones reales una conexión justificada de un fixture sintético etiquetado: dos cúbicas colineales separadas 2 px y un tercero independiente. La recta es exactamente `M 140 300 L 142 300`; las dos C se conservan. Se pasa de tres entidades a dos, con una única entrada de historial y tercero idéntico. La configuración UI fue proximidad, máximo 3 px y 30°/30°.

Tinta completa estimada **2,7930 px²**, exclusiva **1,2070 px²**; raster local **62 píxeles distintos**. Cambiar una tolerancia invalidó la simulación y deshabilitó aplicar. Se descargaron recibo y proyecto, se comprobaron undo/redo exactos y se reabrió el archivo realmente guardado: documento, snapshot, `flatColor` y `colorEditor` conservaron sus datos. En el contenedor original `colorEditor` es null; no se generaliza esta prueba a todo formato cromático. El fixture reutiliza imagen y color del bar solo como contenedor de proyecto; sus tres recorridos son sintéticos y no se presenta como un bar optimizado.

Una variante con un tercero que cruza la recta fue rechazada sin cambios. Las capturas del AnimationRenderer existente a igual avance normalizado 25/50/75/100 %, a 1024 × 683, dieron **4 / 4 / 3 / 2 píxeles distintos**. Confirman cambio geométrico y de avance; no miden duración natural ni calidad artística. Solo se reduce el límite de entidades en la unión; añadir longitud e invertir puede alterar la cronología y los viajes de vecinos.

## Pruebas y revisión independiente

Regresión completa final: **468 JavaScript aprobadas, cero fallos, una omisión histórica**, de 469; **332 Python aprobadas**, exit 0. Total **800 aprobadas**, frente a las 766 del hito anterior. La omisión sigue siendo el fixture de cabra de una ruta antigua; no se transforma en PASS.

Los oráculos cubren exactitud/proximidad, límites inclusivos de distancia y ángulo, rectas/cúbicas, inversiones, curvas originales conservadas, un único L declarado, atributos/referencias/compactos/bifurcaciones/cierres, cruces/contactos rectos y cúbicos, arcos indeterminados, presupuesto/cancelación, intención de aberturas no inferida, cobertura por unión, áreas parciales null, entradas asíncronas capturadas, UI vigente y resaltado excluido del raster. La fachada comprueba conservación, atomicidad, idempotencia/conflictos, concurrencia, sesión obsoleta, fallos posteriores al commit y undo/redo.

El revisor independiente no implementó archivos. Su comprobación final pasó **65/65** pruebas focalizadas y no dejó bloqueos identificados. Además ejecutó 100 cúbicas con cruce garantizado por signo y envolvente interior, todas rechazadas, y 100 envolventes cúbicas separadas, todas despejadas. Se corrigieron con pruebas tres extremos numéricos: productos de tangentes diminutas que daban NaN y evadían tolerancias, normalización subnormal que confundía 45° con 0°, y un diagonal colineal que acos rechazaba bajo tolerancia 0°. El cálculo final escala por máximo componente y utiliza atan2 de producto cruzado/escalar, con guardas finitas. Los tres oráculos fueron revalidados independientemente.

La pasada final de navegador se recapturó tras esas correcciones y la reparación de acentos. Se conservan un intento sin servidor local y otro con un selector del guion que cerró una vista ya abierta; no se presentan como ejecuciones aprobadas del producto. La regresión Python terminó correctamente; un fallo posterior de impresión del wrapper por codificación de consola no cambia el exit 0 del proceso de pruebas, registrado junto al log bruto.

## Límites y conservación

La comprobación topológica se limita a líneas centrales de terceros y aritmética conservadora finita. No certifica solapamiento por grosor, auto-intersecciones con participantes, regiones coloreables ni intención artística. La cobertura es binaria muestreada, sin cota de error certificada ni composición/tiempo; complete significa cálculo resuelto con sus límites. El raster depende de la proyección, encuadre, resolución y navegador. Por eso permanecen `appearanceEquivalent:false` y `rasterEquivalent:false`.

Original SHA-256 intacto: `dc8ea0c407110946362ae7afd22364ea15b2031c7a348004b8abbae67f31b25e`. También se verifican originales auxiliares, EditorDocument/lock y diagnóstico protegidos. Sin cambios de vectorización, detectores magenta, agentes permanentes o skills. Sin fusiones automáticas/masivas, suavizado, solapamientos parciales o Drawing Units. Se conserva el trabajo local y expedientes anteriores; main/HEAD, staging vacío, sin commits ni push.

Evidencias, baseline de 469 orientaciones, alternativas, capturas, fixture/copia guardada, recibos, logs, revisión y manifiesto: `artifacts/evidence/TS-ENGINE-STROKE-MERGE-PROXIMITY-001/`. Script: `scripts/stroke_merge_proximity_evidence.cjs`. La modalidad queda entregada para utilización humana y programática; la evaluación artística y aceptación del arquitecto/Owner permanecen separadas de esta verificación técnica.
