# TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001

## Diagnóstico y recomendación

**La reconstrucción actual demuestra el mecanismo de la hipótesis en dos terminaciones de la muestra:** la línea interior de la oreja de Cabra (`stroke-0066→0067`) y un remate del contorno inferior de la cabeza de la foca (`stroke-0706→0707`). El motor conserva primero una cadena continua del esqueleto, estima su ancho local y después la divide explícitamente por variación de grosor. Cada pieza se exporta con un ancho constante. No fue la aproximación mediante curvas la que creó esas dos entidades en el replay. La vinculación con los resultados guardados se fundamenta en las coincidencias de máscara y atributos descritas abajo; no se dispone de capturas históricas de esas etapas intermedias.

La muestra intencional comprende **9 parejas de 3 ilustraciones**: 2 A (terminación afinada), 1 B (detalle independiente), 1 C (ramificación legítima) y 5 F (otros orígenes demostrados o intención indeterminada respecto a la taxonomía). **2/9 = 22,2 % de esta muestra**, sin estimar prevalencia en TrazoStudio. No se demostró D (redundancia geométrica) ni E (residuo de extracción) en ella. Ninguna de esas etiquetas autorizaría por sí sola una eliminación. Dos F son ensanchamientos separados por el mismo mecanismo; F no significa desconocer su causa técnica.

Los dos terminales A conservan tinta del gesto original: la máscara se afina y su retirada simulada pierde aproximadamente **20,65 y 13,47 px² de tinta vectorial exclusiva**, respectivamente. Es una estimación binaria del comparador, no una comparación raster certificada contra la imagen original. Las vistas ampliadas y los perfiles apoyan su función gráfica; no se recomienda eliminarlos ni convertir ambas piezas a un mismo ancho.

**Recomendación concreta: alternativa C como primer prototipo experimental aislado de representación**, alimentado por el perfil que la extracción ya calcula. Su objetivo sería comprobar si una trayectoria central con perfil de ancho conserva mejor el afinamiento que las piezas escalares actuales. No se recomienda implementarla ahora en producto ni migrar proyectos históricos. Antes de integrar debe demostrar apariencia, reproducción, mano, color y persistencia. A aporta cadena/perfil/procedencia; eliminar sus cortes manteniendo la salida de ancho escalar no resuelve el problema. B es una posible coordinación futura del gesto, pero en los dos A ya consecutivos y orientados **no aporta mejora de reproducción demostrada**. D desacopla tinta y mano con más riesgos y superficie de cambio.

Investigación terminada para evaluación del arquitecto y del Owner. No se implementó ninguna alternativa.

## Fuentes, muestra y procedencia

Expediente completo: [artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/).

| Caso | Entrada preservada | Recorridos | Intervalo de anchos documentales |
|---|---|---:|---:|
| Cabra paracaidista | Cabra-paracaidista-piloto-002-recuperada.trazo, expediente de persistencia | 166 | 1–12,806 px |
| El maniquí | output/implementation/TS-OT-STUDIO-INTEGRATION-001/casos/maniqui.trazo | 138 | 1–11,621 px |
| Variación pronunciada | experiments/test-micros/test-microtrazo.trazo: foca, serpiente e insecto | 812 | 1–19,516 px |

Rutas exactas y SHA-256: [sources.json](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/sources.json), [manifest de fuentes](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/sources/manifest.json) y `sources/<caso>/provenance.json`. Se eligió el tercer caso porque ya existía, presenta variación pronunciada y contiene los rechazos observados en la prueba anterior. No se usó El bar del zumbido: los tres casos principales bastaron y añadirlo no resolvía una incertidumbre concreta.

Cada proyecto contiene imagen fuente, máscara binaria guardada y SVG de extracción. Se extrajeron copias literales de esos recursos a `sources/`. Se ejecutó el motor actual tres veces, con las opciones aplicadas y sin ediciones de máscara, mediante el callback diagnóstico existente e instrumentación externa de lectura. **Las tres máscaras reconstruidas son idénticas píxel a píxel a las guardadas y todos los atributos SVG por ID coinciden: 166/166, 138/138 y 812/812.** Los archivos SVG completos tienen bytes diferentes; no se declara identidad de archivo ni de orden histórico.

