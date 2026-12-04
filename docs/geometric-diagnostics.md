# Diagnóstico geométrico de trazos

Extensión local del inspector existente, TS-ENGINE-GEOMETRIC-DIAGNOSTICS-001. No modifica dibujos, colores, orden, dirección, zonas, grupos, historial ni archivos originales. Los informes son externos. Los hallazgos son candidatos a revisión, nunca autorización para eliminar o fusionar.

## Uso directo

**Independiente:** abrir `Abrir visor de trazos.cmd`, elegir el `.trazo` y desplegar **Diagnóstico geométrico · solo lectura** en el panel Detalle. Pulsar Diagnosticar. No requiere servidor. **Studio:** abrir el proyecto, pasar a Trazos y pulsar **Diagnóstico y edición**, sobre el visor. Elegir la pestaña **Diagnóstico** de la tarjeta arrastrable. Comparte tarjeta con Eliminación y Fusión; cambiar de pestaña o cerrar/reabrir no descarta la evidencia vigente. Recargar Studio después de actualizar estos archivos.

Filtrar por categoría y elegir un hallazgo. A es el primer ID mostrado y B el segundo, en el mismo orden de `measures.participants`; no son posiciones de la lista de secuencia. Hay vistas A aislado, B aislado, superposición, coincidencias/diferencias del eje y contexto. Comparten encuadre. A es azul, B naranja discontinuo en superposición; verde indica coincidencia numérica y rojo diferencia. Son colores de presentación. «Ampliar comparación» abre una vista mayor; «Seleccionar y encuadrar» utiliza la selección y el encuadre del inspector. Sus filtros, zoom, dirección, etiquetas y exportación anteriores siguen disponibles.

El detalle desplegable muestra longitudes, extremos, grosor y las dos coberturas del eje y de tinta, área exclusiva de cada participante, resolución y límites. En G/F puede haber un solo participante. H incluye el microtrazo y su vecino evaluado. Descargar informe JSON conserva configuración, huella y evidencia para futuras consultas.

La interfaz cede control durante el cálculo, permite Cancelar y tiene un presupuesto de 60 segundos. Sus valores iniciales son maxPairs=10000, maxSamples=128 e inkCells=2048. Se pueden reducir en «Umbrales y límites configurables» para obtener antes un resultado acotado. **PARCIAL** significa que faltan comparaciones o preparación; nunca se presenta como completo. Un resultado cancelado puede no contener hallazgos. Cambiar el documento invalida el resultado mostrado; la fachada también verifica sesión y revisión.

## Acceso estructurado

```js
const api = StudioEditor.organization;
await api.ready;
api.getCapabilities(); // schemas de consulta y configuración
const control = new AbortController();
const result = await api.diagnose({maxPairs:10000}, {
  signal: control.signal, maxMs:60000
});
// control.abort() cancela cooperativamente desde otro evento.
api.diagnosticResults({category:'B'});
api.diagnosticEvidence(result.report.findings[0].id); // si hay hallazgos
api.compareGeometry({a:'stroke-0001', b:'stroke-0002', config:{inkCells:4096}});
// La selección sigue usando api.select({expected:api.getDocument().expected, ids:[...]})
```

Todas son consultas de lectura salvo la selección visual ya existente. Los resultados retornados no comparten la caché interna. La fachada rechaza evidencia al cambiar documento/revisión, incluso al reabrir el mismo archivo. No utiliza applyOrganization ni crea historial. No se añade REST ni MCP.

```powershell
node studio/herramientas/trazos-deterministas/bin/trazos.js diagnose experiments/mosquitos-test/El-bar-del-zumbido.trazo --out diagnostico.json
node studio/herramientas/trazos-deterministas/bin/trazos.js compare experiments/mosquitos-test/El-bar-del-zumbido.trazo --a stroke-1633 --b stroke-1632 --out comparacion.json
```

`--config configuracion.json` acepta las mismas propiedades. Código de salida 0: análisis terminado según su configuración; 2: parcial; errores de lectura/uso conservan los códigos de la CLI. El escritor impide usar como salida una entrada o dependencia, incluso con `--force`. Un 0 no certifica calidad artística.

Offline Node: `toolkit().diagnostics.run(inventory,config)` o `runAsync(inventory,config,{signal,maxMs,onProgress})`. El inventario se obtiene con `toolkit.inspector.inspect(readFile(ruta))`. `query(report,{category,ids})`, `evidence(report,id)` y `compare(inventory,a,b,config)` reutilizan el mismo núcleo que las interfaces.

