# Recursos del tutorial de Trazos

El [tutorial completo](../../tutorial-trazos.md) utiliza estos archivos locales, sin dependencias de imágenes externas.

- `figura-magenta.png`: referencia proporcionada por el usuario, 1254 × 1254 px, copiada sin modificaciones. SHA-256: `af1f8c559da8bef8c268f451674d28dbfe1de3c354f31773902b3e30975dfe6f`.
- `01-…` a `19-…`, incluida `11a-cambiar-pasada.png`: **20 capturas reales**, 1600 × 1050 px, obtenidas en Studio. El orden de lectura está indicado en el tutorial.
- `maniqui-ejemplo.trazo`: proyecto guardado desde la aplicación. Contiene 138 recorridos, 14 zonas (13 automáticas y una manual), los grupos Articulaciones y Rodillas, y dos versiones recuperables. Los cuatro miembros de Articulaciones ocupan las primeras posiciones de la secuencia manual.

La captura de zonas reordenadas muestra una prueba de arrastre que después se deshace para continuar con Cabeza en primer lugar. Los cambios de grosor y dirección también se deshacen antes de guardar el ejemplo. El proyecto conserva las curvas y anchuras iniciales; el orden, pertenencias y pasadas corresponden a la práctica.

La sesión puede repetirse con [el recorrido de captura](../../../experiments/capture-tutorial-trazos.js), ejecutado mediante Playwright con Studio local disponible. El script toma las capturas de la interfaz y descarga el proyecto, sin dibujar controles simulados ni modificar las imágenes de las capturas.