Los esqueletos, perfiles, bifurcaciones y momentos de corte son **reconstrucciones experimentales actuales**, no capturas intermedias históricas recuperadas. La coincidencia de entradas y salidas refuerza el vínculo del experimento con los proyectos, sin convertirlo en registro histórico de ejecución.

La selección se fijó en tres recorridos cortos por caso, con sus vecinos y controles: longitud inferior a 10 px, contexto localizado y variación de ancho u origen contrastante. La pasada `micro` no fue condición necesaria: también se incluyeron `detail` y `main`. No se inspeccionaron indiscriminadamente todos los microtrazos ni se ajustaron tolerancias para encontrar positivos.

## Flujo del motor y causas demostradas

Mapa completo, condiciones y referencias actuales: [auditoría de extracción](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/extraction/extraction-audit.md), con [huellas del código observado](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/extraction/current-source-map.json).

1. `image.py:109`, `prepare_image`: selección de tinta y fuerza local. `engine.py:109`, `_prepare_tracing_image`: transformaciones opcionales, pupilas, textura y ediciones. La máscara puede cambiar conectividad; no se atribuye ese efecto a todo caso.
2. `tracing.py:241`: transformada de distancia y protección de agujeros. `_graph:28` esqueletiza y construye conectividad; `_collapse_junctions:76` reduce regiones de bifurcación cuando no invade huecos.
3. `_prune_spurs:108` retira ciertas ramas terminales muy cortas, no todos los puntos o componentes pequeños. `_chains:43` termina cadenas en grado distinto de 2; `_join_continuations:134` une direcciones suficientemente opuestas. Aquí aparecen separaciones topológicas independientes del ancho.
4. `_widths:182` mide transversalmente la fuerza de tinta, con fallback de distancia, filtros, recentrado limitado y protección de huecos. No produce un perfil documental variable: es un dato intermedio.
5. **`extract_strokes:261–288` segmenta por ancho.** Con ancho automático, activa la partición si p90−p10 supera `max(1.5, 0.4×mediana)`. Introduce cortes cuando la mediana local difiere del ancla más de `max(0.9, 0.28×ancla)`, con recorrido mínimo de 4 px y suficientes puntos a ambos lados. Comparte el punto de corte y asigna un ancho mediano a cada pieza. Puede aislar afinamientos, ensanchamientos o cambios interiores. El ancho fijo explícito evita esta partición, pero no conserva por sí solo el afinamiento.
6. `extract_strokes:249–254` representa un nodo aislado mediante un segmento de 0,05 px. Explica el maniquí `0042`; no es un terminal del recorrido `0041`.
7. El filtro por longitud, ajuste al lienzo, ordenación y retirada de duplicados exactos son etapas posteriores. La retirada de duplicados exige geometría y estilo coincidentes; no elimina automáticamente terminales próximos. La simplificación y aproximación de `geometry.py`, seguida de `svg.py`, genera curvas y SVG a partir de los Stroke ya separados.

En el replay de Cabra, `0066/0067` pertenecen a la **cadena 46 de 63 puntos, con único corte en 55**. En la foca, `0706/0707` pertenecen a la **cadena 233 de 17 puntos, corte en 9**. Los cortes están dentro de una cadena, no en sus bifurcaciones de origen. Asociaciones y casos especiales: [selected-stage-associations.json](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/extraction/selected-stage-associations.json) y [suplemento](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/extraction/selected-origin-supplement.json).

Como comprobación de etapas, cadena+cortes−duplicados coincide con los paths finales: Cabra `119+47−0=166`; maniquí `102+37−1=138`; variación `402+414−4=812`. Son recuentos del pipeline, **no** porcentajes de afinamiento ni clasificación artística de todos los paths.

## Tabla de clasificación y mediciones

Longitudes, anchos, separación y tangentes corresponden al documento guardado y a la orientación evaluada por la herramienta existente. Separación no significa distancia mínima entre cualquier parte de ambos recorridos. Áreas exclusivas: estimación binaria en px², completa bajo sus límites, sin cota certificada de error; no miden intención, color ni equivalencia perceptiva. Las longitudes de los intermedios sin simplificar difieren de las curvas documentales y se conservan separadas.

