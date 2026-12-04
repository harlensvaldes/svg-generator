# Fusión exacta y controlada de recorridos

La misma herramienta permite ahora una modalidad explícita de
[conexión por proximidad](stroke-merge-proximity.md), con una única recta añadida,
tolerancias y comprobación de terceros. La modalidad **Exacta** y sus políticas
descritas aquí conservan su alcance sin geometría nueva y siguen como default.

TS-ENGINE-STROKE-MERGE-EXACT-001. Disponible en el inspector integrado y en `StudioEditor.organization`. Une dos entidades mediante sus segmentos existentes, con una decisión explícita del operador. El diagnóstico no aplica fusiones.

## Uso en Studio

Recarga Studio, abre una copia del proyecto y entra en **Trazos → Diagnóstico y edición → Fusión**. El botón está sobre el visor, junto a Zonas y grupos. La tarjeta flota dentro del visor: arrástrala por la cabecera o muévela con las flechas al enfocar su título. Cerrar y reabrir, o cambiar de pestaña, conserva la simulación mientras siga vigente. La cabecera permanece visible y el contenido tiene desplazamiento propio.

1. En **Candidatos y orientación explícita**, pulsa **Consultar candidatos de fusión**. Describe coincidencias, proximidad, orientaciones e incompatibilidades; muestra hasta 30 alternativas o las correspondientes a los dos IDs seleccionados. Selecciona los IDs con el inspector/editor habitual.
2. Selecciona exactamente dos recorridos consecutivos de la secuencia manual vigente. Si hace falta, marca **Invertir explícitamente [ID]** para cada participante. Toda inversión se registra.
3. La política predeterminada exige continuidad tangente analítica exacta y mismo sentido. Para examinar una esquina, activa **Evaluar unión redonda opaca con giro**. Esta opción solo permite tinta opaca compatible y caps/joins redondos; conserva las demás guardas. Revisa siempre su apariencia.
4. Pulsa **Simular fusión**. Examina Anterior, Posterior simulado y Diferencia geométrica estimada; usa la ampliación y la evidencia estructurada de geometría, IDs, longitudes, referencias y secuencia. Rojo indica pérdida estimada y azul adición estimada. Los colores reales del documento no cambian.
5. **Comparar píxeles de las vistas** mide diferencias RGBA de esas proyecciones en el navegador. El mapa magenta y su PNG son evidencia local a ese encuadre, resolución y navegador. Un resultado cero no certifica todos los tamaños ni la reproducción completa.
6. Cuando la decisión esté autorizada, pulsa **Aplicar fusión**. Se verifica de nuevo la vigencia y se crea una sola entrada en el historial real. Despliega **Recibo de la transacción y estado observado** para descargar la procedencia y el resultado. **Deshacer fusión / cambio** y **Rehacer cambio** reutilizan el historial existente.

Cambiar selección, inversión, configuración, sesión o revisión invalida la simulación. Durante la aplicación se mantiene el bloqueo hasta recibir el resultado. **Cancelar simulación** se habilita mientras se está calculando; no revierte una modificación aplicada. Guardar y abrir utilizan el proyecto completo existente; conserva el original en un archivo separado.

El inspector independiente continúa siendo de solo lectura y conserva diagnóstico, filtros, selección, zoom y vistas. No incorpora controles de aplicación ni un segundo historial.

## API estructurada

Discovery en `getCapabilities()` describe las mismas schemas que valida el runtime. La consulta es síncrona; las simulaciones y aplicaciones son asíncronas.

```js
const api = StudioEditor.organization;
await api.ready;
const query = api.findMergeCandidates({maxCandidates:10000});
if (query.status !== 'ok') throw Error(JSON.stringify(query.errors));
console.log(query.report.status, query.report.stats, query.report.candidates);

// El operador elige una alternativa tras estudiar sus advertencias.
const candidate = query.report.candidates.find(c => c.eligible);
const request = candidate && {
  expected: query.expected,
  ids: candidate.ids,
  reverseIds: candidate.reverseIds,
  config: {inkCells:4096, maxSamples:128}
};
const preview = request && await api.simulateMergeStrokes(request);
console.log(preview); // Solo simula. No aplica cambios automáticamente.
```

Para consultar giros explícitamente, utiliza `junctionPolicy:'round-opaque-explicit'` tanto en consulta como en simulación y aplicación. El default es `tangent-continuous`. Proximidad es solo un filtro de consulta: ni esta opción ni `proximity` autorizan ajustar extremos.

Una aplicación decidida por el operador reutiliza exactamente los IDs, inversiones, configuración y `expected` de su simulación:

```js
// Ejecutar únicamente tras evaluar preview.status, impacto y autorización.
const receipt = await api.mergeStrokes({
  ...request, expected:preview.expected, requestId:crypto.randomUUID()
});
console.log(receipt.status, receipt.mapping, receipt.capsJoinAssessment);
api.getRequestStatus(receipt.requestId);
// Restauración/reaplicación cuando el operador lo decida:
api.undo({expected:api.getDocument().expected});
api.redo({expected:api.getDocument().expected});
```

`simulateMergeStrokes(request,{signal,onProgress})` permite cancelación/progreso; `mergeStrokes(request,{signal})` respeta cancelación antes del commit. Un cálculo parcial nunca acredita equivalencia gráfica. Aplicar vuelve a preparar y validar la operación; la UI exige además una simulación vigente.

Se comparte con eliminación el transactor, registro `requestId`, guardas, recibos e historial. Mismo ID/contenido devuelve el recibo original sin volver a aplicar, incluso después de undo; contenido diferente produce conflicto. El registro vive en la página, no entre recargas. `applied_visualization_failed` significa que el commit ocurrió y falló la actualización posterior; `indeterminate` exige reconciliar el estado antes de repetir. No interpretar ninguno como rollback.

