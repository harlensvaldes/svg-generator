# Hito 3: catálogos de estilos de TrazoStudio

Catálogos candidatos 0.1.0, integrados en `dibujante-bocetos` de forma experimental.
La base estable 1.0.0 conserva su aprobación histórica; esta integración no
constituye una nueva promoción. No modifica Studio ni el motor.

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

### Uso desde dibujante-bocetos

El agente interpreta el pedido natural, traduce los cuatro ejes a IDs y ejecuta
el resolver antes de componer el prompt; el script valida la combinación, no
analiza lenguaje natural. Usa las guías devueltas por el JSON.

- «Doodle avanzado y color plano»: `doodle`, `advanced`, `color-plano`,
  `ilustracion-color`; rellenos planos, contornos magenta y fondo blanco.
- «Doodle avanzado»: `doodle`, `advanced`, `sin-color`, `boceto`; contrato
  magenta íntegro e interiores blancos.

Para color se construye un prompt independiente: no se concatenan los bloques
monocromos que prohíben rellenos. El modo boceto sigue usando esos bloques
íntegros. Un modo monocromo explícito junto con rellenos exige aclaración;
recolorear una imagen existente requiere su contrato de preservación.

## Verificación sin dependencias

`python -m unittest discover -s tests -p test_catalogos_estilos_hito3.py -v`

La suite prueba perfiles, referencias de los dos skills y las combinaciones admitidas. La prueba visual y la integración del agente se evalúan aparte.

### Prueba del agente — 2026-12-03

En `stinky/hito-3-catalogos-estilos`, el agente previo identificó el color plano
como incompatible con su prohibición de colorear y no tenía el resolver integrado.
Tras el cambio, una instancia nueva de `dibujante-bocetos` confirmó que recibió
el perfil actualizado nativamente, ejecutó ambos comandos con salida 0 y generó
dos imágenes independientes de un hipopótamo alegre, de cuerpo entero en tres
cuartos (una llamada por caso, sin referencias ni correcciones).

Los JSON conservaron `doodle / advanced` en ambos casos. La salida con color
presenta rellenos y contornos magenta; la salida sin color conserva interiores
visualmente blancos. La integración y el cambio de modo están demostrados en
estos dos casos; no constituyen una certificación artística general.

El candidato a color no es plenamente conforme: pupilas sin borde magenta,
algunas líneas internas más oscuras y variaciones en los rellenos. El boceto
conserva pupilas huecas, con contactos entre contornos en la región ocular.
Los RGB medidos no coinciden uniformemente con #FF00FF/#FFFFFF. Extracción,
separación de capas y SVG renderizado: **NO VERIFICADOS**.

Evidencia local en `output/validation/hito3-agent-catalogs/`: comandos, JSON,
prompts, `A-original.png` (color), `B-original.png` (boceto), recortes y mediciones
RGB. Las 12 pruebas existentes del resolver pasan; perfil TOML válido y
`git diff --check` sin errores. No se modificaron el resolver, los catálogos,
el contrato magenta estable ni el motor.
