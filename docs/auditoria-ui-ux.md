# Auditoría inicial del Studio

Se revisó el flujo con la imagen de ejemplo de Julio César en Edge, en un servidor local independiente. Las observaciones describen pruebas realizadas por el equipo, no un estudio con usuarios. La captura inicial se tomó mientras comenzaba la implementación; muestra la superposición observada, pero no debe considerarse una captura controlada de toda la versión anterior.

| Hallazgo | Evidencia y efecto | Respuesta de esta iteración |
| --- | --- | --- |
| El panel de grupos tapa parte del dibujo. | [Panel superpuesto](evidencias-ui-ux/panel-superpuesto.png), a 1440 × 900. | El visor reserva espacio para el panel cuando dispone de al menos 620 px de ancho; [resultado](evidencias-ui-ux/panel-reservado.png). |
| Es difícil apreciar un margen de pocos píxeles. | El cambio ocurre junto al contorno y se ve menos a escala de ajuste. | El editor explica cómo ampliar o desmarcar trazos y advierte que un margen mayor puede reducir detalles finos. |
| El ZIP original y las descargas editadas tienen alcances distintos. | Están en controles separados; sin una descarga conjunta hay que reunir los archivos manualmente. | Color ofrece un ZIP editado con trazos, SVG y PNG simplificados y sombras disponibles. El ZIP original se conserva. |
| Las vistas del lienzo no comunicaban su selección como pestañas accesibles. | Se identificó al revisar el HTML y la navegación. | Se añadieron roles y estado de selección; las flechas, Inicio y Fin permiten moverse entre vistas disponibles. |
| Las barras laterales tapaban las pestañas en un visor de 800 px. | La pestaña Resultado no recibía clic cuando la barra izquierda estaba expandida. | Las barras empiezan debajo de las pestañas en pantallas estrechas; se comprobó el clic con ambas abiertas. |

En una prueba de navegador se generaron capas, se analizaron colores, se cambió el margen a 3 px y un grupo a `#13aaf5`. El ZIP editado contenía ese color en SVG y PNG y el PNG conservaba 1024 × 1536; el ZIP original conservó su color. Se guardó el proyecto `.trazo`, se cambiaron ambos valores y se comprobó que al reabrirlo se recuperaban los valores guardados. No se registraron errores de página en ese recorrido.

En la primera revisión, las barras se superponían al lienzo en pantallas estrechas. En la segunda iteración se comprobó con Edge que entre 601 y 800 px las barras comparten espacio con el lienzo y se pueden contraer con teclado. El editor de grupos sigue flotando y puede cubrir el dibujo; por debajo de 601 px las barras también pueden superponerse al expandirse. Quedan pendientes pruebas de lectores de pantalla y de VideoScribe con los nuevos paquetes.

Una prueba de navegador con una imagen sintética de dos colores verificó que el GIF muestra al final la paleta editada, conserva el otro color y no incluye el resaltado temporal de la selección. La vista de animación y el GIF utilizan el color editado cuando se han analizado los grupos; el MP4 contiene trazos.
