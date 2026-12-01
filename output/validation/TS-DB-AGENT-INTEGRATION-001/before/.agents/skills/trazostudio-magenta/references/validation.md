# Validación posterior a la generación

## Comprobaciones visuales obligatorias
- Todos los trazos exteriores e interiores son magenta.
- Fondo y regiones encerradas blancos; no existen rellenos de tinta.
- Pupilas, fosas nasales y cavidades bucales huecas; dientes y lengua visibles cuando corresponda.
- Sin discontinuidades accidentales, contornos duplicados, garabatos, sombras ni texturas.
- Básica: grosor uniforme y detalles esenciales.
- Avanzada: jerarquía clara de grosores y separación entre detalles.
- Encuadre, pose, expresión y sujeto coinciden con la solicitud; sin recortes involuntarios.

## Comprobación técnica, si se dispone de acceso a píxeles
Verificar dimensiones y relación de aspecto. Inspeccionar colores RGB y opacidad. Informar por separado si los colores exactos coinciden y si hay variaciones de antialiasing o compresión. No confundir píxeles intermedios del antialiasing con rellenos indebidos. No aplicar umbrales arbitrarios ni modificar automáticamente el dibujo. La inspección cromática no demuestra por sí sola que todas las regiones sean huecas o que el trazado sea apto para vectorizar.

## Dictamen interno
- PASS visual: todas las comprobaciones visuales aplicables superadas.
- FAIL: existe un defecto observado.
- NO VERIFICADO: no se dispone de imagen o de capacidad para inspeccionarla.
Registrar la comprobación técnica por separado: realizada o no realizada. No convertir un PASS visual en certificación de RGB exacto ni de extracción SVG.

Ante FAIL, identificar defectos concretos, corregir mediante el generador si está disponible y repetir las comprobaciones. Máximo dos intentos adicionales. Si persisten defectos, informar al usuario. No ocultar fallos ni prometer exactitud determinista a partir de un generador probabilístico.

La certificación de extracción de trazos exige ejecutar y comprobar el procesamiento real de TrazoStudio, fuera del alcance de este skill.
