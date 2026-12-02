# TrazoStudio: informe de fricción humana, interfaz y controles

## 1. Objetivo y alcance

Revisar el recorrido desde la perspectiva de una persona que abre TrazoStudio y quiere convertir una imagen en una secuencia de trazos animada, sin recurrir a IA, scripts, inspección de geometría ni API internas. El informe **excluye el módulo de Color y su análisis**.

La pregunta central no es si el editor puede producir el resultado, sino si alguien puede entender qué hacer, comprobarlo y conservar su trabajo con las herramientas visibles.

### Método y límites

- Se recorrió la instancia local en una pestaña independiente con el ejemplo **Julio César**: máscara, generación, selección, zonas, políticas, versiones y diálogo de exportación. La generación produjo **390 trazos**, en un lienzo de **1024 × 1536 px**.
- Se propusieron 12 zonas; al seleccionar la primera se seleccionaron 125 trazos. Se aplicó **Por objeto**, se modificó la pasada de la selección y se observó el aviso de orden pendiente. Con el lazo y la opción «Mayor parte dentro», una selección de aproximadamente la mitad superior del área de imagen incluyó 253 trazos. Estos números describen únicamente esta imagen y esos gestos, no umbrales generales.
- Se contrastaron la guía y el tutorial de trazos del proyecto, además de la experiencia previa con la cabra y la revisión anterior de pantalla estrecha.
- Es una **inspección experta y exploratoria, no un estudio con usuarios reales**. Los riesgos para una persona sin asistencia son hipótesis justificadas por las observaciones, no dificultades medidas en una muestra. No se probaron todas las imágenes, combinaciones, navegadores, dispositivos, herramientas, atajos ni lectores de pantalla.
- Para esta revisión no se descargó un nuevo archivo ni se verificó la reapertura del proyecto de prueba. El GIF de la cabra sí se verificó en el ejercicio anterior. Las pruebas de teclado y de pantalla estrecha no constituyen una auditoría de accesibilidad.

**Leyenda:** **O** = observado en la interfaz o ejercicio; **D** = documentado; **H** = hipótesis de fricción o propuesta. **P0** = atención inmediata por riesgo de pérdida o resultado inesperado; **P1** = problema principal de flujo; **P2** = mejora posterior o que requiere investigación. Son prioridades propuestas, no una valoración de incidencia.

## 2. Conclusión ejecutiva

El proyecto dispone de una base útil: máscara editable, comparación con el original, lazo, selección múltiple, zonas y grupos, tres políticas de orden, avisos de cambios pendientes, historial, versiones, reproducción, proyecto editable y exportación. **La principal debilidad no es una ausencia general de herramientas**, sino la distancia entre esas herramientas y las preguntas de una persona:

1. **¿Qué parte del dibujo estoy seleccionando y cómo compruebo todos sus trazos?** La lista larga de identificadores, las zonas geométricas y el espacio reducido del lienzo dificultan la correspondencia visual.
2. **¿Qué debo hacer para convertir mi organización en orden de animación?** Seleccionar, asignar zona, cambiar pasada, ordenar zonas y aplicar una política son acciones distintas. Existe aviso de orden pendiente, pero debe interpretarse y encontrarse en el momento oportuno.
3. **¿Qué resultado se va a exportar y qué trabajo queda guardado?** La exportación y el proyecto editable son productos diferentes, y los cambios no aplicados y no guardados son dos estados distintos.
4. **¿Cómo arreglo un trazo que atraviesa varias partes?** Las selecciones actúan sobre paths completos; hoy no se pueden dividir ni unir desde el editor.

La solución recomendada es **mejorar primero la orientación, la inspección y la seguridad del flujo existente**, sin imponer un asistente obligatorio ni prometer identificación semántica automática.

## 3. Recorrido completo y puntos de fricción

### 3.1. Inicio, imagen y orientación

**Existe:** Archivo permite abrir imagen o proyecto y guardar `.trazo`; se muestra el nombre del proyecto y el estado «Cambios sin guardar». La interfaz separa Máscara y Trazos; se pueden contraer paneles y usar Modo enfoque.

