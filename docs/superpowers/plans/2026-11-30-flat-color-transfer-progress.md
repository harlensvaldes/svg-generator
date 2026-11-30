# Progreso: transferencia de colores planos

## Preparacion — 2026-11-30

- Worktree `.worktrees/flat-color-transfer`, rama `feat/flat-color-transfer`, base `8d7f636`.
- Decision de interfaz actualizada: entrada en la pestana Color, tambien antes de generar trazos.
- Linea base: 230 pruebas Python y 124 pruebas Node, todas aprobadas.
- Boceto `boceto.png`: SHA-256 `c6389450fc337ee8cffbdac0207d340dabdccaf7fffd1a6d6372f5c2c3b379f8`.
- Referencia `boceto-color.png`: SHA-256 `e46db6c699160f6209ff0811468b7604dbce32a5cae170ab8b096d8686e56c8e`.
- Probe diagnostico en 1254 x 1254: 260852 pixeles de tinta del trazador, 402598 protegidos por magenta conservador y 141746 protegidos fuera de esa mascara; 27 componentes interiores, 22 con al menos 25 pixeles. Esto no valida la calidad semantica de la segmentacion.
- Superposicion visual: hay desviaciones entre contornos de las dos imagenes y franjas/texturas en la referencia sin limites equivalentes en el boceto. El soporte diagnostico de bordes de identidad a 8 px fue 0,973; no garantiza correspondencia cromatica ni semantica.
- Ejecucion local del probe: 0,935 s y 90 084 228 bytes de pico medido por tracemalloc para el par real; 1,183 s y 220 660 036 bytes para un caso sintetico de 2000 x 2000. Son mediciones del probe, no limites ni garantias del motor futuro; tracemalloc no sustituye memoria RSS del proceso.
- Mapas y superposicion generados en `experiments/evidence-studio-editor/flat-color-probe/`, ignorados por Git. Los originales permanecen intactos.

## Regiones y propuestas — estado intermedio

La base de regiones conserva los componentes sin pixeles editables, protege la tinta magenta y valida barreras y limites. Pasan 12 pruebas sinteticas de regiones; se debe seguir probando la funcion durante su integracion y verificar en particular el diagnostico individual de barreras multiples.

La propuesta de colores incorpora registro por escala y traslacion, cuantizacion, deteccion de contornos oscuros y estados de revision; pasan 10 pruebas sinteticas. En el par real produce 27 regiones, soporte geometrico 0,9732, 15 propuestas y 12 regiones para revision; dos ejecuciones produjeron el mismo hash. Las cifras no certifican la calidad visual de los colores. La composicion y la API ya estan iniciadas; la interfaz y la persistencia siguen pendientes. La entrada acordada se situara en la pestana Color, incluso antes de generar trazos.

## Composicion experimental — estado intermedio

La composicion genera PNG compuesto, PNG transparente y SVG de rellenos por region; valida decisiones, hash de propuesta y conservacion RGBA. Una prueba diagnostica con el par real, confirmando programaticamente todas las propuestas incluso las dudosas, arroja cero cambios en pixeles protegidos y fuera de permiso. Esto no es una revision humana ni una salida final aprobada. La inspeccion visual muestra halos claros y ruido blanco abundante dentro de los rellenos, consecuencia de conservar los pixeles originales no autorizados: es una limitacion visible que requiere revision de producto y no debe ocultarse ni declararse resuelta. La API permite analizar, generar y exportar tras recalcular la propuesta y validar las decisiones. Pasan 31 pruebas del nuevo motor y API, 23 de Studio y 12 de grupos de color. La interfaz sigue pendiente.

## Modelo de revision — estado intermedio

Se ha iniciado un modelo independiente para decisiones y una sesion de red que invalida resultados tardios tras cambios de entrada o barreras. Aun no hay interfaz visible ni conexion con el proyecto, la generacion o el historial; no se considera terminada la tarea 6. Pasaron 261 pruebas Python y 132 pruebas Node en la rama. El resultado visual del par real sigue mostrando los halos y ruido ya documentados.

## Integración funcional — 2026-11-30

La función está disponible en **Color → Colorear desde referencia**, incluso antes de generar trazos. El visor permite comparar las dos entradas, ajustar solo la referencia, elegir regiones, confirmar colores (incluidos blanco y negro), bloquear y dibujar barreras. Las regiones diminutas se conservan; las que carecen de píxeles editables quedan bloqueadas automáticamente. Los cambios de topología exigen otra propuesta. La revisión se cierra sin perder decisiones.

