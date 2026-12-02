# Backlog consolidado de evolución del producto

**TS-OT-DETERMINISTIC-TOOLS-001, apartado 11 · 2026-12-02.** Fuente única: [backlog-producto.json](backlog-producto.json); este documento se genera a partir de él.

Los informes de referencia son inspecciones hechas por un agente, en parte desde la perspectiva de una persona que usa la interfaz. No son un estudio de usabilidad con personas. Cada entrada indica si es un defecto reproducido, una mejora, una hipótesis o una funcionalidad nueva.

Las prioridades son propuestas: P0, riesgo de resultado inesperado o de bloqueo; P1, problema principal de flujo; P2, mejora posterior o que requiere investigación. Ninguna entrada está implementada como cambio del producto. Tres de ellas tienen ya su capacidad base en el módulo de este mandato, fuera de la interfaz.

## Resumen

| Naturaleza | Entradas |
|---|---|
| Defecto (4) | BL-08, BL-09, BL-10, BL-26 |
| Mejora (18) | BL-01, BL-02, BL-03, BL-04, BL-05, BL-06, BL-07, BL-12, BL-14, BL-16, BL-17, BL-18, BL-19, BL-22, BL-24, BL-27, BL-28, BL-29 |
| Hipótesis (4) | BL-11, BL-20, BL-21, BL-23 |
| Nueva funcionalidad (3) | BL-13, BL-15, BL-25 |

| ID | Entrada | Naturaleza | Usuario | Prioridad | Estado |
|---|---|---|---|---|---|
| BL-01 | Identificación visual de trazos | mejora | ambos | P1 | Capacidad base implementada fuera de la interfaz (visor auxiliar y línea de órdenes). Integración en el Studio pendiente de autorización. |
| BL-02 | Búsqueda y filtros en la secuencia | mejora | ambos | P1 | Capacidad base implementada fuera de la interfaz. Integración pendiente de autorización. |
| BL-03 | Encuadre y aislamiento de la selección | mejora | ambos | P1 | Capacidad base implementada fuera de la interfaz. Integración pendiente de autorización. |
| BL-04 | Operaciones por lotes | mejora | ambos | P2 | Propuesto. |
| BL-05 | Inspección temporal por trazo y por zona | mejora | ambos | P1 | Propuesto. Datos de apoyo disponibles en el inventario. |
| BL-06 | Estados pendientes visibles en un solo lugar | mejora | humano | P1 | Propuesto. |
| BL-07 | Guardado y recuperación del trabajo | mejora | ambos | P1 | Propuesto. El contrato del organizador ya exige guardar y reabrir el .trazo. |
| BL-08 | Exportación con orden pendiente | defecto | ambos | P0 | Observado en la interfaz y en el código. No se ha exportado un archivo en ese estado para confirmar el resultado. |
| BL-09 | Etiqueta incorrecta al renombrar | defecto | ambos | P1 | Defecto reproducido. Sin corregir. |
| BL-10 | Selector de referencia bloqueado tras generar | defecto | ambos | P0 | Defecto reproducido en dos sesiones. Causa sin demostrar. Sin corregir. |
| BL-11 | Revisión de la incertidumbre de color | hipótesis | ambos | P1 | Discrepancia observada entre la guía y la interfaz. Pendiente de decisión de producto. |
| BL-12 | Jerarquía y disposición de paneles | mejora | humano | P1 | Propuesto. |
| BL-13 | Optimización de microtrazos | nueva funcionalidad | ambos | P1 | Analizado. Propuesta por fases pendiente de autorización. |
| BL-14 | Limpieza de zonas y grupos vacíos | mejora | ambos | P1 | Analizado. Propuesta pendiente de autorización. |
| BL-15 | División y unión de recorridos | nueva funcionalidad | ambos | P2 | Propuesto. La unión está analizada en BL-13; la división no se ha estudiado. |
| BL-16 | Indicar los recorridos que cruzan zonas | mejora | ambos | P1 | Propuesto. |
| BL-17 | Vocabulario: zona, grupo, colección, pasada y los dos órdenes | mejora | humano | P1 | Propuesto. |
| BL-18 | Resumen y límites de la exportación | mejora | ambos | P1 | Propuesto. Mayor resolución, P2 y pendiente de medición. |
| BL-19 | Máscara: comparar y entender antes de generar | mejora | humano | P1 | Propuesto. |
| BL-20 | Revisión guiada de pasadas | hipótesis | ambos | P1 | Hipótesis sobre el clasificador, sin reproducir. Corrección manual disponible. |
| BL-21 | Orientación inicial por etapas | hipótesis | humano | P2 | Hipótesis. Pendiente de validar con personas. |
| BL-22 | Accesibilidad y pantallas estrechas | mejora | humano | P2 | Propuesto. |
| BL-23 | Mensajes de error con contexto | hipótesis | ambos | P2 | Hipótesis. Sin reproducir. |
| BL-24 | Compatibilidad con destinos externos | mejora | ambos | P2 | Propuesto. |
| BL-25 | Aplicación de una organización por lotes para agentes | nueva funcionalidad | agente | P2 | Pendiente. No autorizado. |
| BL-26 | Invertir un recorrido cerrado sin segmentos | defecto | ambos | P2 | Defecto reproducido en prueba unitaria. Documentado; no corregido. |
| BL-27 | Conversión de SVG a registros dentro de EditorDocument | mejora | agente | P2 | Propuesto. Duplicación acotada y declarada. |
| BL-28 | Geometría sin navegador para las políticas de orden | mejora | agente | P2 | Propuesto. |
| BL-29 | Identidad pública del documento activo | mejora | agente | P2 | Propuesto. |