**Fricción H:** la primera pantalla presenta varias áreas, capas, ajustes, iconos y acciones antes de que el usuario sepa cuál es el siguiente paso. Para una persona novel no necesariamente es evidente qué acciones preparan una generación y cuáles editan un resultado ya generado.

**Propuesta P1:** una guía breve y no modal, con pasos y estado: **1. Preparar máscara → 2. Generar → 3. Organizar y revisar → 4. Guardar y exportar**. Cada paso conduce al control existente; permitir descartarla y volver a abrirla. No bloquear el regreso a etapas anteriores.

**Aceptación:** en una prueba con participantes, cada persona puede localizar cómo abrir una imagen, generar trazos, volver a corregir la máscara y guardar sin depender de instrucciones externas. Medir finalización y errores antes de fijar metas numéricas.

### 3.2. Máscara y calidad de extracción

**Existe D/O:** selección de tinta, umbral cuando corresponde, comparación con original y pinceles de añadir/quitar tinta. El tamaño del pincel aparece contextualizado y se expresa en píxeles de la imagen original. La guía advierte sobre filtros experimentales y pérdida potencial de detalles.

**Fricción H:** «máscara», «umbral», «simplificación» y filtros técnicos exigen un modelo mental que el usuario puede no tener. Corregir una zona visible no basta si no queda claro que después hay que regenerar. Un pincel de tamaño expresado en píxeles originales puede percibirse muy distinto según zoom y resolución.

**Propuestas P1:**

- Mostrar una explicación breve orientada a resultado: «La máscara indica qué tinta se convertirá en trazos». Mantener el vocabulario técnico disponible en ayuda.
- Comparación original/máscara/resultado con cambios resaltados opcionalmente y zoom sincronizado; no reemplazar la superposición actual.
- Cursor con diámetro real del pincel a la escala visible, valor editable, atajos descubiertos junto al control y una indicación clara de que una pincelada se puede deshacer.
- Cuando haya correcciones o parámetros pendientes, mantener visible «La máscara cambió; actualiza el trazado para aplicar» y diferenciar lo que está viendo de lo que ya se generó.

**Aceptación:** añadir y quitar tinta en una muestra, comparar antes y después, deshacer una pincelada y comprobar que el resultado cambia solo al actualizar. Confirmar que no se presenta la vista pendiente como resultado ya generado.

### 3.3. Generación y ajustes

**Existe O/D:** «Cartoon limpio», «Con textura o rayado» y «Líneas finas» son puntos de partida; simplificación y ajustes avanzados incluyen grosor, detección exterior, eliminación de trazos cortos y orden inicial. Se advierte que el orden experimental para personaje de pie utiliza zonas verticales, no reconocimiento anatómico. Si una generación falla o se cancela, la guía indica que se conserva el resultado anterior.

**Fricción H:** «Orden de dibujo» en generación y «Manual / Por objeto / Por pasadas» en edición pueden parecer el mismo ajuste, pero operan en momentos distintos. Regenerar después de organizar puede cambiar los recorridos y obligar a rehacer decisiones.

**Propuestas P1:**

- Renombrar contextualmente como **«Orden inicial al generar»** y **«Orden de la secuencia editada»**, con una frase sobre cuándo se aplica cada uno.
- Mostrar antes de regenerar qué se sustituirá y dónde recuperar el resultado anterior; incluir resumen de configuraciones que han cambiado. No prometer conservar asignaciones sobre un resultado de geometría diferente.
- Ofrecer una comparación reversible del resultado anterior y el nuevo, mostrando trazos perdidos o añadidos cuando exista una correspondencia fiable; si no existe, indicarlo.

**Aceptación:** cambiar simplificación u orden inicial, identificar el estado pendiente y comprobar que el usuario puede conservar o recuperar el resultado anterior. Probar también cancelación y fallo, no solo éxito.

### 3.4. Selección de trazos: encontrar y actuar

**Existe O/D:** clic en lienzo o fila; Mayús + clic para selección múltiple; lazo con **Reemplazar / Añadir / Restar**, dos criterios y atajos; grosor e inversión de dirección. Un punto marca el inicio y una flecha el sentido. La lista se desplaza independientemente y ofrece «Mostrar más trazos».

