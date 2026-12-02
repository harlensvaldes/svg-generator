# Informe 2 — Mejoras y modificaciones de la interfaz

## Alcance

Análisis visual e interactivo de la instancia local de TrazoStudio, complementado con la guía y la implementación. Se revisaron las vistas de Máscara, Trazos y Color; paneles y opciones de generación; versiones y el diálogo de exportación. Se observó el diseño en escritorio y en una ventana emulada de 390 × 844 px. **No se ha realizado un estudio con usuarios, una auditoría de contraste ni una validación con lectores de pantalla reales.**

Los hallazgos observados se distinguen de propuestas e hipótesis. Las recomendaciones no son una propuesta de rediseño cerrada: deben comprobarse con usuarios y tareas reales.

## 1. Lo que conviene preservar

- **Separación Máscara / Trazos / Color:** ofrece un modelo de trabajo claro por etapas, sin impedir volver atrás.
- **Estado y ayuda contextual:** aparecen mensajes de resultado, cambios sin guardar, orden pendiente y avisos en controles experimentales.
- **Espacio de dibujo central:** reúne comparación, selección, zoom y vista previa.
- **Herramientas ya existentes:** paneles contraíbles, modo enfoque, lazo con criterios, historial, versiones, zonas, selección de color y opciones de exportación.
- **Control del usuario:** la propuesta geométrica puede corregirse, y la interfaz advierte que no reconoce partes del cuerpo en el orden experimental.
- **Tema claro/oscuro y navegación con teclado:** existen; su presencia no implica que la accesibilidad esté certificada para todos los usuarios.

## 2. Hallazgos y propuestas

### U01 — Jerarquía y orientación entre etapas

**Observado:** el área principal cambia entre Máscara, Trazos y Color, mientras **Ajustes de generación** contiene sus propias pestañas Trazos, Color y Sombras. «Color» designa tanto un espacio de edición como ajustes de generación de la capa.

**Riesgo:** una persona nueva puede confundir editar colores ya generados con configurar cómo se generan. Es una hipótesis de descubribilidad, no una confusión medida.

**Propuesta:** diferenciar visual y verbalmente **Preparación de capas** de **Edición del resultado**. Añadir un resumen de etapa y de cambios pendientes: por ejemplo «Máscara modificada → requiere regenerar» o «Orden modificado → requiere aplicar». Evitar introducir un asistente obligatorio para usuarios expertos.

**Aceptación sugerida:** con máscara pendiente, orden pendiente o color pendiente, identificar qué acción actualiza cada resultado y qué versión se exportará.

### U02 — Editor de trazos: relación entre lista y lienzo

**Observado:** la secuencia muestra 166 filas con IDs genéricos; las propiedades y las zonas aparecen en paneles separados. Seleccionar trazos y usar lazo son funciones disponibles; en el ejercicio previo se recurrió a un mapa numerado externo para identificar muchos paths.

**Propuesta:** opción «Mostrar IDs», resaltado visible desde lista y lienzo, búsqueda y filtros, y ficha compacta con zona, pasada, grosor y dirección. Usar agrupación plegable y controles de lote; evitar que los identificadores tapen el dibujo en la vista normal.

**Aceptación:** buscar un ID, localizarlo en pantalla, seleccionar varios y comprobar que la selección coincide con la lista; mantener estado al cerrar/reabrir el panel.

### U03 — Zonas y grupos: claridad semántica y operaciones por lote

**Observado:** el panel ofrece Proponer zonas, Ver zonas, Zona nueva, Agrupar, Desagrupar, Quitar selección y orden por objeto. En la cabra la propuesta fue de diez zonas genéricas y algunas mezclaron partes. Al renombrar, el diálogo tenía un botón de confirmación llamado «Crear grupo» en la sesión previa.

**Propuesta:** explicar junto a la propuesta que las zonas son geométricas y que un path completo puede cruzar partes; renombrado en línea o por lote; texto contextual «Guardar nombre», «Crear zona» o «Crear grupo» según la acción. Mantener las zonas primarias distintas de los grupos de selección.