| Caso: corto / vecino | L corto px | Ancho corto / vecino px | Razón | Gap px | Ángulo ° | Exclusiva px² | Clase y lectura |
|---|---:|---:|---:|---:|---:|---:|---|
| Cabra 0067 / 0066 | 7,640 | 3,411 / 6,202 | 0,550 | 0 | 24,00 | 20,65 | **A**. Afinamiento de línea interior de oreja; misma cadena, corte de ancho y tinta terminal necesaria. |
| Cabra 0069 / 0060 | 3,162 | 1,914 / 5,717 | 0,335 | 0 | 179,07 | 0 | **F**. Rama del rasgo ocular en cadenas distintas; entidad artística individual incierta. Cero exclusiva no acredita redundancia. |
| Cabra 0106 / 0107 | 5,886 | 1 / 1 | 1,000 | 3,606 | 63,43 | 4,12 | **F**. Ciclo compacto del grafo en unión de cúpula; no fragmento de afinamiento ni residuo eliminable demostrado. |
| Maniquí 0006 / 0005 | 5,377 | 7,494 / 5,235 | 1,432 | 0 | 10,13 | 10,16 | **F**. Misma cadena, corte por ensanchamiento al encuentro de contornos; no afinamiento. |
| Maniquí 0034 / 0033 | 4,954 | 3,840 / 2,310 | 1,662 | 0 | 8,72 | 3,09 | **F**. Ensanchamiento hacia encuentro de contorno del pie; causa técnica conocida, no A. |
| Maniquí 0042 / 0041 | 0,050 | 1 / 2,135 | 0,468 | 4,704 | 99,65 | 0,81 | **F**. Nodo aislado convertido en segmento mínimo; intención/desechabilidad incierta. |
| Foca 0707 / 0706 | 8,060 | 3,441 / 11,184 | 0,308 | 0 | 11,11 | 13,47 | **A**. Afinamiento del contorno inferior de cabeza; misma cadena y corte de ancho. |
| Foca 0489 / 0484 | 6,882 | 2,823 / 2,533 | 1,114 | 85,230 | 92,26 | 12,08 | **B**. Detalle facial; el vecino de secuencia está en otra región, no forman prolongación. |
| Insecto 0138 / 0122 | 7,206 | 6,155 / 9,325 | 0,660 | 2,677 | 132,64 | 5,54 | **C**. Rama/unión de pata; cadenas distintas y contexto de bifurcación, no unión terminal directa. |

Mediciones completas, tangentes, orientación, pertenencias, parámetros, razones de rechazo y recibos de simulación: [measurements.json](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/geometry/measurements.json) y [CSV](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/geometry/measurements.csv). Interpretación y límites: [geometry-audit.md](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/geometry/geometry-audit.md).

## Evidencia visual

Se reutilizó el exportador del inspector existente y Chrome para rasterizar sus vistas. Las láminas externas muestran, por fila y encuadre localizado: original guardado, máscara histórica con esqueleto experimental, render vectorial del inspector, ejes/direcciones sobre tinta original y perfil local. Conservan coordenadas y referencia al lienzo completo.

- [Contextos de las tres ilustraciones](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/visuals/00-contextos.png).
- [Cabra: tres candidatos/controles ampliados](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/visuals/cabra-comparacion.png).
- [Maniquí: ensanchamientos y nodo aislado](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/visuals/maniqui-comparacion.png).
- [Variación: afinamiento, detalle facial y ramificación](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/visuals/test-comparacion.png).

Azul identifica el vecino; naranja el fragmento corto. Las flechas muestran dirección guardada y los círculos el inicio; no se reorientaron documentos. Las curvas de ancho proceden del `_widths` realmente observado en el replay. Para los dos casos sin asociación raw directa en el primer mapping se muestra, rotulado, el **diámetro inscrito de la máscara por EDT**, que no es el ancho transversal; el suplemento resuelve sus orígenes. Estas vistas son evidencias científicas externas, no un inspector nuevo ni nuevas ilustraciones. Los SVG individuales, frames y procedencia están en `visuals/view-manifest.json`.

## Límites de fusión comprobados

Se efectuaron **19 llamadas reales a simulateMergeStrokes**: las 18 de la matriz de 9 pares×2 modalidades y una prueba inicial repetida. Todas resultaron rechazadas. También hubo 10 comparaciones geométricas (9+prueba inicial) y 9 simulaciones de retirada para cobertura. **Cero eliminaciones, fusiones o aplicaciones reales.** No se relajaron tolerancias, no se reordenó para habilitar uniones. Se conservan además seis preparaciones offline inicialmente rechazadas por un problema de identidad de objetos entre contextos JavaScript; no son simulaciones de fachada ni se ocultan como éxitos. Registro: [method-ledger.json](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/geometry/method-ledger.json).

