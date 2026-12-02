# Herramientas compartidas · contrato de operación 1

Referencia de documentación para los tres skills. No contiene una implementación del módulo. Versión compatible comprobada: **trazos-deterministas 0.1.0-rc.3, contrato 1, documento v2**. Es candidata integrada aceptada técnicamente, no versión estable. El ejecutable de CLI se llama `bin/trazos.js`, no es una API de mutación.

## Localizar y comprobar

En un checkout de TrazoStudio, partir de la raíz y localizar `studio/herramientas/trazos-deterministas/`. Si el consumidor entrega una distribución externa, localizar su carpeta raíz `trazos-deterministas/`. Leer su `README.md`, `CONTRACT.md` e `INSTALLATION.md` según la tarea; no asumir rutas del equipo del autor. Estos documentos pertenecen a la dependencia compartida y se instalan una vez, fuera de los skills.

Desde la raíz del módulo, comprobar identidad antes de basarse en su validador:

```powershell
node -e "const k=require('./src/node.js').toolkit(); console.log(k.tool,k.editorDocument)"
```

Exigir versión/contrato compatibles y `editorDocument.matches: true`. El pin LF esperado figura en `dependencies.json` de cada skill. Una discrepancia se informa; no se cambia el lock, ni se suministra otra gramática, ni se elimina una regla para obtener PASS. Node.js 20+ para CLI. El visor usa navegador; el trabajo en la sesión real necesita el Studio y una herramienta de interacción disponible, sin proveedor de IA obligatorio.

## Lectura y vistas

Ejemplos de sintaxis desde la raíz del módulo; las entradas/salidas son rutas relativas elegidas para el encargo y las salidas van a un directorio de artefactos existente. No sobrescribir D0, archivos de entrada ni evidencia previa.

```powershell
node bin/trazos.js fingerprint entrada.trazo
node bin/trazos.js inspect entrada.trazo --out inventario.json --csv inventario.csv
node bin/trazos.js render entrada.trazo --out region.svg --zone "Nombre observado" --frame focus --labels focus
node bin/trazos.js render entrada.trazo --out recorrido.svg --ids ID_REAL --frame focus --route --label-text id
node bin/trazos.js capture-script --out captura.js
node bin/trazos.js import-capture captura.json
```

`capture-script` produce la expresión existente que se evalúa en la página real; solo llama `serialize()` y `geometry()`, comprueba lecturas antes/después y limita sus intentos. Guardar la respuesta como JSON con la herramienta de archivos del entorno; no reimplementar el capturador. No ejecutar el archivo de captura con Node como si fuera un proyecto. La captura viva no acredita contexto completo guardado. Un `.trazo` offline no acredita la sesión activa. La igualdad se vincula a la huella, no al nombre del archivo ni al número de paths.

El visor independiente `viewer/index.html` abre proyectos/capturas y ofrece búsqueda, filtros zona/grupo/pasada, encuadre, atenuación, aislamiento, etiquetas paginadas, inicio/final y sentido. No se comunica con Studio. El inspector integrado usa los mismos servicios sobre el documento vigente: Buscar ID real, Quitar filtros, Inspección visual, Encuadrar selección, Vista completa, Resto y Mostrar IDs. Filtros y selección son distintos. La selección puede quedar fuera de un filtro; la UI lo indica. Las capas de referencia se ocultan durante la inspección acotada para evitar desalineación. No hay filtros UI de grosor/longitud, edición geométrica ni Drawing Units.

El inventario incluye `geometry.length`, `width`, extremos, `bounds`, `inkBounds`, cierres, zonas/grupos/pasadas/fijaciones y saltos. Datos exactos, calculados, aproximados y del navegador tienen procedencia distinta; ninguna tolerancia visual sustituye conservar literalmente `d` salvo inversión acreditada.

## Operación en Studio: lectura frente a edición

