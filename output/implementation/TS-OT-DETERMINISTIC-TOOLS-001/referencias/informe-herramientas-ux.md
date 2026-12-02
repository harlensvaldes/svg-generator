# Informe 1 — Herramientas, opciones y experiencia de trabajo

## Alcance y método

Revisión de la instancia local el 2 de diciembre de 2026 con el boceto de la cabra y el ejercicio anterior como casos de uso. Se abrió una pestaña de prueba separada, se inspeccionaron los espacios y menús, se generaron 166 trazos, se propusieron zonas, se analizaron grupos de color, se exploró el selector de referencia y se ejecutó una transferencia de prueba. Se contrastaron además documentación e implementación.

Esta es una **inspección amplia, no una certificación exhaustiva**: no se probaron todas las combinaciones, versiones de navegador, formatos, imágenes, lectores de pantalla o exportaciones. La transferencia de referencia empleó el mismo boceto magenta como boceto y referencia, por lo que sirve para explorar el flujo, no para evaluar calidad cromática. No se modificaron archivos del proyecto durante esta revisión.

**Leyenda:** O = observado; D = documentado o corroborado en implementación; H = hipótesis o necesidad propuesta. Una propuesta no implica que la función no exista parcialmente.

## 1. Inventario: lo que ya ofrece el Studio

| Área | Capacidades disponibles |
|---|---|
| Archivo y estado | Abrir imagen/proyecto, guardar `.trazo`, nombre editable, estado de cambios, deshacer/rehacer y versiones. |
| Lienzo | Original, superposición con opacidad, zoom y ajuste, desplazamiento, cambio de fondo y visibilidad de capas. |
| Máscara | Selección de tinta oscura, negro/gris o magenta; umbral; detección automática; filtros experimentales; pupilas; pincel para añadir/quitar tinta. |
| Generación | Presets, simplificación, grosor, detección exterior, eliminación experimental de trazos cortos y orden inicial; formato de color; relleno y suavizado experimentales; sombras y sus parámetros. |
| Trazos | Secuencia, selección y selección múltiple, lazo con añadir/restar y criterio, grosor, invertir dirección, reordenamiento, zonas, grupos, clasificación por pasada, silueta y microdetalles. |
| Políticas y revisión | Manual, Por objeto y Por pasadas; aviso de orden pendiente, reproducción, Avance y vista previa flotante. |
| Color | Grupos y regiones, margen 0–3 px, restauración de colores, referencia cromática, ajuste de alineación, candidatos, color manual, bloqueo y barreras. |
| Exportación | SVG de trazos, SVG para Inkscape, ZIP editado, capas originales, GIF/MP4 y descargas de color; pintado por capas experimental. GIF/MP4 son distintos y no incluyen sombras. |

El ZIP editado ya agrupa los trazos y el color simplificado y, si existen, sombras; no se propone como función ausente. El lazo, el orden por objeto, la inversión de dirección, las versiones y la selección de regiones también existen.

## 2. Hallazgos funcionales prioritarios

### F01 — Selector de referencia bloqueado después de generar capas

**Evidencia O:** en una pestaña limpia se cargó el PNG de la cabra y se abrió Color: **Elegir referencia** estaba habilitado. Después se seleccionó tinta magenta, se pulsó **Generar capas**, se esperó el cierre del diálogo y se volvió a Color: el botón estaba deshabilitado. En otra sesión de prueba también siguió deshabilitado tras esperar y analizar grupos de color; no había diálogos abiertos. La UI seguía diciendo «Elige una referencia para comenzar» sin explicar el bloqueo.

**Impacto:** interrumpe el flujo de colorear desde referencia después de generar, aunque el boceto esté presente. Es un resultado reproducido en estas pruebas, no se ha establecido su frecuencia en todos los entornos.

**Indicio técnico D:** el botón depende del archivo y del estado de procesamiento (`studio/static/flat-color-workspace.js:187–191`); el observador del diálogo actualiza el estado general (`studio/static/studio-editor.js:467`) y no se identificó ahí un refresco del panel de color. **Causa probable, no demostrada:** el estado `disabled` podría quedar desactualizado al cerrarse el diálogo. Hace falta depurar y probar la causa exacta.