La aplicación de color utiliza una fuente derivada reversible. El boceto original y los bytes de ambas entradas se conservan. La generación, la máscara, el análisis de colores y el revelado reciben la fuente aplicada y la tinta del original por separado; así los rellenos, incluso magenta, no se convierten en trazos ni alteran sus grosores. Se conservan las capas existentes hasta regenerar y se bloquean las exportaciones que mezclarían revisiones distintas.

El proyecto JSON v1 guarda activos compartidos, propuestas, decisiones, barreras, alineación y revisiones. El documento del editor solo referencia snapshots por ID: no duplica imágenes en cada acción. Deshacer/rehacer y Versiones recuperan la fuente adecuada. La validación precede a la sustitución de sesión, incluye las referencias de Versiones y conserva la apertura de proyectos antiguos. Las respuestas tardías y restauraciones desplazadas por otro archivo se descartan. El guardado vuelve a comprobar la revisión después de serializar.

Se reforzaron los límites reales de regiones y metadatos, los desempates deterministas, los diagnósticos por barrera y la correspondencia píxel a píxel entre rellenos SVG y PNG. El informe declara los algoritmos `flat-regions-v2` y `flat-reference-v2`, sus parámetros y los contadores de protección. No se añadieron dependencias de producto.

### Evidencia del motor

El [manifiesto reproducible](../../../experiments/boceto-a-color/evidence-flat-v1/manifest.json) identifica entradas, decisiones y salidas por SHA-256. El probe admite `--engine`, `--repeat`, `--synthetic-4m` y `--artifacts`. Los recursos raster/SVG completos se regeneran en una carpeta explícita; se versionan las métricas compactas.

Con la versión final del algoritmo, el par inicial conserva 27 regiones: 13 propuestas automáticas y 14 por revisar antes de los bloqueos automáticos de la UI. Las decisiones del probe confirman propuestas y bloquean dudas; las decisiones realizadas a través de controles manuales en la prueba de navegador también son automatización. Ninguna representa aprobación artística humana ni debe atribuirse al algoritmo como correspondencia semántica correcta.

La integridad se comprueba por igualdad RGBA: cero cambios en píxeles protegidos y cero fuera del permiso. Las variantes pictóricas producen regiones pendientes y no se presentan como transferencia de estilos. El ejemplo real conserva halos claros y numerosos puntos claros/ruido heredados del boceto; la protección conservadora no los elimina. Corregir esa apariencia requiere una política posterior explícita.

Mediciones locales del motor con validación y repetición: el par real de 1254 × 1254 tarda 4,14–4,60 s, con pico trazado de 120,2 MB. El caso sintético de 2000 × 2000 tarda 8,34–9,81 s, con pico trazado de 304,0 MB. Los tiempos y picos concretos figuran en el manifiesto; `tracemalloc` no mide la memoria RSS total ni constituye una garantía de rendimiento. No se declara aceleración GPU ni validación nativa en VideoScribe.

### Verificación de la entrega

- Suite completa Python: **288 pruebas correctas**. La prueba de pipeline comprueba igualdad del SVG de trazos antes y después de colorear, un relleno magenta que no se convierte en tinta y borrado posterior de una línea con reconstrucción del RGB aplicado.
- Suite completa JavaScript: **155 pruebas correctas**. Incluye proyectos antiguos, referencias de Versiones, restauración tardía, permisos de exportación, decisiones masivas, conservación de los ajustes de tinta al aplicar y ausencia de copias de binarios por decisión. Sintaxis de JavaScript y compilación Python correctas; `git diff --check` limpio.
- Navegador real: ocho combinaciones de caso sintético/par real, 1280/390 px y temas claro/oscuro. Carga, comparación, revisión, exportación ZIP, aplicación, deshacer/rehacer y guardar/reabrir verifican origen y fuente aplicada por SHA-256. Ambos contadores de integridad permanecen en cero.
- Regeneración adicional en caso sintético y real: los trabajos reciben el color aplicado y `ink_source` original, la máscara conserva su hash exacto, las Versiones recuperan ambas fuentes y el ZIP generado mantiene un lienzo coherente. El caso real produce 262 trazos con las opciones de la prueba; no es una cantidad contractual.
- Cambiar referencia conserva el último aplicado al guardar/reabrir. Una imagen guardada corrupta se rechaza sin modificar la sesión. También se abre un proyecto v1 sin transferencia.
- Prueba estrecha a 400 px: barrera dibujada con ratón, invalidación, deshacer/rehacer, recálculo de 2 a 3 regiones y persistencia sin cambios de máscara. Teclado, cierre con Escape y retorno de foco, zoom y desplazamiento con revisión abierta funcionan. No hubo errores de página. Las cancelaciones esperadas de máscara se registran aparte.

