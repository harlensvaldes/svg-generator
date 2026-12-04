# Studio guide

Open an image or project from **Archivo** (File). The header lets you rename the project, undo or redo, and access **Versiones** and **Exportar**. The canvas stays in the center as you switch between **Máscara** (Mask), **Trazos** (Strokes), and **Color**; the properties on the right change with the task.

To learn the tools with a specific figure, follow the [illustrated strokes tutorial: zones, groups, and sequence](tutorial-trazos.md). It includes screenshots of each stage and an example project.

**Guardar proyecto** downloads a `.trazo` file using the name in the header, even if you have not generated layers yet. You can change the name there before saving. The file retains the original image name internally.

## Light and dark themes

Use **Claro / Oscuro** in the header to change the Studio appearance. On small screens, sun and moon icons appear; hover over them to see their names. With the keyboard, focus the selector with Tab and use the arrow keys.

Initially, trazoStudio follows your system theme and changes to it. An explicit choice is remembered in this browser and takes priority over the system. If the browser prevents preferences from being saved, you can still change the theme for the session. This preference is independent of `.trazo` files and editing history.

The light theme uses an ivory workspace and white panels; the dark theme uses dark teal surfaces. Both use orange actions with dark teal text. The drawing, transparency, zone colors, and exported files retain their own colors.

![Light theme: ivory workspace, white panels, and zones beside the drawing](assets/identidad/tema-claro.png)

![Dark theme: dark teal panels and the same stroke sequence](assets/identidad/tema-oscuro.png)

## Correcting ink and ordering the drawing

1. In **Máscara**, choose the ink type and review detection. **Añadir tinta** and **Quitar tinta** in the toolbar beside the canvas change only the ink selection. When either is active, adjust **Tamaño** above the canvas using the slider or numeric field, from **1 to 256 px** in the original image. The brush and eraser share this size; the control remains available when the sidebar is closed. A complete brush stroke counts as one history action.
2. Enable **Superponer original** and adjust its opacity to compare the mask or strokes with the reference. **Ver original** displays the image; these aids are not exported. Views retain zoom and pan.
3. Click **Generar capas** or **Actualizar trazado**. The SVG uses the corrected mask, and the color layer fills erased ink with neighboring colors; for example, a removed mouth can recover the face color. The original image is preserved. If generation fails or is canceled, the previous result remains available.
4. In **Trazos**, click a path in the drawing or its row in **Secuencia de dibujo** in the right panel. The list scrolls independently, and selection properties appear beneath it. Shift-click adds or removes strokes. The dot indicates the start and the arrow the direction. Properties let you reverse it and change the width.
5. In **Secuencia**, use **Subir / Bajar**, the up/down arrows, or drag rows to change the order. **Agrupar** saves the selection under a name, even when its strokes are interleaved. A stroke can belong to several groups, and moving it preserves those memberships. **Desagrupar** removes selected strokes from manual groups without changing the order.
6. **Reproducir** below the canvas shows the edited order; **Avance** lets you inspect a position in the sequence. Playback is also available in Color. This release does not edit individual timings or split or join geometry. For fine retouching use **Exportar → SVG para Inkscape**; it downloads an SVG and does not open the application or reimport changes.

Use **Vista previa** below the canvas to open an independent floating animation of the current strokes. Drag its title or use the arrow keys to move it; use + and - to resize it. You can play, pause, restart or close it while editing. Changes to strokes reset the preview.

When playback started with **Reproducir** ends, Studio automatically returns to the previous editing workspace with the selection, tool, zones, and framing preserved. You can return earlier using **Trazos** or **Color**. Moving **Avance** pauses the preview at that position until you leave it.

**Deshacer / Rehacer** retains up to 60 manual mask and sequence actions during the session. Shortcuts are Ctrl+Z and Ctrl+Shift+Z (also Ctrl+Y). Selecting, panning, and comparing do not add actions. Automatic settings and color edits have their own reset controls.

**Versiones** retains up to five restore points containing the result, manual edits, settings, and color. You can explicitly save a version; a completed generation preserves the previous result. Restoring a version or opening a project starts a new history. Archivo → Guardar proyecto stores corrections, groups, order, and versions in the `.trazo` alongside the previous data. Older projects still open; imports are validated before replacing the session.