**Propuesta P0:** corregir la sincronización del estado y explicar cualquier bloqueo vigente. Pruebas: botón habilitado antes y después de generación exitosa, cancelada o fallida; deshabilitado mientras corresponda; recuperación sin recargar ni perder selección. Verificar con y sin archivo, al abrir proyecto y al cambiar de espacio.

### F02 — Las regiones inciertas se aplican automáticamente y la guía describe otro flujo

**Evidencia O:** con el boceto usado como referencia, **Proponer y aplicar colores** terminó mostrando «67 regiones · 20 con señales de baja confianza · Colores aplicados automáticamente» y «Color aplicado · actualiza las capas». La región 000029 ofrecía candidato, color manual, bloqueo y motivo «Pocas muestras de color».

**Evidencia D:** `docs/guia-studio.md:100` describe un flujo con confirmaciones antes de aplicar. La UI observada indica aplicación automática. Puede tratarse de documentación desactualizada o de diferencias de versión; debe verificarse qué comportamiento se pretende.

**Impacto:** la existencia de advertencias de baja confianza no impidió aplicar la transferencia. La prueba no demuestra que los colores finales sean erróneos ni que se pierda el original, pero sí que la guía puede inducir expectativas distintas.

**Propuesta P0/P1:** decidir explícitamente si la revisión previa debe ser opcional o obligatoria; como mínimo comunicar que el botón aplica, resumir incertidumbre antes de reemplazar la fuente derivada y facilitar deshacer. Actualizar guía y pruebas para el comportamiento decidido. No imponer silenciosamente un bloqueo por baja confianza sin validar el flujo esperado.

### F03 — Identificación y edición de trazos a escala

**Evidencia O:** 166 trazos aparecieron con identificadores genéricos. Para organizar la cabra anterior se necesitó leer geometría, generar láminas externas numeradas y seleccionar lotes mediante `StudioEditor.select`; la sesión no demuestra cuánto tardaría una persona usando solamente lazo y clic.

**Impacto:** asociar trayectoria ↔ parte visual ↔ pasada es costoso y el número por sí solo no expresa significado.

**Propuesta P1:** etiquetas opcionales sobre el lienzo, búsqueda por ID, filtros de zona/pasada/selección y resaltado bidireccional; mostrar inicio, fin y longitud aproximada. Poder seleccionar por lista, rango o filtro sin acceder a APIs internas. Evitar que las etiquetas invadan la vista por defecto.

### F04 — Paths que cruzan varias partes

**Evidencia O/D:** la propuesta de la cabra agrupó por geometría y varios paths unían oreja/cuerda o costura/cuerda. El lazo y la asignación operan sobre el path entero. La guía (`docs/guia-studio.md:28`) indica que la UI no divide ni une geometría.

**Impacto:** no es posible asignar partes de un mismo path a momentos diferentes sin editar geometría por otro medio.

**Propuesta P1/P2:** primero visualizar y avisar qué paths cruzan límites; después explorar **dividir en un punto** y unir extremos con previsualización, deshacer, conservación de atributos y pruebas de compatibilidad. Son cambios de motor y producto, no solo botones.

### F05 — Guardado y recuperación del trabajo

**Evidencia O:** en el ejercicio anterior el GIF quedó descargado, pero no se guardó un `.trazo`; la UI mostraba «Cambios sin guardar». Existe advertencia al intentar reemplazar un proyecto con cambios y existen versiones, pero estas se conservan dentro del proyecto guardado.

**Impacto:** exportar una imagen/animación no garantiza la persistencia de las zonas y la secuencia editables.

**Propuesta P1:** recordatorio contextual antes de exportar con cambios sin guardar, opción explícita «Guardar proyecto y exportar» y recuperación local optativa con información de límites y privacidad. No bloquear una exportación voluntaria sin decisión de producto.

### F06 — Secuencia narrativa difícil de comprobar

**Evidencia O:** se revisó Avance en varios puntos; el GIF comienza ya con una parte dibujada y tiene transición/pausa, por lo que porcentaje del deslizador y tiempo total no son necesariamente equivalentes. Las capturas anteriores se solicitaron en paralelo con los cambios y no prueban una sincronización exacta; se inspeccionó el GIF con fotogramas posteriores.