Los dos A fallan por `INCOMPATIBLE_ATTRIBUTES` (incluye grosor) y `TANGENT_CONTINUITY_POLICY`. Proximidad no resuelve el grosor ni sustituye la política exacta cuando gap=0. El A de foca añade `MANUAL_SEQUENCE_REQUIRED`, `MANUAL_ORDER_MISMATCH` y `COMPACT_MARK_REVIEW` en el proyecto automático original. Esto es una restricción de su estado documental, no una causa de extracción. Se usó el original pedido, no la copia semántica producida durante otra misión.

Los controles muestran más bloqueos: trayectoria cerrada, extremos no coincidentes, gap mayor al máximo, ángulos de tangente/conector, bifurcación y recorridos no consecutivos. La pata tiene posiciones 131 y 134: no se movieron los intermedios. Cabra 0106 tiene grosor compatible con 0107 y aun así no es elegible. El grosor es una limitación relevante, **no la única**. El comparador conserva null/limitaciones cuando corresponde; un rechazo no prueba que una hipotética unión sería artísticamente incorrecta, solo que no está autorizada por ese contrato.

Las guardas actuales protegen un modelo de ancho constante. Unir segmentos de distinto ancho en un path con un solo `stroke-width` no preserva generalmente la silueta. No se recomienda modificar esas guardas para representar afinamientos.

## Arquitectura: comparación A–D

Auditoría de consumidores y referencias concretas: [architecture-audit.md](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/renderer/architecture-audit.md). Documento, SVG, preview, reproductor y exportación Canvas usan anchos escalares. El reproductor reparte progreso por suma de longitudes y sitúa la mano en el path activo: **no añade tiempo de viaje ni una pausa por path**. Los dos A ya son vecinos orientados con gap=0, por lo que este expediente no demuestra un salto extra entre sus piezas ni un ahorro de tiempo al unirlas.

| Alternativa | Beneficio posible | Límite demostrado y riesgos | Complejidad y compatibilidad |
|---|---|---|---|
| **A. Extracción** | Preservar cadena, perfil y procedencia antes de IDs; distinguir corte topológico de partición por ancho y evitar cortes artificiales si se prueban. | El corte observado también representa variación real de tinta. Suprimirlo con ancho escalar aplana el perfil. Reextraer históricos puede cambiar IDs, organización y color. | Media para diagnóstico/procedencia; alta si cambia la representación. Limitar cualquier futuro comportamiento a nuevas extracciones opt-in. |
| **B. Unidades lógicas** | Mantener tinta, IDs y anchos exactos; coordinar miembros orientados y cronología como gesto, distinto de grupos organizativos. | No recupera un perfil perdido ni mejora los dos A ya continuos/consecutivos. Asociar mal un detalle o rama cambia narrativa; no mover ni invertir silenciosamente. | Media. Contrato explícito de pertenencia, orientación, huecos/ramas y fallback legacy; hoy no existe tal contrato. Requiere consumidores de reproducción/exportación coherentes. |
| **C. Trayectoria + perfil de ancho** | Expresar directamente el afinamiento que `_widths` ya mide; mano sobre una trayectoria central y tinta progresiva de ancho variable. Es la correspondencia más directa con la causa observada. | El perfil estimado no garantiza silueta original exacta; uniones, huecos, caps, cruces y simplificación requieren prueba. No tiene beneficio temporal demostrado en esta muestra. | Alta: representación versionada, validador, edición, inversión del perfil, renderer, export y contexto cromático. Históricos conservan su ancho constante; no migración implícita. Recomendada solo como prototipo aislado inicial. |
| **D. Trayectoria separada de tinta** | Conservar una silueta/tinta compleja y revelar según otra trayectoria; puede representar más que un perfil transversal. | Mapear progreso a región puede anticipar ramas o revelar vecinos; relacionar edición, trayectoria, tinta y color es difícil. | Alta/muy alta. SVG permite máscaras, pero whitelist/importación y renderers actuales no aceptan ese contrato sin adaptación. Fallback histórico explícito imprescindible. |

