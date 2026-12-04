# Fusión por proximidad

TS-ENGINE-STROKE-MERGE-PROXIMITY-001 amplía la [fusión controlada existente](stroke-merge.md). El default sigue siendo **Exacta**, con sus políticas anteriores. Proximidad es una elección explícita: conserva los segmentos originales orientados y añade **una única recta L**, sin desplazar extremos, suavizar ni reconstruir curvas. Una separación corta puede ser deliberada; ningún candidato se aplica automáticamente.

## Uso humano

Recarga Studio, abre una copia y entra en **Trazos → Diagnóstico y edición → Fusión**. La tarjeta sigue siendo arrastrable y utiliza la selección del inspector.

1. En **Modalidad, tolerancias y orientación explícita**, elige **Proximidad (añade una recta)**. Ajusta separación máxima, tolerancia entre tangentes y tolerancia de dirección del conector respecto a cada tangente. Los valores iniciales son 1 px y 30°/30°; son ajustes de partida, no umbrales universales óptimos.
2. Consulta candidatos y selecciona exactamente dos IDs consecutivos de un orden manual coherente. La consulta distingue orientaciones, coincidencia exacta, distancia, ángulos, relación distancia/grosor, pertenencias, atributos e incompatibilidades. Cualquier inversión debe marcarse explícitamente.
3. Pulsa **Simular fusión**. Examina ambos originales, resultado posterior, diferencia geométrica y **Segmento nuevo resaltado (vista aparte)**. Esta última vista señala la recta nueva en naranja y no cambia los colores documentales. Todas las vistas pueden ampliarse.
4. Revisa coordenadas, longitud añadida, cobertura global, tinta total del conector, tinta nueva exclusiva, intersecciones, referencias y secuencia. **Comparar píxeles de las vistas** rasteriza solo antes/después, sin incluir el resaltado explicativo ni metadatos.
5. Si el operador decide conectar, pulsa **Aplicar fusión**. Requiere una simulación vigente y completa de proximidad, con intersecciones despejadas. Cambiar modo, parámetros, inversiones, selección, revisión o sesión invalida el resultado. Descarga el recibo y utiliza deshacer/rehacer del historial real.

Cancelar detiene una simulación pendiente; no revierte un commit. Una simulación parcial sigue siendo examinable y permite comparación raster, pero **Aplicar** queda deshabilitado. Guardar descarga un proyecto completo separado; conserva el original. Cerrar la tarjeta o cambiar de pestaña conserva una simulación que siga vigente.

La casilla de unión redonda con giro mantiene su alcance para **extremos coincidentes**, incluso si se solicitó Proximidad. Una separación cero se clasifica como fusión exacta y nunca añade una recta degenerada; sigue cumpliendo la política exacta elegida.

## API y contrato

Los mismos métodos y schemas se anuncian en `StudioEditor.organization.getCapabilities()`. No hay otro transactor, servidor de fusión ni acceso gráfico obligatorio.

```js
const api = StudioEditor.organization;
await api.ready;
const config = {
  mode:'proximity', maxGap:1,
  maxTangentAngle:30, maxConnectorAngle:30,
  maxIntersectionChecks:20000, maxCandidates:10000
};
const found = api.findMergeCandidates(config);
const candidate = found.status === 'ok' &&
  found.report.candidates.find(c => c.eligible && c.mode === 'proximity');
// El operador elige y revisa; encontrar no modifica el dibujo.
const request = candidate && {
  expected:found.expected, ids:candidate.ids,
  reverseIds:candidate.reverseIds, config
};
const preview = request && await api.simulateMergeStrokes(request);
console.log(preview?.impact?.geometry, preview?.impact?.connectorCoverage);
```

Tras la evaluación y decisión explícita, `await api.mergeStrokes({...request, expected:preview.expected, requestId:crypto.randomUUID()})` aplica la propuesta. Conservar exactamente parámetros, IDs, orientaciones y expected. `getRequestStatus`, `reconcile`, `undo` y `redo` mantienen sus contratos; el registro de recibos vive en la página, no entre recargas. Una operación repetida con mismo ID/contenido no vuelve a ejecutarse; otro contenido con ese ID se rechaza. Los estados de commit confirmado, fallo posterior de visualización e indeterminado conservan su significado anterior.

`simulateMergeStrokes(request,{signal,onProgress})` permite cancelación/progreso; aplicación respeta cancelación antes del commit. Una comparación parcial de proximidad produce simulación consultable, pero se rechaza al aplicar. La modalidad exacta conserva su comportamiento anterior ante cobertura parcial, sin afirmar equivalencia visual.

En Node: `kit.merge.candidates(document,config)`, `kit.merge.prepare(document,ids,reverseIds,config)` y `await kit.merge.simulate(document,ids,reverseIds,config,options)`. `prepare` mantiene compatible su cuarto argumento antiguo como string de política exacta. El núcleo no escribe archivos, historial ni proyectos completos y captura sus entradas antes de los cálculos asíncronos.

| Parámetro | Inicio y rango | Significado |
|---|---|---|
| `mode` | exact / proximity; default exact | Autoriza explícitamente una recta cuando hay separación |
| `maxGap` | 1 px; positivo finito | Separación máxima inclusiva en Proximidad |
| `maxTangentAngle` | 30°; 0–180 | Ángulo máximo inclusivo entre tangentes de entrada/salida |
| `maxConnectorAngle` | 30°; 0–180 | Ángulo máximo inclusivo de la recta respecto a cada tangente |
| `maxIntersectionChecks` | 20000; entero 1–200000 | Presupuesto global de intersecciones de la consulta; propio en preparación individual |
| `proximity` | 1 px; positivo finito | Radio de consulta de la modalidad exacta; no autoriza geometría nueva |

