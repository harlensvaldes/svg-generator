# Guía de Studio

En **Archivo**, abre una imagen o un proyecto. La cabecera permite cambiar el nombre del proyecto, deshacer/rehacer y acceder a Versiones y Exportar. El lienzo se mantiene en el centro al cambiar entre **Máscara**, **Trazos** y **Color**; las propiedades de la derecha acompañan la tarea.

Para aprender las herramientas con una figura concreta, sigue el [tutorial ilustrado de Trazos: zonas, grupos y secuencia](tutorial-trazos.md). Incluye capturas de cada etapa y un proyecto de ejemplo que puedes abrir.

**Guardar proyecto** descarga un `.trazo` con el nombre de la cabecera, también si todavía no has generado capas. Puedes cambiarlo allí antes de guardar. El archivo conserva el nombre original de la imagen en su interior.

## Tema claro y oscuro

En la cabecera, usa **Claro / Oscuro** para cambiar la apariencia del estudio. En pantallas pequeñas verás los iconos de sol y luna; sus nombres aparecen al mantener el puntero encima. Con el teclado, enfoca el selector con Tab y cambia de tema con las flechas.

La primera vez, trazoStudio sigue el tema de tu sistema y sus cambios. Una elección explícita se recuerda en este navegador y tiene prioridad sobre el sistema. Si el navegador impide guardar preferencias, puedes cambiar igualmente el tema durante la sesión. Esta preferencia es independiente de los archivos `.trazo` y del historial de edición.

El tema claro usa una mesa marfil y paneles blancos; el oscuro usa superficies petróleo. Ambos comparten acciones naranjas con texto petróleo. El dibujo, la transparencia, los colores de las zonas y los archivos exportados conservan sus colores propios.

![Tema claro: mesa marfil, paneles blancos y zonas junto al dibujo](assets/identidad/tema-claro.png)

![Tema oscuro: paneles petróleo y la misma secuencia de trazos](assets/identidad/tema-oscuro.png)

## Corregir la tinta y ordenar el dibujo

1. En **Máscara**, elige el tipo de tinta y revisa la detección. **Añadir tinta** y **Quitar tinta**, en la barra junto al lienzo, modifican solo la selección de tinta. Al activar cualquiera de las dos, ajusta **Tamaño** sobre el lienzo con el deslizador o el campo numérico, de **1 a 256 px** del original. El pincel y la goma comparten el tamaño elegido; el control sigue disponible con el panel lateral cerrado. Una pincelada completa cuenta como una acción de historial.
2. Activa **Superponer original** y ajusta su opacidad para comparar la máscara o los trazos con la referencia. **Ver original** permite consultar la imagen; estas ayudas no se exportan. Las vistas conservan el zoom y el desplazamiento.
3. Pulsa **Generar capas** o **Actualizar trazado**. El SVG usa la máscara corregida y la capa de color rellena la tinta borrada con tonos vecinos; por ejemplo, una boca eliminada puede recuperar el color de la cara. La imagen original se conserva. Si se produce un error o se cancela, el resultado anterior permanece disponible.
4. En **Trazos**, pulsa un recorrido en el dibujo o su fila en **Secuencia de dibujo**, en el panel derecho. La lista tiene desplazamiento propio y las propiedades de la selección quedan debajo. Mayús + clic añade o quita trazos. El punto indica el inicio y la flecha, la dirección. Las propiedades permiten invertirla y cambiar el grosor.
5. En **Secuencia**, usa **Subir / Bajar**, las flechas arriba/abajo o arrastra filas para cambiar el orden. **Agrupar** guarda la selección con un nombre, aunque sus trazos estén intercalados. Un trazo puede pertenecer a varios grupos; moverlo conserva esas pertenencias. **Desagrupar** quita los trazos seleccionados de los grupos manuales sin alterar el orden.
6. **Reproducir**, al pie del lienzo, muestra el orden editado; **Avance** permite inspeccionar una posición de la secuencia. La reproducción también está disponible en Color. Esta entrega no edita tiempos individuales ni divide o une geometría. Para retoque fino utiliza **Exportar → SVG para Inkscape**; descarga un SVG y no abre la aplicación ni reimporta cambios.

