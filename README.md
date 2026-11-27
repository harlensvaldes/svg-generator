# SVG Generator

Motor Python para convertir dibujos PNG/JPEG en SVG de líneas centrales con grosor y recorridos ordenados, orientados a VideoScribe. Ofrece una biblioteca y una CLI; la web y la API se añadirán sobre este motor.

## Desarrollo local

Python 3.12. Crear `.venv` cuando todavía no exista e instalar las dependencias dentro del entorno:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

El entorno queda excluido de Git. También puede instalarse el mismo archivo con `uv pip install --python .venv/Scripts/python.exe -r requirements.txt`.

## Interfaz de línea de comandos

Ejecuta los comandos desde la raíz del proyecto. La CLI recibe una imagen PNG o
JPEG y requiere una ruta para el SVG:

```powershell
.\.venv\Scripts\python.exe -m svg_generator ENTRADA --output SALIDA.svg [opciones]
```

Si el entorno está activado con `.\.venv\Scripts\Activate.ps1`, puedes sustituir
`.\.venv\Scripts\python.exe` por `python`. Para consultar la ayuda integrada:

```powershell
.\.venv\Scripts\python.exe -m svg_generator --help
```

Conversión básica con informe opcional:

```powershell
.\.venv\Scripts\python.exe -m svg_generator imagen.png --output resultado.svg --report resultado.json
```

Ejemplo reproducible con la imagen de referencia:

```powershell
.\.venv\Scripts\python.exe -m svg_generator tests/fixtures/unicorn.png --output examples/unicorn/engine/unicorn-python.svg --report examples/unicorn/engine/conversion.json
```

### Referencia completa

| Argumento u opción | Valores y efecto | Valor predeterminado |
| --- | --- | --- |
| `ENTRADA` | Ruta posicional de la imagen PNG o JPEG. Obligatoria. | Ninguno. |
| `--output RUTA`, `-o RUTA` | Ruta del SVG de salida. Obligatoria. | Ninguno. |
| `--report RUTA` | Escribe un informe JSON con opciones, recuentos, métricas y advertencias de la conversión. | No se escribe informe. |
| `-h`, `--help` | Muestra la ayuda y termina sin convertir. | — |
| `--threshold ENTERO` | Umbral de separación de tinta, entre 0 y 255 inclusive. | Estimación automática. |
| `--stroke-color COLOR` | Color de los trazos, en hexadecimal de seis dígitos, por ejemplo `'#183449'`. | Color representativo de la tinta. |
| `--stroke-width NÚMERO` | Grosor fijo de los trazos, finito y mayor que 0. | Estimación local. |
| `--simplify-tolerance NÚMERO` | Tolerancia de simplificación y ajuste de curvas, en píxeles; número finito mayor o igual que 0. | `0.65`. |
| `--max-pixels ENTERO` | Número máximo de píxeles de la imagen decodificada; entero positivo. | `16000000`. |
| `--pupils {trace,circles}` | `trace` usa el trazado normal; `circles` reconstruye las pupilas detectadas como discos circulares con brillo blanco. | `trace`. |
| `--shadows` | Añade sombreado geométrico experimental al dibujo. | Desactivado. |
| `--shadows-only` | Exporta solo el rayado; activa el sombreado e incluye únicamente sombras, sin contornos ni fondo. | Desactivado. |
| `--shadow-color COLOR` | Color del rayado, en hexadecimal de seis dígitos. | `'#333333'`. |
| `--shadow-spacing NÚMERO` | Separación entre líneas de sombreado, en píxeles de la imagen original; número finito mayor que 0. | `6.0`. |
| `--shadow-strength NÚMERO` | Intensidad del sombreado, entre 0 y 1 inclusive; con 0 no se generan sombras. | `0.65`. |
| `--shadow-light-angle NÚMERO` | Dirección de la luz en grados; número finito. `0` apunta a la derecha, `90` abajo, `180` a la izquierda y `270` arriba. | `225.0`. |
| `--shadow-light-elevation NÚMERO` | Elevación de la luz sobre el plano, en grados; número finito mayor que 0 y hasta 90 inclusive. | `45.0`. |

En PowerShell, escribe los colores entre comillas para que `#` no comience un
comentario. Pon también entre comillas las rutas que contengan espacios. Las
opciones de sombras solo afectan al resultado cuando se activa `--shadows` o
`--shadows-only`; esta última prevalece si se indican ambas. La opción
`--pupils circles` no se ejecuta en el modo `--shadows-only`.

Ejemplo con parámetros de trazado explícitos:

```powershell
.\.venv\Scripts\python.exe -m svg_generator "mi dibujo.png" -o "salida/dibujo.svg" --report "salida/dibujo.json" --threshold 150 --stroke-color '#183449' --stroke-width 4 --simplify-tolerance 0.65 --max-pixels 16000000
```

