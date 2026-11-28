# trazostudio

**De ilustración a dibujo animado de pizarra.**
Convierte un PNG/JPEG en trazos SVG de línea central listos para animar (estilo mano dibujando), más capas independientes de color y sombras. Todo se procesa en local.

<!-- Demo pendiente: imagen -> trazos -> mano dibujando -> color -->

<!-- Cuadrícula de resultados (mapache astronauta): original, trazos, color, sombras -->
![Comparación de la ilustración, los trazos, el color y las sombras](examples/referencias/estudio-parametros-mapache/comparacion.png)

---

## Por qué existe

Para una animación de dibujo a mano se necesitan **caminos con trazo explícito y `fill="none"`** que la mano pueda seguir. trazostudio reconstruye el centro de cada línea, estima su grosor y ordena los recorridos para reducir saltos. La calidad y el orden dependen de la imagen y deben revisarse antes de exportar.

## Qué obtienes

| Capa | Formato | Uso |
|---|---|---|
| **Trazos** | SVG (`fill="none"`, grosor y orden definidos) | La capa que se anima |
| **Color** | PNG transparente (o SVG relleno) | Aparece después de los trazos |
| **Sombras** | PNG transparente o SVG de rayado | Capa opcional y experimental |

El SVG de trazos, el color y las sombras conservan el tamaño y el origen del lienzo original. El PNG mantiene transparentes las zonas sin color, tanto en la descarga individual como dentro del ZIP. La alineación final depende de cómo la aplicación de destino importe cada archivo.

## Inicio rápido

Requisitos: Python 3.12.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn studio.app:app --host 127.0.0.1 --port 8765
```

Abre <http://127.0.0.1:8765>, arrastra una imagen PNG/JPEG y pulsa **Generar capas**. Usa la pestaña **Animación** para previsualizar el recorrido: al terminar, la capa de color aparece suavemente bajo los trazos. Pulsa **Exportar capas** para descargar un ZIP.

En **Animación → Exportar animación** puedes descargar una vista previa en GIF o MP4, con duración de 6, 12 o 20 segundos, resolución máxima de 320, 480 o 640 px y la mano opcional. Se utiliza el orden de los trazos de Studio, sobre fondo blanco; esta primera versión no incluye color, sombras ni audio. El GIF se genera localmente a 10 fotogramas por segundo y puede tardar en prepararse. El MP4 se graba en tiempo real y está disponible solo si el navegador admite su codificación; mantén la pestaña activa durante la grabación. La animación es una vista de Studio y puede diferir de la reproducción en VideoScribe.

Si acabas de actualizar Studio y la exportación GIF indica que el servidor no está actualizado, guarda tu proyecto y reinicia el servidor para cargar la nueva versión del backend.

Durante la generación se muestra una ventana con la etapa actual y un botón para
cancelar. La cancelación se solicita de inmediato; una etapa que ya está en
ejecución puede tardar en detenerse.

La pestaña **Máscara** muestra la tinta seleccionada antes de convertirla en
trazos. Puedes guardar el trabajo con **Guardar proyecto** y volver a abrir el
archivo `.trazo`, incluidos la imagen, los ajustes y las capas ya generadas.
La exportación descarga un ZIP convencional; descomprímelo para importar cada
capa en la herramienta de destino. Los proyectos o ZIP guardados con versiones
anteriores pueden contener un PNG recortado: vuelve a generar las capas desde la
imagen original para obtener el lienzo completo.

Studio inicia con umbral manual **90**, tinta **negra y gris**, grosor automático,
simplificación de **3 px**, orden por proximidad y pupilas originales. Las
sombras, el grosor exterior y los filtros experimentales están desactivados.
Son valores iniciales para dibujos de contorno grueso; reduce la simplificación
o ajusta el umbral si se pierden detalles. Al abrir un proyecto `.trazo`, se recuperan sus ajustes
guardados. Estos valores de Studio no cambian los valores de la CLI ni de la
biblioteca. Véase el [estudio de parámetros](examples/referencias/estudio-parametros-mapache/README.md).

En **Trazos**, los ajustes preestablecidos ofrecen puntos de partida: **Cartoon
limpio**, **Con textura o rayado** y **Líneas finas**. Este último usa tinta de
todos los tonos oscuros y una simplificación menor. Al modificar manualmente un
control aparece **Personalizado**; los controles adicionales están en
**Avanzado**. Elegir un ajuste no genera capas: pulsa **Generar capas** para
aplicarlo. El proyecto guarda el ajuste seleccionado y el estado de Avanzado;
los proyectos anteriores se abren como Personalizado. Los valores se pueden
calibrar en `studio/static/stroke-presets.js`.

Las dos barras laterales pueden contraerse por separado; sus iconos permiten
volver a abrirlas y generar capas sigue disponible en la barra derecha. Usa
**Modo enfoque** para ocultarlas mientras trabajas o reproduces la animación.
Los atajos son `[` y `]` para las barras, `F` para el enfoque y `Esc` para salir
del enfoque. El navegador recuerda el estado de las barras, pero no el modo
enfoque; estas preferencias no se guardan en el proyecto. En pantallas estrechas
la barra derecha empieza contraída en la primera visita y las barras se
superponen al lienzo cuando falta espacio. El lienzo se ajusta al cambiar el
espacio disponible salvo que hayas elegido un zoom manual; **Ajustar** vuelve a
activar el encuadre automático.

En **Resultado**, el botón **Fondo** alterna todo el área entre blanco y el
patrón que representa la transparencia. Usa la rueda del ratón sobre el área
para acercar o alejar el dibujo, y **Ajustar** para restablecer el encuadre.
En **Animación**, la rueda también controla el zoom entre el 50 % y el encuadre
completo; la mano se adapta al visor para que el antebrazo continúe fuera del
borde inferior.

Si un relleno gris oscuro aparece como una masa de trazos, activa **Reducir
rellenos grises y textura oscura** en Trazos y vuelve a generar. El filtro
experimental intenta retirar regiones grises amplias conservando la tinta más
oscura; también puede eliminar líneas grises conectadas al relleno. Compara la
vista **Máscara** y el resultado antes de exportar. Otra opción es bajar el
umbral manual, aunque esto puede perder líneas más claras. El filtro no modifica
la capa de color.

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
- [ ] Prueba documentada de importación en VideoScribe
- [ ] Relleno de color bajo el contorno (sin huecos ni halos)
- [ ] Instalador / lanzador de doble clic
- [ ] Mejor soporte de líneas finas

## Documentación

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
