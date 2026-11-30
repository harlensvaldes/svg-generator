# Strokes tutorial: organizing and drawing the magenta mannequin

This exercise walks through Studio's **Trazos** workspace: selecting paths, reviewing zones, creating groups, ordering the drawing, and checking how the hand draws it. We will use the same figure throughout. Control names below match the Spanish interface.

You can [download the magenta figure](assets/tutorial-trazos/figura-magenta.png) to start from scratch or [open the example project](assets/tutorial-trazos/maniqui-ejemplo.trazo) with **Archivo → Abrir proyecto** to explore the result. The project includes zones, groups, a manual sequence, and two recoverable versions.

The **20 screenshots** come from a real Studio session with this image. Click a screenshot to enlarge it. The settings used here produced **138 strokes and 13 automatic zones**; creating a manual zone brings the total to 14. These numbers help you follow the exercise and may vary with different settings or engine versions.

**The key action:** when you are satisfied with the zones and their order, click **Aplicar por objeto** in the viewer panel or **Por objeto** in the right sidebar. If you subsequently change zones or passes while an automatic policy is active, **Orden pendiente de actualizar** appears with an **Actualizar orden** button. Proposing, selecting, or renaming zones does not itself apply a new sequence.

## 1. Prepare the figure

1. Load `figura-magenta.png` using **Archivo → Abrir imagen**.
2. Open **Máscara**.
3. Under **Selección de tinta**, choose **Tinta magenta (tonos)**.
4. Check that the head, arms, joints, legs, and feet appear. They are shown in black in the mask.
5. Click **Generar capas** and wait for it to finish.

The original illustration retains its magenta lines. The mask indicates which ink becomes paths, and the SVG in this mode uses black strokes. The white inside the figure should not be mistaken for a stroke.

[![Mannequin mask with magenta ink selected and the Generate layers button](assets/tutorial-trazos/01-mascara-magenta.png)](assets/tutorial-trazos/01-mascara-magenta.png)

*Magenta ink selection before generation. Threshold is not used in this mode.*

