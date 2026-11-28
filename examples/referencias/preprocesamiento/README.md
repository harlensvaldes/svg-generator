# Comparación experimental de preparación de trazos

Se compararon individualmente seis métodos con la máscara habitual (`none`). Las
cuatro referencias se redujeron a 512 px de ancho, conservando su proporción;
se usó `--threshold 90 --ink-mode neutral --simplify-tolerance 1.5`. La tabla
muestra recorridos SVG resultantes en una ejecución por combinación:

| Método | Ratón | Robot | Perro | Martí |
| --- | ---: | ---: | ---: | ---: |
| Sin preparación | 155 | 724 | 1166 | 1610 |
| Histéresis | 155 | 564 | 1155 | 1563 |
| Componentes | 155 | 654 | 985 | 1602 |
| Sauvola | 155 | 439 | 1167 | 1433 |
| Mediana | 151 | 424 | 1077 | 838 |
| Cierre | 156 | 467 | 1152 | 730 |
| Meijering | 157 | 201 | 1067 | 658 |

**Menos recorridos no demuestra una mejora:** pueden haberse unido trazos o
eliminado detalles. Las láminas muestran las máscaras antes de convertirlas,
no el renderizado de los SVG: [ratón](raton-mascaras.png),
[robot](robot-mascaras.png), [perro](perro-mascaras.png) y
[Martí](marti-mascaras.png).
También se conservan SVG de ejemplo para comparar
[robot sin preparación](robot-none.svg), [robot con Sauvola](robot-sauvola.svg),
[robot con Meijering](robot-ridge.svg), [Martí sin preparación](marti-none.svg),
[Martí con Sauvola](marti-sauvola.svg) y [Martí con Meijering](marti-ridge.svg).

- **Histéresis:** no cambió la máscara del ratón y quitó 461 píxeles al robot.
  Conserva candidatos conectados a tinta más oscura; no distingue por sí sola
  un trazo débil aislado de ruido.
- **Componentes:** eliminó 307 píxeles del perro en componentes inferiores a
  cuatro píxeles; puede eliminar puntos o detalles intencionales del mismo tamaño.
- **Sauvola:** en Martí retiró 57 914 píxeles y redujo gran parte de la zona
  oscura de la ropa. En el robot también modificó la pantalla oscura; según la
  imagen puede eliminar relleno o tinta deseada.
- **Mediana:** en Martí y el robot redujo recorridos, pero visualmente fusiona
  parte de la textura fina. Puede borrar líneas finas.
- **Cierre:** añadió 2635 píxeles en Martí y redujo recorridos; puede unir
  trazos cercanos y rellenar detalles intencionales.
- **Meijering:** redujo la máscara oscura del robot y de Martí a regiones de
  contorno. Puede producir contornos dobles en trazos anchos. En las mediciones
  realizadas tardó aproximadamente 0,4–0,8 s solo para calcular la máscara,
  frente a unas decenas de milisegundos en las otras variantes; una única
  medición no permite garantizar tiempos.

Los recuentos, píxeles modificados y tiempos se guardan en [resultados.json](resultados.json).
Son una sola ejecución sobre imágenes reducidas, sin máscara de referencia
manual ni comparación de calidad automática. El renderizado y la animación de
los SVG en VideoScribe están pendientes; versión no indicada.

Para repetir el estudio desde la raíz:

```powershell
.\.venv\Scripts\python.exe -m experiments.compare_preprocessing
```

El script sobrescribe estas láminas, los seis SVG y el informe, sin modificar
los originales. No se ha generado una imagen nueva porque las cuatro referencias
existentes ya permiten observar casos diferentes en esta primera evaluación.