| Capacidad actual | Vía real y límite |
|---|---|
| Leer y seleccionar | `StudioEditor.serialize()`, `geometry()`, `svg()` leen. `StudioEditor.select(ids)` selecciona explícitamente sin editar documento. Filtrar no selecciona. Verificar los IDs vigentes antes de un lote. |
| Zonas primarias | Zonas y grupos: Proponer/Recalcular zonas es análisis que muta metadatos, solo con organización autorizada y fuente/máscara aplicadas. No reconoce semántica. Zona nueva crea desde selección; Zona principal asigna un path entero; arrastre o Alt+flecha cambia orden de zonas; lápiz abre renombrado. |
| Grupos | Agrupar/Desagrupar y renombrar; miembros pueden solaparse entre grupos. No tienen orden de animación propio ni son unidades de dibujo. |
| Colecciones | Silueta exterior y Microdetalles se calculan a partir de atributos; no son grupos manuales ni zonas nuevas. No usar la papelera de Microdetalles. |
| Pasadas/fijaciones | Combo Pasada: `main`, `detail`, `micro`; es clasificación, no tamaño. La asignación manual fija `passPinned`; asignar zona fija `zonePinned` cuando no es nula. Verificar su efecto real, no inventar un control genérico de fijaciones. |
| Orden | Manual permite mover filas con arrastre/Subir/Bajar. Por objeto aplica zonas y pasadas dentro de ellas; Por pasadas prioriza pasadas. Aplicar una política puede reemplazar un orden manual cuidadosamente preparado. Comprobar secuencia efectiva y `orderStale`; Actualizar orden aplica cambios pendientes. |
| Dirección | Invertir dirección actúa sobre selección con historial. Registrar antes/después usando el servicio existente de inversiones. No confundir invertir con cambiar el inicio de un cerrado. |
| Historial | Deshacer/Rehacer de la sesión; no equivalen a archivo guardado. Si interviene el humano, recapturar y reconciliar antes de seguir. |
| Vacías | Limpiar vacías en Zonas y grupos llama `EditorDocument.pruneEmpty`: v2 válido, solo zonas sin trazos y grupos vacíos; una entrada de historial cuando cambia, ninguna sin cambio. No borra microtrazos ni repara referencias inválidas; no es automático al guardar. |
| Persistencia | Archivo → Guardar proyecto descarga `.trazo`; recuperar el archivo real. Archivo → Abrir proyecto debe cargar esa copia y permitir inspeccionarla. `serialize()` o leer JSON no guardan ni prueban reapertura. |

`EditorDocument` ofrece funciones puras (`assignZone`, `setPass`, `move`, `setOrderPolicy`, `reversePath`, `pruneEmpty`, historial). Modificar una copia no aplica cambios al editor: **no hay commit público ni API general de mutación**. No usar `StudioEditor.restore` para editar lotes ni llamar helpers privados. Si la UI o la herramienta del entorno no permite una operación, registrar la carencia y conservar el estado; no crear un puente alternativo. `analyzeGroups()` existe, pero no es una consulta de lectura.

Selectores actuales útiles al automatizador, siempre contrastados con el estado visible: `#inspect-id`, `#inspect-zone`, `#inspect-group`, `#inspect-pass`, `#inspect-frame`, `#inspect-full`, `#inspect-ids`; `#editor-zone-assignment`, `#editor-pass-assignment`, `#editor-reverse`, `#editor-prune-empty`, `#editor-undo`, `#editor-redo`, `#project-input`. Si cambian, redescubrir los controles accesibles; no editar la UI. `#editor-group-name` pertenece al diálogo de zona/grupo; en esta versión la confirmación aún puede decir Crear grupo al renombrar. Verificar el documento después, no deducir éxito de ese rótulo.

## Validación e inversiones

```powershell
node bin/trazos.js validate --d0 original.trazo --df organizado.trazo --inversions inversiones.json --out integridad.json
```

Sin inversiones, omitir `--inversions`. Código 0 = PASS, 1 = FAIL, 2 = INDETERMINADO; 64 uso y 65 datos no legibles. Conservar resultado y reglas. `documentVerdict` es limitado al documento; `verdict` incluye contexto de proyecto. Un PASS no prueba calidad artística ni reapertura.

No existe una orden CLI para registrar inversiones. Usar la API **ya implementada** de la misma dependencia: `kit.inversions.create(huellaD0)` y `kit.inversions.record(registro, accion, ids, documentoAntes, documentoDespues)` con `accion` igual a `invertir`, `deshacer` o `rehacer`. Es una llamada al servicio existente, no un algoritmo auxiliar ni una mutación del Studio. Capturar los documentos reales antes/después y conservar el registro externo con la herramienta del entorno. `record` comprueba la operación y el historial antes de añadir eventos; no fabricar paridad ni reconstruir evidencia ausente por apariencia. Si no puede registrarse, conservar dirección o declarar INDETERMINADO. `reversePath("M x y Z")` tiene un límite conocido: conservar esos casos degenerados sin aproximarlos.

## Pendiente, no disponible

API general de mutación/applyOrganization, MCP, Drawing Units, unión/división, filtros UI adicionales, navegación de secuencia por ID activo y mejoras de exportación siguen fuera de estas capacidades. Las propuestas históricas no autorizan implementarlas. Abrir/reproducir un proyecto usa controles existentes; exportar GIF/MP4 no pertenece a estos skills.
