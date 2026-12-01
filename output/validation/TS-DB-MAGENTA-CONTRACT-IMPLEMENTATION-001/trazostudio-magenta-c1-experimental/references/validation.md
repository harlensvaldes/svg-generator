# Validación del candidato C1

Revisar imagen nativa y una vista proporcional contenida en 512 × 512, sin sustituir el original. Registrar tamaño de uso final si se conoce. No confundir píxeles de antialias con superficies indebidamente rellenas ni la selección tolerante de tinta con exactitud RGB.

## Gráfica y semántica

- Sujeto, estilo, pose, expresión y encuadre requeridos; sin recortes involuntarios, copia de lámina, múltiples viñetas o motivos flotantes. La boca del sujeto pedido rugiendo sigue abierta.
- Tinta magenta, fondo blanco opaco; ausencia de sombras, degradados, hachurado, transparencias, garabatos, duplicados y texturas densas.
- REGION: cierre real, interior blanco legible y compartimentos requeridos. Una región minúscula detectada no demuestra una cavidad útil.
- Básica: grosor uniforme de líneas y fronteras, comparando segmentos largos lejos de cruces y puntas. No contar diámetros de MARK como anchuras lineales. Preferir ceja uniforme y boca cerrada lineal.
- MARK básico: permiso de variante, función admitida en [clases](classes.md), acento compacto/local, deliberadamente no coloreable, separado y sin función tonal acumulada. No exigir que aparezcan MARK. Superficie coloreable, pelo, ropa, manchas o cavidades no admiten esta excepción. Ante ambigüedad, anotar INDETERMINADO, sin convertirlo en PASS.
- Avanzada: jerarquía exterior/estructura/detalle donde existan esas funciones; pupilas, fosas y cavidades huecas; ningún MARK sólido. No exigir proporción numérica universal de grosores.
- Rasgo requerido omitido es FAIL, nunca NO APLICA. Un punto apenas detectable no acredita legibilidad anatómica.

## Técnica, si hay acceso a píxeles o motor

Medir dimensiones, relación de aspecto, RGB y opacidad por separado del dictamen visual. Conservar desviaciones de magenta/blanco exactos y el original intacto. Ninguna corrección silenciosa de color. Si se ejecuta extracción, usar implementación/perfil identificados y conservar máscara real, SVG intacto y previsualización, fallos y diferencias original → máscara → salida. XML válido, path único o muchos paths no prueban conservación de forma; múltiples perfiles tampoco prueban ramas.

Segmentar el original y revisar las regiones requeridas y la tinta protegida, incluyendo MARK. Permisos medidos no equivalen a una exportación de pintura E2E. Un diagnóstico del SVG negro recoloreado a magenta solo en una copia se identifica como tal; no se atribuye al flujo productivo esa entrada. Si no se ejecutó el motor, extracción y coloreado quedan NO VERIFICADOS. Animación requiere prueba real en reproductor; no se certifica por un path o por el tamaño de un disco.

## Dictámenes y revisión

Por criterio: PASS, FAIL, NO APLICA o NO VERIFICADO; clasificación semántica INDETERMINADA no cuenta como éxito. Registrar ubicación y razón de cada defecto. Separar visual, cromático, extracción, topología, protección, coloreado E2E y animación. No elevar aprobación de evidencia sintética a aprobación del candidato o de personajes completos.

En uso individual autorizado se pueden realizar hasta dos correcciones, conservando intentos y dictámenes; no ocultar el FAIL anterior. En baterías autorizadas prevalece el límite de llamadas y primera salida del protocolo; sin sustituciones ni autocorrecciones implícitas. La futura viabilidad requiere operación independiente y máximo 24 llamadas iniciales. Este paquete no ejecuta ni autoriza esa batería.

Los diagnósticos humanos están en [la guía de láminas](diagnostic-guide.md), fuera del índice generativo. No cargarlos en el contexto de generación. La evaluación futura comparará por separado la rúbrica C0, la C1 y la calidad funcional común para evitar confundir flexibilización con mejora del dibujo.
