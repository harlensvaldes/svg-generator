# Initial Studio audit

The workflow was reviewed with the Julius Caesar example image in Edge on a separate local server. The observations describe tests performed by the team, not a user study. The initial screenshot was taken as implementation began; it shows the observed overlap but should not be treated as a controlled screenshot of the entire previous version.

| Finding | Evidence and effect | Response in this iteration |
| --- | --- | --- |
| The group panel covers part of the drawing. | [Overlaid panel](evidencias-ui-ux/panel-superpuesto.png), at 1440 × 900. | The viewer reserves room for the panel when at least 620 px wide; [result](evidencias-ui-ux/panel-reservado.png). |
| A margin of a few pixels is hard to see. | The change occurs beside the outline and is less visible at fit scale. | The editor explains how to zoom or hide strokes and warns that a larger margin can reduce fine details. |
| The original ZIP and edited downloads have different scopes. | They use separate controls; without a combined download, files must be gathered manually. | Color offers an edited ZIP with strokes, simplified SVG and PNG, and available shadows. The original ZIP remains available. |
| Canvas views did not communicate their selection as accessible tabs. | Identified during HTML and navigation review. | Roles and selection state were added; arrows, Home, and End move between available views. |
| Sidebars covered tabs in an 800 px viewport. | The Resultado tab could not be clicked when the left sidebar was expanded. | Sidebars start below the tabs on narrow screens; clicking was checked with both open. |

In a browser test, layers were generated, colors analyzed, the margin changed to 3 px, and a group changed to `#13aaf5`. The edited ZIP contained that color in SVG and PNG and the PNG retained 1024 × 1536 dimensions; the original ZIP retained its color. The `.trazo` project was saved, both values changed, and reopening restored the saved values. No page errors were recorded during that workflow.

In the first review, sidebars overlapped the canvas on narrow screens. In the second iteration, Edge was used to verify that between 601 and 800 px sidebars share space with the canvas and can be collapsed with the keyboard. The group editor still floats and may cover the drawing; below 601 px sidebars may also overlap when expanded. Screen-reader and VideoScribe tests with the new packages remained pending.

A browser test with a synthetic two-color image verified that the GIF ends with the edited palette, retains the other color, and excludes temporary selection highlighting. Animation preview and GIF use edited color when groups have been analyzed; MP4 contains strokes.