## Fuentes de evidencia

- **CABRA**: output/bocetos/cabra-paracaidista/informe-cabra-paracaidista.md
- **HERR**: referencias/informe-herramientas-ux.md
- **UI**: referencias/informe-mejoras-ui.md
- **DET**: referencias/informe-determinismo-razonamiento.md
- **FRIC**: referencias/informe-friccion-humana-sin-color.md
- **AUD**: output/audits/TS-OT-BASELINE-AUDIT-001/OT-BASELINE-AUDIT-001/OT-BASELINE-AUDIT-001.md
- **CONTRATO**: output/design/TS-OT-PROFESSIONAL-CONTRACT-001/OT-PROFESSIONAL-CONTRACT-001.md
- **OT**: Este mandato: pruebas/, ejemplos/ y analisis/

## Entradas

### BL-01 · Identificación visual de trazos

- **Problema:** La secuencia muestra identificadores genéricos («Trazo 0015») y no hay forma de ver sobre el dibujo qué identificador corresponde a cada trazo.
- **Evidencia disponible:** CABRA 6.1: para organizar 166 trazos se usaron láminas numeradas externas y una extracción auxiliar. HERR F03, UI U02, FRIC 3.4: 390 trazos con identificadores genéricos en Julio César. OT: el inspector y las vistas reproducen ese mapa con identificadores reales (ejemplos/cabra/02-mapa-de-identificadores-p1.svg).
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Clic en el lienzo o en la fila, resaltado de la selección, punto de inicio y flecha de sentido del trazo seleccionado.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P1
- **Dependencias:** Módulo trazos-deterministas (inspector y vistas). Autorización para modificar la interfaz.
- **Criterio de aceptación:** Con una opción visible, cada trazo del encuadre muestra su identificador real o su sufijo; ningún identificador se renumera; las etiquetas se paginan o se limitan al encuadre; al desactivarla el lienzo queda como antes.
- **Estado:** Capacidad base implementada fuera de la interfaz (visor auxiliar y línea de órdenes). Integración en el Studio pendiente de autorización.

### BL-02 · Búsqueda y filtros en la secuencia

- **Problema:** No se puede buscar un trazo por identificador ni filtrar la lista por zona, pasada o selección. La lista carga 250 filas y el resto bajo demanda.
- **Evidencia disponible:** FRIC 3.4, HERR F03, UI U02, CABRA 8 (prioridad 2). OT: inspector.select resuelve identificadores, zonas, grupos y pasadas, y el visor los ofrece como filtros.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Lista de secuencia con desplazamiento propio; bloques por zona plegables con la política Por objeto; colecciones Silueta exterior y Microdetalles.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P1
- **Dependencias:** BL-01 comparte la misma base. Autorización de interfaz.
- **Criterio de aceptación:** Escribir un identificador o su sufijo localiza el trazo en la lista y en el lienzo; los filtros por zona, pasada y selección se combinan; un criterio inexistente informa del error en lugar de dejar la lista vacía sin explicación; el recuento visible coincide con la selección.
- **Estado:** Capacidad base implementada fuera de la interfaz. Integración pendiente de autorización.

