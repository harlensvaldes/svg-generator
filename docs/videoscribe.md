# Usar las capas en VideoScribe

Esta guía propone un flujo para VideoScribe de escritorio en Windows. Las
opciones pueden cambiar según la versión. En una [prueba visual con un cuadrado](../examples/referencias/videoscribe-caja-comun/README.md),
el PNG se importó más pequeño que el SVG; el SVG de color se mostró del tamaño
de su selección. La prueba no garantiza la alineación ni la animación de todas
las ilustraciones.
En una prueba posterior comunicada por el usuario con el SVG simplificado, la
alineación fue casi perfecta y solo requirió un ajuste de tamaño aproximado de
dos píxeles. El resultado puede variar con la imagen y la versión de VideoScribe.

## Preparar las capas

1. En TrazoStudio carga la imagen y pulsa **Generar capas**. En **Resultado**
   revisa los trazos y, en **Grupos de color**, pulsa **Analizar colores**.
2. Comprueba el margen y activa **Color encima de trazos** para simular el
   orden. Ajusta los colores si lo deseas.
3. En la sección **Color**, pulsa **Exportar resultado editado · ZIP** y
   extrae el SVG de trazos y el SVG de color simplificado. El paquete incluye
   la paleta y el margen elegidos. También puedes descargar los archivos por
   separado; **Exportar capas originales** conserva las capas sin esas ediciones.

## Importar y comprobar

1. Importa primero el SVG de trazos y colócalo en el lienzo de VideoScribe.
2. Importa después el SVG de color simplificado. Alinea las dos capas y revisa
   su tamaño; aunque compartan el lienzo, VideoScribe puede interpretarlas de
   forma distinta. Si hace falta, ajusta manualmente la posición y la escala.
3. En la línea de tiempo sitúa el color después de los trazos. Comprueba la
   reproducción: el relleno puede cubrir parte del contorno o animarse de
   manera distinta según la ilustración y la versión. Vuelve a ajustar el
   margen en TrazoStudio si es necesario.

Como alternativa, un tutorial de VideoScribe describe duplicar el SVG de
trazos y reemplazar la imagen duplicada desde sus propiedades por el SVG de
color. Este método **no se ha verificado aquí con las capas de TrazoStudio**:
comprueba la alineación y la animación antes de usarlo en un trabajo final.

El PNG de color también se puede importar, pero en la prueba indicada quedó
más pequeño que el SVG. La vista previa de TrazoStudio no reproduce todas las
decisiones de importación y animación de VideoScribe.