Al terminar la reproducción iniciada con **Reproducir**, vuelves automáticamente al espacio de edición anterior con la selección, la herramienta, las zonas y el encuadre conservados. Puedes regresar antes con **Trazos** o **Color**. Mover **Avance** pausa la vista previa y la mantiene en esa posición hasta que salgas de ella.

**Deshacer / Rehacer** conserva hasta 60 acciones manuales de máscara y secuencia durante la sesión. Los atajos son Ctrl+Z y Ctrl+Mayús+Z (también Ctrl+Y). Seleccionar, desplazar o comparar no añade acciones. Los ajustes automáticos y la edición de color mantienen sus controles de restauración propios.

**Versiones** conserva hasta cinco puntos de retorno con resultado, edición manual, ajustes y color. Puedes guardar una versión expresamente; una generación completada conserva el resultado anterior. Recuperar una versión o abrir el proyecto inicia un historial nuevo. Archivo → Guardar proyecto conserva las correcciones, grupos, orden y versiones en el `.trazo`, junto con los datos anteriores. Los proyectos antiguos siguen abriéndose; las importaciones se validan antes de sustituir la sesión.

El aviso **Cambios pendientes de generar** distingue los ajustes o retoques de máscara del resultado ya calculado. Si quedan retoques de tinta pendientes, actualiza el trazado antes de descargarlo desde el menú del editor. Los archivos originales del motor siguen disponibles por separado.

El pincel actualiza la máscara localmente, también al deshacer y rehacer. Cambiar la detección de tinta vuelve a calcular la base; espera a que termine antes de seguir pintando. La reconstrucción de color se aplica al generar y se conserva en PNG, SVG, paleta, ZIP y pintado por capas. La limpieza incluye los bordes suavizados alrededor de la tinta borrada para evitar restos del contorno. Conserva los trazos restantes y las zonas blancas que atravieses con la goma. En límites entre tonos el relleno es aproximado; si no encuentra muestras cercanas válidas, conserva el hueco. **Rellenar bajo los trazos** sigue siendo una opción independiente para actuar sobre la tinta restante. Los retoques pendientes no cambian la paleta del último resultado generado.

## Zonas, grupos y políticas de dibujo

En **Trazos**, el panel **Zonas y grupos** está dentro del visor, junto a las herramientas del lienzo. La barra derecha conserva la **Secuencia de dibujo** y las propiedades del trazo, visibles mientras trabajas con las zonas. El panel del visor tiene desplazamiento propio; ciérralo con **×** y vuelve a abrirlo desde **Zonas y grupos**, sobre el lienzo, cuando necesites más espacio. También está disponible en modo enfoque.

Dentro del panel, **Proponer zonas** analiza la máscara del resultado generado y asigna una zona principal a cada recorrido completo. Tiene en cuenta la silueta, las regiones interiores grandes y los colores; los nombres son genéricos y puedes cambiarlos. Las colecciones **Silueta exterior** y **Microdetalles** permiten seleccionar recorridos por su clasificación. Los microdetalles deben ser cortos y finos; no se eliminan automáticamente.

Activa **Ver zonas** para inspeccionar la propuesta. Desmarca **Mostrar capa de color**, junto a **Ver zonas**, para distinguir mejor el mapa: solo oculta el color en Trazos, recuerda la elección al volver desde Color y conserva la paleta, la animación y las exportaciones; una imagen o proyecto nuevo comienza con el color visible. En ese mismo panel, selecciona trazos y usa **Zona principal** para corregir su pertenencia, o **Zona nueva** para crear una. **Agrupar / Desagrupar** organiza selecciones manuales. **Pasada** permite clasificarlos como principal, interior/detalle o microdetalle. Las correcciones manuales se conservan al recalcular zonas del mismo resultado. Las zonas geométricas pueden juntar partes que tú prefieras separar, y la silueta exterior puede omitir recorridos que también atraviesan el interior. No se reconocen automáticamente caras, prendas u objetos por su significado.