### BL-03 · Encuadre y aislamiento de la selección

- **Problema:** Tras seleccionar una zona grande no hay una acción para encuadrarla ni para atenuar u ocultar el resto y comprobar qué contiene.
- **Evidencia disponible:** FRIC 3.4 y 3.5: al seleccionar «Zona 1» quedaron 125 trazos seleccionados sin forma directa de revisarlos. OT: vistas con encuadre de selección, resto atenuado u oculto y recorte por coordenadas (ejemplos/cabra/03-zona-ampliada.svg y 08-conjunto-aislado.svg).
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Zoom con rueda, Ajustar, Desplazar, Ver zonas y ocultar la capa de color.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P1
- **Dependencias:** Autorización de interfaz.
- **Criterio de aceptación:** «Encuadrar selección» ajusta la vista a la tinta seleccionada con margen; «Aislar» atenúa u oculta el resto sin cambiar el documento; al salir se recupera el encuadre anterior; selección, zoom y herramienta se conservan.
- **Estado:** Capacidad base implementada fuera de la interfaz. Integración pendiente de autorización.

### BL-04 · Operaciones por lotes

- **Problema:** Renombrar zonas se hace una a una con un diálogo; asignar zona o pasada a un lote no muestra un resumen de lo que va a cambiar.
- **Evidencia disponible:** CABRA 6.4: diez zonas renombradas de una en una. FRIC 3.4 y 3.5. HERR F03.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Selección múltiple con Mayús, lazo con Reemplazar, Añadir y Restar, asignación de Zona principal y Pasada a toda la selección, deshacer.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P2
- **Dependencias:** BL-09 para el renombrado. Autorización de interfaz.
- **Criterio de aceptación:** Se puede renombrar en línea y pasar a la zona siguiente con el teclado; una asignación por lotes indica cuántos trazos y a qué destino antes de aplicarse; cada lote es una sola entrada de historial.
- **Estado:** Propuesto.

### BL-05 · Inspección temporal por trazo y por zona

- **Problema:** Reproducir y Avance muestran el dibujo progresando, pero no qué trazo o zona se está dibujando ni permiten avanzar trazo a trazo. El porcentaje de Avance no equivale al tiempo del archivo exportado.
- **Evidencia disponible:** CABRA 6.6 y 4: el GIF empieza ya iniciado e incluye remate y pausa. HERR F06, UI U07, FRIC 3.9. AUD: Avance es proporcional a la longitud acumulada. OT: el inventario da longitud por trazo, posición y saltos entre trazos.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Reproducir, control Avance, Vista previa flotante, punto de inicio y flecha de sentido.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P1
- **Dependencias:** Autorización de interfaz. Para agentes, el skill validacion-secuencia aún no implementado.
- **Criterio de aceptación:** Durante la revisión se ve el trazo y la zona activos; hay paso anterior y siguiente por trazo y por zona; un marcador lleva al inicio de cada zona; se distingue progreso de dibujo y tiempo total del archivo.
- **Estado:** Propuesto. Datos de apoyo disponibles en el inventario.

### BL-06 · Estados pendientes visibles en un solo lugar

- **Problema:** Máscara pendiente de generar, orden pendiente de actualizar y cambios sin guardar son tres estados distintos que se muestran en sitios diferentes.
- **Evidencia disponible:** FRIC 3.6 y 3.10, UI U01. FRIC: tras cambiar una pasada apareció «Orden pendiente de actualizar» dentro del panel y «Zonas y grupos · Pendiente» al cerrarlo.
- **Usuario afectado:** humano
- **Capacidad existente relacionada:** Aviso «Cambios pendientes de generar», aviso «Orden pendiente de actualizar» con botón, indicador «Cambios sin guardar».
- **Naturaleza:** mejora
- **Prioridad propuesta:** P1
- **Dependencias:** Autorización de interfaz.
- **Criterio de aceptación:** Un resumen siempre visible indica política activa, orden aplicado o pendiente, máscara aplicada o pendiente y proyecto guardado o no, cada uno con la acción que lo resuelve.
- **Estado:** Propuesto.