The **Cambios pendientes de generar** notice distinguishes mask settings or corrections from the already computed result. If ink corrections are pending, update the tracing before downloading it from the editor menu. Original engine files remain available separately.

The brush updates the mask locally, including during undo and redo. Changing ink detection recalculates the base; wait for it to finish before painting again. Color reconstruction is applied during generation and retained in PNG, SVG, palette, ZIP, and layered painting. Cleanup includes antialiased edges around erased ink to prevent outline remnants. It preserves remaining strokes and white areas crossed by the eraser. Filling at color boundaries is approximate; if no valid nearby samples are found, the gap remains. **Rellenar bajo los trazos** remains a separate option for the remaining ink. Pending corrections do not change the palette of the last generated result.

## Zones, groups, and drawing policies

In **Trazos**, the **Zonas y grupos** panel is inside the viewer beside the canvas tools. The right sidebar retains **Secuencia de dibujo** and stroke properties, visible while working with zones. The viewer panel scrolls independently; close it with **×** and reopen it using **Zonas y grupos** above the canvas when you need more space. It is also available in focus mode.

In the panel, **Proponer zonas** analyzes the generated result's mask and assigns a primary zone to each complete path. It considers the silhouette, large interior regions, and colors; names are generic and can be changed. The **Silueta exterior** and **Microdetalles** collections select paths by classification. Microdetails must be short and thin; they are not automatically deleted. Use the cleanup icon beside **Microdetalles** to highlight candidates, Shift-click to revise the selection, and choose **Eliminar seleccionados** to remove the selected candidates. You can cancel or undo the operation; at least one stroke must remain.

Enable **Ver zonas** to inspect the proposal. Uncheck **Mostrar capa de color** beside it to see the map more clearly: this hides color only in Trazos, remembers the choice when returning from Color, and preserves the palette, animation, and exports; a new image or project starts with color visible. Select strokes in the same panel and use **Zona principal** to correct membership, or **Zona nueva** to create a zone. **Agrupar / Desagrupar** organizes manual selections. **Pasada** classifies them as main, interior/detail, or microdetail. Manual corrections survive recalculation for the same result. Geometric zones can combine parts you would prefer to separate, and the exterior silhouette can omit paths that also cross the interior. Faces, garments, and objects are not recognized by meaning.

Before applying an ordering policy, you can **drag zones by their dotted handle** to reorder their list, or focus a name and use **Alt + ↑/↓**. The insertion marker shows whether the zone will be placed before or after the target row. Moving a zone preserves members, colors, and the current sequence; click **Por objeto** to make strokes follow the new zone order. The move can be undone, and the order is preserved when saving or recalculating zones for the same result.

Choose an ordering policy in the right sidebar:

- **Manual:** restores the last manual sequence.
- **Por objeto:** completes each zone, with its main strokes before details.
- **Por pasadas:** draws main strokes for all zones, then interiors, and finally microdetails.

These policies change order without modifying curves or reversing directions. Reassigning zones or passes retains the current sequence and warns when an automatic policy needs to be reapplied. Grouping, renaming, or selecting also leaves the order unchanged. Regenerating creates a new stroke proposal and retains the previous result in **Versiones**.

The **Orden pendiente de actualizar** notice in the viewer includes **Actualizar orden** to reapply the active policy. It disappears when applied and returns if you undo the update. With the panel closed, **Zonas y grupos · Pendiente** indicates unapplied changes. In Manual, an explanation and **Aplicar por objeto** let you start ordering by zones without confusing this with a pending update.

## Selecting with the lasso

In **Trazos**, click **Lazo** or press **L** and circle the paths. **Mayor parte dentro** selects a stroke when more than half its length is inside the lasso; **Cualquier parte dentro** includes those it touches. The whole path is always selected. If it crosses several parts of the drawing, choose the most suitable criterion before grouping it.

Choose **Reemplazar**, **Añadir**, or **Restar**; Shift adds and Alt subtracts during the gesture. **Esc** cancels, and **Space** cancels and temporarily activates panning. The lasso works with the current zoom and pan. The provisional selection is not saved in history; creating groups, assigning zones, and applying a policy can be undone.