**Evidencia O:** en el ejemplo había 390 trazos con identificadores genéricos; la lista mostró inicialmente 250 y permite cargar más. Una selección por lazo sobre una parte amplia reunió 253. En la cabra se recurrió previamente a láminas numeradas externas y selección mediante API: ese procedimiento **no demuestra facilidad de uso humana**.

**Fricción H:** pasar de «quiero la mano» a una selección completa y correcta puede requerir alternar repetidamente entre dibujo y lista, distinguir fragmentos pequeños y verificar inclusiones accidentales. «Mayor parte dentro» es útil pero no significa «solo los fragmentos que veo dentro»: selecciona paths completos.

**Propuestas P1:**

- Resaltado bidireccional claro entre fila y lienzo, con botón **«Localizar/encuadrar selección»** y una opción temporal para aislarla o atenuar el resto.
- Búsqueda por ID y filtros combinables por zona, pasada y selección; lista agrupable y plegable, con contador visible del total y del subconjunto.
- IDs opcionales al acercar el dibujo o al pasar el puntero, no etiquetas permanentes que tapen la ilustración.
- Antes de asignar en lote, resumen de cantidad y destino, y una forma visible de revisar o quitar elementos. Confirmación obligatoria solo en operaciones potencialmente destructivas, no en cada selección.
- En el lazo, texto corto: «Se selecciona el recorrido completo». Mostrar un anticipo que diferencie lo que se añadirá y lo que quedará fuera.

**Aceptación:** encontrar un ID, localizarlo en el lienzo, seleccionar un lote y quitar un elemento sin alterar otros; comprobar Reemplazar/Añadir/Restar y ambos criterios sobre un trazo que cruza el lazo. La selección final debe concordar con la lista y el contador.

### 3.5. Zonas, grupos y pasadas

**Existe O/D:** proponer y recalcular zonas, renombrarlas, ordenarlas, asignar zona principal, crear grupos manuales, seleccionar colecciones de silueta y microdetalles y clasificar pasadas. Las zonas son geométricas; un path completo tiene una zona principal o ninguna. Los grupos pueden solaparse y no ordenan automáticamente sus miembros. Las colecciones son selecciones por clasificación, no zonas.

**Evidencia O:** la propuesta del ejemplo generó 12 zonas; «Zona 1» seleccionó 125 trazos. El panel mostró nombres genéricos y recuentos. Al elegir el lápiz de la zona, el diálogo tenía título **«Cambiar nombre»**, pero su confirmación decía **«Crear grupo»**. El tutorial del proyecto documenta también esa etiqueta. En la cabra, algunas zonas mezclaban partes y varios paths cruzaban regiones.

**Fricción H:** «zona», «grupo», «colección» y «pasada» son conceptos cercanos, con consecuencias diferentes. El número de elementos no explica qué partes contienen; una selección tan grande es difícil de validar visualmente. El texto «Crear grupo» durante un renombrado contradice la acción que se intenta hacer.

**Propuestas P1:**

- Corregir la etiqueta a **«Guardar nombre»** al renombrar; mantener «Crear grupo» únicamente al crear un grupo. Probar cancelación, foco y conservación de pertenencias y orden.
- Una ayuda contextual con cuatro definiciones y consecuencias: **zona = pertenencia principal; grupo = selección reutilizable; colección = selección calculada; pasada = prioridad dentro de una política**. Acompañarla con ejemplos concretos.
- Para cada zona, ofrecer miniatura o encuadre, resaltar miembros, número de trazos y pasada predominante o mixta. Permitir avanzar por zonas, renombrar y corregir sin perder selección ni encuadre.
- Ofrecer inspección de paths que se extienden fuera de la zona visual seleccionada; evitar afirmar que la herramienta conoce «cabeza» o «mano» sin un mecanismo demostrado.

**Aceptación:** renombrar una zona sin crear un grupo ni alterar la secuencia; seleccionar una zona y comprobar su ubicación; asignar un lote a otra zona y deshacer. Explicar en la UI por qué un recorrido puede atravesar varias partes.

