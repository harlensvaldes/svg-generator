# TS-OT-STUDIO-INTEGRATION-001

Fecha: 2026-12-02. Estado: implementación y verificación técnica terminadas; candidata **trazos-deterministas 0.1.0-rc.3**, pendiente de evaluación del arquitecto y del Owner. No promoción estable, commit ni push.

## Resultado

El inspector está integrado en la secuencia y el lienzo existentes del espacio Trazos. Incluye búsqueda por ID real o sufijo, filtros combinables de zona/grupo/pasada, contadores, selección bidireccional, etiquetas paginadas de 12 en 12, encuadre ampliado, aislamiento/atenuación y longitud, grosor, extremos y dirección en las propiedades actuales. La selección usa el editor existente. Los filtros y el encuadre son transitorios: no cambian documento, historial, revisión ni dirty. El encuadre restaura el zoom/pan anterior; durante una vista acotada se ocultan las capas de referencia para evitar desalineación.

El adaptador reutiliza `project.read`, `inspector.inspect/select`, geometría y etiquetas de `render.view`. No incorpora otro editor ni otro algoritmo de inspección. El inventario se almacena por huella del contenido: selección y filtros no repiten sus cálculos geométricos. Cada captura comprueba coherencia antes/después, admite dos intentos y rechaza la lectura incoherente. Se actualiza tras edición, ordenación, inversión, zonas/grupos/pasadas, undo/redo, apertura y generación. El navegador verifica el lock antes de habilitar los controles.

`EditorDocument.pruneEmpty` valida primero, exige v2 y devuelve una copia. Retira exclusivamente zonas sin trazos y grupos sin miembros. Conserva literalmente recorridos, IDs, atributos, pertenencias restantes, secuencia y `manualOrder`, incluyendo campos opcionales omitidos y grupos solapados. La UI «Limpiar vacías» aparece en Zonas y grupos, informa el resultado y usa una sola entrada de historial. Sin vacías está desactivada; el servicio puro es idempotente y su commit no crea entradas vacías. Nunca se llama automáticamente al guardar, abrir o reanalizar. `removeStrokes` y la generación de zonas no se modificaron.

## Baseline y preservación

HEAD inicial y final: `b6336ee921a8ec32fee76b9e4f00c9c6bd9f782e`. Se registraron 10.553 archivos previos y se guardó `componentes-antes.zip`. Las 12 modificaciones Git preexistentes en skills/agente se conservaron. `prestate.json`, `git-prestate.txt` e `inventario-modificaciones.json` permiten comprobar el alcance; ningún archivo previo desaparece. Los originales, los ZIP rc.2 y sus expedientes conservan sus bytes.

EditorDocument continúa en esquema v2. Pin LF anterior: `c1f0e7b46e9ecf6978ae4dee3fd690c8b6f68c1132567d02f992731df1fde451`. Pin LF rc.3: `54db3247240286926e49d26750517090c37a56610431c9267fcdb2af59d8a355` (14.695 bytes LF). Se actualizaron lock, copia distribuible, metadatos y pruebas; el contrato sigue en 1 y las 19 reglas no se debilitaron. Paquete rc.3: SHA-256 `39627d0400dc4d82ae42daf7db7926a77e075ab06ce371b2af30de49dc80ab15`.

## Comprobaciones

| Evidencia | Resultado |
|---|---|
| Baseline | 110 módulo + 158 Node + 35 Python, todos aprobados |
| Código final | 116 módulo + 174 Node + 35 Python, todos aprobados |
| Navegador real, cabra y maniquí | 64 comprobaciones aprobadas, `browser-acceptance.json` |
| Casos adicionales de interfaz | 21 aprobadas, `browser-edges.json` |
| Revisión independiente | Favorable, tres hallazgos corregidos y reproducidos |
| Paquete independiente | CRC, 50 sumas y 49 entradas de manifiesto verificadas; reconstrucción idéntica |
| Pruebas desde paquete aislado | 113 PASS, 3 omitidas por ausencia de proyectos locales, 0 FAIL |
| Diff del código de esta operación | `git diff --check` satisfactorio; avisos globales de CRLF en skills previos no se corrigieron |

Las suites focalizadas se solapan con las completas: no se suman dos veces. Las pruebas Python se ejecutaron con `unittest` y el entorno existente, sin instalar dependencias.

