# trazostudio

**From illustration to animated whiteboard drawing.**
TrazoStudio turns PNG or JPEG illustrations into editable SVG strokes and separate color layers. In the local Studio, you can decide what the drawing hand reveals first, edit the palette, and preview the result before exporting.

![Demonstration of the tracing and color reveal of a T. rex](examples/referencias/trex/demo-trazos.gif)

*Demonstration generated using the engine's paths; the first frame already shows part of the drawing.*

---

## Why it exists

Many image-to-SVG converters produce filled silhouettes. Simulating a drawing hand requires **paths with an explicit stroke and `fill="none"`** that the hand can follow. trazostudio reconstructs the center of each line, estimates its width, and orders paths to reduce jumps. Quality and order depend on the image and should be reviewed before export.

## Who it is for

TrazoStudio helps creators and educators prepare layers for whiteboard animations and preview the drawing. It does not generate a complete video from a script or replace a scene editor.

## From drawing to layers

1. **Prepare the ink:** load a PNG or JPEG illustration and review Máscara (Mask). You can add or remove ink with the brush before generating.
2. **Decide how it is drawn:** in Trazos (Strokes), select and group paths, change their order, width, or direction, and review the sequence.
3. **Customize the color:** in Color, analyze groups, identify their regions, change colors, and adjust the margin that protects strokes.
4. **Preview and save:** play the sequence with a hand, keep versions in the project, and use Exportar (Export) to download the edited result or the engine originals.

## What you can do in Studio