### BL-07 · Guardado y recuperación del trabajo

- **Problema:** Exportar un GIF no guarda el proyecto editable. Se puede terminar un encargo con el archivo exportado y sin el .trazo.
- **Evidencia disponible:** CABRA 6.7: el GIF se exportó sin guardar el proyecto; el .trazo se guardó después. HERR F05, FRIC 3.10. DET 3.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Guardar proyecto, indicador de cambios sin guardar, aviso al reemplazar un proyecto modificado, hasta cinco versiones dentro del proyecto.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P1
- **Dependencias:** Decisión de producto sobre recuperación local (almacenamiento y privacidad).
- **Criterio de aceptación:** Al exportar con cambios sin guardar aparece un recordatorio no bloqueante con «Guardar proyecto y exportar»; un fallo de guardado no muestra éxito; guardar y reabrir conserva zonas, pasadas, política y secuencia.
- **Estado:** Propuesto. El contrato del organizador ya exige guardar y reabrir el .trazo.

### BL-08 · Exportación con orden pendiente

- **Problema:** Con el aviso de orden pendiente activo, el diálogo de exportación de GIF y MP4 no advierte de que la secuencia no refleja los últimos cambios.
- **Evidencia disponible:** FRIC 3.11: el diálogo se abrió con orden pendiente y no mostró aviso; no se exportó. AUD: canExport() no comprueba orderStale. OT: confirmado en studio-editor.js:414.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Aviso de orden pendiente en el panel de zonas y en su botón.
- **Naturaleza:** defecto
- **Prioridad propuesta:** P0
- **Dependencias:** Requiere autorización para modificar el exportador o la interfaz. Falta comprobar qué archivo se obtiene.
- **Criterio de aceptación:** Con orden pendiente, antes de confirmar se indica qué orden se exportará y se ofrece «Actualizar orden»; la comprobación incluye el archivo real exportado; cancelar no cambia nada.
- **Estado:** Observado en la interfaz y en el código. No se ha exportado un archivo en ese estado para confirmar el resultado.

### BL-09 · Etiqueta incorrecta al renombrar

- **Problema:** Al renombrar una zona o un grupo, el diálogo se titula «Cambiar nombre» pero su botón de confirmación dice «Crear grupo». Lo mismo ocurre al crear una zona.
- **Evidencia disponible:** CABRA 6.4, UI U03, FRIC 3.5: reproducido en dos sesiones. docs/tutorial-trazos.md lo describe como comportamiento actual. OT: confirmado en el código; el texto del botón es fijo (studio-editor.js:115) y solo cambia el título (stroke-workspace.js:72).
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Diálogo de nombre compartido para crear zona, crear grupo y renombrar.
- **Naturaleza:** defecto
- **Prioridad propuesta:** P1
- **Dependencias:** Autorización de interfaz. Los skills y el tutorial que citan el texto actual deben actualizarse a la vez.
- **Criterio de aceptación:** El botón dice «Guardar nombre» al renombrar, «Crear zona» al crear una zona y «Crear grupo» al crear un grupo; cancelar no cambia nada; renombrar no altera pertenencias ni secuencia.
- **Estado:** Defecto reproducido. Sin corregir.

### BL-10 · Selector de referencia bloqueado tras generar

- **Problema:** En Color, «Elegir referencia» queda deshabilitado después de generar capas, aunque el boceto esté cargado y no haya ningún diálogo abierto.
- **Evidencia disponible:** HERR F01, UI U05: reproducido en dos sesiones de prueba. Indicio en flat-color-workspace.js:187–191; la causa no está demostrada.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Transferencia de color desde referencia, disponible antes de generar.
- **Naturaleza:** defecto
- **Prioridad propuesta:** P0
- **Dependencias:** Módulo de Color, en desarrollo. Fuera del alcance de este mandato y del informe de fricción.
- **Criterio de aceptación:** El botón está habilitado antes y después de una generación correcta, cancelada o fallida cuando se cumplen los requisitos; si está bloqueado, la interfaz explica por qué.
- **Estado:** Defecto reproducido en dos sesiones. Causa sin demostrar. Sin corregir.

### BL-11 · Revisión de la incertidumbre de color