The project saves zones, memberships, passes, and the manual sequence. Older documents and their versions are migrated when opened. If the mask or settings have pending changes, update the tracing before proposing zones. Analysis uses a grid of up to 320 px and proposes at most 32 zones; the lasso samples curves, so cases very close to 50% may vary slightly.

## Exporting a preview

Under **Exportar → Vista previa · GIF / MP4**, download a GIF or MP4 preview lasting 6, 12, or 20 seconds, with a maximum resolution of 320, 480, or 640 px and an optional hand. It uses Studio's stroke order on a white background. Both formats use the available edited palette and margin when groups were analyzed, otherwise the original color. Without color, they end with the strokes. GIF retains its initial started drawing, color transition and short final pause at 10 frames per second. MP4 includes a final color fade, is recorded in real time, and is available only if the browser supports encoding it; keep the tab active while recording. The selected export duration includes the final color phase. Neither includes shadows or audio. Studio's animation may differ from VideoScribe playback.

In **Reproducción del dibujo**, **Animación de microtrazos** offers **Dibujar con la mano** and **Revelar sin desplazamiento de la mano**. Reveal keeps every stroke and its sequence position; it changes only playback. The setting is shared with preview and export and persists with the project. New projects start with reveal; historical files lacking the option retain conventional drawing without adding that option on untouched save. An explicit saved setting takes precedence. **Animación en proyectos nuevos**, inside Configuración, changes only the local preference for future projects, leaving the current project unchanged. [Playback details and API](animation-playback.md).

If you have just updated Studio and GIF export reports that the server is out of date, save your project and restart the server to load the new backend.

## Layered painting in VideoScribe (experimental)

After generating layers, open **Color → Descargas de color → Pintado por capas** and export the ZIP. It contains two SVGs with embedded PNG images and invisible guides: the first reveals detected ink following the engine's strokes; the second reveals color by region, alternating horizontal and vertical passes. Brush size controls the width of these passes. This is a different export from the usual vector SVGs.

The starting point is 48 px; 64 px can reduce the number of passes, while a smaller brush gives details more time. The effect also depends on the illustration size and the duration chosen in VideoScribe.

In VideoScribe, import `linea-guiada.svg`, duplicate it, and replace the duplicate's image with `color-guiado.svg` in its properties. Both elements then retain the same position and scale. Set the time and hand for each element and play the sequence. Studio's animation does not represent this effect: check it in VideoScribe before using it.

If you change the palette in **Grupos de color**, painting uses the edited simplified color and selected margin; without palette changes it retains the original color. Ink selected in the mask and a minimum 2 px protection margin remain transparent in this second layer, which sits over the first. The margin reduces antialiasing halos but can remove very fine color details. The export attempts to remove white background connected to the edge; open white areas can be mistaken for background, and undetected strokes may remain in the color layer. Invisible anchors that help align layers may introduce extra hand movements. Alignment and coverage depend on the image and VideoScribe version.

## Generation and projects

During generation, a window shows the current stage and a cancel button. Cancellation is requested immediately; a stage already running may take time to stop.

**Máscara** is available when an image is opened and shows selected ink before conversion to strokes. Adjust threshold, ink type, preparation, texture reduction, and pupils there; the preview updates after you stop moving a control and displays an indicator while calculating. Use the mouse wheel over the drawing to zoom around the cursor and **Ajustar** to reset framing. Stroke presets can also change some of these values.

A higher threshold can recover light lines but also include noise. Threshold is not used in magenta mode. With circular pupils, the engine can replace some ink with pupil strokes that do not appear in the mask. Previewing does not regenerate existing layers: click **Generar capas** when satisfied. Save with **Guardar proyecto** and reopen the `.trazo`, including the image, settings, and generated layers.

For an image with magenta lines, select **Máscara → Selección de tinta → Tinta magenta (tonos)** and regenerate. Selection accepts magenta variations without requiring an exact RGB value; the resulting stroke SVG is black by default, and the color layer retains black and gray fills. Reserve magenta hues for strokes: a similar fill can be mistaken for ink, and a different-colored line will not be detected in this mode. Threshold and dark-texture reduction do not apply to magenta selection. Check the mask and color, especially antialiased edges and small details; results depend on the image.