### 3.6. Orden narrativo y cambios pendientes

**Existe O/D:** **Manual** restaura la última secuencia manual; **Por objeto** procesa las zonas en su orden, con principales antes de detalles dentro de cada zona; **Por pasadas** prioriza las pasadas a través de todas las zonas. Las zonas se pueden arrastrar o mover con teclado, y los trazos se pueden subir, bajar o arrastrar. La UI muestra «Orden pendiente de actualizar» y ofrece «Actualizar orden» cuando se cambian zonas o pasadas bajo una política automática.

**Evidencia O:** se aplicó **Por objeto** en el ejemplo; después, cambiar la pasada de 125 trazos mostró: «La secuencia sigue con el orden anterior. Actualiza Por objeto para aplicar los cambios». Al cerrar el panel, el botón indicó **«Zonas y grupos · Pendiente»**.

**Fricción H:** el aviso es una protección real, pero interpretar la diferencia entre pertenencia, orden de la lista de zonas y secuencia aplicada requiere atención. El usuario puede suponer que al cambiar la pasada el dibujo ya se ha reordenado. Tampoco es obvio a simple vista que **Manual** recupera una secuencia manual anterior y no simplemente convierte el orden actual en manual.

**Propuestas P1:**

- Resumen siempre visible: **política activa**, **orden aplicado/pendiente** y acción concreta para actualizar. Explicar cada política con un ejemplo visual corto, sin alterar su comportamiento.
- Antes de cambiar de política, ofrecer una vista de qué cambiará y cómo volver; explicar específicamente la restauración de la secuencia manual.
- En la lista de secuencia, marcadores de límites de zona y pasada y una vista compacta por bloques. Mantener el control fino de trazos y la posibilidad de deshacer.
- Incorporar navegación por «trazo anterior/siguiente» y «zona anterior/siguiente» para comprobar la narración antes de exportar.

**Aceptación:** reordenar dos zonas, demostrar que la secuencia no cambia hasta aplicar la política y que después sí cambia; editar una pasada, ver el aviso, actualizar y deshacer. Verificar Manual, Por objeto y Por pasadas con un ejemplo pequeño de orden conocido.

### 3.7. Límite estructural: paths que atraviesan partes

**Existe D:** el lazo y las zonas operan sobre recorridos completos; la guía dice que el editor no divide ni une geometría. El SVG para Inkscape se descarga, pero no abre Inkscape ni reimporta automáticamente las modificaciones.

**Fricción H:** cuando una misma línea une, por ejemplo, una oreja y una cuerda, ninguna reasignación de zona puede dibujar ambas mitades en momentos separados. Cambiar la pasada es una alternativa de organización, no una división real.

**Propuestas:** primero P1, **identificar visualmente los recorridos que cruzan áreas de interés** y explicar el límite. Después P2, investigar **dividir un path en un punto** y unir extremos: preservar geometría, dirección, grosor, orden, zona y grupos; ofrecer previsualización, deshacer y comprobaciones de exportación. No presentarlo como un simple retoque visual: afecta al modelo de datos y a la compatibilidad.

**Aceptación para una futura implementación:** dividir un recorrido conocido, verificar que las partes conservan su forma y pueden ordenarse por separado, deshacer/rehacer y guardar/reabrir; comprobar SVG y animación reales. Si no se implementa, documentar claramente el flujo externo y la ausencia de reimportación automática.

### 3.8. Lienzo, paneles y espacio de trabajo

**Evidencia O:** en escritorio, el panel flotante **Zonas y grupos** tapó una parte importante del ejemplo mientras la secuencia y el inspector ocupaban el lateral. El panel y la lista poseen desplazamientos independientes. Una revisión anterior de 390 × 844 px mostró que cabecera y controles ocupaban gran parte del primer encuadre; la documentación también advierte solapamientos en ciertos tamaños.

**Existe:** cerrar el panel, contraer barras, Modo enfoque, zoom, desplazar, «Ajustar» y controles de teclado. Por tanto, el problema es principalmente descubrirlos y mantener contexto, no su ausencia.

**Propuestas P1:**