- **Problema:** La transferencia de color se aplica automáticamente aunque haya regiones con baja confianza, y la guía describe un flujo con confirmación previa.
- **Evidencia disponible:** HERR F02, UI U06: 67 regiones, 20 con baja confianza, «Colores aplicados automáticamente». docs/guia-studio.md describe confirmaciones. La prueba usó el mismo boceto como referencia: no evalúa la calidad cromática.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Candidatos por región, color manual, bloqueo y motivo de baja confianza.
- **Naturaleza:** hipótesis
- **Prioridad propuesta:** P1
- **Dependencias:** Decisión de producto: cuál es el flujo pretendido. Módulo de Color, en desarrollo.
- **Criterio de aceptación:** Guía e interfaz describen el mismo flujo; se distingue propuesto, aplicado y pendiente de regenerar; hay un filtro o un paso «siguiente región incierta».
- **Estado:** Discrepancia observada entre la guía y la interfaz. Pendiente de decisión de producto.

### BL-12 · Jerarquía y disposición de paneles

- **Problema:** El panel flotante «Zonas y grupos» cubre parte del dibujo; lista, lienzo y paneles compiten por el espacio, sobre todo en ventanas estrechas.
- **Evidencia disponible:** CABRA 6.5 (1024 × 768), UI U04, FRIC 3.8, docs/auditoria-ui-ux.md. Una observación puntual a 390 × 844 px.
- **Usuario afectado:** humano
- **Capacidad existente relacionada:** Cerrar el panel, contraer barras laterales, Modo enfoque, zoom y Ajustar.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P1
- **Dependencias:** Autorización de interfaz. Pruebas con personas para fijar tamaños.
- **Criterio de aceptación:** En tamaños definidos de escritorio y de pantalla estrecha se puede ver y editar el dibujo con el panel abierto; el panel se acopla o se redimensiona; zoom, posición y selección se conservan al abrirlo y cerrarlo.
- **Estado:** Propuesto.

### BL-13 · Optimización de microtrazos

- **Problema:** Los microtrazos multiplican las filas de la secuencia y el trabajo de organizarlas. La única herramienta para reducirlos los elimina, y con ellos su tinta.
- **Evidencia disponible:** OT, analisis/optimizacion-microtrazos.md: entre el 10 % y el 22 % de las filas y entre el 0,3 % y el 1,4 % de la tinta en dos proyectos. CABRA 6.3.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Pasada Microdetalle, colección Microdetalles, limpieza explícita con deshacer, filtro «Eliminar trazos cortos» al generar, unión de extremos alineados en la máscara.
- **Naturaleza:** nueva funcionalidad
- **Prioridad propuesta:** P1
- **Dependencias:** Autorización para modificar EditorDocument y la interfaz. Decisión sobre el registro de retiradas.
- **Criterio de aceptación:** Por fases: plegar el bloque de microtrazos sin cambiar el documento; unidad ordenada que las políticas respetan y que conserva cada identificador y cada geometría; retiradas con registro. Ninguna fase elimina tinta sin una acción explícita.
- **Estado:** Analizado. Propuesta por fases pendiente de autorización.

### BL-14 · Limpieza de zonas y grupos vacíos

- **Problema:** Una zona cuyos trazos se reasignan queda con 0 trazos y permanece en el documento, en el panel y en la lista. Una zona automática vacía no se puede quitar desde la interfaz.
- **Evidencia disponible:** OT: el proyecto de ejemplo del tutorial contiene «Zona 7» con 0 trazos (ejemplos/maniqui/resumen.json); reproducido en la interfaz (pruebas/studio-activo/07-entidades-vacias-interfaz.json); 14 escenarios en analisis/escenarios-entidades-vacias.json.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Botón «×» para zonas manuales y grupos; Desagrupar elimina los grupos que vacía.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P1
- **Dependencias:** Autorización para modificar EditorDocument y la interfaz.
- **Criterio de aceptación:** Los catorce criterios de analisis/limpieza-entidades-vacias.md, apartado 7. En resumen: acción explícita, una entrada de historial, sin cambios en trazos ni secuencia, nunca al guardar.
- **Estado:** Analizado. Propuesta pendiente de autorización.

### BL-15 · División y unión de recorridos

