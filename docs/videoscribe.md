# Using layers in VideoScribe

This guide suggests a workflow for VideoScribe Desktop on Windows. Options may vary by version. In a [visual test with a square](../examples/referencias/videoscribe-caja-comun/README.md), the PNG imported smaller than the SVG; the color SVG appeared at the size of its selection. The test does not guarantee alignment or animation for every illustration. In a later test reported by the user with the simplified SVG, alignment was nearly perfect and required only an approximate two-pixel size adjustment. Results may vary with the image and VideoScribe version.

## Prepare the layers

1. Load the image in TrazoStudio and click **Generar capas**. Review the strokes in **Resultado**, then click **Analizar colores** in **Grupos de color**.
2. Check the margin and enable **Color encima de trazos** to simulate the layer order. Adjust the colors if desired.
3. In the **Color** section, click **Exportar resultado editado · ZIP** and extract the stroke SVG and simplified color SVG. The package includes the selected palette and margin. You can also download the files separately; **Exportar capas originales** retains the layers without those edits.

## Import and check

1. First import the stroke SVG and place it on the VideoScribe canvas.
2. Then import the simplified color SVG. Align the two layers and check their size; even though they share a canvas, VideoScribe may interpret them differently. Adjust position and scale manually if needed.
3. Place the color after the strokes on the timeline. Check playback: the fill may cover part of the outline or animate differently depending on the illustration and version. Adjust the margin again in TrazoStudio if necessary.

As an alternative, a VideoScribe tutorial describes duplicating the stroke SVG and replacing the duplicate image through its properties with the color SVG. This method **has not been verified here with TrazoStudio layers**: check alignment and animation before using it in a final project.

The color PNG can also be imported, but it appeared smaller than the SVG in the test described above. The TrazoStudio preview does not reproduce all of VideoScribe's import and animation decisions.