En la barra derecha eliges la política de orden:

Antes de aplicarla, puedes **arrastrar las zonas desde el asa de puntos** para ordenar su lista, o enfocar el nombre y usar **Alt + ↑/↓**. Se insertan antes o después de la fila indicada por la marca de inserción. El movimiento conserva miembros, colores y la secuencia actual; pulsa **Por objeto** para que los trazos sigan el nuevo orden de zonas. Puedes deshacerlo y el orden se conserva al guardar o recalcular zonas del mismo resultado.

- **Manual:** recupera la última secuencia manual.
- **Por objeto:** termina cada zona, con sus trazos principales antes de los detalles.
- **Por pasadas:** dibuja los principales de todas las zonas, después los interiores y al final los microdetalles.

Estas políticas cambian el orden sin modificar curvas ni invertir direcciones. Reasignar zonas o pasadas conserva la secuencia actual y avisa si hay que volver a aplicar la política automática. Agrupar, renombrar o seleccionar tampoco reordena. Una regeneración crea una nueva propuesta de trazos y conserva el resultado anterior en **Versiones**.

El aviso **Orden pendiente de actualizar**, dentro del visor, incluye **Actualizar orden** para reaplicar la política activa. Desaparece al aplicarla y vuelve si deshaces esa actualización. Con el panel cerrado, **Zonas y grupos · Pendiente** recuerda que hay cambios sin aplicar. En Manual aparece una explicación y **Aplicar por objeto**, para iniciar el orden por zonas sin confundirlo con una actualización pendiente.

## Seleccionar con el lazo

En **Trazos**, pulsa **Lazo** o **L** y rodea los recorridos. **Mayor parte dentro** selecciona un trazo cuando más de la mitad de su longitud está en el lazo; **Cualquier parte dentro** incluye los que lo tocan. Siempre se selecciona el recorrido entero. Si cruza varias partes del dibujo, usa el criterio más adecuado antes de agruparlo.

Elige **Reemplazar**, **Añadir** o **Restar**; Mayús añade y Alt resta durante el gesto. **Esc** cancela y **Espacio** cancela para activar temporalmente el desplazamiento. El lazo funciona con el zoom y desplazamiento actuales. La selección provisional no se guarda en el historial; crear grupos, asignar zonas y aplicar una política sí se pueden deshacer.

El proyecto guarda zonas, pertenencias, pasadas y la secuencia manual. Los documentos antiguos y sus versiones se migran al abrirlos. Si la máscara o los ajustes tienen cambios pendientes, actualiza el trazado antes de proponer zonas. El análisis usa una cuadrícula de hasta 320 px y un máximo de 32 zonas propuestas; el lazo utiliza muestras de las curvas, por lo que los casos muy próximos al 50 % pueden variar ligeramente.

## Exportar una vista previa

En **Exportar → Vista previa · GIF / MP4** puedes descargar una vista previa en GIF o MP4, con duración de 6, 12 o 20 segundos, resolución máxima de 320, 480 o 640 px y la mano opcional. Se utiliza el orden de los trazos de Studio, sobre fondo blanco. El GIF comienza con el dibujo iniciado y termina con una transición al color y una breve pausa; si analizaste los grupos utiliza la paleta y el margen editados, y si no, usa el color original. Si no hay color, termina con los trazos. La duración seleccionada incluye la transición y la pausa. El GIF se genera localmente a 10 fotogramas por segundo y puede tardar en prepararse. El MP4 contiene solo trazos, se graba en tiempo real y está disponible solo si el navegador admite su codificación; mantén la pestaña activa durante la grabación. Ninguno incluye sombras ni audio. La animación es una vista de Studio y puede diferir de la reproducción en VideoScribe.

Si acabas de actualizar Studio y la exportación GIF indica que el servidor no está actualizado, guarda tu proyecto y reinicia el servidor para cargar la nueva versión del backend.

## Pintado por capas en VideoScribe (experimental)

