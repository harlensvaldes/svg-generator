# Boceto en tinta magenta para TrazoStudio

## Objetivo y uso

Crear un boceto limpio de líneas magenta sobre blanco para preparar la extracción de trazos. Las dos variantes dejan todos los interiores blancos, incluidas las zonas que normalmente serían oscuras.

Para generar una imagen:

1. Copia el **prompt común**.
2. Añade **solo una** variante: básica o avanzada.
3. Sustituye los parámetros entre corchetes por la descripción deseada. No copies las dos variantes juntas.

Las instrucciones de generación se mantienen en inglés. Las notas de uso y comprobación no forman parte del prompt.

## Parámetros

- `[SUBJECT]`: personaje, animal u objeto y sus rasgos distintivos.
- `[FRAMING]`: cuerpo completo, busto u objeto completo; por defecto, sujeto completo.
- `[POSE]`: postura solicitada; por defecto, postura natural y sencilla.
- `[EXPRESSION]`: emoción solicitada; por defecto, neutra. Para objetos, indica «not applicable».
- `[ASPECT_RATIO]`: proporción de la imagen; por defecto, 1:1.

## Prompt común — obligatorio en ambas variantes

```text
Create a clean outline-only illustration of [SUBJECT].
Framing: [FRAMING]. Pose: [POSE]. Expression: [EXPRESSION].
Aspect ratio: [ASPECT_RATIO].

PURPOSE
This is an uncolored technical line drawing for later stroke extraction in TrazoStudio. Render an image with a clean vector-like appearance.

INK AND BACKGROUND — APPLY TO THE ENTIRE IMAGE
Use solid magenta (#FF00FF, RGB 255, 0, 255) for every drawing stroke.
Use pure white (#FFFFFF) for the background and every enclosed interior.
Magenta is reserved exclusively for lines, never for filled surfaces.
These rules apply equally to external contours, internal contours, facial features, anatomical details, clothing, accessories and patterns, regardless of the selected variant.

HOLLOW SHAPES — INCLUDING SMALL FACIAL FEATURES
Represent each visible area as an outline with a white interior, even if that area would normally be dark or colored.
- Pupils: draw hollow circles or ellipses with clearly visible white centers, never solid dots or disks.
- Nostrils and other small openings: draw hollow closed contours with white centers.
- Open mouths: outline the cavity, tongue and individual visible teeth; leave all their interiors white.
- Hair, fur patches, spots, clothing, footwear and accessories: outline their visible shapes and leave them white.
Keep small contours large enough and sufficiently separated so their white interiors remain visible. Simplify or enlarge a small feature rather than filling it or omitting an essential feature.
Close the boundaries of enclosed shapes. Leave intentional open lines, such as folds and wrinkles, open.

LINE QUALITY
Use smooth, continuous, opaque strokes with clearly separated details.
Avoid accidental gaps, duplicate contours, overlapping scribbles and dense marks that merge into solid patches.
Do not add color fills, solid dark areas, solid magenta patches, shadows, shading, hatching, gradients, textures or translucent marks.
Do not use black, gray or any other ink color for drawing lines.

COMPOSITION
Preserve the subject's recognizable anatomy, proportions, pose and requested expression.
Center the subject with generous white margins. Keep every feature required by the selected framing inside the canvas.
Keep the background empty and white, without ground lines, cast shadows, decorative elements, text or watermarks.

FINAL VISUAL CHECK
Check that every line is magenta, every enclosed interior is white, and pupils, nostrils and mouth cavities remain hollow.
If a small region has become a solid patch, redraw it as a readable hollow contour before delivering the image.
Return only the illustration, without labels, explanations or a visible checklist.
```

## Variante básica — añadir al prompt común

```text
BASIC VARIANT
Use simple, recognizable shapes and only the essential details needed to identify the subject and convey the requested expression.
Use one uniform, clearly readable stroke width for external contours and internal lines.
Avoid tiny features, complex anatomy and dense repeated patterns.
Keep facial features hollow and readable even at this simplified level.
The common magenta-only ink and white-interior rules remain mandatory.
```

## Variante avanzada — añadir al prompt común

```text
ADVANCED VARIANT
Use a controlled selection of meaningful anatomical and structural details appropriate to the subject: facial features, joints, claws, clothing folds, seams, accessories and surface patterns where relevant.
Use a clear stroke hierarchy: thick external contours, medium structural lines and thinner but clearly readable internal details.
Keep thin lines opaque and distinct. Preserve visible white space between nearby contours and inside every small enclosed feature.
Add detail through lines only; do not add shading or filled areas.
The common magenta-only ink and white-interior rules remain mandatory.
```

## Ejemplo de parámetros: dinosaurio triste

Usa los mismos parámetros con cualquiera de las dos variantes para comparar el nivel de detalle:

- `[SUBJECT]`: a dinosaur with a long tail and small arms.
- `[FRAMING]`: full body.
- `[POSE]`: sitting with its head slightly lowered.
- `[EXPRESSION]`: sad, with lowered eyebrows and a downturned mouth.
- `[ASPECT_RATIO]`: 1:1.

## Comprobación del resultado

Revisar la imagen generada, especialmente los detalles pequeños:

- Todas las líneas son magenta, tanto exteriores como interiores.
- El fondo y todos los interiores son blancos.
- Las pupilas, las fosas nasales y la boca no se han convertido en manchas sólidas.
- La variante básica mantiene grosor uniforme; la avanzada diferencia los grosores sin perder legibilidad.
- El encuadre, la postura y la expresión coinciden con lo solicitado.

La revisión pedida al generador es una instrucción, no una garantía de cumplimiento. El color exacto, los interiores blancos y la calidad de extracción se comprueban sobre la imagen obtenida; este prompt no genera ni certifica un SVG.

## Procesamiento en TrazoStudio

En **Máscara → Selección de tinta**, utiliza **Tinta magenta (tonos)** y revisa la máscara antes de generar las capas. El modo admite variaciones del magenta; el SVG de trazos resultante es negro por defecto. Esto no cambia el magenta solicitado para la imagen de entrada.
