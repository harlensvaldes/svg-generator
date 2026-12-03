# Hito 3: catálogos de estilos de TrazoStudio

Candidato 0.1.0. No activa los skills en el agente estable, no modifica Studio ni el motor.

## Cuatro decisiones separadas

| Eje | Valores iniciales | Responsabilidad |
|---|---|---|
| Variante | `basic`, `advanced` | Complejidad y jerarquía del trazo |
| Ilustración | `toon`, `doodle`, `anime`, `semi-realista` | Lenguaje visual |
| Coloreado | `sin-color`, `color-plano`, `cel-shading` | Tratamiento cromático |
| Modo | `boceto`, `ilustracion-color` | Contrato de salida |

Los ejes artísticos son independientes; el modo impone compatibilidad cromática. Sujeto, pose, expresión, escala y encuadre se resuelven antes de elegir perfiles. No inferir el coloreado a partir del estilo ni la complejidad por el acabado.

### Modo boceto

Aplicar íntegro el [contrato magenta estable](../.agents/skills/trazostudio-magenta/SKILL.md), incluidos fondo e interiores blancos y pupilas huecas cuando son pertinentes. Solo admite `sin-color`. Aplicar `formatos-boceto` y `validacion-boceto` dentro de su alcance.

### Modo ilustración a color (experimental)

Admite `color-plano` y `cel-shading`. No aplicar el contrato de boceto monocromo como si validara una ilustración a color. Mantener el fondo blanco, pedir trazos estructurales #FF00FF, nunca usar ese color en rellenos y no contornear los límites tonales con magenta. Conservar los detalles pertinentes al sujeto y a la variante, incluidos los contornos de las pupilas. Si hay una contradicción explícita entre modo y acabado, resolverla antes de generar.

Para una edición de un boceto ya entregado, estos perfiles no sustituyen el flujo de preservación de la tinta existente. La conservación píxel a píxel no se deduce de dos imágenes visualmente similares. Separar visualmente las capas, ejecutarlas con el extractor y comprobar el SVG son gates posteriores, no una consecuencia automática de la selección de estilos.

## Prueba propuesta: hipopótamo Doodle

Brief fijo: cuerpo entero, tres cuartos, pose estable, expresión alegre, fondo blanco, mismo encuadre. Mantener los rasgos comparables entre casos: hocico, ojos, orejas, patas y silueta. No usar una sola generación simultánea como prueba de independencia.

| Caso | Variante | Acabado | Qué debe poder comprobarse |
|---|---|---|---|
| HB-01 | básica | sin color | Un grosor; interiores y pupilas huecas, sin relleno |
| HB-02 | avanzada | sin color | Jerarquía legible; más detalle sin perder pupilas |
| HB-03 | básica | color plano | El color no convierte Doodle en otro estilo ni añade trazos |
| HB-04 | avanzada | color plano | Contornos y detalles sobreviven; rellenos sin tinta magenta |

Comparar HB-01↔HB-02 y HB-03↔HB-04 para aislar la variante; HB-01↔HB-03 y HB-02↔HB-04 para comprobar que el acabado no redefine la forma. En los casos a color, inspeccionar original → máscara → SVG renderizado y anotar pérdidas o falsos trazos. No exigir identidad píxel a píxel entre generaciones originales independientes. Si no se generan imágenes o no se ejecuta el extractor, el resultado visual queda **NO VERIFICADO**.

## Resolver una combinación

```sh
python scripts/resolve_style_catalogs.py --illustration doodle --variant advanced
python scripts/resolve_style_catalogs.py --illustration doodle --variant advanced --mode ilustracion-color --coloring color-plano
```

La salida JSON mantiene separadas las instrucciones de forma y color. El comando no genera imágenes ni cambia el proyecto.

## Verificación sin dependencias

`python -m unittest discover -s tests -p test_catalogos_estilos_hito3.py -v`

La suite prueba perfiles, referencias de los dos skills y las combinaciones admitidas. La prueba visual y la integración del agente se evalúan aparte.