Para C, la representación conceptual sería una centrolinea y muestras de ancho indexadas por longitud de arco, con unidades y tolerancias definidas; no una lista introducida en el campo escalar actual. Invertir exige invertir dirección y perfil; editar/recortar exige recalcular o transportar las muestras, no conservarlas ciegamente. La mano sigue la centrolinea, pero el revelado debe generar la envolvente parcial con caps y uniones coherentes. El SVG convencional no representa un perfil `w(s)` mediante `stroke-width`: habría que exportar un contorno relleno o una subdivisión/fallback explícita. Los archivos históricos seguirían leyendo sus strokes escalares sin cambios.

El color puede conservar sus datos mientras cambia la frontera de tinta que da sentido a regiones/rellenos. Por tanto no basta preservar JSON cromático: se debe contrastar tinta final, barreras, regiones y composición. En el prototipo recomendado no se tocarían capas históricas ni el documento v2; una futura integración requeriría decidir versión y compatibilidad, además de todas las rutas de reproducción/exportación.

Fuentes primarias normativas: [SVG 2: stroke-width](https://www.w3.org/TR/SVG2/painting.html#StrokeWidth), propiedad escalar por elemento; [SVG 1.1: masking/clipping](https://www.w3.org/TR/SVG11/masking.html), mecanismos posibles para D cuya existencia normativa no acredita soporte en TrazoStudio.

## Respuestas y siguiente decisión

1. **¿Causa relevante?** Existe y explica 2 de los 9 controles/candidatos examinados. No está medida su importancia poblacional; tampoco todo corte por ancho es afinamiento.
2. **¿Etapa?** Tras extracción/unión de cadenas y estimación de ancho, al dividir por variación de grosor; antes de aproximar/exportar curvas. Otros casos nacen del grafo, ciclos o nodos aislados.
3. **¿Proporción?** 2/9 (22,2 %) en muestra intencional fija; sin extrapolación ni campaña exhaustiva.
4. **¿Función artística?** Los dos A conservan remates afinados de contornos visibles. Otros son detalle facial, pata ramificada, ensanchamientos y marcas de intención incierta. No se autorizó retirada alguna.
5. **¿Por qué no fusionan?** Anchos distintos y política de tangencia, además de estado manual, marcas compactas, bifurcaciones, gap o consecutividad según caso. La unión escalar no resuelve tinta variable.
6. **¿Dónde intervenir?** La extracción es el lugar para conservar cadena y perfil nativos; la organización debe mantener la semántica y no compensar una limitación de representación mediante borrados/reordenaciones. El renderer deberá consumir una representación nueva si se adopta C. Esta muestra no demuestra una deficiencia temporal que se resuelva solo organizando.
7. **¿Primera implementación?** Someter a aprobación un **prototipo C externo/aislado, sin integración ni migración**, sobre los dos A y los controles, conservando el perfil nativo y comparando contra la misma máscara y salida escalar. Aprobar integración solo si preserva/mejora la tinta con mano y progresión coherentes, sin anticipación de ramas, y con exportación/color/roundtrip verificados. Si no supera esa comparación, conservar la representación actual; el menor número de paths no es criterio de éxito.

No se ejecutó ese prototipo. Tampoco se implementaron B, C, D ni mejoras de extracción. La recomendación inicial condicional de B del especialista en renderer se refina aquí con la evidencia de que los dos A ya son consecutivos: B no tiene beneficio demostrado en ellos. Los informes previos se conservan sin reescribirlos como si hubieran partido de esta conclusión.

## Revisión, preservación y cierre

[Informe independiente compacto](../../../artifacts/evidence/TS-ENGINE-TAPERED-STROKE-DIAGNOSTICS-001/independent-review.md). El revisor contrasta por separado fuentes, máscaras, XML por ID, simulaciones, figuras y alcance de la recomendación. Sus reservas no se sustituyen por un PASS global de arquitectura.

Baseline propia de **281 archivos protegidos** (producto, motor, renderer, EditorDocument, agentes, skills/configuración y tres originales). Comprobación final en `preservation-final.json`; no se normalizaron archivos ni se alteraron proyectos. Los scripts y vistas son artefactos externos de investigación. Matplotlib se utilizó desde una carpeta temporal, sin modificar dependencias del producto. Sin nuevas ilustraciones, commits ni push. Fin de la investigación; pendiente evaluación del arquitecto y del Owner.
