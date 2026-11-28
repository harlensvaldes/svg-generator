# Prueba del prompt maestro: Segunda Guerra Mundial

Cinco ilustraciones nuevas generadas a partir de `examples/prompt-master.md`
para observar su comportamiento con personajes y objetos de temática histórica.
Son interpretaciones estilizadas, no reconstrucciones históricas verificadas.

| Imagen | Sujeto y caso visual |
| --- | --- |
| [enfermera.png](enfermera.png) | Figura completa con uniforme, cartera y zonas azul grisáceo. |
| [piloto.png](piloto.png) | Figura completa con gafas, ropa marrón y botas oscuras. |
| [avion.png](avion.png) | Avión de hélice aislado, con alas y grandes superficies verdes. |
| [radio.png](radio.png) | Radio de campaña con auricular, antena y mandos. |
| [jeep.png](jeep.png) | Vehículo en perspectiva con neumáticos oscuros y espacios blancos entre formas. |

## Prompt y observaciones

Se mantuvieron las instrucciones del prompt maestro: ilustración educativa para
pizarra, contornos negros uniformes y continuos, colores planos, paleta limitada,
detalles simples, fondo blanco y sin sombras ni texturas. En cada generación se
concretaron el sujeto, encuadre y paleta; se añadieron márgenes generosos, la
ausencia de texto y logotipos, y un tono histórico respetuoso. Para el avión y
el jeep se pidió expresamente no incluir insignias.

La revisión visual de las cinco imágenes indica:

- Los sujetos aparecen aislados sobre fondo blanco y presentan contornos negros
  definidos. La enfermera y el piloto se muestran de cuerpo completo.
- Las zonas de color no son siempre completamente planas: se observan
  variaciones suaves pese a solicitar la ausencia de degradados y texturas.
- La radio y el jeep incluyen elementos repetidos, como rejillas, a pesar de la
  instrucción de evitar patrones repetidos. La enfermera incluye cruces rojas,
  un color que no se había incluido expresamente en su paleta.
- El margen inferior de la enfermera y el piloto es relativamente estrecho;
  pedir «márgenes generosos» no garantiza un margen mínimo cuantificable.
- El estilo es útil como punto de partida, pero las instrucciones no garantizan
  contornos realmente cerrados, una paleta exacta ni precisión histórica.

Estas observaciones son visuales: **aún no se han generado ni evaluado los SVG o
mapas de color** para estas cinco referencias. No se modificó el prompt maestro.