Las [capturas y el resumen del navegador](../../../experiments/boceto-a-color/evidence-flat-v1/browser/) incluyen SHA-256 y comandos de reproducción. En pantallas estrechas la tarjeta de revisión tiene desplazamiento interno y ocupa parte del dibujo; se puede cerrar y reabrir sin perder decisiones. La comparación se cierra al volver al flujo normal de Color.

Las tareas técnicas 1–7 y la demostración reproducible están terminadas en `feat/flat-color-transfer` (integración `3d53119`, conservación de ajustes de tinta `275b358`). Sigue pendiente la evaluación artística humana de los colores dudosos y de los halos/ruido ya observados. Se distingue de las pruebas técnicas; no se presenta la ilustración real como resultado final aprobado. La rama se publicó en `origin/feat/flat-color-transfer`; su integración en `main` se registra al final de este documento.

## Correccion de exportacion

Se reprodujo un bloqueo despues de aplicar color y regenerar: los controles de descarga se calculaban antes de actualizar la revision de color generada. Ahora se sincronizan al terminar. La prueba de navegador descarga el ZIP y comprueba que ambos SVG contienen PNG con alfa visible y se renderizan; pasan las 155 pruebas JavaScript y las 9 de pintado.

## Diagnóstico del pintado aparentemente vacío

El proyecto facilitado del cowboy conserva la referencia y una propuesta de 67 regiones: 41 confirmadas, 13 bloqueadas y 13 pendientes de revisión. No contiene ningún resultado de transferencia aplicado; las capas generadas corresponden todavía al boceto original. Por ello, el SVG de color anterior contenía principalmente blanco. La corrección previa del botón de descarga no resolvía esta causa.

La descarga de pintado ahora muestra qué falta antes de la primera aplicación: proponer, revisar, aplicar color al proyecto o actualizar las capas. Impide descargar el boceto como si fuera la transferencia terminada. Los proyectos sin referencia mantienen su exportación normal; cambiar una referencia conserva la posibilidad de exportar el último color ya aplicado y generado. Deshacer y reabrir recalculan este estado.

Verificación: 158 pruebas JavaScript y las 9 pruebas Python de pintado correctas; sintaxis y `git diff --check` correctos. En Chromium se abrió el archivo proporcionado, se comprobó el aviso de 13 regiones, se bloquearon esas dudas únicamente en la sesión automatizada, se aplicaron las 41 regiones ya confirmadas, se actualizaron las capas y se descargó el ZIP. El SVG de color contiene 334.475 píxeles coloreados visibles tanto en su PNG incrustado como al renderizarlo en Chromium, en un lienzo de 1086 × 1448. No hubo errores de página. El proyecto original no se modificó; estas decisiones de prueba no sustituyen la revisión artística del usuario. La importación y animación en VideoScribe siguen pendientes.

La prueba opcional `tests/browser/paint_export.py` admite `--project` para repetir este flujo con un proyecto local y ahora verifica contenido coloreado además de alfa. Las capturas, el ZIP y el informe de la ejecución local permanecen en la carpeta de evidencia ignorada por Git.

## Integración en main

Se integraron sin conflictos los 11 commits de `feat/flat-color-transfer`, hasta `8aef544`, mediante un commit de integración que conserva el historial de la rama. Incluye la transferencia desde referencia en Color, la persistencia del proyecto, la conservación de la tinta original y ambas correcciones de exportación de pintado. El worktree de la rama se conserva.

Comprobaciones ejecutadas sobre el resultado integrado: **288 pruebas Python y 158 pruebas JavaScript correctas**; `git diff --cached --check` limpio. Se mantienen pendientes la evaluación artística humana y la importación y animación reales en VideoScribe descritas arriba.