Se crean los directorios de salida necesarios. La entrada, el SVG y el informe
deben ser archivos distintos. Si ya existe un archivo de salida, se reemplaza;
los archivos temporales y las copias de recuperación protegen frente a fallos
durante la escritura. Al finalizar se muestra la ruta, el número de trazos y el
tiempo; las advertencias se escriben en la salida de error. El código de salida
es `0` si la conversión termina correctamente y `2` ante errores de argumentos o
conversión. El JSON permite revisar, entre otros campos, `options`, `warnings`,
`path_count`, `pupils` y `shadows`.

## Imágenes de referencia y resultados

Los archivos aportados y sus resultados se agrupan por imagen en
`examples/referencias/`: `arabe/`, `borracho/`, `designer/`, `dino/`,
`indiana/` y `perrito/`. La referencia visual de rayado está en `sombreado/`.
En `designer/`, `resultado.svg` corresponde a `Designer.png`; en `indiana/`,
`resultado.json` describe `indiana.svg`. Los ejemplos de revisión y sus informes
siguen en `examples/diagnostics/` y `examples/shadows/`.

## Pupilas circulares

Para regularizar las pupilas pequeñas y conservar sus brillos:

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/indiana/indiana.jpg -o examples/referencias/indiana/indiana-circulos.svg --pupils circles
```

También puede combinarse con `--shadows`. En Python se activa mediante
`TraceOptions(pupils="circles")`. El modo `trace` conserva la conversión anterior.

El detector busca manchas compactas en regiones blancas con contexto de ojo.
Un ojo cerrado puede apoyar a otro cercano con el contorno abierto. Se excluyen
encuadres rectangulares y huecos centrales parecidos a botones. Esta selección es
geométrica: puede omitir pupilas conectadas al contorno o con un brillo centrado.
No convierte indiscriminadamente todos los puntos y botones del dibujo.

Las pupilas se exportan con arcos circulares exactos y trazo, sin rellenos ni
máscaras. Se conserva el color de la tinta; el brillo usa tinta blanca explícita,
no un agujero transparente. El radio define el grosor del disco. Los pares de
pupila y brillo se pintan después del dibujo y de las sombras para mantenerlos
visibles. `--shadows-only` omite esta etapa y conserva su salida independiente.

El informe `pupils` contiene centros, radios, brillos y límites de análisis.
Se examinan como máximo 2048 componentes oscuros, de hasta 256 px por lado;
si hay más de 8192 regiones blancas, se omite la detección con una advertencia.
Las métricas de optimización corresponden a los contornos trazados; las métricas
`total_*` incluyen también los discos y las sombras.

La comparación de Indiana está en `examples/diagnostics/indiana-eye/`.
El renderizado de los arcos se ha comprobado en Chromium; su importación y
animación en VideoScribe permanecen pendientes para esos archivos exactos.

## Sombras opcionales

`--shadows` añade rayado fino y oscuro inspirado en `examples/referencias/sombreado/sombreado.png`. El cálculo
de sombras es una etapa independiente: conserva los caminos `stroke-*` del dibujo,
incluidos su orden, color y grosor, y añade después caminos `shadow-*`.
Sin esta opción, el SVG conserva exactamente el comportamiento anterior.

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/designer/Designer.png -o examples/shadows/designer-shadows.svg --shadows --report examples/shadows/designer-shadows.json
```

| Opción | Efecto |
| --- | --- |
| `--shadows` | Activa el sombreado geométrico experimental. |
| `--shadows-only` | Exporta únicamente las sombras, sin contornos ni fondo. Activa el sombreado por sí solo. |
| `--shadow-color '#333333'` | Color del rayado; puede cambiarse sin recolorear el dibujo. |
| `--shadow-spacing 6` | Separación entre líneas, en píxeles de la imagen original. |
| `--shadow-strength 0.65` | Intensidad entre 0 y 1; con 0 no se generan sombras. |
| `--shadow-light-angle 225` | Dirección de la luz: 0 derecha, 90 abajo, 180 izquierda, 270 arriba. |
| `--shadow-light-elevation 45` | Elevación sobre el plano, mayor que 0 y hasta 90 grados. |

En Python: `TraceOptions(shadows=True, shadow_light_angle=180)`.
Para obtener solo el rayado, usar `TraceOptions(shadows_only=True)` o:

```powershell
.\.venv\Scripts\python.exe -m svg_generator imagen.png -o sombras.svg --shadows-only
```

