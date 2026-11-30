# trazostudio

**De ilustración a dibujo animado de pizarra.**
TrazoStudio convierte ilustraciones PNG o JPEG en trazos SVG que una mano puede seguir y capas de color independientes. Desde su Studio local puedes revisar el trazado, editar la paleta y previsualizar cómo se dibuja.

![Demostración del trazado y aparición del color de un T. rex](examples/referencias/trex/demo-trazos.gif)

*Demostración generada con los recorridos del motor; el primer fotograma ya muestra parte del dibujo.*

---

## Por qué existe

Muchos convertidores de imagen a SVG producen siluetas rellenas; para simular una mano dibujando se necesitan **caminos con trazo explícito y `fill="none"`** que la mano pueda seguir. trazostudio reconstruye el centro de cada línea, estima su grosor y ordena los recorridos para reducir saltos. La calidad y el orden dependen de la imagen y deben revisarse antes de exportar.

## Para quién es

TrazoStudio ayuda a creadores y docentes a preparar capas para animaciones de pizarra y a previsualizar el dibujo. No genera un vídeo completo a partir de un guion ni sustituye un editor de escenas.

## Del dibujo a las capas

1. **Prepara la tinta:** carga una ilustración PNG o JPEG y revisa Máscara. Puedes añadir o quitar tinta con el pincel antes de generar.
2. **Decide cómo se dibuja:** en Trazos selecciona recorridos, agrúpalos, cambia su orden, grosor o dirección y revisa la secuencia.
3. **Personaliza el color:** en Color analiza los grupos, identifica sus zonas, cambia los tonos y ajusta el margen que protege los trazos.
4. **Previsualiza y guarda:** reproduce la secuencia con una mano, conserva versiones en el proyecto y utiliza Exportar para descargar el resultado editado o los originales del motor.

## Qué puedes hacer en Studio

- **Afinar el trazado:** utiliza preajustes para ilustraciones limpias, imágenes con textura o líneas finas; en Máscara puedes ajustar y previsualizar la selección de tinta y su preparación. Los filtros de preparación son experimentales y pueden eliminar o unir detalles.
- **Detectar tinta magenta:** para imágenes preparadas con contornos magenta, selecciona **Máscara → Selección de tinta → Tinta magenta (tonos)**. El motor identifica una gama de tonos, genera trazos negros y conserva los rellenos oscuros como color.
- **Corregir la selección de tinta:** Añadir tinta y Quitar tinta actúan sobre la máscara sin alterar la imagen original. Ajusta su tamaño de **1 a 256 px** junto al lienzo. El pincel responde localmente; cambiar la detección recalcula la máscara base. Al **Actualizar trazado**, la capa de color reconstruye la tinta borrada con tonos vecinos, también en el SVG y la paleta editable. La reconstrucción es aproximada en límites entre colores.
- **Organizar y ordenar:** propone zonas geométricas, corrígelas con el lazo y crea grupos de trazos intercalados o solapados desde **Zonas y grupos**, un panel plegable dentro del visor. La secuencia permanece en el inspector derecho. Alterna **Manual / Por objeto / Por pasadas**, mueve selecciones en la lista, invierte recorridos o cambia su grosor. Los grupos no alteran el orden por sí solos.
- **Experimentar y recuperar:** deshacer/rehacer conserva hasta 60 acciones manuales durante la sesión; cada pincelada cuenta como una acción. Versiones conserva hasta cinco resultados recuperables dentro del `.trazo`; al regenerar guarda el resultado anterior. El historial de acciones se reinicia al abrir o recuperar una versión.
- **Editar grupos de color:** selecciona una fila para localizar ese tono, cámbialo y observa la composición con el color por encima de los trazos. El SVG simplificado agrupa tonos parecidos; cada grupo puede contener varias formas y huecos.
- **Revisar la animación:** observa el recorrido de los trazos con una mano y la aparición del color al finalizar. Si analizaste los grupos, verás el color editado; de lo contrario, el original. La vista previa es propia de Studio y puede diferir de VideoScribe.
- **Retomar el trabajo:** en Archivo guarda un proyecto `.trazo` con imagen, ajustes, capas, edición de color, correcciones de tinta, grupos, secuencia y versiones. Los proyectos anteriores siguen abriéndose.

## Qué obtienes

| Capa | Formato | Uso |
|---|---|---|
| **Trazos** | SVG (`fill="none"`, grosor y orden definidos) | La capa que se anima |
| **Color** | PNG transparente o SVG relleno simplificado | Capa independiente; puede colocarse después de los trazos |
| **Sombras** | PNG transparente o SVG de rayado | Capa opcional y experimental |

Los SVG de trazos y de color simplificado y los PNG conservan el tamaño y el origen del lienzo original; las zonas sin color son transparentes. Desde **Color** descarga el SVG o PNG simplificado, o usa **Exportar resultado editado · ZIP** para reunirlos con los trazos y las sombras disponibles. Incluyen la paleta y el margen editados. El ZIP de **capas originales** sigue disponible sin esas ediciones.

El menú **Exportar** ofrece el SVG de trazos editados, el ZIP editado y **SVG para Inkscape**, que descarga geometría limpia con el orden, dirección, grosor y lienzo actuales. Esta opción no inicia Inkscape ni importa sus cambios de vuelta. El ZIP original del motor se conserva por separado; las ayudas de selección y comparación no se exportan.