- **Problema:** Un recorrido que atraviesa dos partes del dibujo solo puede pertenecer entero a una zona y a un momento. El editor no divide ni une geometría.
- **Evidencia disponible:** CABRA 6.2 y 3.3: recorridos que unen oreja y cuerda o costura y cuerda. HERR F04, FRIC 3.7. docs/guia-studio.md lo declara como límite. OT: ejemplos/cabra/05-trazo-individual-recorrido.svg muestra uno de esos recorridos.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Asignación por recorrido completo; corrección por pasada; «SVG para Inkscape», sin reimportación.
- **Naturaleza:** nueva funcionalidad
- **Prioridad propuesta:** P2
- **Dependencias:** Cambio del modelo de datos y de EditorDocument. Un registro de operaciones geométricas verificable, como el de inversiones. BL-13 para la unión.
- **Criterio de aceptación:** Dividir en un punto conserva la forma, el grosor, el color y la dirección de las dos partes; cada parte se ordena por separado; deshacer restaura el recorrido; guardar y reabrir lo conserva; el validador reconoce la operación registrada.
- **Estado:** Propuesto. La unión está analizada en BL-13; la división no se ha estudiado.

### BL-16 · Indicar los recorridos que cruzan zonas

- **Problema:** Antes de asignar un recorrido no se ve si atraviesa varias regiones, de modo que una zona puede incluir tinta lejana sin que se note.
- **Evidencia disponible:** CABRA 3.2 y 6.2. FRIC 3.7 lo propone como primer paso antes de dividir. OT: el inventario da la caja de cada trazo y la de cada zona, y las vistas aíslan un recorrido.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Ver zonas, criterios del lazo «Mayor parte dentro» y «Cualquier parte dentro».
- **Naturaleza:** mejora
- **Prioridad propuesta:** P1
- **Dependencias:** BL-01 y BL-03. Un criterio de cruce que hay que definir con evidencia.
- **Criterio de aceptación:** Al seleccionar una zona se distinguen los recorridos cuya tinta sale de su región; cada uno se puede inspeccionar aislado; la interfaz explica que un recorrido se asigna entero.
- **Estado:** Propuesto.

### BL-17 · Vocabulario: zona, grupo, colección, pasada y los dos órdenes

- **Problema:** Cuatro conceptos cercanos con consecuencias distintas, y dos controles llamados orden: el de generación y el de la secuencia editada.
- **Evidencia disponible:** UI U09, FRIC 3.3 y 3.5. OT: al desagrupar un grupo desapareció también otro que compartía miembros (pruebas/studio-activo/07-entidades-vacias-interfaz.json).
- **Usuario afectado:** humano
- **Capacidad existente relacionada:** Guía y tutorial con definiciones; avisos en el panel.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P1
- **Dependencias:** Autorización de interfaz.
- **Criterio de aceptación:** Una ayuda contextual define los cuatro conceptos con un ejemplo; los dos órdenes se llaman de forma distinta; Desagrupar indica a cuántos grupos afecta.
- **Estado:** Propuesto.

### BL-18 · Resumen y límites de la exportación

- **Problema:** El diálogo ofrece una resolución máxima, no las dimensiones finales, y no resume qué contiene cada formato. El lado mayor está limitado a 640 px.
- **Evidencia disponible:** CABRA 6.8, HERR F07, UI U08, FRIC 3.11. Memoria del repositorio: el exportador limita a 640 px y no alcanza 1080 × 1920.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** GIF y MP4, 6, 12 o 20 segundos, 320, 480 o 640 px, mano opcional.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P1
- **Dependencias:** Modificar el exportador, no autorizado en este mandato. Medición de coste y calidad para resoluciones mayores.
- **Criterio de aceptación:** El resumen previo indica formato, dimensiones calculadas, duración, mano y contenido; las dimensiones anunciadas coinciden con las del archivo en lienzo cuadrado, vertical y horizontal.
- **Estado:** Propuesto. Mayor resolución, P2 y pendiente de medición.

### BL-19 · Máscara: comparar y entender antes de generar