To reproduce the screenshots, keep the other default settings. If you need to correct ink, first consult the [mask guide](guia-studio.md#correcting-ink-and-ordering-the-drawing). Complete those corrections before organizing strokes.

## 2. Understand the screen

After generation, Studio opens **Trazos**. There are three areas:

| Area | Purpose |
|---|---|
| **Central viewer** | Inspect the drawing, select paths, and use the lasso. |
| **Zonas y grupos**, inside the viewer | Propose zones, correct membership, and create or select sets. It scrolls independently. |
| **Secuencia de dibujo**, on the right | Choose the ordering policy and move paths. The selection's width and direction appear below. |

[![Strokes workspace with the mannequin in the center, Zones and groups in the viewer, and the sequence on the right](assets/tutorial-trazos/02-espacio-trazos.png)](assets/tutorial-trazos/02-espacio-trazos.png)

*Zones and sequence have separate lists and can be viewed at the same time.*

The **×** button closes the viewer panel. **Zonas y grupos** above the canvas reopens it. Closing it does not erase its contents. The mouse wheel scrolls a list when over it and changes zoom over the canvas. **Desplazar**, or **H**, pans the drawing; **Ajustar** restores framing.

### Stroke, zone, group, collection, and sequence

| Concept | Meaning in this figure | Rule |
|---|---|---|
| **Stroke** | A path the hand will follow, such as a head curve or joint detail. | A visible line may consist of several paths. A path can also cross different parts of the figure. |
| **Zone** | A primary set, such as the proposal containing the head. | Each stroke has one primary zone or is **Sin zona**. Assigning another zone changes that membership. |
| **Group** | A named selection, such as “Articulaciones” (Joints). | A stroke can belong to several groups as well as its primary zone. |
| **Collection** | **Silueta exterior** or **Microdetalles**. | A way to access strokes with that classification, not an additional zone or ordering instruction. |
| **Sequence** | The list of paths the hand will draw, from top to bottom. | Each stroke appears once, even if it belongs to several groups. |

A group's strokes can be scattered throughout the sequence. Creating “Articulaciones” does not bring its members together in a drawing block; that happens when you move the selection.

## 3. Propose and review zones

### Get the proposal

1. Open **Zonas y grupos**.
2. Click **Proponer zonas**.
3. Enable **Ver zonas** to see the color map.
4. Browse the list. The number beside a name indicates how many strokes the zone contains.

[![Initial proposal of thirteen geometric zones on the mannequin](assets/tutorial-trazos/03-zonas-propuestas.png)](assets/tutorial-trazos/03-zonas-propuestas.png)

*The proposal distinguishes regions of the figure. Inspection colors do not recolor the illustration and are not exported.*

If the original colors make the map hard to read, uncheck **Mostrar capa de color** beside **Ver zonas**. The map remains visible and only the illustration color in Trazos is hidden; opening Color or playing the animation retains normal color, without changing the project or exports.

The program analyzes shapes, containment, and colors; it does not recognize anatomical names. That is why zones are named “Zona 1”, “Zona 2”, and so on, and some may include parts you would prefer to separate. A path crossing several regions is assigned in full to its predominant region, without splitting its geometry.

### Select and check a zone

Click **Zona 1**. In this reference it contains 14 head paths. Members are highlighted in lilac and their rows are selected in the sequence. Look at the entire drawing to check what is included.

[![Zona 1 selected: its fourteen strokes are highlighted in the head and sequence](assets/tutorial-trazos/04-seleccionar-zona.png)](assets/tutorial-trazos/04-seleccionar-zona.png)

*Selection lets you inspect and edit a set; it does not change its position in the sequence.*

On zone and group rows:

- **Click:** replace the selection with that row's members.
- **Shift + click:** add its members to the selection.
- **Alt + click:** subtract its members.
- **Quitar selección:** clear highlighting without deleting paths.

### Rename

Click the **pencil** for Zona 1, type **Cabeza** (Head), and confirm the dialog. In the current interface, the dialog's confirmation button says **Crear grupo**, even when renaming a zone.

[![The first zone is named Cabeza and retains the same fourteen paths](assets/tutorial-trazos/05-zona-renombrada.png)](assets/tutorial-trazos/05-zona-renombrada.png)

*Renaming helps identify a zone; it changes neither its strokes nor their order.*

### What collections mean

**Silueta exterior** selects paths classified near the outer edge. It may omit a path that combines edge and interior; it does not guarantee a perfectly closed silhouette.

**Microdetalles** gathers paths considered short and thin. It is a selection for review or drawing at a different priority. They are not automatically deleted. In this figure, some small joint centers may be simplified during generation; compare the result with the original if their shape matters.

The collection does not create those lines; it identifies existing paths. Some are disposable fragments and others intentional details. The current interface lets you select them and change their pass, width, or direction; it does not offer a button to selectively delete collection members. **Eliminar trazos cortos** in generation settings is a different filter: it acts by length when regenerating and can remove useful details. Save a version before trying it; do not confuse it with deleting only selected microdetails.

## 4. Correct zones with the lasso

We will create a zone for the **hand and wrist on the right side of the screen**. Left and right in this tutorial always refer to the screen.

1. Close the panel with **×** to clear the drawing.
2. Activate **Lazo** in the viewer toolbar, or press **L** with focus on the canvas.
3. Keep **Reemplazar** and **Mayor parte dentro** selected.
4. Circle the hand and wrist and release the pointer. The lasso closes automatically.

[![Lasso in progress around the mannequin's right hand and wrist](assets/tutorial-trazos/06-lazo-mano.png)](assets/tutorial-trazos/06-lazo-mano.png)

*A provisional selection appears while drawing the lasso. Esc cancels the gesture.*

The two criteria work differently:

| Criterion | When it selects a path |
|---|---|
| **Mayor parte dentro** | More than half its length lies inside the lasso. This is the recommended starting point. |
| **Cualquier parte dentro** | Any part touches or enters the lasso. Useful for long paths, but may include more than expected. |

The whole path is always selected. The lasso does not cut a line where it crosses it. Use **Añadir** to expand the selection and **Restar** to correct it; you can also hold **Shift** or **Alt** during the gesture. For individual corrections, activate **Seleccionar**, or **V**, and Shift-click a path to add or remove it.

### Create a zone or reassign to an existing one

The exercise selected **7 strokes**. Check your selection before continuing: a slightly different lasso may produce a different result.

1. Reopen **Zonas y grupos**.
2. Click **Zona nueva**.
3. Type **Mano y muñeca** (Hand and wrist) and confirm.
4. Check the **Zona principal** selector at the bottom of the panel.

[![New manual Mano y muñeca zone with seven strokes and its membership visible in the panel](assets/tutorial-trazos/07-zona-manual.png)](assets/tutorial-trazos/07-zona-manual.png)

*The selected paths move to this primary zone. There are still the same 138 strokes.*

If the destination zone already exists, choose it directly in **Zona principal**. **Varias zonas** means the selection contains paths with different memberships.

The correction changes which strokes belong to each zone; the color map still represents the automatic proposal's regions. Check membership through selection highlighting. A manually created zone does not draw a new colored region.

An automatic zone can have **0 strokes** after its members are reassigned. This happens to Zona 7 in the example. No ink has been lost: its paths are in another zone. The **×** on a manual zone deletes the set, not its strokes; its members become Sin zona. Automatic zones do not have that button.

**Recalcular zonas** preserves manual corrections and the order of existing zones while working with the same result. Choosing **Sin zona** releases manual membership and allows later analysis to assign it again.

## 5. Create groups and understand overlap

### “Articulaciones” group

We will create a group from the small central paths of **both elbows and both knees**.

1. Close the panel and activate the lasso.
2. Circle the center of one elbow with **Reemplazar**.
3. Hold **Shift** and circle the center of the other elbow.
4. Continue by adding the centers of both knees.
5. Open the panel and click **Agrupar**.
6. Type **Articulaciones** and confirm.

[![Articulaciones group with four paths selected at elbows and knees](assets/tutorial-trazos/08-grupo-articulaciones.png)](assets/tutorial-trazos/08-grupo-articulaciones.png)

*The group contains four strokes from different zones. “Varias zonas” is correct here.*

### “Rodillas” group

Make a new selection with the two knee centers. Click **Agrupar** and name it **Rodillas** (Knees).

[![Articulaciones group with four members and Rodillas group with two, with the knees selected](assets/tutorial-trazos/09-grupos-solapados.png)](assets/tutorial-trazos/09-grupos-solapados.png)

*The two Rodillas strokes also belong to Articulaciones. They have not been duplicated.*

A group is useful for selecting, moving, reversing, or changing the width of a frequently used selection. **Por objeto** uses **primary zones**, not manual groups. To give a set its own block under that policy, assign it a primary zone.

To modify sets:

| Action | Result |
|---|---|
| Group pencil | Renames it. |
| Group **×** | Deletes the entire group but retains its paths. |
| Select strokes and click **Desagrupar** | Removes those strokes from every manual group they belong to. Other members remain. |

For example, ungrouping both knees removes them from both Articulaciones and Rodillas. It does not change their primary zones or delete lines. You can undo the operation.

## 6. Order zones and apply the proposal

### Move zones in their list

Zones have a dotted handle **⠿** on the left. Drag a row by its handle to another zone. The lilac marker indicates whether it will be inserted before or after the target row. To use the keyboard, focus a zone name and press **Alt + ↑** or **Alt + ↓**.

Try moving **Zona 2** above **Cabeza**:

[![Zona 2 placed before Cabeza in the viewer list while the manual sequence remains unchanged](assets/tutorial-trazos/18-reordenar-zonas.png)](assets/tutorial-trazos/18-reordenar-zonas.png)

*The zone order changed. Names are preserved and the sequence has not yet changed.*

You can order both automatic and manual zones. Dragging changes neither their members nor their colors. The order is saved in the project and can be undone.

To continue the example, return **Cabeza** to first place or undo the test. Now choose how to turn that organization into a sequence.

### By object: finish one zone before the next

In Manual, the viewer panel displays **Estás usando orden manual** and the **Aplicar por objeto** button. Click it, or choose **Por objeto** above the sequence on the right. You do not need to select every zone.

[![Por objeto policy applied: the sequence starts with Cabeza paths](assets/tutorial-trazos/10-orden-por-objeto.png)](assets/tutorial-trazos/10-orden-por-objeto.png)

*Cabeza is first in the zone list and its paths appear at the start of the sequence.*

Studio follows zone order from top to bottom. Within each zone it places main strokes, interiors/details, then microdetails, and uses proximity to order paths within those blocks. Sin zona strokes follow the defined zones.

To start with the hand, move **Mano y muñeca** to the top and click **Actualizar orden** in the notice that appears. Renaming a zone does not establish its priority or trigger a pending-order notice.

### Correct a pass and reapply

With **Por objeto** active, select the **Rodillas** group and choose **Principal** under **Pasada** at the bottom of the viewer panel:

[![Knees classified as Principal and the notice to reapply order](assets/tutorial-trazos/11a-cambiar-pasada.png)](assets/tutorial-trazos/11a-cambiar-pasada.png)

*“Orden pendiente de actualizar” explains that the sequence retains the previous order and provides a direct action.*

Changing Pasada changes priority, not width. When you reassign zones, change passes, or reorder zones with an automatic policy applied, the **Orden pendiente de actualizar** notice appears. Click **Actualizar orden**: it uses the active policy, **Por objeto** or **Por pasadas**, and the notice disappears once applied. You can also choose another policy in the right sidebar.

The notice remains while changes are pending. If you close the panel, the button above the canvas says **Zonas y grupos · Pendiente** and the active policy remains marked. Reopen the panel to update. If you undo an update, the notice reappears if unapplied changes are restored. Saving and reopening the project also preserves this state.

### By passes: work by detail level

Click **Por pasadas** to compare:

[![Por pasadas policy applied to the same mannequin, with a different path order](assets/tutorial-trazos/11-orden-por-pasadas.png)](assets/tutorial-trazos/11-orden-por-pasadas.png)

*The figure retains its lines. What changes is when each is drawn.*

This policy first draws **main strokes from all zones**, then **interiors and details**, and finally **microdetails**. Within each pass it also respects zone order.

### Manual: restore your sequence

**Manual** restores the last manual order. Switching between automatic policies does not replace it. If you then move paths with Subir/Bajar or by dragging, the new sequence becomes your manual order.

## 7. Adjust the sequence manually

Read the right-hand list from top to bottom. A row such as **001 Trazo 0021** means path 0021 will be drawn in position 001. The stroke identifier is not its current position.

To start by drawing the four joints in the example:

1. Click **Manual**.
2. In the viewer, select the **Articulaciones** group.
3. Use **Subir** until its four rows are at the top.

[![The four Articulaciones members occupy the first positions of the manual sequence](assets/tutorial-trazos/12-orden-manual-grupo.png)](assets/tutorial-trazos/12-orden-manual-grupo.png)

*The group retains its members and Rodillas still contains the same two strokes.*

You can also drag a sequence row onto another: the selection is placed before the target row. If you drag a selected row with other paths selected, the whole selection moves, retaining relative order. If you drag an unselected row, only that path moves.

Moving several scattered paths brings them together at the destination. You can move an individual group member without ungrouping it; membership is retained. To select several individual paths, use **Shift + click** on their rows or on the drawing.

**Subir / Bajar** are useful for small adjustments and multiple selections. The ↑/↓ arrows also reorder when focus is in the sequence context; inside the zones panel they do not change stroke order. A long list scrolls independently and may offer **Mostrar más trazos**.

## 8. Change width and direction

1. Activate **Seleccionar**, or press **V** with focus on the canvas.
2. Select a path on the head outline or its sequence row.
3. In the properties on the right, change **Grosor del trazo**, for example to **4 px**.
4. Click **Invertir dirección** to try the opposite direction.

[![A selected head path with width 4 px and the Reverse direction option](assets/tutorial-trazos/13-propiedades-trazo.png)](assets/tutorial-trazos/13-propiedades-trazo.png)

*The dot marks the start and the arrow shows the path direction.*

Changing width preserves the centerline; reversing preserves its shape and changes the end where the hand starts. With several strokes selected, both operations apply to the entire selection. **Varios** in the width field indicates different widths.

In this exercise we undo both tests before saving the example. You do not need **Actualizar trazado** to apply manual order, width, or direction changes. Studio does not offer path splitting/joining or free node editing here; for fine retouching you can export the SVG for Inkscape.

## 9. Review how it is drawn

Click **Reproducir** below the viewer. Watch the start and transitions between zones or sets. Move **Avance** to stop at a position in the drawing; a stroke may be partially drawn.

[![Playback paused using Avance: joints appear first, followed by part of the rest of the figure](assets/tutorial-trazos/14-revisar-animacion.png)](assets/tutorial-trazos/14-revisar-animacion.png)

*The partial view helps check manual order. Use the checkbox to show or hide the hand.*

Progress is distributed by path length; it does not directly represent the percentage of completed rows. **At the end of playback, Studio automatically returns to the editing canvas**, preserving zones, selection, order, tool, and framing. To return earlier, click **Trazos**. If you used Avance, playback remains paused at that position until you return to editing or restart it.

[![Automatic return to editing after playback, with Articulaciones still selected](assets/tutorial-trazos/19-regreso-automatico.png)](assets/tutorial-trazos/19-regreso-automatico.png)

*When playback ends you can continue organizing the same selection. There is no need to go through Color to recover the canvas.*

**Exportar animación** prepares a preview; exporting a video is not required to check the sequence.

This panel does not assign an individual duration to each stroke. Studio playback is a local check; for the final VideoScribe result, also check importing in your version.

## 10. Undo, save versions, and continue later

**Deshacer / Rehacer** restores up to 60 manual actions during the session, including groups, membership, and zone or stroke moves. Selecting and closing panels do not add actions. Opening a project or restoring a version starts a new history.

Before experimenting with another order, open **Versiones** and click **Guardar versión actual**:

[![Versiones dialog with two results saved during the exercise](assets/tutorial-trazos/15-versiones.png)](assets/tutorial-trazos/15-versiones.png)

*The example retains a version from before applying policies and another with the final manual sequence.*

You can retain up to five versions with results, corrections, organization, and settings. Clicking a version in the list restores that state. Use a version to return to a complete stage and Undo to step back through recent actions.

To save everything to disk, use **Archivo → Guardar proyecto**.

The file uses the **project name in the header**, followed by `.trazo`. If you call it “Estudio de articulaciones”, it downloads as `Estudio de articulaciones.trazo`, both before and after layer generation. Characters not allowed in the filename are replaced with hyphens. The original image name is retained inside the project.

[![Archivo menu with Abrir imagen, Abrir proyecto, and Guardar proyecto](assets/tutorial-trazos/17-guardar-proyecto.png)](assets/tutorial-trazos/17-guardar-proyecto.png)

The `.trazo` includes the image, generated layers, zones and their order, groups, passes, manual sequence, and versions. Reopen it with **Archivo → Abrir proyecto**. [The prepared project for this exercise](assets/tutorial-trazos/maniqui-ejemplo.trazo) keeps the four Articulaciones paths at the start.

If you change Máscara or generation settings, finish those corrections and update the tracing before proposing zones again. **Actualizar trazado** rebuilds paths and their organization starts from a new result; the previous version lets you recover earlier work. Do not click it to confirm a manual order you already like.

## 11. Export the right result

[![Exportar menu with edited SVG, edited ZIP, SVG for Inkscape, and preview](assets/tutorial-trazos/16-exportar.png)](assets/tutorial-trazos/16-exportar.png)

| Option | What you get |
|---|---|
| **Trazos editados · SVG** | Paths with the current order, width, and direction. |
| **Resultado editado · ZIP** | Edited strokes with available layers; includes color edits when present. |
| **SVG para Inkscape** | A stroke SVG for external retouching. It downloads the file; it does not open Inkscape or reimport changes. |
| **Vista previa · GIF / MP4** | An animation to review or share. See options in the [export guide](guia-studio.md#exporting-a-preview). |
| **Exportar capas originales** | The engine result from before manual edits. |

To use your prepared sequence, choose an **edited export**. Studio's editable sets are retained in the `.trazo`; the SVG uses the path sequence and does not replace the project for continued zone and group organization.

See [Importing layers into VideoScribe](videoscribe.md) to check scale, alignment, and animation at the destination.

## 12. Shortcuts and common questions

| Shortcut | Action |
|---|---|
| **V** | Select tool. |
| **L** | Lasso, in Trazos. |
| **H** | Pan the drawing. |
| **Space** | Temporary panning from the canvas; cancels a lasso in progress. |
| **Esc** | Cancel a lasso in progress. |
| **Shift / Alt during lasso** | Add / subtract paths. |
| **Alt + ↑/↓ on a zone name** | Move that zone in its list. |
| **↑/↓ in the sequence context** | Move selected strokes. |
| **Ctrl+Z** | Undo. |
| **Ctrl+Shift+Z / Ctrl+Y** | Redo. |

Tool shortcuts do not act while you type in a field or have a dialog open. You can always use their buttons.

**The zones look right, but the hand still draws as before.** Use **Aplicar por objeto** if you are in Manual. If **Orden pendiente de actualizar** appears, click **Actualizar orden**. The preview uses the applied sequence until you confirm those changes.

**I moved a group and Manual is now active.** This is expected: moving paths establishes a manual sequence. Reapplying a policy calculates another sequence from zones and passes.

**I have Articulaciones and Rodillas; Por objeto does not draw those groups as blocks.** That policy follows primary zones. Select a group and move it manually, or use a primary zone for that drawing block.

**The lasso selects a line that extends outside the circled area.** The whole path is selected. Review the Mayor parte dentro/Cualquier parte dentro criterion and remove paths you do not want.

**I cannot find my group or a property.** Scroll the Zonas y grupos panel list. Zona principal and Pasada appear when there is a selection; width and direction are in the right sidebar. On small screens you can also scroll the panel contents.

**Proponer/Recalcular zonas is disabled.** Check that generated layers exist, no process is active, and no mask or generation changes are pending. If you open an older project without the mask needed for analysis, save a version and regenerate first.

**The soft color of a region did not change when I reassigned its strokes.** That map represents the geometric proposal. Check current membership by selecting the zone and looking at its highlighted paths.

**I want the same result as the example.** Keep 138 paths, a Cabeza zone, a manual Mano y muñeca zone, Articulaciones with four members and Rodillas with two, and the four Articulaciones members in the first rows. Exact counts can change with settings; the key is to retain the paths and understand what each operation changes.