- Panel de zonas acoplable y redimensionable cuando haya espacio; en pantalla estrecha, explorar un cajón inferior con altura ajustable. El usuario debe poder cerrarlo rápidamente y recuperar su posición.
- Mantener una mini barra de contexto que muestre selección, herramienta y pendientes cuando el panel esté cerrado.
- Priorizar el lienzo y el inspector de selección; agrupar acciones menos frecuentes en secciones plegables. Evitar más barras fijas que reduzcan el dibujo.
- Conservar zoom, desplazamiento y selección al alternar paneles; proporcionar «Encuadrar selección» y «Ajustar dibujo» como acciones distintas.

**Aceptación:** verificar escritorio y pantallas estrechas en tamaños definidos, tanto con paneles abiertos como cerrados; comprobar que lienzo y acciones necesarias son utilizables con ratón, tacto y teclado. Medir el área útil y tareas reales antes de fijar límites.

### 3.9. Animación y revisión

**Existe O/D:** **Reproducir**, deslizador **Avance** y una **Vista previa** flotante independiente, desplazable y redimensionable. El punto y la flecha permiten inspeccionar dirección; el grosor y la inversión son editables.

**Evidencia O/D:** el GIF anterior de la cabra empezaba con algunos fragmentos ya dibujados y la mano ocultaba temporalmente parte de la figura. La guía señala que la duración total incluye remate y pausa. No se debe equiparar sin comprobación el porcentaje de Avance con un porcentaje del tiempo total del GIF.

**Fricción H:** ver el dibujo progresar no siempre permite saber qué trazo se está dibujando, qué zona viene después o qué movimiento concreto conviene corregir. En imágenes con muchos recorridos, localizar el punto de una anomalía y volver al editor puede ser laborioso.

**Propuestas P1/P2:** trazo activo y zona activa visibles, botones de paso anterior/siguiente, marcadores de zonas y un enlace de la vista previa a la fila correspondiente. Diferenciar **progreso de dibujo** y **tiempo total de archivo**. Permitir comparar mano activada/desactivada y mostrar el contexto de la duración de remate si el formato la incluye.

**Aceptación:** elegir un trazo conocido, ir a su inicio y avanzar al siguiente con estado sincronizado; comparar el avance en Studio con el archivo exportado sin suponer que sus porcentajes son equivalentes. Validar visualmente que la mano no impide revisar elementos importantes.

### 3.10. Guardado, historial y recuperación

**Existe O/D:** deshacer/rehacer de acciones manuales, hasta 60 según la guía; hasta cinco versiones del resultado dentro del proyecto; al regenerar se conserva el resultado anterior como versión; **Archivo → Guardar proyecto** descarga un `.trazo`. Abrir un proyecto inicia un historial nuevo. La interfaz indica cambios sin guardar y advierte antes de reemplazar un proyecto modificado.

**Evidencia O:** el diálogo Versiones explicó que se guardan hasta cinco dentro del proyecto. En el ejercicio anterior se exportó un GIF, pero no se guardó el `.trazo`; el GIF no conserva una sesión editable de zonas y orden.

**Fricción H:** una persona puede confundir **deshacer de sesión**, **versión recuperable** y **proyecto descargado**. Una versión que existe en el navegador no equivale por sí sola a una copia persistente descargada.

**Propuestas P0/P1:**

- Mostrar junto al estado una acción clara **«Guardar proyecto»** y explicar que el `.trazo` conserva el trabajo editable; separar «cambios sin guardar» de «orden pendiente de aplicar».
- En exportación, un recordatorio no bloqueante si hay cambios sin guardar y una opción explícita **«Guardar proyecto y después exportar»**, sin impedir descargar solo el resultado.
- En Versiones, indicar que se incluyen en el archivo guardado y diferenciar **guardar versión** de **guardar proyecto**. Mostrar fecha/nombre y qué incluye cada punto de retorno si esos datos están disponibles.
- Investigar recuperación local optativa con explicación de almacenamiento, privacidad, cuota y eliminación; no denominarla copia de seguridad permanente.