Export downloads a conventional ZIP; extract it to import each layer into the destination tool. VideoScribe may require manual scale and position adjustments; see the [import test](../examples/referencias/videoscribe-caja-comun/README.md).

## Color from a reference

Open **Color** after loading a magenta sketch; tracing does not need to be generated first. In **Colorear desde referencia**, choose a second PNG or JPEG as the chromatic reference. The original sketch remains the project's source. Both inputs are limited to 12 MiB and 4,000,000 pixels for this operation.

Click **Proponer colores** to prepare regions and candidates. In the viewer, compare the sketch, aligned reference, overlay and proposed flat fills. Scale and position controls affect the reference only. Select a region in the drawing or review list, choose a candidate or manual color, then confirm it. **Bloquear** preserves that region's original pixels. White is a valid confirmed color. Tiny regions are retained in a collapsed section.

Alignment supports uniform scale from 0.25 to 4 and translation up to twice the sketch dimensions per axis. It does not correct rotation, perspective or changed anatomy. Automatic normalization requires aspect ratios within 2%. Close the review card to return to the regular Color view, then use **Abrir revisión en el visor** to continue. Escape closes the review and returns keyboard focus; on the canvas it cancels a barrier.

**Confirmar propuestas** confirms the automatic suggestions; ambiguous regions still require individual review. If a surface needs dividing, use **Barrera** and draw across it. Barriers affect only color segmentation and require another proposal; they do not become ink or animated strokes. A notice identifies ineffective barriers.

When every region is confirmed or locked, **Aplicar color al proyecto** creates a derived source, and **Exportar** downloads the composite PNG, transparent fills PNG, fills SVG and report. After applying, use **Actualizar trazado**. The resulting layers then use the same source. Applying preserves the existing stroke edits until you explicitly regenerate. Pending layers cannot be exported.

The sketch, reference, decisions, alignment, barriers and last applied color are saved. Undo and redo cover the color actions. Pixel protection is conservative: all magenta, including faint edges, and pixels outside the permitted white range are retained. This can leave pale halos and visible noise. A reference with altered geometry or textures may need manual corrections; this first version transfers flat colors, not styles or textures.

## Color groups

After generating layers, open **Color** and click **Analizar colores** to prepare the simplified SVG. The detected colors appear in a panel on the right of the viewer, or below the drawing when the viewer is narrow. Select a swatch to change its color; the simplified SVG appears on the canvas when the color layer is visible. Download individual files from **Descargas de color** in the right sidebar. The top menu **Exportar → Resultado editado · ZIP** also includes manual stroke order, direction, and width.

Click a group row to highlight its regions in the drawing; click again to clear the selection. Highlighting is only visible in the preview and is not exported. Each group can be restored individually or all at once. The outline count includes both separate shapes and holes. The algorithm groups similar colors, reassigns small islands to nearby colors, and discards components smaller than six pixels.

To modify specific regions, enable **Seleccionar zonas de color** with the button at the upper left of the viewer and click a region. Hold **Shift** while clicking to add or remove regions from the selection. Choose **Color de la selección** in the editor to change all selected regions. Other regions retain their color; **Restaurar esta zona** or **Restaurar zonas seleccionadas** undoes the corresponding changes. Click the button again to leave selection mode. Individual edits are saved in the project and included in edited downloads, animation, and layered painting. Groups still change all regions of the same color; an individual edit takes priority.

If a margin change removes the point of an edited region, Studio warns you and waits for you to restore the previous margin or reset the edited regions before export. Older projects with unrecognized SVG curves may need color analysis again before individual regions can be selected.

If a connection error occurs during analysis, check that Studio is still open and click **Reintentar análisis**. Magenta ink selection is also used when analyzing groups; magenta reserved for strokes should not be used as fill.

