# Pupilas circulares con brillo

## Peticion y causa comprobada

El usuario pide reconstruir las pupilas como circulos y elige conservar el brillo
blanco. En `indiana.jpg`, la pupila pequena ocupa 11 x 13 px y 105 pixeles de tinta.
El limite escalar de grosor para proteger huecos reduce sus dos recorridos a
aproximadamente 2 px y produce un aro. Quitar la simplificacion no lo corrige;
desactivar solo ese limite en una prueba aislada recupera la masa negra. No se
desactiva la proteccion global: otras zonas necesitan conservar sus blancos.

## Enfoque y alcance

Agregar `--pupils circles` / `TraceOptions(pupils='circles')`; valor predeterminado
`trace` conserva la conversion existente. Reconstruir manchas compactas con
contexto de ojo, no convertir todos los puntos o botones en pupilas. Usar regiones
blancas interiores y, cuando un ojo esta abierto, el apoyo de otro ojo cercano.
La deteccion es geometrica y conservadora; no es reconocimiento semantico universal.

Alternativas: corregir solo el grosor mantiene las irregularidades del raster;
rellenos SVG o mascaras cambian el perfil de dibujo. Elegir circulos representados
por caminos de trazo basico, con dos arcos exactos, y conservar el perfil sin relleno.

## Representacion

Un disco de radio R se pinta con un recorrido circular de radio R/2 y un trazo
de anchura R: su borde exterior es circular y el trazo cubre el interior. El brillo
se representa del mismo modo en blanco, despues de su pupila. Es tinta blanca
explicita, no un agujero transparente. El fondo del lienzo sigue siendo transparente.
No hay contornos invisibles, filtros, mascaras ni imagenes incrustadas.

El detector devuelve una mascara exclusiva para el trazado y una lista de discos;
la mascara de origen usada para sombras queda intacta. El centro y radio se estiman
de la envolvente convexa de la mancha. El brillo se estima de los pixeles claros
interiores y mantiene su posicion relativa; no se inventa si no existe.
Procesar componentes compactos de hasta 256 px por lado y examinar como maximo
2048 componentes oscuros, aunque no se acepte ningun candidato. Limitar tambien
los metadatos de regiones blancas: si hay mas de 8192, omitir la deteccion con
advertencia. Informar limites y detecciones. Los componentes conectados a las
lineas del ojo y los brillos casi centrados pueden quedar sin detectar.

Pintar primero los trazos generales, despues las sombras y finalmente cada par
pupila/brillo, para que el rayado no cubra los brillos blancos. `Stroke`
agrega un campo opcional `circle=(cx,cy,r)` para el radio del recorrido central;
su longitud es 2*pi*r y la exportacion usa dos comandos A. Las metricas de
optimizacion describen los trazos generales; las metricas totales incluyen discos
y sombras. Informar numero de pupilas, brillos, centros y radios.

Los controles globales de color aplican al disco oscuro; el brillo permanece blanco.
El ancho de los discos deriva de su radio, no de `--stroke-width`.
En `--shadows-only` se omite esta etapa y las sombras deben ser identicas.

## Validacion

- Caso real recortado de Indiana y dos ojos sinteticos, con brillo arriba/izquierda.
- Pupilas como discos exactos mediante dos arcos, brillo ordenado despues del negro.
- Botones anulares y puntos sin contexto de ojo no se sustituyen.
- CLI real, opciones invalidas, independencia de sombras y regresion del modo trace.
- SVG real en Chromium, comparacion de ambos ojos y comprobacion del brillo blanco.
- Importacion y animacion de los arcos exactos en VideoScribe pendientes de prueba real.