**En VideoScribe, las capas pueden requerir un ajuste manual de escala y posición.** En una [prueba de importación](examples/referencias/videoscribe-caja-comun/README.md), el PNG apareció más pequeño incluso al usar la misma caja que el SVG. Consulta el [flujo de importación](docs/videoscribe.md) y comprueba el resultado en tu versión.

## Inicio rápido

Requisitos: Python 3.12. La instalación se ha utilizado en Windows; los comandos de macOS y Linux son equivalentes, pero no se han verificado en esos sistemas.

En Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn studio.app:app --host 127.0.0.1 --port 8765
```

También puedes hacer doble clic en [Iniciar TrazoStudio.cmd](Iniciar%20TrazoStudio.cmd). Necesitas
Python 3.12 instalado y el lanzador `py`; la primera ejecución crea `.venv` e
instala las dependencias desde Internet. Mantén abierta la ventana que aparece:
el navegador se abrirá cuando el servidor esté listo. Para detenerlo, cierra
esa ventana o pulsa `Ctrl+C`. Si el puerto 8765 está ocupado, ciérralo en la
otra aplicación antes de iniciar. Este lanzador no incluye Python ni es un
instalador autónomo.

En macOS y Linux:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn studio.app:app --host 127.0.0.1 --port 8765
```

Abre <http://127.0.0.1:8765>, carga una imagen, revisa **Máscara** y pulsa **Generar capas**. En **Color** pulsa **Analizar colores** para editar la paleta. Al pie del lienzo puedes reproducir y revisar el trazado; **Exportar → Vista previa · GIF / MP4** prepara una vista previa sobre blanco: el GIF termina con el color editado si hay grupos analizados, o el original en caso contrario; el MP4 contiene los trazos. Ninguno incluye sombras.

Consulta la [guía de Studio](docs/guia-studio.md) para los controles, formatos, atajos y limitaciones de exportación.

## Línea de comandos

```powershell
# Trazos
python -m svg_generator imagen.png -o trazos.svg --layer strokes --threshold 55

# Trazos con reducción experimental de rellenos grises oscuros
python -m svg_generator imagen.png -o trazos.svg --threshold 90 --ink-mode neutral --suppress-dark-texture

# Trazos a partir de contornos magenta
python -m svg_generator imagen.png -o trazos.svg --ink-mode magenta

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

Como alternativa, la plantilla incluye una **opción de tinta magenta**: reserva el magenta para todos los trazos y no lo uses en los rellenos. Este modo puede conservar rellenos negros y grises, pero no convierte en trazos las líneas oscuras que no sean magenta; revisa la máscara y los bordes del color.

Referencias generadas: [león básico](examples/referencias/leon-variantes/leon-basico.png), [león avanzado](examples/referencias/leon-variantes/leon-avanzado.png) y [T. rex](examples/referencias/trex/trex.png).

## Limitaciones conocidas

- Las zonas y el orden automático son geométricos. Pueden requerir correcciones con el lazo; no reconocen nombres de objetos. La clasificación de silueta y microdetalles es aproximada y no elimina trazos.
- Las líneas finas y las texturas de lápiz pueden fragmentarse.
- La capa de color puede dejar huecos o bordes oscuros junto al contorno. El relleno bajo trazos y el suavizado son opcionales y experimentales: pueden introducir artefactos.
- Las sombras y la detección de bordes exteriores son experimentales.
- La animación y el GIF muestran el color simplificado editado si se han analizado los grupos; el MP4 solo incluye trazos. El ZIP original no incluye los cambios de la paleta.
- **Compatibilidad con VideoScribe:** el SVG se ha diseñado para esa herramienta, pero la importación y la animación deben comprobarse en tu versión. Una vista correcta no demuestra por sí sola que anime bien.

## Estado del proyecto

- [x] Motor de trazos de línea central
- [x] Capas de color y sombras
- [x] Studio local con vista de animación
- [x] Pruebas de trazos e importación en VideoScribe; alineación automática de capas pendiente
- [x] Relleno bajo trazos opcional y experimental; precisión sin huecos ni halos pendiente
- [x] Exportación de vista previa GIF/MP4, ajustes preestablecidos y modo enfoque
- [x] Lanzador de doble clic para Windows con Python 3.12 instalado
- [ ] Instalador autónomo sin requisito previo de Python
- [ ] Mejor soporte de líneas finas

## Documentación

- [Guía de Studio](docs/guia-studio.md)
- [Tutorial ilustrado de Trazos: zonas, grupos y secuencia](docs/tutorial-trazos.md): práctica con el maniquí magenta, capturas reales y proyecto de ejemplo.
- [Importar capas en VideoScribe](docs/videoscribe.md)
- [Prueba de alineación en VideoScribe](examples/referencias/videoscribe-caja-comun/README.md)
- [Contrato del SVG de salida](.agents/skills/videoscribe-svg/references/contrato-svg.md)
- [Ejemplos de referencia](examples/referencias/)
- [Estudio de parámetros con el mapache astronauta](examples/referencias/estudio-parametros-mapache/README.md): comparación histórica de ajustes, incluida su [lámina de resultados](examples/referencias/estudio-parametros-mapache/comparacion.png).
- [Matriz de mejoras del motor](docs/matriz-mejoras-motor.md)
- [Hito planificado: transferencia de colores planos desde una referencia](docs/superpowers/plans/2026-11-30-flat-color-transfer.md): dos imágenes aportadas por el usuario; implementación pendiente.

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Licencia

Este proyecto se distribuye bajo la [licencia MIT](LICENSE).

*trazostudio es un proyecto independiente y no está afiliado a VideoScribe ni a Sparkol.*
