# Guía de Studio

Abre una imagen y pulsa **Generar capas** para empezar.

## Exportar una vista previa

En **Animación → Exportar animación** puedes descargar una vista previa en GIF o MP4, con duración de 6, 12 o 20 segundos, resolución máxima de 320, 480 o 640 px y la mano opcional. Se utiliza el orden de los trazos de Studio, sobre fondo blanco. El GIF comienza con el dibujo iniciado y termina con una transición al color original y una breve pausa; si no hay color, termina con los trazos. La duración seleccionada incluye la transición y la pausa. El GIF se genera localmente a 10 fotogramas por segundo y puede tardar en prepararse. El MP4 contiene solo trazos, se graba en tiempo real y está disponible solo si el navegador admite su codificación; mantén la pestaña activa durante la grabación. Ninguno incluye sombras ni audio. La animación es una vista de Studio y puede diferir de la reproducción en VideoScribe.

Si acabas de actualizar Studio y la exportación GIF indica que el servidor no está actualizado, guarda tu proyecto y reinicia el servidor para cargar la nueva versión del backend.

## Generación y proyectos

Durante la generación se muestra una ventana con la etapa actual y un botón para
cancelar. La cancelación se solicita de inmediato; una etapa que ya está en
ejecución puede tardar en detenerse.

La pestaña **Máscara** muestra la tinta seleccionada antes de convertirla en
trazos. Puedes guardar el trabajo con **Guardar proyecto** y volver a abrir el
archivo `.trazo`, incluidos la imagen, los ajustes y las capas ya generadas.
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

## Espacio de trabajo

Las dos barras laterales pueden contraerse por separado; sus iconos permiten
volver a abrirlas y generar capas sigue disponible en la barra derecha. Usa
**Modo enfoque** para ocultarlas mientras trabajas o reproduces la animación.
Los atajos son `[` y `]` para las barras, `F` para el enfoque y `Esc` para salir
del enfoque. El navegador recuerda el estado de las barras, pero no el modo
enfoque; estas preferencias no se guardan en el proyecto. En pantallas estrechas
la barra derecha empieza contraída en la primera visita y las barras se
superponen al lienzo cuando falta espacio. El lienzo se ajusta al cambiar el
espacio disponible salvo que hayas elegido un zoom manual; **Ajustar** vuelve a
activar el encuadre automático.

En **Resultado**, el botón **Fondo** alterna todo el área entre blanco y el
patrón que representa la transparencia. Usa la rueda del ratón sobre el área
para acercar o alejar el dibujo, y **Ajustar** para restablecer el encuadre.
En **Animación**, la rueda también controla el zoom entre el 50 % y el encuadre
completo; la mano se adapta al visor para que el antebrazo continúe fuera del
borde inferior.

## Rellenos grises

Si un relleno gris oscuro aparece como una masa de trazos, activa **Reducir
rellenos grises y textura oscura** en Trazos y vuelve a generar. El filtro
experimental intenta retirar regiones grises amplias conservando la tinta más
oscura; también puede eliminar líneas grises conectadas al relleno. Compara la
vista **Máscara** y el resultado antes de exportar. Otra opción es bajar el
umbral manual, aunque esto puede perder líneas más claras. El filtro no modifica
la capa de color.