Después de generar las capas, abre **Color → Descargas de color → Pintado por capas** y exporta el ZIP.
Contiene dos SVG con imágenes PNG incrustadas y guías invisibles: el primero
revela la tinta detectada siguiendo los trazos del motor; el segundo revela el
color por zonas, alternando pasadas horizontales y verticales. El
tamaño de pincel controla el grosor de estas pasadas. Es una exportación distinta
de los SVG vectoriales habituales.

El punto de partida es 48 px; 64 px puede reducir el número de pasadas, mientras
que un pincel menor da más tiempo a los detalles. El efecto depende también del
tamaño de la ilustración y de la duración elegida en VideoScribe.

En VideoScribe, importa `linea-guiada.svg`, duplícalo y, en las propiedades del
duplicado, sustituye su imagen por `color-guiado.svg`. Así ambos elementos
conservan la misma posición y escala. Configura el tiempo y la mano de cada
elemento y reproduce la secuencia. La animación de Studio no representa este
efecto: compruébalo en VideoScribe antes de utilizarlo.

Si cambias la paleta en **Grupos de color**, el pintado usa el color simplificado
editado y el margen seleccionado; sin cambios de paleta conserva el color original.
La tinta seleccionada en la máscara y un margen de protección mínimo de 2 px se dejan
transparentes en esta segunda capa, que se coloca sobre la primera. El margen
reduce halos del suavizado, pero puede eliminar detalles de color muy finos.
Se intenta quitar un fondo blanco conectado al
borde; zonas blancas abiertas pueden confundirse con el fondo y trazos no
detectados pueden quedar en la capa de color. Los anclajes invisibles que ayudan
a alinear las capas pueden introducir movimientos adicionales de la mano.
La alineación y la cobertura dependen de la imagen y de la versión de VideoScribe.

## Generación y proyectos

Durante la generación se muestra una ventana con la etapa actual y un botón para
cancelar. La cancelación se solicita de inmediato; una etapa que ya está en
ejecución puede tardar en detenerse.

El espacio **Máscara** está disponible al abrir la imagen y muestra la tinta
seleccionada antes de convertirla en trazos. Ajusta allí el umbral, el tipo de
tinta, la preparación, la reducción de textura y las pupilas; la vista se
actualiza al dejar de mover el control y muestra un indicador mientras se calcula.
Usa la rueda del ratón sobre el dibujo para ampliar alrededor del cursor y
**Ajustar** para recuperar el encuadre. Los preajustes de Trazos también pueden
modificar algunos de estos valores.
Un umbral más alto puede recuperar líneas claras y también incluir ruido. En
modo magenta no se utiliza el umbral. Con pupilas circulares, el motor puede
sustituir parte de la tinta por trazos de pupila que no aparecen en la máscara.
La previsualización no regenera las capas existentes: pulsa **Generar capas**
cuando estés conforme. Puedes guardar el trabajo con **Guardar proyecto** y volver a abrir el
archivo `.trazo`, incluidos la imagen, los ajustes y las capas ya generadas.

Para una imagen con líneas magenta, selecciona **Máscara → Selección
de tinta → Tinta magenta (tonos)** y vuelve a generar las capas. La selección
admite variaciones de magenta sin exigir un valor RGB exacto; el SVG de trazos
resultante es negro por defecto y la capa de color conserva los rellenos negros
y grises. Reserva los tonos magenta para los trazos: un relleno similar puede
confundirse con tinta y una línea de otro color no se detectará en este modo.
El umbral y la reducción de textura oscura no se aplican a la selección magenta.
Revisa la máscara y el color, especialmente los bordes suavizados y los detalles
pequeños; el resultado depende de la imagen.
La exportación descarga un ZIP convencional; descomprímelo para importar cada
capa en la herramienta de destino. En VideoScribe puede hacer falta ajustar manualmente la escala y la posición; consulta la [prueba de importación](../examples/referencias/videoscribe-caja-comun/README.md).

## Grupos de color

