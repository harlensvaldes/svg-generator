# trazostudio

**De ilustración a dibujo animado de pizarra.**
Convierte un PNG/JPEG en trazos SVG de línea central listos para animar (estilo mano dibujando), más capas independientes de color y sombras. Todo se procesa en local.

![Demostración del trazado y aparición del color de un T. rex](examples/referencias/trex/demo-trazos.gif)

*Demostración generada con los recorridos del motor; el primer fotograma ya muestra parte del dibujo.*

<!-- Cuadrícula de resultados (mapache astronauta): original, trazos, color, sombras -->
![Comparación de la ilustración, los trazos, el color y las sombras](examples/referencias/estudio-parametros-mapache/comparacion.png)

---

## Por qué existe

Muchos convertidores de imagen a SVG producen siluetas rellenas; para simular una mano dibujando se necesitan **caminos con trazo explícito y `fill="none"`** que la mano pueda seguir. trazostudio reconstruye el centro de cada línea, estima su grosor y ordena los recorridos para reducir saltos. La calidad y el orden dependen de la imagen y deben revisarse antes de exportar.

## Para quién es

TrazoStudio ayuda a creadores y docentes a preparar capas para animaciones de pizarra y a previsualizar el dibujo. No genera un vídeo completo a partir de un guion ni sustituye un editor de escenas.

## Qué obtienes

| Capa | Formato | Uso |
|---|---|---|
| **Trazos** | SVG (`fill="none"`, grosor y orden definidos) | La capa que se anima |
| **Color** | PNG transparente (o SVG relleno) | Aparece después de los trazos |
| **Sombras** | PNG transparente o SVG de rayado | Capa opcional y experimental |

El SVG de trazos y los PNG conservan el tamaño y el origen del lienzo original; las zonas sin color son transparentes. **En VideoScribe, las capas pueden requerir un ajuste manual de escala y posición.** En una [prueba de importación](examples/referencias/videoscribe-caja-comun/README.md), el PNG apareció más pequeño incluso al usar la misma caja que el SVG.

## Inicio rápido

Requisitos: Python 3.12. La instalación se ha utilizado en Windows; los comandos de macOS y Linux son equivalentes, pero no se han verificado en esos sistemas.

En Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn studio.app:app --host 127.0.0.1 --port 8765
```

En macOS y Linux:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn studio.app:app --host 127.0.0.1 --port 8765
```

Abre <http://127.0.0.1:8765>, carga un PNG/JPEG y pulsa **Generar capas**. En **Animación** puedes ver el trazado y la aparición del color; **Exportar capas** descarga el ZIP.

- Guarda y abre proyectos `.trazo` con su imagen, ajustes y capas.
- Usa ajustes preestablecidos, controles avanzados y la vista de máscara.
- Edita grupos de color, ajusta el margen de protección y descarga el resultado simplificado en SVG o PNG.
- Exporta una vista previa GIF o MP4 de los trazos sobre blanco.
- Amplía el lienzo con las barras contraíbles, el modo enfoque y el zoom.


Consulta la [guía de Studio](docs/guia-studio.md) para los controles, formatos, atajos y limitaciones de exportación.

## Línea de comandos

```powershell
# Trazos
python -m svg_generator imagen.png -o trazos.svg --layer strokes --threshold 55

# Trazos con reducción experimental de rellenos grises oscuros
python -m svg_generator imagen.png -o trazos.svg --threshold 90 --ink-mode neutral --suppress-dark-texture

# Capa de color
python -m svg_generator imagen.png -o color.png --layer colors

# Solo sombras
python -m svg_generator imagen.png -o sombras.png --shadows-only
```

`python -m svg_generator --help` muestra todas las opciones.

## Biblioteca

```python
from pathlib import Path
from svg_generator import TraceOptions, convert_image

result = convert_image(Path("imagen.png").read_bytes(), TraceOptions(simplify_tolerance=0.65))
Path("trazos.svg").write_text(result.svg, encoding="utf-8")
```

## Cómo preparar tu imagen (importante)

El motor funciona mejor con **dibujos cartoon de contorno grueso, colores planos y fondo blanco**. Para generar buenos originales con una IA de imágenes:

- Trazos negros puros (`#000000`), con contornos claros y formas cerradas cuando corresponda.
- Colores planos: sin degradados, sombreado, rayado ni texturas.
- Máximo 5 colores, pocos detalles, sin líneas finas (radios, rejillas, plumas).
- Un personaje u objeto principal sobre fondo blanco puro.
- Resolución de 1024 px o más.

La [plantilla de prompt](examples/prompt-master.md) ofrece dos variantes:

- **Básica:** líneas gruesas y uniformes, pocos detalles y colores planos.
- **Avanzada:** anatomía y detalles más definidos, contornos exteriores gruesos y líneas interiores más finas; admite blanco y negro, color plano o *cel shading* sencillo.

Ambas solicitan tinta negra pura y rellenos que se distingan de ella. Los generadores de imágenes pueden añadir píxeles intermedios en los bordes o no seguir exactamente el prompt, por lo que conviene revisar la imagen y la máscara antes de exportar. Los detalles finos y las sombras de color pueden dificultar el trazado.

Referencias generadas: [león básico](examples/referencias/leon-variantes/leon-basico.png), [león avanzado](examples/referencias/leon-variantes/leon-avanzado.png) y [T. rex](examples/referencias/trex/trex.png).

## Limitaciones conocidas

- El orden de dibujo es geométrico (por proximidad), no semántico.
- Las líneas finas y las texturas de lápiz pueden fragmentarse.
- La capa de color puede dejar huecos o bordes oscuros junto al contorno. El relleno bajo trazos y el suavizado son opcionales y experimentales: pueden introducir artefactos.
- Las sombras y la detección de bordes exteriores son experimentales.
- **Compatibilidad con VideoScribe:** el SVG se ha diseñado para esa herramienta, pero la importación y la animación deben comprobarse en tu versión. Una vista correcta no demuestra por sí sola que anime bien.

## Estado del proyecto

- [x] Motor de trazos de línea central
- [x] Capas de color y sombras
- [x] Studio local con vista de animación
- [x] Pruebas de trazos e importación en VideoScribe; alineación automática de capas pendiente
- [x] Relleno bajo trazos opcional y experimental; precisión sin huecos ni halos pendiente
- [x] Exportación de vista previa GIF/MP4, ajustes preestablecidos y modo enfoque
- [ ] Instalador / lanzador de doble clic
- [ ] Mejor soporte de líneas finas

## Documentación

- [Guía de Studio](docs/guia-studio.md)
- [Prueba de alineación en VideoScribe](examples/referencias/videoscribe-caja-comun/README.md)
- [Contrato del SVG de salida](.agents/skills/videoscribe-svg/references/contrato-svg.md)
- [Ejemplos de referencia](examples/referencias/)
- [Estudio del prompt y parámetros del motor](examples/referencias/estudio-parametros-mapache/README.md)
- [Matriz de mejoras del motor](docs/matriz-mejoras-motor.md)

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Licencia

Este proyecto se distribuye bajo la [licencia MIT](LICENSE).

*trazostudio es un proyecto independiente y no está afiliado a VideoScribe ni a Sparkol.*
