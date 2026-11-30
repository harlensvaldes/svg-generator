# TrazoStudio: primera entrega de edición manual

Diseño aprobado en la conversación del 30 de noviembre de 2026. Ejecución autorizada exclusivamente en un worktree nuevo; main y su trabajo local se preservan. No se solicita commit, merge ni publicación.

## Intención

El motor propone un resultado y el usuario puede corregir la selección de tinta y decidir cómo se dibujan los recorridos. Se conserva el tema grafito y lila, la aplicación local y las funciones actuales de color, sombras y animación.

## Espacio de trabajo

- Cabecera: archivo, nombre del proyecto, deshacer/rehacer, versiones y exportación.
- Izquierda: referencia original y capas generadas.
- Centro: lienzo permanente; espacios Máscara, Trazos y Color; referencia y superposición con opacidad ajustable.
- Herramientas junto al lienzo: selección, desplazamiento y pinceles de añadir/quitar tinta solo en Máscara.
- Derecha: en Trazos, lista vertical de grupos y recorridos con desplazamiento propio; debajo, propiedades de la selección y ajustes de generación. En Máscara y Color se muestran las herramientas de esas tareas.
- Pie del lienzo: reproducción y avance, independientes de la lista. En esta entrega se edita orden y dirección, no tiempos individuales.

Revisión posterior del usuario: la secuencia se traslada del panel inferior al inspector derecho para recuperar altura del lienzo.

## Comportamiento

1. Cada pincelada y cada edición de secuencia es una acción de historial. Deshacer/rehacer no depende de regenerar la imagen.
2. Las correcciones de máscara usan coordenadas del original, conservan el original y se aplican también en la generación real. Los cambios pendientes se identifican claramente.
3. Los trazos tienen identidad estable dentro de un resultado. Se pueden seleccionar, agrupar con nombres del usuario, reordenar e invertir; el grosor es una propiedad de la selección. No hay edición libre de nodos, división ni unión de geometría.
4. Regenerar conserva una versión recuperable del resultado anterior, incluidas sus ediciones y colores. No se intenta transferir identidad o ediciones a geometrías nuevas de forma silenciosa.
5. Guardar/abrir .trazo conserva máscara, secuencia, grupos y versiones. Los proyectos anteriores siguen abriéndose. Se valida toda la información importada antes de sustituir la sesión.
6. La reproducción y las descargas del resultado editado usan la misma geometría y secuencia. Las capas originales siguen accesibles por separado.
7. «Exportar SVG para Inkscape» descarga SVG limpio con lienzo, dirección, grosor y secuencia conservados. No se promete iniciar una aplicación local ni reimportar sus cambios.

## Entregas posteriores

Edición geométrica fina en Inkscape, integración de apertura local, revelado de color editable y validación avanzada con localización de incidencias. Se mantiene el pintado experimental existente y sus limitaciones.

## Aceptación

- Reparar una interrupción con el pincel, generar y observar la reparación en el SVG exportado.
- Mover recorridos y grupos, invertir un recorrido y verificar secuencia y dirección tanto en reproducción como en descarga.
- Deshacer y rehacer las acciones completas; guardar, abrir y recuperar una versión anterior.
- Comparar con la referencia sin exportar ayudas visuales.
- Mantener verdes las pruebas existentes y recorrer generación, color, proyectos y exportación en navegador.
- Revisar disposición de escritorio, teclado y tamaños estrechos; distinguir pruebas técnicas de comprobación real en VideoScribe.