- **Problema:** Umbral, simplificación y filtros experimentales exigen conocer el modelo; el pincel se mide en píxeles de la imagen y no muestra su tamaño real en pantalla.
- **Evidencia disponible:** HERR F08, FRIC 3.2.
- **Usuario afectado:** humano
- **Capacidad existente relacionada:** Superponer original, Ver original, pincel y goma con tamaño, deshacer por pincelada, avisos en filtros experimentales.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P1
- **Dependencias:** Autorización de interfaz.
- **Criterio de aceptación:** Hay comparación original, máscara y resultado con zoom sincronizado; el cursor muestra el diámetro del pincel a la escala visible; un aviso indica que la máscara cambió y hay que actualizar el trazado.
- **Estado:** Propuesto.

### BL-20 · Revisión guiada de pasadas

- **Problema:** La clasificación automática puede dejar como Principal un rasgo corto y grueso o un detalle junto al borde, que entonces abre el dibujo.
- **Evidencia disponible:** CABRA 6.3. AUD, incidencia de la tortuga: la rama «exterior» no exige longitud mínima; el episodio original no se pudo reproducir. Memoria del repositorio sobre cejas y ojos gruesos.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Selector Pasada con fijación, aviso de orden pendiente.
- **Naturaleza:** hipótesis
- **Prioridad propuesta:** P1
- **Dependencias:** Estudio del clasificador en el motor, no autorizado en este mandato. BL-05.
- **Criterio de aceptación:** Se pueden revisar los primeros trazos de cada zona y una simulación «solo Principal»; las sugerencias no reasignan sin confirmación; las decisiones manuales sobreviven al reanálisis.
- **Estado:** Hipótesis sobre el clasificador, sin reproducir. Corrección manual disponible.

### BL-21 · Orientación inicial por etapas

- **Problema:** La primera pantalla presenta paneles, capas y ajustes antes de que quede claro cuál es el paso siguiente.
- **Evidencia disponible:** FRIC 3.1, UI U01. Hipótesis de descubrimiento, no medida.
- **Usuario afectado:** humano
- **Capacidad existente relacionada:** Espacios Máscara, Trazos y Color; guía y tutorial ilustrado.
- **Naturaleza:** hipótesis
- **Prioridad propuesta:** P2
- **Dependencias:** Pruebas con personas.
- **Criterio de aceptación:** Una guía breve y descartable indica Preparar, Generar, Organizar, Revisar y Entregar con su estado, sin impedir volver atrás.
- **Estado:** Hipótesis. Pendiente de validar con personas.

### BL-22 · Accesibilidad y pantallas estrechas

- **Problema:** Hay roles, etiquetas y atajos, pero no una validación con lectores de pantalla ni una auditoría de contraste.
- **Evidencia disponible:** UI U10, docs/auditoria-ui-ux.md: pruebas con lector de pantalla pendientes.
- **Usuario afectado:** humano
- **Capacidad existente relacionada:** Navegación con teclado, atajos, temas claro y oscuro, diseño adaptable entre 601 y 800 px.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P2
- **Dependencias:** Evaluación formal con tecnologías de asistencia.
- **Criterio de aceptación:** Las tareas principales se completan con teclado y con lector de pantalla en navegadores definidos; los fallos se documentan; no se declara conformidad sin evaluación.
- **Estado:** Propuesto.

### BL-23 · Mensajes de error con contexto

- **Problema:** Apareció una respuesta HTTP 422 en la consola al cargar una imagen, sin efecto visible ni explicación.
- **Evidencia disponible:** CABRA 6.9: un solo episodio, sin aislar la petición ni la causa.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Avisos emergentes y estados por operación.
- **Naturaleza:** hipótesis
- **Prioridad propuesta:** P2
- **Dependencias:** Reproducir el caso.
- **Criterio de aceptación:** El error se reproduce y se identifica su petición; una respuesta obsoleta se distingue de un fallo vigente; el mensaje indica si hay que hacer algo.
- **Estado:** Hipótesis. Sin reproducir.

### BL-24 · Compatibilidad con destinos externos

- **Problema:** La vista previa del Studio no equivale a la reproducción en VideoScribe, y no hay una lista de comprobación por destino.
- **Evidencia disponible:** HERR F10, docs/guia-studio.md, skill videoscribe-svg.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** SVG de trazos, SVG para Inkscape, ZIP editado y original, pintado por capas experimental.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P2
- **Dependencias:** Pruebas con la herramienta real.
- **Criterio de aceptación:** Cada destino tiene una lista de comprobación con sus límites verificados; no se promete compatibilidad sin prueba.
- **Estado:** Propuesto.

