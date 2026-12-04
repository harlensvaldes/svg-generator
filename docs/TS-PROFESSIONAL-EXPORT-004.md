# Exportación MP4 profesional

La modalidad **Exportar → Animación · MP4 profesional** utiliza el snapshot y la programación de `StudioEditor.animationFrames`; envía un PNG cada vez al backend local y FFmpeg codifica H.264. La modalidad histórica permanece disponible. Selecciona tamaño, FPS, duración total, CRF, fondo opaco y mano. Se informan número de frames, duración cuantizada y progreso; se rechazan dimensiones impares y tamaños fuera del límite. El fundido es de 0,5 s cuando hay color y está incluido en la duración elegida. No se altera el proyecto.

## Acceso programático

```js
const caps = await StudioEditor.professionalVideo.getCapabilities();
const prepared = await StudioEditor.professionalVideo.prepare({
  width: 1920, height: 1080, fps: 30, duration: 20, crf: 18,
  background: '#ffffff', hand: true, handSize: 100, rate: 1,
  microstrokes: 'reveal'
});
console.log(prepared.plan); // conteo y cuantización, antes de comenzar
const job = prepared.start({onProgress: progress => console.log(progress)});
// job.progress() consulta el estado local; await job.cancel() cancela.
const {blob, metadata, plan, stats} = await job.done;
// blob es el MP4 terminado; el llamante decide dónde guardarlo.
```

Si una preparación no se inicia, llamar a `prepared.dispose()`. La operación termina con error si el codificador no existe o falla. El servicio acepta índices estrictamente consecutivos y un solo PNG en vuelo, comprueba los PNG y el espacio disponible, no acepta argumentos de codificación del cliente y no publica el resultado hasta comprobar codec, dimensiones, recuento y duración con ffprobe. Cancela el proceso y elimina el directorio temporal; los trabajos abandonados caducan tras cinco minutos de inactividad. Los resultados se eliminan del servidor después de descargarlos. Un origen HTTP distinto al del servidor se rechaza para operaciones que modifican trabajos. El límite inicial es 4096 px por lado y 16.777.216 píxeles, sujeto a memoria, disco y capacidades reales. La descarga final se materializa como Blob; los fotogramas no se guardan todos en memoria.

## Dependencia de desarrollo

En Windows `python scripts/setup_video_tools.py` descarga paquetes fijados y comprueba SHA-256 antes de extraerlos en `.work`, excluido de Git. También se pueden especificar ejecutables con `TRAZO_FFMPEG` y `TRAZO_FFPROBE`, o usar PATH. Las herramientas de esta validación son:

- FFmpeg `7.1-essentials_build-www.gyan.dev`, incluido en `imageio-ffmpeg==0.6.0`; SHA-256 ejecutable `2ce797a0f88d7f067180338fb227f7b1928ea727bd9a4d7a1d022f7c52af71a3`. Compilación estática `--enable-gpl --enable-version3 --enable-libx264 --enable-libzimg` entre otras opciones; la configuración completa se obtiene con `.work/ffmpeg-local/ffmpeg.exe -version`. Disponibles `libx264` y `libx264rgb`.
- ffprobe `N-82301-g1bbb18f`, paquete `@ffprobe-installer/win32-x64@4.0.0`; SHA-256 `4df54de600275ecc74e1b0905ed1e89462851ac201d3d02bed421a853a3eeadb`. Es una versión antigua y no expone todas las etiquetas cromáticas; se comprobó el bitstream con `trace_headers` de FFmpeg 7.1.
- SHA-256 del wheel `imageio_ffmpeg-0.6.0-py3-none-win_amd64.whl`: `02fa47c83703c37df6bfe4896aab339013f62bf02c5ebf2dce6da56af04ffc0a`; del tarball `ffprobe-installer-win32-x64-4.0.0.tgz`: `d979c4fdfd5eb3a0295c37d55de12e88820602bf4d026a801c0e62997f8ce08a`.