The simplified variant leaves detected ink clear so that color animated after strokes does not cover them. This applies even when **Rellenar bajo los trazos** is enabled for regular color export. It adds a **2 px per edge** protection margin around color, both by the background and by interior strokes. You can choose 0–3 px; Studio recalculates the preview. The margin retains the canvas and does not separate touching color regions, but can erase fine details. Detection is approximate: check overlap and animation in VideoScribe, especially for modified strokes.

Use **Color encima de trazos** to simulate appearance order. In **Color**, download the edited SVG or a rasterized PNG of that SVG with the same canvas and transparency. You can also download the original PNG if included during generation. **Exportar capas originales** downloads the ZIP generated before color edits; it does not contain editor changes. In the same section, **Exportar resultado editado · ZIP** bundles strokes, simplified color in SVG and PNG with the current palette and margin, and shadows if generated. The original ZIP remains available separately. To see margin changes, zoom in or disable **Mostrar trazos**; the panel has its own space when the viewer is wide enough. Animation, GIF and MP4 use edited simplified color when groups have been analyzed. If the margin is updating, wait for it to finish before playing or exporting.

The `.trazo` project saves the simplified result, selected colors, and margin. Regeneration asks for confirmation if colors or the margin were customized, because groups can change. Simplification may lose small details or merge similar colors; check the result and its animation in your VideoScribe version.

## Stroke settings

Studio starts with manual threshold **90**, **black and gray** ink, automatic width, **3 px** simplification, proximity ordering, and original pupils. Shadows, exterior width, and experimental filters are disabled. These are starting values for thick-outlined drawings; reduce simplification or adjust the threshold if details are lost. Opening a `.trazo` restores its saved settings. Studio defaults do not change CLI or library defaults. See the [parameter study](../examples/referencias/estudio-parametros-mapache/README.md).

In **Trazos**, presets provide starting points: **Cartoon limpio**, **Con textura o rayado**, and **Líneas finas**. The last uses ink of all dark hues and less simplification. Manually changing a control displays **Personalizado**; additional controls are under **Avanzado**. Choosing a preset does not generate layers: click **Generar capas** to apply it. The project saves the selected preset and Advanced state; older projects open as Personalizado. Values can be calibrated in `studio/static/stroke-presets.js`.

Under **Trazos → Avanzado → Orden de dibujo**, **Grosor: de grueso a fino** prioritizes main paths by estimated image width, thick to thin, leaving short fragments until last. It reduces jumps within each group and still uses estimated width if a uniform output width is set. This is a geometric approximation: a thick stroke is not necessarily exterior, and a variable-width line may be split; short joins may be completed later in the animation. Circular pupils and shadows retain their separate treatment at the end. Select **Proximidad** to restore the usual order and regenerate after changing the option.

## Workspace

The two sidebars can be collapsed independently; their icons reopen them, and layer generation remains available in the right sidebar. Use **Modo enfoque** to hide them while working or playing the animation. Shortcuts are `[` and `]` for the sidebars, `F` for focus, and `Esc` to leave focus. The browser remembers sidebar state but not focus mode; these preferences are not saved in the project. On narrow screens, the right sidebar starts collapsed on the first visit. Between 601 and 800 px, sidebars share width with the canvas; below that, expanded sidebars appear below the canvas. When the canvas area is narrow, mask settings and the color group editor appear in the independently scrollable right or bottom inspector. The canvas fits available space unless you chose manual zoom; **Ajustar** restores automatic framing.

In **Trazos**, **Fondo** switches the entire area between white and the transparency pattern. Use the mouse wheel over the area to zoom and **Ajustar** to reset framing. Navigate workspaces and tools with Tab and activate them with Enter or Space. V selects, H pans, and B/E activate Add/Remove ink in Máscara; hold Space over the canvas to pan temporarily. During playback, the wheel also controls zoom between 50% and full fit; the hand adapts to the viewer so the forearm stays beyond the lower edge.

## Gray fills

If a dark gray fill appears as a mass of strokes, enable **Reducir rellenos grises y textura oscura** in Máscara and regenerate. The experimental filter attempts to remove large gray regions while retaining darker ink; it can also remove gray lines connected to the fill. Compare **Máscara** and the result before exporting. Alternatively, lower the manual threshold, although this can lose lighter lines. The filter does not modify the color layer.