Después de generar las capas, abre **Color** y pulsa **Analizar colores** para preparar el SVG simplificado. Se muestra en el lienzo cuando la capa de color está visible; selecciona cada muestra para cambiar su color. Los archivos individuales se descargan desde **Descargas de color**, en ese mismo panel. El menú superior **Exportar → Resultado editado · ZIP** incluye también el orden, dirección y grosor manuales de los trazos.
Pulsa la fila de un grupo para resaltar sus zonas en el dibujo; vuelve a
pulsarla para quitar la selección. El resaltado solo aparece en la vista y no
se incluye en los archivos exportados.
Cada grupo se puede restaurar individualmente o puedes restaurar todos a la vez.
La cifra de contornos incluye tanto formas separadas como huecos. El algoritmo
agrupa tonos similares, reasigna pequeñas islas a tonos cercanos y descarta
componentes de menos de seis píxeles.

Para modificar zonas concretas, activa **Seleccionar zonas de color** con el
botón situado arriba a la izquierda del visor y pulsa una zona del dibujo.
Mantén pulsada **Mayús** mientras haces clic para añadir o quitar zonas de
la selección. Elige **Color de la selección** en el editor para cambiar todas
las seleccionadas. Las demás zonas conservan su color; **Restaurar esta zona**
o **Restaurar zonas seleccionadas** deshace los cambios correspondientes.
Vuelve a pulsar el botón para salir del modo de selección. Las ediciones
individuales se guardan en el proyecto y se incluyen en las descargas editadas,
la animación y el pintado por capas. Los grupos siguen permitiendo cambiar
todas las zonas de un mismo tono; una edición individual tiene prioridad.
Si un cambio de margen elimina el punto de una zona editada, Studio avisa y
espera a que recuperes el margen anterior o restaures las zonas editadas antes
de exportar. Para proyectos antiguos con curvas SVG no reconocidas puede ser
necesario volver a analizar los colores para seleccionar zonas individuales.

Si aparece un error de conexión durante el análisis, comprueba que Studio siga
abierto y pulsa **Reintentar análisis**. La selección de tinta magenta también
se utiliza al analizar los grupos; los tonos magenta reservados para los trazos
no deben usarse como relleno.

La variante simplificada deja libre la tinta detectada para que el color,
al animarse después de los trazos, no los cubra. Esto se aplica aunque la opción
general **Rellenar bajo los trazos** esté activada para la exportación de color
habitual. Añade un margen de protección
de **2 px por borde** alrededor del color, tanto junto al fondo como junto a
trazos interiores. Puedes elegir entre 0 y 3 px; Studio recalcula la vista. El margen
conserva el lienzo y no separa regiones de color que se tocan, pero puede borrar
detalles finos. La detección es aproximada: comprueba la superposición y la
animación en VideoScribe, especialmente en trazos modificados.

Usa **Color encima de trazos** para simular su orden de aparición. En la pestaña
**Color** puedes descargar el SVG editado o un PNG rasterizado de ese mismo SVG,
con igual lienzo y transparencia. También puedes descargar el PNG original si
lo incluiste al generar las capas. **Exportar capas originales** descarga el
ZIP generado antes de editar los colores; no contiene los cambios del editor.
En esa misma sección, **Exportar resultado editado · ZIP** reúne los trazos,
el color simplificado en SVG y PNG con la paleta y el margen actuales y, si se
generaron, las sombras. El ZIP original sigue disponible por separado. Para
apreciar los cambios de margen, amplía el dibujo o desactiva **Mostrar trazos**;
el panel dispone de un espacio propio cuando el visor es suficientemente ancho.
La vista de animación y el GIF utilizan el color simplificado editado cuando los
grupos están analizados; el MP4 solo contiene trazos. Si el margen se está
actualizando, espera a que termine antes de reproducir o exportar el GIF.

El proyecto `.trazo` guarda el resultado simplificado, los colores elegidos y
el margen. Al volver a generar las capas se pide confirmación si hay colores o
un margen personalizado, ya que los grupos pueden cambiar. La simplificación
puede perder detalles pequeños o unir tonos próximos; comprueba el resultado y
su animación en tu versión de VideoScribe.

## Ajustes de trazos