## Interpretación y límites

| Categoría | Significado |
|---|---|
| A/B | Identidad normalizada demostrada de segmentos, misma dirección / inversión. Reconoce también subdivisión colineal de rectas. |
| C/D | Contención / solapamiento parcial del eje según muestreo y tangentes aproximadamente paralelas. Son candidatos numéricos. |
| E | Coincidencia aproximada completa del eje, o cobertura de tinta direccional superior a 0,8. Consultar cuál de las medidas la motiva. |
| F | Repetición colineal de segmentos de la polilínea; descarta cruces puntuales. No demuestra detección exhaustiva de tangencias o retrazado curvo. |
| G/H | Corto absoluta y relativamente: aislado / conectado o próximo bajo los criterios activos. La intención artística es desconocida. No se emite G si falta explorar su proximidad; se cuenta en unclassifiedMicro. |

Las unidades son píxeles de imagen, px² y razones 0–1. `axis.AbyB` mide la fracción de A próxima/paralela a B, `BbyA` la recíproca. `ink.AbyB/BbyA` son razones de intersección sobre cada área binaria; `exclusiveA/B` son áreas, no razones. Una cobertura puede ser null si no hay muestras resueltas; no significa cero.

La cobertura de tinta es una **cuadrícula binaria sobre polilíneas con extremos redondos**, limitada a inkCells; informa tamaño de celda y áreas muestreadas. Ignora composición, opacidad y tiempo, aunque conserva atributos disponibles en la evidencia. No es una comparación exacta del raster del navegador. La escala adaptativa de una región grande puede perder marcas subcelda. Más celdas no constituyen una prueba de equivalencia visual.

La geometría usa EditorDocument y `geometry.walker` existentes. Las curvas tienen el límite histórico de 512 puntos por segmento y no hay cota certificada de error geométrico. El núcleo limita sus propias polilíneas y muestras a maxSamples y lo declara. Cúbicas equivalentes con parametrización distinta pueden ser E numérico; A/B se reservan a los casos normalizados demostrables. Distancias/intervalos de A/B exactos son 0/total; no se mezclan con el error de una aproximación intermedia. El cierre Z y el retorno geométrico al inicio siguen siendo conceptos diferentes.

Defaults completos: axisTolerance=.25, proximity=3, microLength=8, microRelative=.01, sampleStep=1, maxSamples=128, inkCells=2048, maxPairs=10000, maxStrokes=10000, maxSegments=1024, maxWalkerPoints=8192, maxCandidateChecks=2000000. Se registran en cada informe. G/H requieren L<=microLength y L/diagonal<=microRelative; además se informa L/grosor y marca compacta, sin atribuirles defecto. Los umbrales de 0,8 de E y coseno>0,98 para alineación son reglas fijas de la versión 1. F usa tolerancia perpendicular 1e-8 px.

El barrido espacial usa cajas existentes expandidas por max(proximity,axisTolerance). Cuenta pares potenciales, comprobaciones, candidatos y evaluados. Si se alcanza maxCandidateChecks, candidateCountComplete=false y el recuento de candidatos es un límite inferior. Límites de trazos/preparación/comparaciones o tiempo producen parcial y recorridos omitidos explícitos. «Completo» significa que se ejecutó el algoritmo configurado, **no** que su muestreo demuestre ausencia universal de redundancias. elapsedMs es telemetría y no forma parte del ID estable. Los IDs y comparaciones usan orden por código, independiente del idioma del sistema.

## Evidencia de esta entrega

`node scripts/geometric_diagnostics_evidence.cjs` reproduce informes locales sobre bar, maniquí, cabra y comparaciones Doodle sin escribir originales. Conserva copias separadas para comprobar reapertura byte a byte; los JSON diagnósticos nunca entran en ellas. Los expedientes históricos no se reescriben. El original del conejo no está disponible en las rutas auditadas: se conserva su antecedente documental y no se reconstruye.

Los datos, capturas, script de prueba real de navegador y resumen están en `artifacts/evidence/TS-ENGINE-GEOMETRIC-DIAGNOSTICS-001/functional/`. El informe de resultados distingue regresión, integridad, medidas aproximadas y evaluación del Owner. No se han regenerado distribuibles ni modificado skills/agentes permanentes; las dependencias candidatas y sus ZIP históricos conservan su identidad.