### BL-25 · Aplicación de una organización por lotes para agentes

- **Problema:** Un agente organiza hoy a través de la interfaz, control a control. No hay un punto único que aplique un lote de operaciones con historial.
- **Evidencia disponible:** CONTRATO 6: propone applyOrganization solo si el coste de operar por la interfaz lo justifica. CABRA 3.2: se usó StudioEditor.select y scripts auxiliares.
- **Usuario afectado:** agente
- **Capacidad existente relacionada:** StudioEditor.select, serialize, geometry y analyzeGroups; operaciones puras en EditorDocument.
- **Naturaleza:** nueva funcionalidad
- **Prioridad propuesta:** P2
- **Dependencias:** Piloto de operación por interfaz con el inspector y el validador. Este mandato prohíbe crear una API de mutación.
- **Criterio de aceptación:** Los definidos en CONTRATO 6: huella esperada, operaciones permitidas, una entrada de historial por lote, rechazo sin cambios, resultado con huellas e integridad.
- **Estado:** Pendiente. No autorizado.

### BL-26 · Invertir un recorrido cerrado sin segmentos

- **Problema:** EditorDocument.validate acepta «M x y Z», pero reversePath lanza un error con ese recorrido.
- **Evidencia disponible:** OT: prueba «degenerate cases» en tests/inversions.test.cjs. No aparece en los dos proyectos reales.
- **Usuario afectado:** ambos
- **Capacidad existente relacionada:** Invertir dirección para el resto de recorridos.
- **Naturaleza:** defecto
- **Prioridad propuesta:** P2
- **Dependencias:** Autorización para modificar EditorDocument.
- **Criterio de aceptación:** Invertir ese recorrido devuelve el mismo recorrido o lo rechaza con el mensaje de validación habitual; la interfaz no lanza una excepción sin capturar.
- **Estado:** Defecto reproducido en prueba unitaria. Documentado; no corregido.

### BL-27 · Conversión de SVG a registros dentro de EditorDocument

- **Problema:** La conversión del SVG de trazos en registros vive en una función privada de la interfaz. El validador tuvo que reproducirla para comparar.
- **Evidencia disponible:** OT: integrity.embeddedStrokes refleja recordFromSvg de studio-editor.js.
- **Usuario afectado:** agente
- **Capacidad existente relacionada:** recordFromSvg en studio-editor.js; EditorDocument.normalizePath.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P2
- **Dependencias:** Autorización para modificar EditorDocument y studio-editor.js.
- **Criterio de aceptación:** Una sola función compartida que usan la interfaz y el validador; las pruebas existentes de importación siguen pasando.
- **Estado:** Propuesto. Duplicación acotada y declarada.

### BL-28 · Geometría sin navegador para las políticas de orden

- **Problema:** Longitudes, extremos y puntos se miden con el navegador. Una política no se puede reproducir fuera de él con el mismo resultado garantizado.
- **Evidencia disponible:** OT: el módulo calcula longitudes que difieren como máximo 0,0011 px de las del navegador en los dos proyectos; el validador no reproduce la política por ese motivo.
- **Usuario afectado:** agente
- **Capacidad existente relacionada:** StudioEditor.geometry(); geometry.js de este mandato.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P2
- **Dependencias:** Decisión de arquitectura sobre dónde vive la geometría. Autorización para modificar EditorDocument.
- **Criterio de aceptación:** La misma política da la misma secuencia en Node y en el navegador para los proyectos de prueba; las diferencias de medida quedan documentadas.
- **Estado:** Propuesto.

### BL-29 · Identidad pública del documento activo

- **Problema:** StudioEditor.serialize() no expone un número de revisión. Para saber si el documento cambió hay que leerlo entero dos veces.
- **Evidencia disponible:** CONTRATO 5. OT: la captura lee antes y después de medir y compara.
- **Usuario afectado:** agente
- **Capacidad existente relacionada:** serialize(); la huella calculada por este módulo.
- **Naturaleza:** mejora
- **Prioridad propuesta:** P2
- **Dependencias:** Autorización para modificar studio-editor.js.
- **Criterio de aceptación:** Una lectura barata indica si el documento cambió desde una captura; coincide con la comparación completa en las pruebas.
- **Estado:** Propuesto.
