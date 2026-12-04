# Exportación PNG profesional

Con un proyecto abierto y sus capas actualizadas, selecciona **Exportar → Composición · PNG profesional**. Elige resolución original, HD, Full HD, QHD, 4K o dimensiones personalizadas, fondo y capas; la ventana indica el tamaño y los márgenes resultantes. Los presets usan el lado mayor como referencia y respetan la proporción. Una proporción personalizada distinta centra el dibujo completo y deja márgenes. El color blanco que forma parte de una capa no se elimina.

Se exportan los trazos editados y el color actual, incluidos los cambios de grupos resueltos; las sombras se ofrecen si existen. Las capas de color y sombra raster se interpolan, por lo que su resolución de origen limita el detalle. Los trazos se rasterizan directamente desde la geometría vectorial al tamaño solicitado. El PNG transparente tiene canal alfa. La salida se limita inicialmente a 4096 píxeles por lado y 16.777.216 píxeles, pero la disponibilidad real depende de la memoria y del navegador. La prueba 4K realizada en un equipo no garantiza compatibilidad universal. La gestión de perfiles ICC y equivalencia de color entre navegadores no están certificadas.

## Acceso programático

Con un documento cargado en Studio:

```js
const capabilities = StudioEditor.pngExport.getCapabilities();
const {blob, width, height, placement} = await StudioEditor.pngExport.export({
  width: 1920, height: 1080,
  background: 'transparent', // también 'white' o '#RRGGBB'
  layers: {ink: true, color: true, shadows: false}
});
```

La operación devuelve un `Blob` PNG y coordenadas del rectángulo de la ilustración dentro de la salida; no inicia una descarga ni altera el documento. Rechaza capas inexistentes, dimensiones no válidas, color pendiente y cambios de proyecto durante la preparación o codificación. El llamante gestiona el Blob. La exportación histórica SVG, PNG original, ZIP y animación conserva sus rutas.
