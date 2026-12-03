# Observación de animación — Doodle V2.1

Se reprodujeron los seis SVG completos con los componentes **existentes** `AnimationRenderer` y `AnimationTimeline`, sin cambiar geometría, orden ni tiempos por path. Configuración de prueba: 20 segundos por dibujo, velocidad 1, mano activada, tamaño 100, sin color. El banco es independiente del editor; esta es evidencia funcional de los componentes, no una importación/guardado/exportación E2E de Studio.

La primera pasada sufrió limitación del navegador en segundo plano: 22 actualizaciones por caso, aproximadamente 1 Hz. Se conservan los seis `animation-natural-throttled.json`; no se usan para juzgar fluidez. Se repitió llevando la pestaña al primer plano, sin modificar el motor o reloj. Chromium 158.0.0.0 (user agent), `document.visibilityState=visible`. Los seis recorridos finalizaron a 20.000 ms. Los índices fueron vinculados a IDs del SVG mediante comparación completa de los seis atributos copiados y del orden; el renderer no conserva IDs. Las capturas `natural-1/2/3.png` corresponden aproximadamente a 5/10/15 s; incluyen el tiempo de captura y no se presentan como instantes exactos.

| Caso | Actualizaciones naturales | Mediana / máximo intervalo (ms) | Paths de marcas aisladas con al menos un frame activo | Paths visibles al final |
|---|---:|---:|---:|---:|
| V21-01 | 1202 | 16.7 / 49.8 | 0/0 | 239/239 |
| V21-02 | 1203 | 16.7 / 17.2 | 1/4 | 120/120 |
| V21-03 | 1204 | 16.7 / 17.1 | 0/0 | 123/123 |
| V21-04 | 1204 | 16.7 / 18.4 | 1/4 | 260/260 |
| V21-05 | 1204 | 16.7 / 18.0 | 4/5 | 119/119 |
| V21-06 | 1203 | 16.7 / 17.0 | 1/4 | 76/76 |

La ausencia de un frame **activo** de la mano no significa desaparición de tinta. El path pasa de oculto a terminado entre fotogramas y queda visible. En cada caso todos los paths terminan visibles, con capturas finales conservadas. Los datos se encuentran en [animation-analysis.json](animation-analysis.json) y `animation-natural.json` por caso.

## Qué ocurre con cada clase

- **Ojos puntuales y fosas circulares aisladas (02,04,06):** los discos se representan mediante líneas de aproximadamente 0,05–1,42 px con extremos redondos y un grosor próximo al diámetro. Son puntos visuales, pero el reproductor los trata como recorridos. Sus intervalos son de aproximadamente 0,10–3,93 ms; algunos atraviesan un fotograma y otros aparecen ya terminados en el siguiente. No hay un gesto de punteo o pausa dedicado. El distinto muestreo entre ojos no es una decisión expresiva.
- **Fosas alargadas (05,06):** cápsulas/recorridos de 4,47–7,72 px, con 9,10–16,92 ms. En esta pasada se registra un frame activo para cada una salvo la fosa casi circular derecha06. El rasgo conserva tinta, aunque se altera su forma o área.
- **Pupila izquierda05:** `stroke-0061` (6,33 px; 13,87 ms) seguido por `stroke-0062` (8,60 px; 18,84 ms). Se observó un frame activo de mano en cada tramo. Hay una segunda trayectoria que aporta muy poca tinta nueva, documentada en el inventario; no es una pupila que desaparezca ni dos puntos separados. La muestra por seek permite verla sin la mano que la tapa. La pupila derecha05 tiene un único recorrido de 1,42 px y 3,10 ms, sin frame activo de mano en esta pasada.
- **Pupilas en contacto01:** los grupos de 8/7 paths incluyen contornos oculares, no 8/7 fragmentos de pupila. Los cuerpos principales `stroke-0072`/`stroke-0063` duran 17,95/18,93 ms y registran un frame activo cada uno. Hay segmentos de transición con cobertura muy redundante; algunos reciben un frame de mano, otros se saltan entre fotogramas. El contacto con el ojo existe ya en el raster.
- **Regiones oculares y fosas huecas03:** se reproducen sus contornos por tramos. La ausencia original de un tercer compartimento iris/pupila no se corrige ni se origina durante la reproducción. Se conserva el interior hueco final. Los minúsculos componentes dentro de las fosas se documentan aparte en el inventario: no se reclasifican como marcas intencionales del artista.

No se observaron pérdidas finales de los 16 MARK aislados examinados. La fragmentación relevante es la representación de una marca por más de un tramo, particularmente05; no se ha demostrado una fragmentación perceptiva en puntos separados. Los saltos entre paths cambian instantáneamente la posición de la mano: no son trazos de unión dibujados. La segunda trayectoria de05 y transiciones01 mayormente cubiertas añaden actividad sin un aporte proporcional de tinta. Su necesidad artística no está justificada por el raster. No se eliminó ni corrigió ninguna.

## Muestras deterministas separadas

Cada caso conserva `animation-seek.json`, capturas antes/mitad/después de dos paths y una hoja `animation-seek-comparison.png`. Los tiempos se calculan con `getTotalLength()` del mismo navegador y la distribución de longitud del renderer. Las vistas sin mano usan la opción pública `enabled:false`; las capturas `*-hand.png` conservan la mano para verificar su posición. No se cambian los paths. Estas muestras hacen visible un intervalo submilisegundo, pero **no prueban que el usuario lo perciba a velocidad natural**.

[Banco reproducible](playback-evidence.html). Servir la raíz del repositorio con `python -m http.server 8871 --bind 127.0.0.1` y abrir `/output/validation/TS-DB-DOODLE-V21-FUNCTIONAL-VALIDATION-001/playback-evidence.html`. Requiere los componentes originales del checkout. No usar `file://` para reproducción por sus restricciones de fetch. No se certifican exportadores GIF/MP4, VideoScribe, otras velocidades, frecuencias de pantalla o hardware. No se hicieron cambios para paliar los comportamientos.
