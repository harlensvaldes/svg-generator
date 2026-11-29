# Guía de Studio

Abre una imagen y pulsa **Generar capas** para empezar.

## Exportar una vista previa

En **Animación → Exportar animación** puedes descargar una vista previa en GIF o MP4, con duración de 6, 12 o 20 segundos, resolución máxima de 320, 480 o 640 px y la mano opcional. Se utiliza el orden de los trazos de Studio, sobre fondo blanco. El GIF comienza con el dibujo iniciado y termina con una transición al color y una breve pausa; si analizaste los grupos utiliza la paleta y el margen editados, y si no, usa el color original. Si no hay color, termina con los trazos. La duración seleccionada incluye la transición y la pausa. El GIF se genera localmente a 10 fotogramas por segundo y puede tardar en prepararse. El MP4 contiene solo trazos, se graba en tiempo real y está disponible solo si el navegador admite su codificación; mantén la pestaña activa durante la grabación. Ninguno incluye sombras ni audio. La animación es una vista de Studio y puede diferir de la reproducción en VideoScribe.

Si acabas de actualizar Studio y la exportación GIF indica que el servidor no está actualizado, guarda tu proyecto y reinicia el servidor para cargar la nueva versión del backend.

## Pintado por capas en VideoScribe (experimental)

Después de generar las capas, abre **Color → Pintado por capas** y exporta el ZIP.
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

La pestaña **Máscara** está disponible al abrir la imagen y muestra la tinta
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

Después de generar las capas, abre **Resultado** y pulsa **Grupos de color**
para mostrar u ocultar el editor y pulsa **Analizar colores** para preparar el
SVG simplificado. Después se muestra en Resultado cuando la capa de color está
visible; selecciona cada muestra para cambiar su color. Las descargas están en
**Color**, en el panel derecho.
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
el editor de grupos de color se colocan debajo del dibujo y pueden desplazarse.
El lienzo se ajusta al cambiar el
espacio disponible salvo que hayas elegido un zoom manual; **Ajustar** vuelve a
activar el encuadre automático.

En **Resultado**, el botón **Fondo** alterna todo el área entre blanco y el
patrón que representa la transparencia. Usa la rueda del ratón sobre el área
para acercar o alejar el dibujo, y **Ajustar** para restablecer el encuadre.
Las pestañas de vistas se pueden recorrer con las flechas del teclado; Inicio y
Fin llevan a la primera y la última vista disponibles.
En **Animación**, la rueda también controla el zoom entre el 50 % y el encuadre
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