**Aceptación:** los nombres de botones y encabezados coinciden con la operación, teclado y cancelación funcionan, y renombrar no altera secuencia ni pertenencias.

### U04 — Paneles flotantes y área útil de dibujo

**Observado:** en escritorio el panel de colores detectados ocupó una franja bajo el dibujo y redujo su espacio visible. La documentación de auditoría del proyecto también señala que los paneles pueden cubrir el lienzo. A 390 × 844, con lazo y zonas abiertos, la cabecera, los controles y los paneles ocuparon gran parte del primer encuadre; la inspección no representa todas las configuraciones móviles.

**Propuesta:** panel acoplable/redimensionable y opción de colocarlo lateral o debajo; conmutar temporalmente a vista amplia; conservar zoom, posición, paneles y selección. En pantallas estrechas explorar un cajón inferior con altura controlable y acceso fácil al lienzo.

**Aceptación:** en tamaños representativos se puede ver y editar el dibujo con el panel abierto, acceder a sus acciones y cerrarlo por teclado. Medir cobertura del lienzo en escenarios concretos, no fijar un porcentaje universal sin pruebas.

### U05 — Estados deshabilitados y mensajes de error

**Observado:** después de generar capas, «Elegir referencia» quedó deshabilitado aunque el boceto estaba cargado y el diálogo de generación cerrado; el mensaje decía «Elige una referencia para comenzar». Se reprodujo en dos sesiones de prueba. Tras cargar antes de generar estaba habilitado.

**Propuesta:** además de corregir la sincronización funcional, mostrar la razón real de cualquier bloqueo en texto visible y anunciar cambios de estado. Evitar que la ayuda invite a una acción imposible. Reproducir errores sin depender de un simple tooltip de un control deshabilitado.

**Aceptación:** la causa y la acción para resolverla se entienden por vista y por teclado; el botón vuelve a habilitarse al acabar, fallar o cancelar la operación cuando los requisitos se cumplen.

### U06 — Color: incertidumbre, selección y aplicación

**Observado:** la prueba con boceto como referencia mostró 67 regiones, 20 con señales de baja confianza y una aplicación automática. El panel permite ver candidatos, introducir color y bloquear. La guía disponible describe un flujo de confirmación distinto.

**Propuesta:** hacer explícita la diferencia entre «proponer», «aplicar» y «regenerar capas»; mostrar resumen de incertidumbre antes de confirmar si se decide incorporar una confirmación; filtros por estado y botón «siguiente región incierta». No presentar el resultado como validado solo porque se aplicó.

**Aceptación:** el usuario distingue resultado propuesto, aplicado y capas pendientes; la guía y las pruebas describen el mismo flujo.

### U07 — Secuencia y animación

**Observado:** Avance y Reproducir permiten inspección; el GIF incorpora mano y termina con pausa/transición. La vista previa no equivale automáticamente al tiempo total del archivo. En el GIF de la cabra la mano tapa temporalmente parte del dibujo.

**Propuesta:** línea de tiempo o tira de hitos con zona activa, trazo actual, inicio/fin por zona, pasos anterior/siguiente y un indicador explícito de tiempo de dibujo frente a remate. Vista con/sin mano y opción de inspeccionar la posición de esta.

**Aceptación:** moverse a un hito muestra el trazo esperado tras finalizar el render; el usuario puede saber qué parte está siendo dibujada sin interpretar porcentajes ambiguos.

### U08 — Exportación y expectativas

**Observado:** el diálogo explica que GIF y MP4 no contienen lo mismo; ofrece resoluciones máximas y no presenta una cifra de dimensiones finales para cada relación de aspecto. Las opciones de ZIP editado y original ya existen.

**Propuesta:** resumen previo de formato, dimensiones calculadas, duración, fondo, mano, capas incluidas y estado del proyecto. Explicar el límite de resolución y no prometer Full HD. En destinos externos, ofrecer una lista de verificación, no una promesa de compatibilidad.

