# Evaluación determinista de la animación

`AnimationTimeline.evaluate(config, milliseconds)` calcula fases y progresos sin reloj. El reproductor principal sigue usando su reloj de reproducción para solicitar instantes y usa esa misma función; la vista previa pequeña también la usa. `AnimationRenderer.prepare` continúa siendo el plan compartido de los recorridos. No se ha añadido codificación ni exportación de vídeo CFR.

## Acceso programático

```js
const capabilities = StudioEditor.animationFrames.getCapabilities();
const snapshot = await StudioEditor.animationFrames.capture({
  drawingDuration: 19500, colorDuration: 500, rate: 1,
  initialHold: 0, finalHold: 0,
  microstrokes: 'reveal', hand: {enabled: true, size: 100}
});
const phases = snapshot.durations();
const state = snapshot.evaluate(10000);
const plan = snapshot.schedule(60);        // 1200 fotogramas para 20 s
const last = snapshot.schedule(60, 1199);  // PTS y tiempo que debe evaluarse
const frame = await snapshot.render({time: last.frame.time, width: 1920, height: 1080, background: '#ffffff'});
// frame.blob es PNG; el llamante es responsable de conservarlo.
snapshot.dispose();
```

Los tiempos están en milisegundos. La captura copia geometría, clasificación, color y mano disponibles, comprueba la revisión durante la preparación y no modifica el documento. Después de la captura, las consultas usan sus propios recursos, aunque el proyecto cambie. La entrada no expone el snapshot editable; `dispose()` invalida consultas posteriores. Cada render reutiliza `AnimationRenderer.createCanvas`, dibuja desde cero y libera sus superficies. El color sigue la composición del reproductor de animación: bajo tinta, con fundido después del trazado. Las sombras no forman parte del reproductor actual. Los límites de Canvas son 4096 por lado y 16.777.216 píxeles, sujetos a disponibilidad real.

`evaluate` devuelve fase, tiempo, progreso general, dibujo y color, además de IDs completos, fracciones, recorrido activo y distancia, microtrazos revelados y posición de la mano en coordenadas del documento. La mano actual mantiene orientación fija de 0 grados; los desplazamientos entre recorridos son instantáneos y no consumen tiempo. Se informa ese comportamiento existente sin inventar una trayectoria o rotación nueva. En los límites exactos entre recorridos puede no existir recorrido activo ni mano, como en el renderer existente. Sin color, `colorProgress` es cero y no hay fase de color; velocidad afecta al dibujo, no al fundido ni a los mantenimientos.

## Presupuesto y cuantización

La duración solicitada `T` es mantenimiento inicial + duración de dibujo dividida por velocidad + duración del fundido cuando hay color + mantenimiento final. Para FPS `F`, el número `N = max(1, round(T*F/1000))`; la duración representable es `N*1000/F` y se informa su diferencia con T. Las marcas de presentación son `i*1000/F`. Se evalúan esos instantes salvo el último, que evalúa exactamente `T`, dentro del presupuesto de N imágenes; por tanto, con N>1 el estado final se adelanta como máximo un intervalo respecto a su instante continuo. Si N=1 se prioriza el estado final. Esta regla explícita evita añadir un fotograma y permite alcanzar el final sin mantenimiento. Un futuro codificador deberá usar estas marcas y verificar el archivo: el plan por sí solo no acredita CFR.

## Evidencia y límites

`tests/animation_deterministic.test.cjs` cubre fases, velocidad, ausencia de color, fundido instantáneo, consultas fuera de orden, cuantización y conteos a 24/25/30/60 FPS. `tests/browser/animation_frames.cjs` abre el proyecto existente de 2743 trazos, verifica 1200 frames planificados para 20 s a 60 FPS, revelado micro con fixture, mano y color, igualdad de evaluación repetida, PNG repetido byte a byte, dos resoluciones y serialización documental inalterada. Las imágenes y resultados están en `output/validation/TS-PROFESSIONAL-EXPORT-003/`. La igualdad está comprobada en el mismo navegador; no se garantiza rasterización idéntica entre navegadores.

Revisión independiente: se solicitó tanto para EXP-002 como para estos cambios. Ambos revisores comunicaron que carecían de acceso operativo a los archivos o a herramientas de ejecución; la revisión efectiva permanece pendiente, no aprobada. El caso real no tiene microtrazos clasificados y el revelado se comprueba mediante fixture. No se ha hecho una campaña de rendimiento, reproducción audiovisual, ni prueba de codificación. La evaluación artística completa corresponde al arquitecto y al Owner.
