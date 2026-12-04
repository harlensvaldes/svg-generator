# Eliminación controlada de recorridos

TS-ENGINE-STROKE-DELETION-001. La eliminación es una decisión explícita del usuario o del operador autorizado. Un hallazgo diagnóstico, incluso de identidad geométrica, nunca aplica cambios por sí mismo.

## Uso en Studio

Recarga Studio, abre una **copia** del proyecto y entra en Trazos. Selecciona IDs con el inspector/editor y abre **Diagnóstico y edición**, sobre el visor, y elige la pestaña **Eliminación**. La tarjeta se puede arrastrar por su cabecera y cerrar sin perder una simulación vigente.

1. Pulsa **Simular eliminación**. El documento y el historial no cambian.
2. Examina Anterior, Posterior simulado y Diferencia geométrica estimada. Las vistas comparten encuadre y pueden ampliarse. Consulta longitud, tinta exclusiva retirada, referencias, conectividad, secuencia y advertencias cromáticas.
3. Opcionalmente pulsa **Comparar píxeles de las vistas**. El navegador rasteriza ambas proyecciones en el mismo encuadre/resolución, excluye pies/metadatos y muestra diferencias RGBA en magenta, con PNG descargable y procedencia del navegador.
4. Solo si la decisión está autorizada, pulsa **Aplicar eliminación**. Se comprueba de nuevo sesión, revisión, huella e IDs; se crea una sola entrada en el historial real. Puedes descargar el recibo de transacción.
5. **Deshacer eliminación / cambio** y **Rehacer cambio** usan el historial existente. Los controles generales y sus atajos siguen disponibles. Guardar descarga el proyecto; para las evaluaciones se utiliza siempre una copia separada.

Cambiar selección, documento o configuración invalida la simulación. Durante la aplicación se mantiene el bloqueo del flujo hasta recibir el resultado; no se interpreta una cancelación visual como rollback. Una simulación puede cancelarse. Si una respuesta indica `applied_visualization_failed` o `indeterminate`, consulta el recibo/estado e historial antes de repetir: no significa que no haya ocurrido una modificación.

El inspector independiente conserva la lectura del original. No se habilita exportación de `.trazo` optimizado desde ese modo: necesita un servicio completo de escritura de proyecto y contexto cromático, fuera de esta ampliación. El núcleo de simulación sí es compartido con Node y navegador.

## Acceso programático

```js
const api = StudioEditor.organization;
await api.ready;
const current = api.getDocument();
const request = {
  expected: current.expected,
  ids: ['stroke-1366'],
  config: {inkCells:4096, maxSamples:128}
};
const preview = await api.simulateDeleteStrokes(request);
// Misma consulta: await api.inspectDeletionImpact(request)
if (preview.status === 'simulated') {
  console.log(preview.impact.coverage, preview.impact.warnings);
  // Aquí el operador evalúa el impacto y decide; el ejemplo NO aplica cambios.
}
```

Una modificación **autorizada por el operador**, usando los IDs exactos y el expected de su simulación:

```js
const receipt = await api.deleteStrokes({
  requestId: crypto.randomUUID(),
  expected: preview.expected,
  ids: request.ids,
  config: request.config
});
api.getRequestStatus(receipt.requestId);
// Cuando se decida restaurar/reaplicar:
api.undo({expected:api.getDocument().expected});
api.redo({expected:api.getDocument().expected});
```

Discovery proporciona schemas en `getCapabilities()`. Las consultas son asíncronas salvo las operaciones de historial. Se rechazan IDs inexistentes, duplicados, vacíos, datos inválidos y expected obsoleto. El modelo vigente exige conservar al menos un recorrido; eliminar todos se rechaza. Los resultados retornados están desacoplados de la caché.

`simulateDeleteStrokes(request,{signal,onProgress})` permite cancelar el análisis; `deleteStrokes(request,{signal})` respeta cancelación antes del commit. La simulación se mantiene hipotética incluso si produce cobertura parcial. Aplicar no requiere manipular sliders, coordenadas ni botones: utiliza la misma fachada que la interfaz.

El registro de requestId se comparte con las transacciones de organización. Mismo ID/contenido devuelve el recibo original sin repetir, incluso tras undo. Otro contenido con ese ID se rechaza. Una petición simultánea con el mismo ID se reconoce como en curso y no se ejecuta dos veces. El registro es local a la página y se pierde al recargar: hay que conservar el recibo fuera y volver a inspeccionar, no asumir que una nueva sesión recuerda operaciones anteriores.