Con `--shadows`, `result.strokes` contiene el dibujo seguido de las sombras.
Con `--shadows-only`, contiene exclusivamente las sombras y no se ejecuta el
trazado de contornos. Si se indican ambos flags, prevalece `--shadows-only`.
Los controles `--shadow-*` funcionan en ambos modos. Si no hay regiones sombreables
o la intensidad es cero, el modo solo sombras devuelve un SVG vacío del mismo tamaño.
`result.shadow_strokes` contiene solo las sombras. El informe separa `drawing_path_count`,
`shadow_path_count` y los parámetros de análisis en `shadows`.
El campo `output_mode` identifica el modo y los contadores corresponden a los
caminos exportados: `drawing_path_count` es cero con `--shadows-only`.
La comparación entre `pen_up_distance` y `baseline_pen_up_distance` corresponde
solo al dibujo; `total_pen_up_distance` incluye las sombras y el salto entre etapas.

El algoritmo estima un relieve convexo en regiones cerradas y calcula iluminación
direccional. Deja blancas las zonas iluminadas y recorta el rayado para evitar la
tinta original. No utiliza coordenadas específicas del soldado ni necesita un
agente o un servicio externo para cada conversión. Cambiar `--stroke-color` o
`--stroke-width` no cambia el rayado generado.

Es una aproximación ilustrativa: no reconoce semánticamente caras, ropa, ventanas
o huecos, ni calcula sombras proyectadas al suelo o entre objetos. Las regiones
abiertas pueden quedar sin sombrear; los detalles pequeños se omiten en esta etapa.
El análisis intenta cerrar discontinuidades de uno o dos píxeles de análisis;
una abertura intencional pequeña también puede interpretarse como un cierre.
El análisis tiene un máximo de 1024 px por lado, 2048 regiones y 12000 caminos;
el informe y las advertencias indican límites alcanzados. La separación mínima
efectiva es de dos píxeles de análisis para evitar una densidad descontrolada.
El rayado aumenta los movimientos y puede alargar la animación.

La comparación visual y los SVG con y sin sombras están en `examples/shadows/`.
Su importación y animación en VideoScribe requieren una prueba real.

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

El orden del dibujo es una aproximación geométrica por proximidad, no una identificación semántica de sus partes. Los cruces ambiguos y las zonas sólidas pueden requerir mejoras. Fotografías, recuperación de sombras existentes, texturas y conservación multicolor quedan fuera del trazado base. La generación opcional de nuevas sombras se describe arriba.

## Pruebas y evidencia

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Las 63 pruebas actuales cubren entradas inválidas, transparencia, color, JPEG, curvas, cruces, bucles, grosores, huecos, puntos, orden, determinismo, CLI y la imagen de referencia. Incluyen 17 pruebas de sombreado y 12 de pupilas circulares, contexto de ojos, brillos y límites de análisis. La regresión usa una representación geométrica de los trazos; la comprobación del SVG real se realiza además mediante Chromium y se conserva junto a las muestras.

- `examples/unicorn/unicorn.svg`: muestra previa generada con intervención del agente; el usuario confirmó que funciona en VideoScribe. Se conserva intacta.
- `examples/unicorn/engine/`: resultado de la CLI automática, informe y revisión del renderizado.
- `examples/engine-cases/`: segundo dibujo independiente y su conversión por la misma CLI.

La confirmación en VideoScribe de la muestra anterior no se traslada al nuevo archivo del motor. Su importación y animación permanecen pendientes de esa prueba real. Las comparaciones raster describen proximidad visual y no certifican por sí solas el comportamiento de la mano.

El contrato detallado de salida está en `.agents/skills/videoscribe-svg/references/contrato-svg.md`.

### Resultado de la primera versión

La ejecución automática del unicornio de 588 × 664 px produjo 133 caminos en aproximadamente 0,3 s en este equipo. El resultado conserva el color azul y los blancos de los ojos sin instrucciones específicas para ellos. Los valores exactos de esa ejecución están en `examples/unicorn/engine/conversion.json`.

El SVG real renderizado en Chromium alcanza un 99,97 % de cobertura de la tinta de origen y un 100 % de soporte de los trazos, con tolerancia cuadrada de 2 px; el área de tinta es un 91,7 % de la original. Son medidas de aproximación visual, no de animación. La comparación y su definición están en `examples/unicorn/engine/validation.json` y `comparison.png`.

La primera entrega contenía 34 pruebas. La revisión independiente encontró fallos que se reprodujeron mediante pruebas y se corrigieron; su registro y los límites pendientes están en `docs/superpowers/reviews/2026-11-27-svg-engine.md`. La revisión del sombreado y sus correcciones están en `docs/superpowers/reviews/2026-11-27-shadows.md`.

Dos mejoras menores quedan pendientes: acelerar la ordenación de imágenes con miles de movimientos y añadir una advertencia específica cuando la variación de grosor provoca particiones. Actualmente esa partición se observa en la lista y cantidad de caminos. La versión no promete un orden semántico ni la misma cantidad de movimientos que un calco manual.