- **Refine tracing:** use presets for clean illustrations, textured images, or thin lines. In Máscara, adjust and preview ink selection and preparation. Preparation filters are experimental and may remove or join details.
- **Detect magenta ink:** for images prepared with magenta outlines, select **Máscara → Selección de tinta → Tinta magenta (tonos)**. The engine converts selected magenta ink into black strokes and leaves dark fills outside that selection in the color layer. The classic detector remains the default. Choose **Detector experimental V2** to adjust hue range, minimum channel difference, and optional minimum brightness independently. Review the live mask, then click **Generar capas** to apply it. See the [V2 guide](docs/detector-magenta-v2.md).
- **Correct ink selection:** Añadir tinta and Quitar tinta add and remove ink from the mask without changing the original image. Adjust the brush size from **1 to 256 px** beside the canvas. The brush responds locally; changing detection recalculates the base mask. When you select **Actualizar trazado**, the color layer reconstructs erased ink using neighboring colors, including in the SVG and editable palette. Reconstruction is approximate at color boundaries.
- **Organize and order:** propose geometric zones, correct them with the lasso, and create groups of interleaved or overlapping strokes in **Zonas y grupos**, a collapsible panel in the viewer. The sequence remains in the right inspector. Switch between **Manual / Por objeto / Por pasadas**, move selections in the list, reverse paths, or change their width. Groups do not change the order by themselves.
- **Experiment and recover:** undo and redo retain up to 60 manual actions during the session; each brush stroke counts as one action. Versiones keeps up to five recoverable results inside the `.trazo` project; regenerating saves the previous result. Action history resets when opening or restoring a version.
- **Edit color groups:** select a row to locate its color, change it, and inspect the composition with color above the strokes. The simplified SVG groups similar colors; each group may contain several shapes and holes.
- **Color from a reference:** in Color, load a second image, review the flat-color proposals, and confirm or lock each region before applying. The original magenta sketch is retained. Conservative protection can leave pale halos or noise; see [the Studio guide](docs/guia-studio.md#color-from-a-reference).
- **Review animation:** click **Reproducir dibujo** to open the player. Scrub through the stroke sequence and set the drawing and color fade durations separately. Color appears beneath the strokes after drawing finishes. If you analyzed the color groups, the player uses the simplified layer with your edits; otherwise, it uses the original color layer. Studio's preview may differ from VideoScribe.
- **Resume work:** in Archivo, save a `.trazo` project with the image, settings, layers, color edits, ink corrections, groups, sequence, and versions. Older projects can still be opened.

## What you get

| Layer | Format | Use |
|---|---|---|
| **Strokes** | SVG (`fill="none"`, defined width and order) | The animated layer |
| **Color** | Transparent PNG or simplified filled SVG | Separate layer; can be placed after the strokes |
| **Shadows** | Transparent PNG or hatched SVG | Optional, experimental layer |

The stroke and simplified color SVGs and PNGs retain the size and origin of the original canvas; areas without color are transparent. Download the simplified SVG or PNG from **Color**, or use **Exportar resultado editado · ZIP** to bundle them with the strokes and available shadows. These include the edited palette and margin. The **capas originales** ZIP remains available without those edits.

The **Exportar** menu offers the edited stroke SVG, edited ZIP, and **SVG para Inkscape**, which downloads clean geometry with the current order, direction, width, and canvas. This option does not launch Inkscape or import changes back. The original engine ZIP is kept separately; selection and comparison aids are not exported.

**In VideoScribe, layers may require manual scale and position adjustments.** In an [import test](examples/referencias/videoscribe-caja-comun/README.md), the PNG appeared smaller even when using the same bounding box as the SVG. See the [import workflow](docs/videoscribe.md) and check the result in your version.

## Quick start

Requirement: Python 3.12. Installation has been used on Windows; the macOS and Linux commands are equivalent but have not been verified on those systems.

On Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn studio.app:app --host 127.0.0.1 --port 8765
```

You can also double-click [Iniciar TrazoStudio.cmd](Iniciar%20TrazoStudio.cmd). Python 3.12 and the `py` launcher must be installed; the first run creates `.venv` and installs dependencies from the Internet. Keep the window open: the browser opens when the server is ready. To stop it, close that window or press `Ctrl+C`. If port 8765 is occupied, close it in the other application before starting. This launcher does not include Python and is not a standalone installer.

On macOS and Linux:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn studio.app:app --host 127.0.0.1 --port 8765
```

Open <http://127.0.0.1:8765>, load an image, review **Máscara**, and click **Generar capas**. In **Color**, click **Analizar colores** to edit the palette. Use **Reproducir dibujo** below the canvas to review the sequence. **Exportar animación** creates a preview on white: GIF reveals the color after the strokes; MP4 contains only strokes and requires browser encoding support. Neither format includes audio or the separate shadow layer.

See the [Studio guide](docs/guia-studio.md) for controls, formats, shortcuts, and export limitations.

## Command line

```powershell
# Strokes
python -m svg_generator imagen.png -o trazos.svg --layer strokes --threshold 55

# Strokes with experimental reduction of dark gray fills
python -m svg_generator imagen.png -o trazos.svg --threshold 90 --ink-mode neutral --suppress-dark-texture

# Strokes from magenta outlines
python -m svg_generator imagen.png -o trazos.svg --ink-mode magenta

# Color layer
python -m svg_generator imagen.png -o color.png --layer colors

# Shadows only
python -m svg_generator imagen.png -o sombras.png --shadows-only
```

`python -m svg_generator --help` lists all options.

## Library

```python
from pathlib import Path
from svg_generator import TraceOptions, convert_image

result = convert_image(Path("imagen.png").read_bytes(), TraceOptions(simplify_tolerance=0.65))
Path("trazos.svg").write_text(result.svg, encoding="utf-8")
```

## How to prepare your image

The engine works best with **thick-outlined cartoon drawings, flat colors, and a white background**. To generate suitable originals with an image AI:

- Use pure black strokes (`#000000`), clear outlines, and closed shapes where appropriate.
- Use flat colors without gradients, shading, hatching, or textures.
- Use at most five colors, few details, and no thin lines such as spokes, grids, or feathers.
- Place one main character or object on a pure white background.
- Use a resolution of at least 1024 px.

The [prompt template](examples/prompt-master.md) offers two variants:

- **Basic:** thick, uniform lines, few details, and flat colors.
- **Advanced:** more defined anatomy and details, thick outer outlines and thinner interior lines; supports black and white, flat color, or simple cel shading.

Both request pure black ink and fills distinguishable from it. Image generators may add intermediate pixels at edges or fail to follow the prompt exactly, so review the image and mask before exporting. Fine details and colored shadows can make tracing harder.

Alternatively, the template includes a **magenta ink option**: reserve magenta for all strokes and do not use it in fills. This mode can preserve black and gray fills, but does not convert non-magenta dark lines into strokes; check the mask and color edges.

Generated references: [basic lion](examples/referencias/leon-variantes/leon-basico.png), [advanced lion](examples/referencias/leon-variantes/leon-avanzado.png), and [T. rex](examples/referencias/trex/trex.png).

## Known limitations

- Zones and automatic ordering are geometric. They may require lasso corrections and do not recognize object names. Silhouette and microdetail classification is approximate and does not remove strokes.
- Thin lines and pencil textures may fragment.
- The color layer may leave gaps or dark edges next to outlines. Filling under strokes and smoothing are optional and experimental and may introduce artifacts.
- Shadows and outer-edge detection are experimental.
- The animation and GIF show the edited simplified color if groups have been analyzed; the MP4 contains only strokes. The original ZIP does not include palette changes.
- **VideoScribe compatibility:** the SVG is designed for that tool, but importing and animation must be checked in your version. A correct appearance alone does not prove that it animates correctly.

## Project status

- [x] Centerline stroke engine
- [x] Color and shadow layers
- [x] Local Studio with a stroke-and-color player
- [x] Experimental V2 magenta detector; classic remains the default
- [x] Stroke and import tests in VideoScribe; automatic layer alignment pending
- [x] Optional experimental fill under strokes; gap-free and halo-free accuracy pending
- [x] GIF/MP4 preview export, presets, and focus mode
- [x] Windows double-click launcher with Python 3.12 installed
- [ ] Standalone installer without a Python prerequisite
- [ ] Better support for thin lines

## Documentation

- [Studio guide](docs/guia-studio.md)
- [Illustrated strokes tutorial: zones, groups, and sequence](docs/tutorial-trazos.md): practice with the magenta mannequin, real screenshots, and an example project.
- [Importing layers into VideoScribe](docs/videoscribe.md)
- [VideoScribe alignment test](examples/referencias/videoscribe-caja-comun/README.md)
- [Output SVG contract](.agents/skills/videoscribe-svg/references/contrato-svg.md)
- [Reference examples](examples/referencias/)
- [Astronaut raccoon parameter study](examples/referencias/estudio-parametros-mapache/README.md): historical comparison of settings, including its [results sheet](examples/referencias/estudio-parametros-mapache/comparacion.png).
- [Engine improvement matrix](docs/matriz-mejoras-motor.md)
- [Color transfer from a reference](docs/guia-studio.md#color-from-a-reference): propose flat colors from a second image and review them before applying.
- [Experimental magenta detector V2](docs/detector-magenta-v2.md)
- [Stroke organization API](docs/organization-api.md)
- [Drawing agent modes](docs/dibujante-bocetos/modes.md): the integrated `dibujante-bocetos` 1.1.0-rc.1 is a candidate, not a stable release.
- [Project roadmap](docs/hoja-ruta-2026-12-03.md): multi-scene production, lettering, and other planned work.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## License

This project is distributed under the [MIT license](LICENSE).

*trazostudio is an independent project and is not affiliated with VideoScribe or Sparkol.*