**Aceptación:** las dimensiones mostradas coinciden con las reales del archivo exportado en casos cuadrado, horizontal y vertical; los contenidos coinciden con el formato y la configuración seleccionada.

### U09 — Descubribilidad y terminología

**Observado:** hay herramientas repartidas entre menú de cabecera, panel lateral, paneles del lienzo, pestañas de configuración y propiedades contextuales. El selector de generación tiene «Proximidad», «Grosor» y «Personaje de pie», mientras el editor ofrece «Manual», «Por objeto» y «Por pasadas».

**Riesgo:** orden inicial de generación y orden editado pueden parecer controles equivalentes, aunque actúan en etapas diferentes.

**Propuesta:** etiquetar «Orden inicial al generar» frente a «Orden de edición/animación» y ofrecer descripciones cortas junto a acciones no evidentes. Proporcionar una guía contextual de una pantalla y un mapa de atajos, sin esconder herramientas existentes.

### U10 — Accesibilidad y responsive

**Observado/documentado:** hay etiquetas, roles, estados, atajos y una estructura adaptable; la auditoría existente deja pendiente validación con lectores de pantalla. La vista estrecha muestra una mayor necesidad de desplazamiento y menos lienzo visible en el escenario observado.

**Propuesta:** probar tabulación completa, retorno de foco desde diálogos y paneles, anuncios de progreso y errores, objetivos táctiles, zoom del navegador y lectores de pantalla reales. Comprobar contraste en ambos temas y no depender solo del color para indicar selección/pasada.

**Aceptación:** tareas clave completables por teclado y lector de pantalla en dispositivos y navegadores definidos; documentar fallos y excepciones, no declarar conformidad WCAG sin evaluación formal.

## 3. Propuesta de jerarquía, sin rediseño radical

1. **Cabecera:** proyecto, guardado/estado, historial, versiones y exportación; el estado debe ser visible y comprensible.
2. **Barra de etapas:** Máscara, Trazos y Color con un resumen de estado, no un bloqueo rígido.
3. **Lienzo:** herramientas contextuales, zoom, comparación y reproducción; espacio ampliable y sin superposiciones obligatorias.
4. **Inspector:** propiedades del elemento seleccionado y acciones de lote, con lista plegable y filtros.
5. **Panel de generación:** separado visualmente de la edición, con nombres y consecuencias claros.
6. **Exportar:** resumen de lo que se entregará y advertencias de cambios no aplicados o no guardados.

## 4. Priorización y evaluación

| Prioridad | Mejora | Validación mínima |
|---|---|---|
| P0 | Botón de referencia y claridad del flujo de aplicación de color | Reproducción antes/después de generar y pruebas de éxito, cancelación y error. |
| P1 | Guardado, cambios pendientes y resumen de exportación | Guardar/reabrir sin pérdida; comprobar salida real. |
| P1 | Lista ↔ lienzo, filtros y estado de selección | Localizar/seleccionar lote y deshacer en dibujos de distinta complejidad. |
| P1 | Paneles y ayuda de zonas/pasadas | Observar tareas en escritorio y móvil con usuarios, medir errores y esfuerzo. |
| P2 | Línea de tiempo, división de paths y perfiles de exportación | Prototipo, pruebas de integridad, rendimiento y decisión de producto. |

**Métricas sugeridas:** tiempo para identificar y reasignar una zona, número de correcciones, pérdidas de trabajo, errores de exportación y finalización de tareas por teclado. Recoger una línea base y condiciones comparables antes de fijar objetivos. No inferir resultados comerciales ni porcentajes de mejora a partir de esta única sesión.

## 5. Límites y fuentes

No se evaluaron todas las combinaciones de filtros, el rendimiento con miles de paths, la consistencia en múltiples monitores, VideoScribe real, ni se generó una exportación nueva en esta auditoría. El GIF anterior sí se verificó aparte. Fuentes complementarias: `docs/guia-studio.md`, `docs/auditoria-ui-ux.md`, `studio/static/studio-editor.js`, `studio/static/stroke-workspace.js` y `studio/static/flat-color-workspace.js`.