**Propuesta P1:** marcadores de zona, trazo activo, avance paso a paso, avance del dibujo separado de tiempo total, y puntos de control comparables. Al exportar, mostrar la duración de trazos frente a transición/pausa si está disponible.

### F07 — Control de exportación

**Evidencia O:** diálogo con GIF/MP4, duraciones 6/12/20 s, lado máximo 320/480/640 px y mano. El GIF de la cabra resultó 640 × 640 px, 12 s y 5 906 049 bytes. La mano cubre parte del dibujo en algunos fotogramas. No se ha medido rendimiento general.

**Propuesta P1:** mostrar dimensiones finales, qué capas incluye cada formato, duración del remate y previsualización con/sin mano. Evaluar mayor resolución y ajustes de compresión como P2, con límites explícitos y pruebas de coste y calidad.

### F08 — Máscara y parámetros técnicos

**Evidencia O:** la máscara ofrece muchos métodos experimentales con una advertencia genérica. Se explica que el umbral no aplica a magenta; el pincel y la goma existen.

**Propuesta P1:** comparador antes/después, explicación breve de cada método y una vista de diferencias o indicadores de posibles pérdidas. Presentar cambios como propuesta reversible y evitar aplicar ajustes destructivos sin mostrar qué modifican.

### F09 — Color y regiones: revisión escalable

**Evidencia O:** el análisis de grupos produjo 1 grupo y 57 contornos en la cabra; el flujo de referencia mostró 67 regiones, 20 de baja confianza y 16 diminutas agrupadas. Son conteos de mecanismos distintos y no deben compararse como si fueran regiones equivalentes.

**Propuesta P1:** filtrar por baja confianza, bloqueadas o pendientes; ir al siguiente problema; identificar regiones con una miniatura y resaltar su posición. Conservar el acceso por lista y la selección en lienzo ya existentes.

### F10 — Exportación y compatibilidad externas

**Evidencia D:** la guía advierte posibles ajustes de alineación al importar en VideoScribe; la vista previa de Studio no es prueba de reproducción allí. Pintado por capas y sombras tienen alcance experimental.

**Propuesta P2:** perfiles de destino y lista de comprobación que incluya límites reales, capas, tamaño/origen y prueba manual externa. No prometer compatibilidad certificada sin probar las versiones de destino.

## 3. Oportunidades por flujo

- **Inicio y máscara:** recomendación guiada del modo de tinta y comparación local con el original, sin alterar automáticamente los parámetros elegidos.
- **Trazos:** selección y búsqueda visuales, indicación de pertenencias y caminos mixtos, edición de geometría con deshacer y gestión en lote.
- **Organización:** sugerencias semánticas opcionales y auditables; el usuario acepta, corrige o descarta. Zonas y grupos deben seguir siendo conceptos distintos.
- **Color:** corregir habilitación de referencia; explicar cuándo se aplica la propuesta; revisar incertidumbre y asegurar coherencia entre interfaz y guía.
- **Animación:** inspección por trazo/zona, control de ritmo por grupos si se decide ampliar el producto y evidencia del movimiento final de la mano.
- **Proyecto:** guardado/reapertura verificables, recuperación y cambios pendientes visibles en el contexto de exportación.
- **Exportación:** dimensiones, contenidos y destino; mayor resolución solo con pruebas y sin confundir vista previa con video de producción.

## 4. Orden sugerido y criterios de aceptación

1. **Corregir F01 y aclarar F02.** Reproducir ambos con pruebas de interfaz, cubrir éxito/error/cancelación y actualizar la guía acorde a la decisión de producto.
2. **Proteger y hacer inspeccionable el trabajo.** Una edición y su orden deben sobrevivir a guardar/reabrir; cualquier actualización pendiente debe ser visible antes de exportar.
3. **Facilitar selección masiva y revisión narrativa.** Encontrar un path por ID, verlo en el lienzo, seleccionar un lote y deshacer sin alterar otros paths.
4. **Investigar división de paths y exportación de mayor calidad.** Validar geometría, rendimiento y compatibilidad antes de comprometer una solución.

Estas prioridades son una recomendación basada en un caso y la revisión realizada, no una estimación de demanda ni un resultado de pruebas con usuarios.
