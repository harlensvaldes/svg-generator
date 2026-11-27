# SVG Generator

Motor Python para convertir dibujos PNG/JPEG en SVG de líneas centrales con grosor y recorridos ordenados, orientados a VideoScribe. Ofrece una biblioteca y una CLI; la web y la API se añadirán sobre este motor.

## Desarrollo local

Python 3.12. Crear `.venv` cuando todavía no exista e instalar las dependencias dentro del entorno:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

El entorno queda excluido de Git. También puede instalarse el mismo archivo con `uv pip install --python .venv/Scripts/python.exe -r requirements.txt`.

## Convertir una imagen

Desde la raíz del proyecto:

```powershell
.\.venv\Scripts\python.exe -m svg_generator imagen.png --output resultado.svg --report resultado.json
```

Ejemplo reproducible con la imagen de referencia:

```powershell
.\.venv\Scripts\python.exe -m svg_generator tests/fixtures/unicorn.png --output examples/unicorn/engine/unicorn-python.svg --report examples/unicorn/engine/conversion.json
```

Opciones disponibles con `--help`:

| Opción | Efecto |
| --- | --- |
| `--threshold 150` | Umbral explícito entre 0 y 255; por defecto se estima. |
| `--stroke-color '#000000'` | Cambia el color; por defecto se conserva un color representativo de la tinta. |
| `--stroke-width 4` | Usa un grosor fijo; por defecto se estima localmente. |
| `--simplify-tolerance 0.65` | Tolerancia de simplificación y ajuste de curvas, en píxeles. |
| `--max-pixels 16000000` | Límite de píxeles de la imagen decodificada. |

La CLI valida que entrada, SVG e informe sean archivos distintos. Las entradas inválidas terminan con código distinto de cero. Se preparan archivos temporales antes de reemplazar los destinos.
Si falla un reemplazo posterior, se restauran los archivos anteriores; si la restauración también falla por una causa del sistema, el error identifica las copias de recuperación conservadas.

## Biblioteca

```python
from pathlib import Path
from svg_generator import TraceOptions, convert_image

result = convert_image(
    Path("imagen.png").read_bytes(),
    TraceOptions(simplify_tolerance=0.65),
)
Path("resultado.svg").write_text(result.svg, encoding="utf-8")
print(result.report)
```

La función no lee rutas, no escribe archivos ni ejecuta llamadas de red. Devuelve el SVG, trazos ordenados, dimensiones, advertencias y estadísticas. El SVG es determinista para la misma imagen y opciones; el informe incluye una duración medida que puede variar.

## Funcionamiento y alcance

La conversión separa tinta y fondo, extrae un esqueleto, reconstruye un grafo, agrupa continuaciones, estima anchuras, ajusta curvas y reduce desplazamientos entre trazos. Todo ello utiliza reglas generales: el motor no contiene regiones ni curvas específicas del unicornio.

Está orientado a dibujos de líneas oscuras, de un color, sobre blanco o transparencia. Reconoce PNG y JPEG y aplica su orientación EXIF. Las imágenes multicolor se reducen a un color con una advertencia cuando se detectan tintas distintas. Los píxeles RGB ocultos bajo transparencia no se convierten en trazos.

El SVG contiene caminos con `fill="none"`, color explícito, grosor positivo y fondo transparente. El grosor es uniforme por camino; los cambios de anchura pueden aumentar la cantidad de caminos. Los puntos pequeños y los huecos se conservan mediante reglas de conectividad y límites geométricos.

El orden es una aproximación geométrica por proximidad, no una identificación semántica de las partes del dibujo. Los cruces ambiguos y las zonas sólidas pueden requerir mejoras. Fotografías, sombras, texturas y conservación multicolor quedan fuera de esta primera versión.

## Pruebas y evidencia

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Las pruebas cubren entradas inválidas, transparencia, color, JPEG, curvas, cruces, bucles, grosores, huecos, puntos, orden, determinismo, CLI y la imagen de referencia. La regresión usa una representación geométrica de los trazos; la comprobación del SVG real se realiza además mediante Chromium y se conserva junto a las muestras.

- `examples/unicorn/unicorn.svg`: muestra previa generada con intervención del agente; el usuario confirmó que funciona en VideoScribe. Se conserva intacta.
- `examples/unicorn/engine/`: resultado de la CLI automática, informe y revisión del renderizado.
- `examples/engine-cases/`: segundo dibujo independiente y su conversión por la misma CLI.

La confirmación en VideoScribe de la muestra anterior no se traslada al nuevo archivo del motor. Su importación y animación permanecen pendientes de esa prueba real. Las comparaciones raster describen proximidad visual y no certifican por sí solas el comportamiento de la mano.

El contrato detallado de salida está en `.agents/skills/videoscribe-svg/references/contrato-svg.md`.

### Resultado de la primera versión

La ejecución automática del unicornio de 588 × 664 px produjo 133 caminos en aproximadamente 0,3 s en este equipo. El resultado conserva el color azul y los blancos de los ojos sin instrucciones específicas para ellos. Los valores exactos de esa ejecución están en `examples/unicorn/engine/conversion.json`.

El SVG real renderizado en Chromium alcanza un 99,97 % de cobertura de la tinta de origen y un 100 % de soporte de los trazos, con tolerancia cuadrada de 2 px; el área de tinta es un 91,7 % de la original. Son medidas de aproximación visual, no de animación. La comparación y su definición están en `examples/unicorn/engine/validation.json` y `comparison.png`.

La suite actual contiene 34 pruebas. La revisión independiente encontró fallos que se reprodujeron mediante pruebas y se corrigieron; su registro y los límites pendientes están en `docs/superpowers/reviews/2026-11-27-svg-engine.md`.

Dos mejoras menores quedan pendientes: acelerar la ordenación de imágenes con miles de movimientos y añadir una advertencia específica cuando la variación de grosor provoca particiones. Actualmente esa partición se observa en la lista y cantidad de caminos. La versión no promete un orden semántico ni la misma cantidad de movimientos que un calco manual.