Casos reales comprobados: cabra **166 trazos / 10 zonas / 68 main / 62 detail / 36 micro**, sin grupos ni vacías; maniquí **138 trazos / 14 zonas / 2 grupos / una zona vacía**, con 37 main, 87 detail y 14 micro. Para probar el filtro de grupo en la cabra se creó un grupo temporal mediante la UI y se deshizo por completo. Las pruebas adicionales recorren 400 trazos, paginación de lista e IDs, limpieza de nueve zonas y un grupo vacíos, lazo filtrado/aislado, cancelación, zona plegada, cambio de zona y regeneración real de la cabra mediante el botón existente (166 trazos). No se exportaron animaciones.

## Limpieza, D0/Df y guardado

El maniquí pasa de 14 a **13 zonas**, manteniendo **138 trazos y dos grupos**. Una sola acción deshace toda la limpieza y una sola acción la rehace. Los fixtures prueban varias vacías, grupos vacíos y solapados, no-op, idempotencia, campos opcionales y rechazo de referencias incorrectas sin reparación.

`casos/maniqui-D0-guardado.trazo` y `casos/maniqui-limpio.trazo` se descargaron mediante **Archivo → Guardar proyecto** en la instancia real. La copia limpia se abrió de nuevo mediante el selector del Studio; su documento coincide exactamente con Df. `D0-Df.json` acredita **PASS de documento** para ambos casos y **PASS global de las 19 reglas** entre el D0 guardado y la copia limpia. Los snapshots de documento por sí solos mantienen su veredicto global INDETERMINADO por falta de contexto; no se convierten artificialmente en PASS de proyecto.

Hay una reserva delimitada: **original antiguo → primer guardado del Studio actual produce FAIL de contexto**, porque el guardado existente añade `flatColor`, ausente en el original. También ocurre en D0 antes de limpiar. El documento conserva PASS y el contraste D0 guardado → Df guardado conserva PASS global. Se retiene el resultado original en `D0-Df-original-versus-primer-guardado.json` y en `D0-Df.json.originalToSaved`. No se quitó esa sección de la comparación ni se modificó el serializador o el validador para ocultarla.

## Uso y fricciones observadas

Probado en la instancia local aislada `http://127.0.0.1:8881`, viewport 1500 × 1000. El módulo y el agente consultan los mismos servicios que usa la UI; no se creó API remota ni MCP. Al arrancar una instancia anterior del Studio debe reiniciarse el servidor para registrar el nuevo montaje de recursos estáticos, y recargar la página.

La búsqueda reduce la lista y localiza el recorrido; un clic lo resalta y el encuadre permite examinar piezas pequeñas. Las etiquetas compartidas hacen innecesario salir a una lámina externa para esta inspección. Las pruebas confirmaron que los filtros no seleccionan ni borran trazos y que el lazo respeta la visibilidad.

Persisten fricciones acotadas: el panel flotante de zonas puede tapar parte del dibujo hasta cerrarlo; al mostrar propiedades largas el panel derecho puede desplazar la búsqueda fuera de su área visible; las etiquetas de recorridos muy próximos pueden solaparse y se indica esa circunstancia. El grosor real se amplía junto al recorrido. No se rediseñaron esos paneles ni se midió ahorro de tiempo. Esto es una revisión operativa por agentes, no un estudio con usuarios ni una certificación de accesibilidad.

`capturas/` contiene estados reales de integración, búsqueda, filtros, aislamiento/IDs, vacío inicial, limpieza y undo. Se revisaron visualmente. `diagnosticos/` conserva la captura inicial anterior al ajuste de estilos de etiquetas y un fallo del arnés de prueba al observar la apertura antes de terminar. El arnés ahora espera tanto el cambio real de imagen como la finalización de la restauración; estos diagnósticos no son capturas de aceptación.

## Entrega

- `paquete/trazos-deterministas-0.1.0-rc.3.zip`: distribución independiente verificada.
- `codigo/` y `cambios.patch`: los componentes finales y el cambio respecto del respaldo inicial.
- `inventario-modificaciones.json`: hashes antes/después y comprobación de preservación.
- `backlog-producto.json`: copia de evolución; únicamente cambia `estado` de BL-01, BL-02, BL-03 y BL-14. BL-02 conserva pendiente el filtro específico por selección de su criterio amplio; el mandato actual implementa zona/grupo/pasada. El backlog histórico no se modifica.
- `browser-*.js`, pruebas, registros, casos reales/copias, D0/Df y capturas.
- `OT-STUDIO-INTEGRATION-001-evidencias.zip`: expediente con manifiesto y sumas verificables. Su verificación exterior queda en `verificacion-entrega.json`.

Se detiene aquí la operación. La evaluación del arquitecto y la aceptación del Owner siguen pendientes.
