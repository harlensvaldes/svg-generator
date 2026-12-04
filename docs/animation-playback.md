# Reproducción del dibujo

El botón **Reproducir** abre una ventana independiente. El dibujo del editor,
su orden, grupos y zonas no cambian al reproducir. Duración, velocidad, fundido
y mano del modal siguen siendo ajustes temporales mientras la página está
abierta. La modalidad de microtrazos sí se guarda en el proyecto y se comparte
con la vista previa y la exportación.

## Tiempos independientes

- **Trazado a 1×:** segundos enteros, entre 1 y 3600.
- **Velocidad:** 1×, 2×, 3× o 5×. Solo afecta al trazado.
- **Fundido del color:** tiempo independiente, inicialmente 0,5 s. Se puede
  ajustar de 0 a 60 s; cero revela el color inmediatamente al terminar el trazo.
- La duración y el contador de trazado excluyen el fundido. Cuando una velocidad
  produce una fracción de segundo, la interfaz muestra una aproximación entera;
  el motor conserva el tiempo exacto.
- La barra de avance recorre las dos fases y permite inspeccionar el fundido.

Por ejemplo, 20 s de trazado a 2× duran 10 s. Después comienza el fundido de
color, con su propia duración. Sin capa de color, la reproducción termina al
completar los trazos y el campo de fundido queda desactivado.

## Responsabilidades reutilizables

### `animation-timeline.js` — reloj y fases

`AnimationTimeline.create({onUpdate, now, requestFrame, cancelFrame})` no depende
del DOM, SVG, imágenes ni del proyecto. Expone:

- `configure({drawingDuration, colorDuration, rate, hasColor})`: duraciones en
  milisegundos. Conserva la fase y su progreso cuando cambian los tiempos.
- `play()`, `pause()`, `restart(autoplay)`, `seek(milliseconds)` y `dispose()`.
- `state()` y `onUpdate(state)`: tiempo transcurrido, duraciones efectivas,
  progreso total, `drawingProgress`, `colorProgress`, fase y estado de marcha.

La velocidad se aplica únicamente a `drawingDuration`. Los progresos se
normalizan de 0 a 1. El reloj se puede utilizar con otro renderizador o controlar
desde una futura línea de tiempo de escenas.

### `animation-renderer.js` — presentación del dibujo

`AnimationRenderer.create({drawing, color, hand, stage, handHeight})` recibe
elementos visuales; no conoce botones, proyectos, guardado ni velocidades.

- `load(sourceSvg)` prepara una copia de los trazos y sus longitudes.
- `render({drawingProgress, colorProgress}, {enabled, size})` aplica el progreso
  y coloca la mano opcional sobre el trazo activo.
- `clear()` descarta la copia visual.

Este adaptador espera el SVG plano de trazos que entrega `StudioEditor.svg()`.
No es un importador de SVG arbitrario con grupos o transformaciones. La imagen
de color se coloca bajo los trazos, conservando el tratamiento actual del editor.

### `animation-player.js` — interfaz y recursos

`AnimationPlayer.attach(options)` conecta los controles con el reloj y el
renderizador. Captura el SVG y el color al abrir, espera que la imagen esté
disponible, libera su URL al cerrar y cancela cualquier reproducción pendiente.
La captura de color utiliza `snapshotAnimationColor()` para respetar el color
vigente y rechazar un resultado pendiente de actualización.

La organización del dibujo sigue perteneciendo a `StudioEditor`. Ninguno de
estos módulos regenera trazos ni escribe en el documento. Una futura función de
escenas puede reutilizar el reloj y el renderizador sin abrir este modal; la
animación de personajes y la coordinación entre escenas todavía no forman parte
de esta implementación.

## Verificación

Las pruebas `animation_timeline.test.cjs` y `animation_player.test.cjs` cubren
fases, velocidades, cambios durante la reproducción, pausa, avance, recursos,
mano y cierre durante la carga. La comprobación de navegador con el dibujo del
dragón está en `output/validation/animation-modal-20261203/browser_probe.py`.

## Animación de microtrazos

En la configuración existente del reproductor, **Animación de microtrazos** ofrece
**Dibujar con la mano** (`draw`) y **Revelar sin
desplazamiento de la mano** (`reveal`). La segunda modalidad usa exclusivamente
la clasificación existente `pass === 'micro'`: conserva todos los recorridos,
sus colores, grosor y orden. Los detalles aparecen completos al llegar a su
posición semántica y no crean un destino para la mano. El tiempo de trazado se
reparte entre los recorridos que se dibujan, proporcionalmente a su longitud.
Cambiar de modalidad conserva el progreso normalizado y no regenera la extracción.

Los proyectos históricos sin propiedad se reproducen con `draw` y conservan la
ausencia al guardarse sin elegir una modalidad. Los proyectos nuevos empiezan
con `reveal`. El selector **Animación en proyectos nuevos**, en la configuración
existente, permite cambiar esa preferencia general del navegador. Se guarda
localmente y solo se aplica a la siguiente creación: nunca cambia un proyecto
actual o abierto, ni su estado de guardado. Las elecciones explícitas del
proyecto siempre tienen prioridad y persisten en su archivo.

Los microtrazos iniciales aparecen al empezar; los finales, al terminar. Varios
microtrazos consecutivos se revelan en el mismo instante. Sin microtrazos, ambas
modalidades coinciden. En un documento compuesto solo por microtrazos no hay
mano: los instantes de revelado usan las posiciones acumuladas iniciales de la
secuencia convencional durante la duración de trazado, para evitar revelarlos
todos de golpe. Es una política explícita para ese caso sin recorrido dibujable.

`AnimationRenderer.prepare(items, {microstrokes, passesById}).sample(progress)`
calcula una única secuencia determinista de fracciones y posición activa. Los
adaptadores SVG y Canvas consumen esa misma secuencia, incluso al retroceder.
`createCanvas({svg,width,height,includeHand,hand,size,colorImage,microstrokes,passesById})`
expone `{canvas,draw(progress,colorOpacity)}`. La clasificación se consulta por ID,
sin añadir atributos al SVG ni modificar el documento.
Para poder retroceder sin conservar tinta obsoleta, Canvas redibuja las
trayectorias visibles en cada fotograma: coste O(n) por fotograma. Esta
integración no demuestra una mejora del coste de renderizado.

GIF y MP4 usan la modalidad seleccionada con sus controles existentes de duración
y resolución. GIF conserva su cadencia histórica (inicio avanzado, 0,8 s de
fundido y 0,5 s de imagen final); MP4 conserva su avance convencional sin color y,
si existe una capa de color, reserva los últimos 0,5 s de la duración elegida
para el fundido. La tinta final es idéntica entre modalidades; los tiempos de
exportación siguen siendo independientes de los ajustes temporales del modal.