En Node: `const {toolkit}=require('./studio/herramientas/trazos-deterministas/src/node.js'); const kit=toolkit();`. Las operaciones puras son `kit.merge.candidates(document,config)`, `kit.merge.prepare(document,ids,reverseIds,policy)` y `await kit.merge.simulate(document,ids,reverseIds,config,options)`. Devuelven documentos hipotéticos; no escriben archivos, sesiones ni proyectos completos.

## Integridad e identidad

El ID resultante es el del primer participante en la secuencia efectiva, independientemente del orden de IDs solicitado. El segundo deja de existir como entidad independiente. `mapping` conserva `sourceIds`, `resultId`, `removedIds`, `reverseIds` y política de identidad en simulación/recibo, fuera del formato documental. Conserva el recibo junto a tu copia si necesitas esa procedencia después de cerrar la página.

Se concatenan los segmentos SVG absolutos analizados por EditorDocument, tras las inversiones explícitas, sin añadir conexión, suavizar, simplificar ni reconstruir curvas. La prueba compara todos los segmentos orientados. La notación textual `d` puede normalizarse; las coordenadas numéricas de los segmentos se conservan. Se conserva exactamente cada registro no participante y su orden relativo. Se filtran miembros del segundo ID en grupos y orden manual; zonas, grupos y entidades vacías permanecen. No se modifica EditorDocument ni su lock.

Esta modalidad exige documento versión 2, orden manual vigente y coherente, recorridos abiertos y extremos exactamente iguales. Rechaza diferencias de grosor/color/atributos organizativos o visuales, transparencia, caps/joins distintos de round, atributos o referencias desconocidos, pertenencias distintas de grupos, marcas compactas de longitud ≤ grosor, un tercer extremo en la unión, cierre geométrico y tangentes de arco no demostradas. La comprobación de bifurcación usa extremos; no es un análisis completo de intersecciones/topología.

No se regenera color. Se mantienen `flatColorSnapshot`, `flatColor`, `colorEditor` y assets; `sourceStrokes` conserva la extracción original. Las referencias desconocidas a los IDs participantes dentro del documento se rechazan. Conservar datos cromáticos no sustituye revisar su relación visual con los recorridos ni demuestra equivalencia de apariencia.

## Medidas y límites

La consulta examina solo vecinos de secuencia y cuatro orientaciones por pareja; no recorre todos los pares ni reordena terceros. Informa exactitud, distancia, tangentes y método, ángulo, longitud, grosor, atributos, pertenencias, posiciones y causas de rechazo. `report.status` distingue complete/partial. Defaults: proximity=1 px, maxCandidates=500 y maxChecks=50000 parejas; topes 10000 y 200000. El panel solicita hasta 10000 candidatos y muestra una selección acotada.

Simulación y eliminación comparten `kit.deletion.compareDocuments`, con un único cálculo acumulado: pérdida de tinta de los participantes anteriores frente a la unión de todos los recorridos locales posteriores; adición de la unión posterior frente a la anterior dentro del encuadre analizado. `selectedInkArea` es el área de los participantes; el campo histórico `removedInkArea` queda null en una comparación genérica/fusión. `lostInkArea`, `addedInkArea` y `retainedCoverageArea` son estimaciones, en px². No se suman coberturas entre pares.

Se informa resolución, muestras, candidatos, límites y tiempo. Es una cuadrícula binaria sobre polilíneas con caps redondos; omite composición, color, opacidad y tiempo, y carece de cota certificada de error. Si faltan participantes resueltos, se agota presupuesto o se cancela, devuelve partial y áreas null. Incluso complete significa cálculo terminado con esos límites. Los defaults de cobertura y límites son los de [eliminación](stroke-deletion.md#medidas-y-límites). El raster usa las vistas del inspector y tiene un tope de cuatro millones de píxeles.

`geometry` informa segmentos/longitudes añadidos y retirados iguales a cero, longitudes antes/después y su delta medido. Las longitudes curvas reutilizan la cuadratura existente. La conservación de segmentos, la cobertura estimada y la diferencia raster son evidencias diferentes. `appearanceEquivalent` y `capsJoinAssessment.rasterEquivalent` nunca se convierten automáticamente en true.

`sequence.independentEntitiesRemoved=1` y `penLiftsRemoved=1` describen solo el límite entre las dos entidades en la unión. No miden ahorro de viaje o duración; las inversiones explícitas pueden cambiar desplazamientos respecto a vecinos. La conectividad informa remapeo de identidad sin retirada de geometría, sin certificar topología completa. La equivalencia temporal y la mejora artística requieren evaluación separada.

## Evaluación reproducible

`node scripts/stroke_merge_browser_evidence.cjs` utiliza Chrome/Playwright locales, Studio en `http://127.0.0.1:8765` y un contexto aislado. Consulta bar/maniquí/cabra, simula los cinco candidatos reales bajo la política explícita y aplica solo el favorable con diferencia raster local cero sobre una copia. Comprueba simulación inmutable, UI, inversiones, recibo, undo/redo, guardado/reapertura y color; captura el renderer existente al 25/50/75/100 % de avance normalizado. Las rutas locales de herramientas están en el script. Las capturas son evidencia derivada, no nuevas ilustraciones.

Resultados, alternativas adversas y copia editada están en `artifacts/evidence/TS-ENGINE-STROKE-MERGE-EXACT-001/`. Véase el [informe compacto](closures/TS-ENGINE-STROKE-MERGE-EXACT-001/RESULTS.md). No se efectúan fusiones masivas, nuevas conexiones, resolución de solapamientos parciales, Drawing Units ni optimización autónoma.