Offline, `toolkit().deletion.prepare(document,ids)` devuelve el documento siguiente y la prueba de conservación de supervivientes. `await toolkit().deletion.simulate(document,ids,config,options)` devuelve `{next,impact,integrity}` sin escribir documentos/archivos ni historial. No es un escritor de proyectos completos.

## Qué conserva y qué cambia

Se reutiliza `EditorDocument.removeStrokes`. Los supervivientes mantienen exactamente sus registros, geometría, IDs, dirección, grosores, colores/estilos disponibles y orden relativo. Se filtran `group.members` y `manualOrder`; grupos y zonas, incluidos los que quedan vacíos, se conservan. La limpieza posterior sigue siendo explícita y separada. Referencias desconocidas a IDs retirados, tanto en claves como en valores de metadatos, producen rechazo conservador.

La prueba específica `integrity.ok` acredita la retirada autorizada y conservación restante. **No** se convierte en PASS de conservación íntegra D0/Df del diagnóstico anterior. Las simulaciones no alteran selección, historial, revisión, dirty ni contexto cromático.

El render y guardado actuales reconstruyen el SVG derivado y el recuento `result.paths`; `sourceStrokes` conserva el resultado original del motor para trazabilidad. No se regenera color. Se mantienen `flatColorSnapshot`, `flatColor`, `colorEditor` y los assets originales. Retirar límites de tinta puede cambiar el aspecto de las cavidades y su correspondencia con regiones coloreables: conservar el archivo de color no prueba equivalencia de su relación visual con los trazos nuevos. Esa consecuencia requiere revisión explícita.

## Medidas y límites

La cobertura calcula tinta seleccionada menos la **unión acumulada de todos los supervivientes locales** cuyas cajas intersectan el área seleccionada. No suma resultados entre pares. Se informa `removedInkArea`, `lostInkArea`, `retainedCoverageArea`, `lostFraction`, resolución, candidatos, muestras, omisiones y límites. Las áreas son px², la longitud px de imagen y la fracción 0–1.

Es una estimación binaria de polilíneas con extremos redondos, que ignora opacidad, color, composición y tiempo. Un cero estimado no demuestra que retirar sea seguro. Si falta preparar candidatos, se agota presupuesto, se cancela o algún recorrido seleccionado no tiene muestras resueltas, el informe indica **partial**, áreas `null` e IDs no resueltos; no inventa pérdida cero. Incluso resuelto, el muestreo no tiene cota certificada de error ni detecta toda diferencia subcelda. Consultar configuración completa y advertencias antes de decidir.

Defaults: inkCells=4096, sampleStep=1, maxSamples=128, maxSegments=1024, maxWalkerPoints=8192, maxCandidateStrokes=10000, maxDistanceChecks=2000000 y connectivityTolerance=1. Se aplican límites superiores, documentados por discovery. Las longitudes reutilizan la geometría existente; las curvas/arcos pueden depender de cuadratura y muestreo.

La conectividad usa proximidad entre extremos, no topología completa ni significado artístico. El orden relativo se conserva, pero retirar longitud altera la cronología de reproducción. Las vistas del inspector representan geometría/grosor/color y no reproducen todos los atributos extra de estilo. La comparación raster compara **esas proyecciones a la resolución indicada**, no el raster fuente ni la reproducción completa: depende del navegador y no autoriza una eliminación automática. Incluye límite de cuatro millones de píxeles y descarta resultados de una selección o sesión ya cambiadas.

## Evaluación reproducible

`node scripts/stroke_deletion_browser_evidence.cjs` simula ambas alternativas de los seis pares A/B del bar; aplica solo dos casos sobre una copia aislada, usa undo/redo y descarga/reabre una copia editada. `python scripts/stroke_deletion_raster_evidence.py` compara capturas progresivas del renderer existente y produce mapas derivados de diferencias. `node scripts/stroke_deletion_ui_evidence.cjs` prueba el flujo humano y una alternativa adversa sin aplicarla. Los scripts usan el Playwright/Chrome ya disponibles en este entorno; sus rutas locales se registran en la evidencia.

Los datos/capturas/copias de evaluación están en `artifacts/evidence/TS-ENGINE-STROKE-DELETION-001/`. Los originales no se modifican. No se retiran los 974 hallazgos, se fusionan recorridos ni se añaden conexiones. El [informe de resultados](closures/TS-ENGINE-STROKE-DELETION-001/RESULTS.md) distingue medidas, pruebas, limitaciones y aceptación del Owner.