**Aceptación:** crear una zona, cambiar una pasada y orden, guardar `.trazo`, cerrar o abrir en una sesión separada y comprobar pertenencias, política, secuencia y versiones. Verificar avisos en edición sin guardar y en reemplazo; probar fallo de guardado y no mostrar éxito si no se produjo.

### 3.11. Exportación y expectativas

**Existe O/D:** exportación de trazos editados en SVG, resultado editado y capas originales, SVG para Inkscape y vista previa GIF/MP4. El diálogo de animación ofrece 6/12/20 segundos, lado máximo 320/480/640 px y mano opcional.

**Evidencia O:** con el aviso de orden pendiente en la sesión, se abrió el diálogo de GIF/MP4; el diálogo mostrado **no incluía un aviso visible sobre ese orden pendiente**. No se ejecutó una exportación en este estado, por lo que no se ha verificado qué archivo produciría ni si otra advertencia aparece al confirmar. El diálogo mostraba la resolución máxima, no dimensiones finales concretas.

**Fricción H:** «resolución máxima» exige calcular dimensiones según proporción; un archivo exportado no es el proyecto editable y puede reflejar la secuencia aplicada anterior. Los formatos pueden incluir contenidos distintos; hace falta explicar cada salida sin inducir expectativas que no se cumplan.

**Propuestas P0/P1:**

- En el resumen previo mostrar formato, dimensiones finales calculadas, duración total, fondo, mano y contenido efectivo; explicar claramente las diferencias entre GIF y MP4, incluida disponibilidad del codificador cuando corresponda.
- Si el orden está pendiente, advertir **antes de confirmar** que se utilizaría el orden aplicado anterior, si ese comportamiento se verifica; ofrecer «Actualizar orden» y «Exportar el orden actual» sin bloqueo silencioso. Igualmente distinguir ajustes de generación pendientes del resultado generado.
- Mostrar si el proyecto editable está guardado, con enlace a Archivo → Guardar proyecto. No confundir ZIP/SVG/GIF/MP4 con `.trazo`.
- P2: estudiar resoluciones y controles de compresión superiores, con límites explícitos y medición de rendimiento, calidad y compatibilidad.

**Aceptación:** comprobar dimensiones anunciadas frente a archivos cuadrados, verticales y horizontales; probar las diferencias efectivas de formatos; con cambios de máscara, orden y proyecto pendientes por separado, verificar mensaje y contenido real de exportación, incluidos cancelación y fallos.

## 4. Rediseño propuesto: misma capacidad, mejor jerarquía

| Área | Organización recomendada | Motivo |
|---|---|---|
| Cabecera | Nombre, estado de guardado con acción, historial, versiones y exportación. | Seguridad y contexto permanentes. |
| Flujo | Indicador breve Preparar / Generar / Organizar / Revisar / Entregar, navegable y descartable. | Orientar sin convertir el editor en un asistente rígido. |
| Lienzo | Herramientas contextuales, comparación, zoom y selección; avisos compactos. | Maximizar espacio para observar y actuar. |
| Inspector | Propiedades de selección primero; lista de secuencia agrupable y filtrable; ajustes de generación separados. | Acercar acciones a la selección y distinguir generación de edición. |
| Zonas y grupos | Panel acoplable, con miniaturas, recuentos, operaciones contextuales y explicación de conceptos. | Reducir desplazamientos y traducción mental entre dibujo y lista. |
| Revisión | Barra de progreso, pasos y marcadores vinculados a zona/trazo. | Localizar el origen de movimientos incorrectos. |
| Entrega | Resumen verificable, pendientes y guardado editable, con acciones claras. | Evitar resultados sorprendentes y pérdida de trabajo. |

Esto es una dirección de diseño, **no un diseño validado**. Conservar todas las funciones existentes y progresar por etapas evita romper el flujo de usuarios avanzados.

## 5. Priorización sugerida