Son herramientas locales de desarrollo, no incluidas para redistribución. La distribución comercial y las obligaciones GPL y de patentes H.264 siguen pendientes de decisión. No se presupone disponibilidad 4K en otros equipos.

## Evidencia

Los dos vídeos completos proceden del proyecto de cinco oficios sin modificarlo. Se utilizó 20 s, CRF 18, fondo blanco, mano al 100 %, velocidad 1× y `reveal` para ambos. La programación es 600 frames a 30 FPS y 1200 a 60 FPS. Las imágenes finales se alcanzan dentro de ese presupuesto según EXP-003. Comprobaciones y métricas en `output/validation/TS-PROFESSIONAL-EXPORT-004/verification.json` y archivos `*-run.json`.

| Salida | Dimensiones | Frames / FPS | Duración | Tamaño | Tiempo observado |
|---|---:|---:|---:|---:|---:|
| Full HD | 1920×1080 | 600 / 30 | 20,000 s | 3.481.267 bytes | 47,6 s |
| 4K | 3840×2160 | 1200 / 60 | 20,000 s | 9.447.691 bytes | 263,2 s |

Los tiempos abarcan el renderizado, la codificación y la comprobación inicial; no incluyen la posterior corrección de etiquetas. Media de render/PNG: ~65,4 ms y ~182,2 ms por frame; máximo observado 323 y 619,6 ms. `performance.memory` registró un valor de heap JS de ~33,4 MB y ~41,5 MB, no el pico de memoria total ni memoria nativa de FFmpeg/GPU.

ffprobe contó todos los frames H.264 `yuv420p`; la decodificación completa terminó sin errores y los PTS discreparon de la cuadrícula ideal menos de 0,000001 s. Se compararon imágenes decodificadas en inicio, mitad, fundido y final con el renderer. La diferencia absoluta media RGB máxima entre esas muestras fue 2,05/255 en Full HD y 1,43/255 en 4K; la compresión y el submuestreo pueden producir diferencias puntuales mayores. Las cabeceras H.264 indican matriz BT.709, primarias BT.709, transferencia sRGB y rango limitado. Esta no es una certificación ICC ni una evaluación visual continua.

Durante la verificación se detectó que las primeras codificaciones tenían primarias y transferencia sin especificar. Los dos MP4 entregados se corrigieron mediante copia/remultiplexación sin recodificación con `h264_metadata`; se volvió a verificar completamente el resultado. El servicio incorpora ahora `setparams` para generar las etiquetas correctas desde el principio. Los archivos `*-run.json` conservan la medición de codificación anterior a esa corrección.

Las pruebas pequeñas reales cubrieron 24/25/30/60 FPS, rechazo de tamaños impares, PNG incorrecto, secuencia fuera de orden, origen externo y cancelación. Hay pruebas unitarias de binarios ausentes, tubería rota, almacenamiento insuficiente y trabajo cancelado; se probó también una cancelación y codificación breve por la API de navegador. La desconexión a mitad de carga y el agotamiento real de disco no se han probado de extremo a extremo. Pasaron 40 pruebas Node de regresión y 12 Python históricas. La revisión independiente acumulada se solicitó de nuevo y quedó bloqueada porque el revisor carecía de acceso operativo al código y herramientas; no se declara PASS. La revisión visual final corresponde al Owner.

## Reserva de consolidaci?n

La revisi?n independiente posterior detect? que, con duraci?n total fija, el `rate` program?tico se multiplica al construir la duraci?n y se divide en el evaluador; por tanto, cambiarlo no cambia el progreso ni el v?deo. La interfaz no expone velocidad. La aprobaci?n visual del Owner de las salidas Full HD y 4K no valida ese par?metro. La definici?n de su interacci?n con duraci?n fija queda pendiente; no se ha modificado el algoritmo durante esta consolidaci?n.