Studio inicia con umbral manual **90**, tinta **negra y gris**, grosor automático,
simplificación de **3 px**, orden por proximidad y pupilas originales. Las
sombras, el grosor exterior y los filtros experimentales están desactivados.
Son valores iniciales para dibujos de contorno grueso; reduce la simplificación
o ajusta el umbral si se pierden detalles. Al abrir un proyecto `.trazo`, se recuperan sus ajustes
guardados. Estos valores de Studio no cambian los valores de la CLI ni de la
biblioteca. Véase el [estudio de parámetros](../examples/referencias/estudio-parametros-mapache/README.md).

En **Trazos**, los ajustes preestablecidos ofrecen puntos de partida: **Cartoon
limpio**, **Con textura o rayado** y **Líneas finas**. Este último usa tinta de
todos los tonos oscuros y una simplificación menor. Al modificar manualmente un
control aparece **Personalizado**; los controles adicionales están en
**Avanzado**. Elegir un ajuste no genera capas: pulsa **Generar capas** para
aplicarlo. El proyecto guarda el ajuste seleccionado y el estado de Avanzado;
los proyectos anteriores se abren como Personalizado. Los valores se pueden
calibrar en `studio/static/stroke-presets.js`.

En **Trazos → Avanzado → Orden de dibujo**, **Grosor: de grueso a fino**
prioriza los recorridos principales según el grosor estimado de la imagen,
de gruesos a finos, y deja los fragmentos cortos para el final. Reduce los
saltos dentro de cada grupo y también utiliza el grosor estimado si has fijado
un grosor uniforme de salida. Es una aproximación geométrica: un trazo grueso no
tiene por qué ser exterior y una línea de grosor variable puede dividirse; las
uniones cortas podrían completarse más tarde en la animación. Las
pupilas circulares y las sombras conservan su tratamiento independiente al
final. Selecciona **Proximidad** para volver al orden habitual y regenera las
capas después de cambiar la opción.

## Espacio de trabajo

Las dos barras laterales pueden contraerse por separado; sus iconos permiten
volver a abrirlas y generar capas sigue disponible en la barra derecha. Usa
**Modo enfoque** para ocultarlas mientras trabajas o reproduces la animación.
Los atajos son `[` y `]` para las barras, `F` para el enfoque y `Esc` para salir
del enfoque. El navegador recuerda el estado de las barras, pero no el modo
enfoque; estas preferencias no se guardan en el proyecto. En pantallas estrechas
la barra derecha empieza contraída en la primera visita. Entre 601 y 800 px las
barras comparten el ancho con el lienzo; por debajo, al expandirlas se colocan
debajo del lienzo. Cuando el espacio del lienzo es estrecho, los ajustes de Máscara y
el editor de grupos de color se consultan en el inspector derecho o inferior, que puede desplazarse independientemente.
El lienzo se ajusta al cambiar el
espacio disponible salvo que hayas elegido un zoom manual; **Ajustar** vuelve a
activar el encuadre automático.

En **Trazos**, el botón **Fondo** alterna todo el área entre blanco y el
patrón que representa la transparencia. Usa la rueda del ratón sobre el área
para acercar o alejar el dibujo, y **Ajustar** para restablecer el encuadre.
Los espacios y las herramientas se pueden recorrer con Tab y activar con Enter o Espacio. V selecciona, H desplaza y B/E activan Añadir/Quitar tinta en Máscara; mantén Espacio sobre el lienzo para desplazar temporalmente.
Durante la reproducción, la rueda también controla el zoom entre el 50 % y el encuadre
completo; la mano se adapta al visor para que el antebrazo continúe fuera del
borde inferior.

## Rellenos grises

Si un relleno gris oscuro aparece como una masa de trazos, activa **Reducir
rellenos grises y textura oscura** en Máscara y vuelve a generar. El filtro
experimental intenta retirar regiones grises amplias conservando la tinta más
oscura; también puede eliminar líneas grises conectadas al relleno. Compara la
vista **Máscara** y el resultado antes de exportar. Otra opción es bajar el
umbral manual, aunque esto puede perder líneas más claras. El filtro no modifica
la capa de color.