| Orden | Cambio | Razón | Evidencia y validación |
|---|---|---|---|
| P0 | Aclarar orden pendiente y guardado antes de exportar. | Evitar exportar una secuencia distinta de la esperada o perder trabajo editable. | Se abrió el diálogo con orden pendiente; comprobar el archivo real y la reapertura en pruebas. |
| P1 | Corregir «Crear grupo» al renombrar; explicar conceptos y políticas. | Contradicción textual observada y carga conceptual elevada. | Prueba del diálogo y tareas de clasificación/orden. |
| P1 | Relación lista–lienzo, búsqueda, filtros y encuadre de selección. | Organización de cientos de recorridos con IDs genéricos. | Pruebas con imágenes simples y complejas, lotes y caminos cruzados. |
| P1 | Paneles adaptables, inspector contextual y guía inicial opcional. | Reducir ocultación del dibujo y mejorar descubrimiento. | Pruebas observacionales de escritorio y pantalla estrecha. |
| P1 | Diferenciar generación, orden aplicado y estados pendientes. | Reducir confusión sobre qué operación actualiza qué resultado. | Casos de regeneración, cambio de política y deshacer. |
| P2 | Navegación paso a paso, comparación de secuencias y división de paths. | Control narrativo más fino; cambios geométricos requieren diseño y pruebas. | Prototipo, integridad, guardado y exportación. |
| P2 | Mayor resolución y recuperación local optativa. | Ampliar posibilidades sin prometer capacidad actual ni persistencia absoluta. | Medición de memoria, tiempo, compatibilidad y privacidad. |

## 6. Validación con personas: plan recomendado

Reclutar perfiles con experiencia distinta en ilustración, edición y animación, incluyendo personas que no conozcan TrazoStudio. Sin darles instrucciones paso a paso:

1. Abrir una imagen y obtener una máscara que conserve un detalle señalado.
2. Generar, identificar una zona, renombrarla y corregir su selección sin usar herramientas externas.
3. Organizar dos zonas y una pasada, aplicar la política y detectar deliberadamente un orden pendiente.
4. Corregir la dirección de un trazo y localizar una anomalía durante la reproducción.
5. Guardar el proyecto, reabrirlo en otra sesión y exportar la animación con dimensiones solicitadas.
6. Repetir tareas seleccionadas con teclado, zoom del navegador y una pantalla estrecha; realizar después una auditoría formal con tecnologías de asistencia.

Registrar finalización, tiempo, desvíos, errores recuperados, solicitudes de ayuda, pérdida de contexto y comentarios. Capturar una línea base y comparar prototipos bajo condiciones equivalentes; no inventar porcentajes de mejora. Incluir dibujos con trazos que cruzan partes y distintos niveles de fragmentación. Separar defectos observados de preferencias y de dificultades asociadas a la imagen.

## 7. Fuentes y límites de confianza

- Observación directa de la instancia local con el ejemplo de 390 trazos y 12 zonas; la prueba con el lazo y la modificación de pasada se hicieron con controles visibles.
- [Guía de Studio](../../../../../../0.-REPOSITORIOS-DESARROLLO/0003.%20EN%20DESARROLLO/trazoStudio/docs/guia-studio.md): controles, políticas, historial, proyecto y exportación. Las afirmaciones documentadas no equivalen a pruebas individuales de todas sus combinaciones.
- [Tutorial de trazos](../../../../../../0.-REPOSITORIOS-DESARROLLO/0003.%20EN%20DESARROLLO/trazoStudio/docs/tutorial-trazos.md): conceptos, selección, zonas y el texto actual del diálogo de renombrado.
- [Auditoría previa del proyecto](../../../../../../0.-REPOSITORIOS-DESARROLLO/0003.%20EN%20DESARROLLO/trazoStudio/docs/auditoria-ui-ux.md): contexto de paneles y adaptación; su estado histórico no se presenta como si fuera una observación nueva.
- [Informe del ejercicio de la cabra](../../../../../../0.-REPOSITORIOS-DESARROLLO/0003.%20EN%20DESARROLLO/trazoStudio/output/bocetos/cabra-paracaidista/informe-cabra-paracaidista.md): resultado y limitaciones de una sesión anterior con apoyo técnico.

No se ha demostrado una tasa de error, ahorro de tiempo o dificultad real en una población; tampoco compatibilidad con aplicaciones externas ni accesibilidad formal. Las prioridades deben revisarse tras pruebas con personas y comprobación técnica de cada comportamiento propuesto.
