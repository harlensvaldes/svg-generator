# Caso de estudio: ratón filósofo

Referencia proporcionada por el usuario: `raton-original.png` (1254 × 1254 px).
La imagen combina pelaje blanco, colores claros y contornos negros gruesos.

## Comparación

- `raton-color.png` y `raton-color.json`: resultado anterior del motor.
- `raton-color-v5.png`, `raton-color-v5.svg` y sus JSON: resultados con la
  nueva selección de reconstrucción oscura. El PNG conserva transparencia;
  el SVG es una versión cuantizada en 27 colores/regiones de paleta.
- `raton-color-vista-blanco.jpg` y `raton-color-vista-gris.jpg`: PNG anterior
  compuesto sobre fondos uniformes, para inspección.
- `raton-color-v5-vista-blanco.jpg` y `raton-color-v5-vista-gris.jpg`: las
  vistas equivalentes del nuevo PNG. El gris permite distinguir el fondo
  transparente del blanco del personaje; no forma parte de las capas exportadas.

En el primer resultado permanecían trazos negros gruesos dentro del mapa de color.
El algoritmo interpretaba algunos como rellenos oscuros porque su densidad de
tinta era alta. En el PNG, los píxeles visibles de luminancia menor que 50
pasaron de **167 346 a 13 863**. La cifra no distingue tinta de color oscuro
legítimo, por lo que debe interpretarse junto con la comparación visual.

El resultado nuevo conserva gran parte del blanco, azul y naranja, pero todavía
presenta manchas oscuras y huecos transparentes donde se eliminan los trazos;
las zonas blancas conectadas al fondo también pueden ser ambiguas. Los ojos y
otras marcas negras pueden desaparecer de la capa de color. La separación de
rellenos casi negros y tinta continúa siendo una aproximación.

Se contrastó con Martí: la cobertura visible medida en las regiones de prueba
del cabello y el bigote pasó respectivamente de 88,6 % y 96,1 % a 87,9 % y
92,8 %. También hay una prueba sintética de relleno casi negro rayado. Estas
cifras miden cobertura alfa, no fidelidad de color o calidad visual.

PNG y SVG usan el mismo lienzo y selección previa; el SVG cuantiza los colores y
puede verse diferente. Se verificó su estructura XML, pero la representación
independiente del SVG y su importación y reproducción en VideoScribe siguen
pendientes.

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/raton-filosofo/raton-original.png -o examples/referencias/raton-filosofo/raton-color-v5.png --layer colors --report examples/referencias/raton-filosofo/raton-color-v5.json
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/raton-filosofo/raton-original.png -o examples/referencias/raton-filosofo/raton-color-v5.svg --layer colors --color-count 32 --report examples/referencias/raton-filosofo/raton-color-v5-svg.json
```