Los restantes límites de candidatos, muestreo y comparación son los del toolkit existente y discovery. Una consulta solo examina vecinos de secuencia y cuatro orientaciones por pareja; no reordena terceros ni busca parámetros óptimos. Informa comprobaciones de intersección y estado complete/partial. Un presupuesto agotado nunca convierte una orientación no examinada en compatible.

## Evidencia e integridad

`geometry.mode` es la modalidad real. `geometry.connector` informa `start`, `end`, `d`, `length`, `width`, `angles`, `distanceWidthRatio` e `intersectionAssessment`. Proximidad declara `addedSegments:1`, longitud añadida y cero segmentos originales retirados. La suma de segmentos anteriores orientados + L + segmentos posteriores se compara con el parser del resultado. La longitud curva y su delta medido conservan las limitaciones de cuadratura existentes.

El ID resultante sigue siendo el primero en la secuencia. `mapping`, orientaciones, parámetros normalizados, recta y evidencia quedan en simulación/recibo y operación; no se añaden campos de procedencia al documento. Se conservan exactamente los registros no participantes y el orden relativo; se actualizan miembros del segundo ID y orden manual. Se mantiene una sola entrada de historial, con guardas de sesión/revisión/huella antes y después del cálculo.

Permanecen las guardas de compatibilidad visual/organizativa, tinta opaca round, marcas compactas, bifurcaciones, referencias desconocidas, cierres y tangentes de arco no demostradas. Conectar no regenera color; se conservan snapshot, `flatColor`, `colorEditor` y assets. La relación visual con regiones coloreables puede cambiar aunque sus datos permanezcan iguales.

`intersectionAssessment` distingue clear, blocked e indeterminate. El método usa filtrado de cajas conservadoras, predicados de rectas y subdivisión de envolventes de control de cúbicas, con presupuesto y profundidad acotados. Comprueba la **línea central nueva frente a líneas centrales de terceros**, incluidos contactos/solapamientos. Cruces, contactos o resultados no resueltos se rechazan; no hay una autorización para ignorarlos en este hito. Arcos de terceros que no puedan descartarse por envolvente se declaran indeterminados. La aritmética es finita y conservadora; no certifica toda la topología de tinta, solapamientos por grosor, auto-intersecciones con participantes ni intención artística.

## Tinta y comparación

La cobertura global reutiliza `compareDocuments`: pérdida de los participantes antes frente a la unión posterior; adición posterior frente a la unión anterior, en el área analizada. El análisis local del conector reutiliza **el mismo algoritmo**, con una entidad temporal externa al documento:

- `connectorCoverage.connectorInkArea`: área estimada completa de la recta con sus caps redondos.
- `exclusiveInkArea`: parte de esa tinta que no estaba cubierta por **la unión de todo el dibujo original**, incluidos ambos participantes y terceros.
- `overlappedInkArea`: tinta del conector ya cubierta por esa unión.

Son áreas binarias muestreadas en px², no medidas de composición o color ni igualdad raster. El cálculo local y el global tienen encuadres/resoluciones distintos; no exigir igualdad numérica entre ellos. Se informan muestras, celdas, candidatos, omisiones, resolución, presupuestos y razón de parcialidad. Si falta resolución o hay candidatos con muestreo limitado, las áreas derivadas del conector son null y se bloquea la aplicación de proximidad. Incluso complete significa cálculo terminado con esos límites, sin cota certificada de error.

El raster nativo compara exclusivamente las proyecciones antes/después en igual encuadre y resolución, con límite de cuatro millones de píxeles. La vista naranja del conector está separada; no contribuye artificialmente a la medida. Se conservan `appearanceEquivalent:false` y `rasterEquivalent:false`: ningún cero muestreado se convierte en garantía visual.

Se retira un límite entre entidades en la unión, pero se añade longitud de dibujo y pueden cambiar tiempos, avance y viajes de vecinos. No se convierte una reducción de paths en mejora artística ni ahorro de duración. Las capturas del renderer por avance normalizado no son una película cronometrada de reproducción natural.

## Reproducción de las pruebas

`node scripts/stroke_merge_proximity_evidence.cjs` utiliza Chrome/Playwright locales y Studio en `http://127.0.0.1:8765`, en un contexto aislado. Conserva consultas del bar/maniquí/cabra, casos reales rechazados y simulados, un proyecto sintético etiquetado, comparación nativa, aplicación UI, recibo, undo/redo, guardado/reapertura y color. El fixture reutiliza la imagen y datos de color del bar solo como contenedor de proyecto; sus tres recorridos son sintéticos y no se presenta como una mejora del bar. Los originales nunca se sustituyen. Capturas y mapas son evidencia derivada, no ilustraciones generadas.

La auditoría inicial de 469 orientaciones y las evidencias están en `artifacts/evidence/TS-ENGINE-STROKE-MERGE-PROXIMITY-001/`. El [informe compacto](closures/TS-ENGINE-STROKE-MERGE-PROXIMITY-001/RESULTS.md) distingue resultados técnicos, límites y evaluación pendiente del Owner.
