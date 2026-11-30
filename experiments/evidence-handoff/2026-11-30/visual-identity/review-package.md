# Identity review package
Base: 962e7add3d5b705e31a27eb0e519551e9416c18d
Working tree: C:\0.-REPOSITORIOS-DESARROLLO\0003. EN DESARROLLO\trazoStudio\.worktrees\visual-identity

 docs/guia-studio.md               |  14 +++-
 studio/static/extras.css          |  72 +++++++++---------
 studio/static/index.html          |  18 +++--
 studio/static/stroke-workspace.js |   2 +
 studio/static/studio-editor.css   | 156 ++++++++++++++++++++------------------
 studio/static/studio-editor.js    |   6 +-
 studio/static/style.css           |   2 +-
 7 files changed, 149 insertions(+), 121 deletions(-)

diff --git a/docs/guia-studio.md b/docs/guia-studio.md
index 124bb03..a872775 100644
--- a/docs/guia-studio.md
+++ b/docs/guia-studio.md
@@ -6,6 +6,18 @@ Para aprender las herramientas con una figura concreta, sigue el [tutorial ilust
 
 **Guardar proyecto** descarga un `.trazo` con el nombre de la cabecera, también si todavía no has generado capas. Puedes cambiarlo allí antes de guardar. El archivo conserva el nombre original de la imagen en su interior.
 
+## Tema claro y oscuro
+
+En la cabecera, usa **Claro / Oscuro** para cambiar la apariencia del estudio. En pantallas pequeñas verás los iconos de sol y luna; sus nombres aparecen al mantener el puntero encima. Con el teclado, enfoca el selector con Tab y cambia de tema con las flechas.
+
+La primera vez, trazoStudio sigue el tema de tu sistema y sus cambios. Una elección explícita se recuerda en este navegador y tiene prioridad sobre el sistema. Si el navegador impide guardar preferencias, puedes cambiar igualmente el tema durante la sesión. Esta preferencia es independiente de los archivos `.trazo` y del historial de edición.
+
+El tema claro usa una mesa marfil y paneles blancos; el oscuro usa superficies petróleo. Ambos comparten acciones naranjas con texto petróleo. El dibujo, la transparencia, los colores de las zonas y los archivos exportados conservan sus colores propios.
+
+![Tema claro: mesa marfil, paneles blancos y zonas junto al dibujo](assets/identidad/tema-claro.png)
+
+![Tema oscuro: paneles petróleo y la misma secuencia de trazos](assets/identidad/tema-oscuro.png)
+
 ## Corregir la tinta y ordenar el dibujo
 
 1. En **Máscara**, elige el tipo de tinta y revisa la detección. **Añadir tinta** y **Quitar tinta**, en la barra junto al lienzo, modifican solo la selección de tinta. Al activar cualquiera de las dos, ajusta **Tamaño** sobre el lienzo con el deslizador o el campo numérico, de **1 a 256 px** del original. El pincel y la goma comparten el tamaño elegido; el control sigue disponible con el panel lateral cerrado. Una pincelada completa cuenta como una acción de historial.
@@ -35,7 +47,7 @@ Activa **Ver zonas** para inspeccionar la propuesta. En ese mismo panel, selecci
 
 En la barra derecha eliges la política de orden:
 
-Antes de aplicarla, puedes **arrastrar las zonas desde el asa de puntos** para ordenar su lista, o enfocar el nombre y usar **Alt + ↑/↓**. Se insertan antes o después de la fila indicada por la marca lila. El movimiento conserva miembros, colores y la secuencia actual; pulsa **Por objeto** para que los trazos sigan el nuevo orden de zonas. Puedes deshacerlo y el orden se conserva al guardar o recalcular zonas del mismo resultado.
+Antes de aplicarla, puedes **arrastrar las zonas desde el asa de puntos** para ordenar su lista, o enfocar el nombre y usar **Alt + ↑/↓**. Se insertan antes o después de la fila indicada por la marca de inserción. El movimiento conserva miembros, colores y la secuencia actual; pulsa **Por objeto** para que los trazos sigan el nuevo orden de zonas. Puedes deshacerlo y el orden se conserva al guardar o recalcular zonas del mismo resultado.
 
 - **Manual:** recupera la última secuencia manual.
 - **Por objeto:** termina cada zona, con sus trazos principales antes de los detalles.
diff --git a/studio/static/extras.css b/studio/static/extras.css
index 39753b2..cfc3107 100644
--- a/studio/static/extras.css
+++ b/studio/static/extras.css
@@ -1,44 +1,44 @@
-.individual-downloads{display:flex;gap:6px;margin-bottom:12px}.individual-downloads button{flex:1;border:1px solid #4a4650;border-radius:5px;padding:8px 3px;background:#2d2b30;color:#d5c1ed;font-size:11px}.individual-downloads button:hover{background:#3b3440}input[type=range]:disabled{opacity:.35;cursor:not-allowed}button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid #d3b6ff;outline-offset:2px}.source-card:hover{border-color:#9a7bc2}.artboard{max-height:none;max-width:none}
+.individual-downloads{display:flex;gap:6px;margin-bottom:12px}.individual-downloads button{flex:1;border:1px solid var(--ui-control-border);border-radius:5px;padding:8px 3px;background:var(--ui-surface);color:var(--ui-text);font-size:11px}.individual-downloads button:hover{background:var(--ui-surface-hover)}input[type=range]:disabled{opacity:.35;cursor:not-allowed}button:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--ui-focus);outline-offset:2px}.source-card:hover{border-color:var(--ui-selection-border)}.artboard{max-height:none;max-width:none}
 
-.color-groups-panel{position:absolute;top:12px;right:12px;z-index:4;width:min(260px,calc(100% - 24px));max-height:calc(100% - 24px);overflow:auto;padding:14px;border:1px solid #53495c;border-radius:8px;background:#252428f2;color:#f0edf4;box-shadow:0 8px 30px #0005;font-size:12px}.color-groups-panel[hidden],.color-groups-panel [hidden]{display:none}.color-groups-panel p{color:#c0b8c5;line-height:1.4;margin:8px 0}.color-groups-panel button,.color-groups-panel select{width:100%;padding:8px;border:1px solid #5a5061;border-radius:5px;background:#39323f;color:#f0edf4}.color-groups-panel button:hover:not(:disabled){background:#4b3d57}.color-groups-panel button:disabled{opacity:.55}.color-groups-panel select{margin-top:5px}.color-groups-overlay{display:flex;align-items:center;gap:6px;margin:10px 0}.color-groups-row{display:flex;align-items:center;gap:7px;padding:5px 0}.color-groups-row input,.color-groups-overlay input{accent-color:#c9a8fb}.color-groups-swatch{width:20px;height:20px;flex:none;border:1px solid #928999;border-radius:3px}#color-groups-list{max-height:220px;overflow:auto;margin-bottom:10px}.canvas-area{position:relative}
+.color-groups-panel{position:absolute;top:12px;right:12px;z-index:4;width:min(260px,calc(100% - 24px));max-height:calc(100% - 24px);overflow:auto;padding:14px;border:1px solid var(--ui-border);border-radius:8px;background:var(--ui-overlay);color:var(--ui-text);box-shadow:0 8px 30px var(--ui-shadow);font-size:12px}.color-groups-panel[hidden],.color-groups-panel [hidden]{display:none}.color-groups-panel p{color:var(--ui-muted);line-height:1.4;margin:8px 0}.color-groups-panel button,.color-groups-panel select{width:100%;padding:8px;border:1px solid var(--ui-control-border);border-radius:5px;background:var(--ui-surface);color:var(--ui-text)}.color-groups-panel button:hover:not(:disabled){background:var(--ui-surface-hover)}.color-groups-panel button:disabled{opacity:.55}.color-groups-panel select{margin-top:5px}.color-groups-overlay{display:flex;align-items:center;gap:6px;margin:10px 0}.color-groups-row{display:flex;align-items:center;gap:7px;padding:5px 0}.color-groups-row input,.color-groups-overlay input{accent-color:var(--ui-accent)}.color-groups-swatch{width:20px;height:20px;flex:none;border:1px solid var(--ui-border);border-radius:3px}#color-groups-list{max-height:220px;overflow:auto;margin-bottom:10px}.canvas-area{position:relative}
 .canvas-toolbar .tabs{min-width:0;overflow-x:auto;scrollbar-width:thin}.canvas-toolbar .tab{flex:none;white-space:nowrap}
-.color-editor-toggle{border:1px solid #62516f;border-radius:5px;padding:5px 9px;color:#e5d3fc;background:#393042;font-size:11px;white-space:nowrap}.color-editor-toggle:hover{background:#4a3b56}.color-editor-toggle[hidden]{display:none}.color-editor-heading{display:flex;align-items:center;justify-content:space-between;gap:8px}.color-groups-panel .color-editor-heading button{width:auto;padding:0 6px;font-size:18px;line-height:1.2}
+.color-editor-toggle{border:1px solid var(--ui-control-border);border-radius:5px;padding:5px 9px;color:var(--ui-text);background:var(--ui-surface);font-size:11px;white-space:nowrap}.color-editor-toggle:hover{background:var(--ui-surface-hover)}.color-editor-toggle[hidden]{display:none}.color-editor-heading{display:flex;align-items:center;justify-content:space-between;gap:8px}.color-groups-panel .color-editor-heading button{width:auto;padding:0 6px;font-size:18px;line-height:1.2}
 .canvas-area.color-editor-docked{box-sizing:border-box;padding-right:284px}
 .canvas-area.color-editor-bottom{padding-bottom:var(--editor-height,0px)}
 .color-editor-bottom .color-groups-panel,.color-editor-bottom .mask-preview-panel{top:auto;right:0;bottom:0;left:0;width:100%;height:min(240px,35%);max-height:none;border-radius:8px 8px 0 0}
 .color-editor-bottom .color-analysis-overlay,.color-editor-bottom .mask-analysis-overlay{bottom:var(--editor-height,0px)}
-.color-downloads #download-edited-zip{background:#c9a8fb;border-color:#c9a8fb;color:#241b32;font-weight:600}
-.color-downloads #download-edited-zip:hover:not(:disabled){background:#dfccff}
-.color-analysis-overlay{position:absolute;inset:0;z-index:3;display:flex;align-items:center;justify-content:center;pointer-events:none}.color-analysis-overlay[hidden],.canvas-area:not(.result-stage) .color-analysis-overlay{display:none}.color-analysis-message{display:flex;flex-direction:column;align-items:center;gap:12px;padding:18px 24px;border:1px solid #62516f;border-radius:8px;background:#252428ed;color:#f0edf4;box-shadow:0 8px 30px #0005;font-size:13px;text-align:center}.color-analysis-message .processing-spinner{width:34px;height:34px}
-.mask-preview-panel{position:absolute;top:12px;right:12px;z-index:4;width:min(260px,calc(100% - 24px));max-height:calc(100% - 24px);overflow:auto;padding:14px;border:1px solid #53495c;border-radius:8px;background:#252428f2;color:#f0edf4;box-shadow:0 8px 30px #0005;font-size:12px}.mask-preview-panel[hidden]{display:none}.mask-preview-panel p{color:#c0b8c5;line-height:1.4;margin:8px 0}.mask-preview-panel label:not(.mask-check){display:flex;justify-content:space-between;margin:12px 0 5px}.mask-preview-panel select{width:100%;padding:8px;border:1px solid #5a5061;border-radius:5px;background:#39323f;color:#f0edf4}.mask-preview-panel input[type=range]{width:100%;accent-color:#c9a8fb}.mask-preview-panel input[type=checkbox]{accent-color:#c9a8fb}.mask-preview-panel .mask-check{display:flex;align-items:center;gap:6px;margin-top:10px}.mask-preview-panel input:disabled{opacity:.5}
+.color-downloads #download-edited-zip{background:var(--ui-accent);border-color:var(--ui-accent);color:var(--ui-on-accent);font-weight:600}
+.color-downloads #download-edited-zip:hover:not(:disabled){background:var(--ui-accent-hover)}
+.color-analysis-overlay{position:absolute;inset:0;z-index:3;display:flex;align-items:center;justify-content:center;pointer-events:none}.color-analysis-overlay[hidden],.canvas-area:not(.result-stage) .color-analysis-overlay{display:none}.color-analysis-message{display:flex;flex-direction:column;align-items:center;gap:12px;padding:18px 24px;border:1px solid var(--ui-border);border-radius:8px;background:var(--ui-overlay);color:var(--ui-text);box-shadow:0 8px 30px var(--ui-shadow);font-size:13px;text-align:center}.color-analysis-message .processing-spinner{width:34px;height:34px}
+.mask-preview-panel{position:absolute;top:12px;right:12px;z-index:4;width:min(260px,calc(100% - 24px));max-height:calc(100% - 24px);overflow:auto;padding:14px;border:1px solid var(--ui-border);border-radius:8px;background:var(--ui-overlay);color:var(--ui-text);box-shadow:0 8px 30px var(--ui-shadow);font-size:12px}.mask-preview-panel[hidden]{display:none}.mask-preview-panel p{color:var(--ui-muted);line-height:1.4;margin:8px 0}.mask-preview-panel label:not(.mask-check){display:flex;justify-content:space-between;margin:12px 0 5px}.mask-preview-panel select{width:100%;padding:8px;border:1px solid var(--ui-control-border);border-radius:5px;background:var(--ui-surface);color:var(--ui-text)}.mask-preview-panel input[type=range]{width:100%;accent-color:var(--ui-accent)}.mask-preview-panel input[type=checkbox]{accent-color:var(--ui-accent)}.mask-preview-panel .mask-check{display:flex;align-items:center;gap:6px;margin-top:10px}.mask-preview-panel input:disabled{opacity:.5}
 .mask-preview-panel [hidden]{display:none}.mask-analysis-overlay{position:absolute;inset:0;z-index:3;display:flex;align-items:center;justify-content:center;pointer-events:none}.mask-analysis-overlay[hidden],.canvas-area:not(.mask-stage) .mask-analysis-overlay{display:none}.mask-analysis-overlay .processing-spinner{width:34px;height:34px}.canvas-area.mask-stage .artboard{transition:none}
 .color-editor-docked .mask-analysis-overlay,.color-editor-docked .color-analysis-overlay{right:284px}
-.color-groups-row{border:1px solid transparent;border-radius:5px;cursor:pointer}.color-groups-row.selected{border-color:#c9a8fb;background:#51415f}.color-groups-panel .color-groups-row .color-groups-info{width:100%;padding:5px 0;border:0;background:transparent;color:inherit;text-align:left;cursor:pointer}.color-groups-panel .color-groups-row .color-groups-info:hover{background:transparent}
-.color-groups-row{display:grid;grid-template-columns:32px minmax(0,1fr) auto;align-items:center;gap:7px}.color-groups-row input[type=color]{width:30px;height:30px;padding:1px;border:1px solid #928999;border-radius:4px;background:transparent;cursor:pointer}.color-groups-row button{width:auto;padding:5px 7px;font-size:11px}.color-groups-row .color-groups-info{min-width:0;overflow-wrap:anywhere}.color-groups-panel #reset-color-groups{margin-top:4px}.color-groups-panel #analyze-color-groups{margin-top:6px}.color-groups-panel .color-groups-overlay{color:#e5ddef}.group-color-above #view-color-groups{z-index:2}.group-color-above #view-strokes{z-index:1}.color-downloads{margin-top:20px;padding-top:16px;border-top:1px solid #3a3a3d}.color-section .color-downloads p{margin:7px 0;color:#b5adb9}.color-downloads button{display:block;width:100%;margin-top:8px;padding:9px;border:1px solid #5a5061;border-radius:5px;background:#39323f;color:#f0edf4;text-align:center;font-size:12px}.color-downloads button:hover:not(:disabled){background:#4b3d57}
-#selected-color-region{margin:10px 0;padding:10px;border:1px solid #8067a2;border-radius:6px}#selected-color-region label{display:block;margin:8px 0 4px}#selected-color-region input[type=color]{width:100%;height:34px;cursor:pointer}#selected-color-region button,#reset-color-regions{margin-top:6px}#color-region-warning{color:#ffce8c}.result-stage.selecting-color-regions .artboard{cursor:crosshair}
+.color-groups-row{border:1px solid transparent;border-radius:5px;cursor:pointer}.color-groups-row.selected{border-color:var(--ui-selection-border);background:var(--ui-selected-bg)}.color-groups-panel .color-groups-row .color-groups-info{width:100%;padding:5px 0;border:0;background:transparent;color:inherit;text-align:left;cursor:pointer}.color-groups-panel .color-groups-row .color-groups-info:hover{background:transparent}
+.color-groups-row{display:grid;grid-template-columns:32px minmax(0,1fr) auto;align-items:center;gap:7px}.color-groups-row input[type=color]{width:30px;height:30px;padding:1px;border:1px solid var(--ui-control-border);border-radius:4px;background:transparent;cursor:pointer}.color-groups-row button{width:auto;padding:5px 7px;font-size:11px}.color-groups-row .color-groups-info{min-width:0;overflow-wrap:anywhere}.color-groups-panel #reset-color-groups{margin-top:4px}.color-groups-panel #analyze-color-groups{margin-top:6px}.color-groups-panel .color-groups-overlay{color:var(--ui-text)}.group-color-above #view-color-groups{z-index:2}.group-color-above #view-strokes{z-index:1}.color-downloads{margin-top:20px;padding-top:16px;border-top:1px solid var(--ui-border)}.color-section .color-downloads p{margin:7px 0;color:var(--ui-muted)}.color-downloads button{display:block;width:100%;margin-top:8px;padding:9px;border:1px solid var(--ui-control-border);border-radius:5px;background:var(--ui-surface);color:var(--ui-text);text-align:center;font-size:12px}.color-downloads button:hover:not(:disabled){background:var(--ui-surface-hover)}
+#selected-color-region{margin:10px 0;padding:10px;border:1px solid var(--ui-selection-border);border-radius:6px}#selected-color-region label{display:block;margin:8px 0 4px}#selected-color-region input[type=color]{width:100%;height:34px;cursor:pointer}#selected-color-region button,#reset-color-regions{margin-top:6px}#color-region-warning{color:var(--ui-warning)}.result-stage.selecting-color-regions .artboard{cursor:crosshair}
 
-.animation-button{border:1px solid #62516f;border-radius:5px;padding:5px 9px;margin-right:8px;color:#e5d3fc;background:#393042;font-size:11px}.animation-button:hover{background:#4a3b56}#view-animation{fill:none;stroke:none}
+.animation-button{border:1px solid var(--ui-control-border);border-radius:5px;padding:5px 9px;margin-right:8px;color:var(--ui-text);background:var(--ui-surface);font-size:11px}.animation-button:hover{background:var(--ui-surface-hover)}#view-animation{fill:none;stroke:none}
 .canvas-area.animation-stage{background:#fff;overflow:hidden}.canvas-area.animation-stage .artboard{box-shadow:none}
 .canvas-area.result-stage{background:#fff}.canvas-area.result-stage.result-checker{background-color:#eee;background-image:linear-gradient(45deg,#d5d5d5 25%,transparent 25%),linear-gradient(-45deg,#d5d5d5 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#d5d5d5 75%),linear-gradient(-45deg,transparent 75%,#d5d5d5 75%);background-size:20px 20px;background-position:0 0,0 10px,10px -10px,-10px 0}.canvas-area.result-stage .artboard{background:transparent;box-shadow:none}
 #animation-color{opacity:0;pointer-events:none}.reveal-animation-color #animation-color{opacity:1;transition:opacity 800ms ease-out}@media(prefers-reduced-motion:reduce){.reveal-animation-color #animation-color{transition:none}}
 
 /* Configuration tabs stay visible while the selected section scrolls. */
 .settings-title{flex:none}
-.settings-tabs{display:flex;flex:none;gap:4px;margin-top:22px;border-bottom:1px solid #3a3a3d}
-.settings-tab{position:relative;flex:1;min-width:0;border:0;background:transparent;color:#a4a1a9;padding:10px 2px 11px;font-size:12px;font-weight:600;white-space:nowrap}
-.settings-tab:hover{color:#f0eaf9}
-.settings-tab[aria-selected="true"]{color:#e5d3ff}
-.settings-tab[aria-selected="true"]::after{content:"";position:absolute;right:8px;bottom:-1px;left:8px;height:2px;border-radius:2px;background:#c4a3f7}
-.settings-content{flex:1 1 auto;min-height:0;overflow-x:hidden;overflow-y:auto;scrollbar-width:thin;scrollbar-color:#55505c transparent}
+.settings-tabs{display:flex;flex:none;gap:4px;margin-top:22px;border-bottom:1px solid var(--ui-border)}
+.settings-tab{position:relative;flex:1;min-width:0;border:0;background:transparent;color:var(--ui-muted);padding:10px 2px 11px;font-size:12px;font-weight:600;white-space:nowrap}
+.settings-tab:hover{color:var(--ui-text)}
+.settings-tab[aria-selected="true"]{color:var(--ui-text)}
+.settings-tab[aria-selected="true"]::after{content:"";position:absolute;right:8px;bottom:-1px;left:8px;height:2px;border-radius:2px;background:var(--ui-surface)}
+.settings-content{flex:1 1 auto;min-height:0;overflow-x:hidden;overflow-y:auto;scrollbar-width:thin;scrollbar-color:var(--ui-scrollbar) transparent}
 .settings-content .setting-section{margin-top:0;border-top:0;padding-top:20px}
 .settings-content input[type="range"]{margin-right:0;margin-left:0}
 .settings-content [role="tabpanel"][hidden]{display:none}
-.advanced-toggle{width:100%;display:flex;align-items:center;justify-content:space-between;margin-top:20px;padding:12px 0;border:0;border-top:1px solid #3a3a3d;background:transparent;color:#e6d8f5;font-size:12px;font-weight:600;text-align:left}.advanced-toggle:hover{color:#fff}.advanced-toggle span{font-size:17px;transition:transform .15s ease}.advanced-toggle[aria-expanded="true"] span{transform:rotate(180deg)}#stroke-advanced[hidden]{display:none}@media(prefers-reduced-motion:reduce){.advanced-toggle span{transition:none}}
+.advanced-toggle{width:100%;display:flex;align-items:center;justify-content:space-between;margin-top:20px;padding:12px 0;border:0;border-top:1px solid var(--ui-border);background:transparent;color:var(--ui-text);font-size:12px;font-weight:600;text-align:left}.advanced-toggle:hover{color:var(--ui-text)}.advanced-toggle span{font-size:17px;transition:transform .15s ease}.advanced-toggle[aria-expanded="true"] span{transform:rotate(180deg)}#stroke-advanced[hidden]{display:none}@media(prefers-reduced-motion:reduce){.advanced-toggle span{transition:none}}
 .settings-bottom{flex:none}
 .project-actions{display:flex;gap:6px;margin-top:14px}
-.project-actions button{flex:1;min-width:0;border:1px solid #48444e;border-radius:5px;background:#2a292e;color:#e2d8ee;font-size:11px;padding:8px 3px}
-.project-actions button:hover:not(:disabled){background:#393240;border-color:#77668a}
-.project-dirty{margin:7px 0 0;color:#d9b67d;font-size:11px}
+.project-actions button{flex:1;min-width:0;border:1px solid var(--ui-control-border);border-radius:5px;background:var(--ui-surface);color:var(--ui-text);font-size:11px;padding:8px 3px}
+.project-actions button:hover:not(:disabled){background:var(--ui-surface-hover);border-color:var(--ui-control-border)}
+.project-dirty{margin:7px 0 0;color:var(--ui-warning);font-size:11px}
 @media(max-width:800px){.settings-content{overflow:visible}.settings-tabs{margin-top:16px}}
 
 .canvas-section{padding:10px 12px 0;min-height:0}
@@ -46,17 +46,17 @@
 .canvas-footer .canvas-status{display:inline-flex;align-items:center;padding:0;margin-right:4px}
 @media(max-width:800px){.canvas-section{padding:10px 10px 0}}
 @media(max-width:470px){.canvas-footer .canvas-status{display:none}}
-.drawing-hand{position:absolute;z-index:3;height:110%;width:auto;max-width:none;transform:translate(-9.06%,-4.66%);pointer-events:none;user-select:none}.hand-controls,.hand-option,.hand-size{display:inline-flex;align-items:center;gap:4px;color:#d2c8dc;white-space:nowrap}.hand-controls{gap:8px;margin-right:8px}.hand-option input,.hand-size input{accent-color:#c8a8fa}.hand-size input{width:65px}.hand-size output{min-width:31px}.canvas-footer{gap:8px;min-height:48px;height:auto;flex-wrap:wrap;padding:6px 0}
-.cancel-button{width:100%;margin-top:8px}.ink-hint{font-size:11px;color:#999a9e;margin:6px 0 0;line-height:1.4}
-.animation-export-dialog{width:min(420px,calc(100vw - 32px));padding:24px;border:1px solid #50465b;border-radius:10px;background:#252428;color:#eee;box-shadow:0 18px 70px #0008}.animation-export-dialog::backdrop{background:#000a}.animation-export-dialog h2{margin:0 0 6px;font-size:18px}.animation-export-dialog p{color:#b4afb9;font-size:12px}.animation-export-dialog>label:not(.check-row){display:block;margin:16px 0 5px;font-size:12px}.animation-export-dialog select{width:100%;padding:9px;border:1px solid #49454d;border-radius:5px;background:#303034;color:#f4f4f4}.animation-export-dialog .check-row{margin-top:16px}.animation-export-dialog progress{width:100%;accent-color:#c9a8fb}.animation-export-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:18px}
+.drawing-hand{position:absolute;z-index:3;height:110%;width:auto;max-width:none;transform:translate(-9.06%,-4.66%);pointer-events:none;user-select:none}.hand-controls,.hand-option,.hand-size{display:inline-flex;align-items:center;gap:4px;color:var(--ui-muted);white-space:nowrap}.hand-controls{gap:8px;margin-right:8px}.hand-option input,.hand-size input{accent-color:var(--ui-accent)}.hand-size input{width:65px}.hand-size output{min-width:31px}.canvas-footer{gap:8px;min-height:48px;height:auto;flex-wrap:wrap;padding:6px 0}
+.cancel-button{width:100%;margin-top:8px}.ink-hint{font-size:11px;color:var(--ui-muted);margin:6px 0 0;line-height:1.4}
+.animation-export-dialog{width:min(420px,calc(100vw - 32px));padding:24px;border:1px solid var(--ui-border);border-radius:10px;background:var(--ui-panel);color:var(--ui-text);box-shadow:0 18px 70px var(--ui-shadow)}.animation-export-dialog::backdrop{background:var(--ui-backdrop)}.animation-export-dialog h2{margin:0 0 6px;font-size:18px}.animation-export-dialog p{color:var(--ui-muted);font-size:12px}.animation-export-dialog>label:not(.check-row){display:block;margin:16px 0 5px;font-size:12px}.animation-export-dialog select{width:100%;padding:9px;border:1px solid var(--ui-control-border);border-radius:5px;background:var(--ui-panel);color:var(--ui-text)}.animation-export-dialog .check-row{margin-top:16px}.animation-export-dialog progress{width:100%;accent-color:var(--ui-accent)}.animation-export-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:18px}
 
-.processing-dialog{width:min(380px,calc(100vw - 40px));padding:34px 30px 28px;border:1px solid #4c4554;border-radius:12px;background:#252428;color:#f0edf4;text-align:center;box-shadow:0 24px 70px #0008;animation:processing-enter 220ms cubic-bezier(.2,0,0,1) both}
-.processing-dialog::backdrop{background:rgba(11,10,14,.72)}
+.processing-dialog{width:min(380px,calc(100vw - 40px));padding:34px 30px 28px;border:1px solid var(--ui-border);border-radius:12px;background:var(--ui-panel);color:var(--ui-text);text-align:center;box-shadow:0 24px 70px var(--ui-shadow);animation:processing-enter 220ms cubic-bezier(.2,0,0,1) both}
+.processing-dialog::backdrop{background:var(--ui-backdrop)}
 .processing-dialog h2{margin:20px 0 8px;font-size:18px;letter-spacing:-.2px}
-.processing-dialog p{margin:0;color:#a9a5af;font-size:13px;line-height:1.5}
-.processing-dialog .processing-stage{margin:18px 0 22px;color:#d4b8fb;font-size:12px;font-weight:600;min-height:18px}
+.processing-dialog p{margin:0;color:var(--ui-muted);font-size:13px;line-height:1.5}
+.processing-dialog .processing-stage{margin:18px 0 22px;color:var(--ui-text);font-size:12px;font-weight:600;min-height:18px}
 .processing-dialog .button{min-width:170px}
-.processing-spinner{width:42px;height:42px;margin:auto;border:3px solid #51475d;border-top-color:#caa9fa;border-radius:50%;animation:processing-spin 900ms linear infinite}
+.processing-spinner{width:42px;height:42px;margin:auto;border:3px solid var(--ui-selection-border);border-top-color:var(--ui-accent);border-radius:50%;animation:processing-spin 900ms linear infinite}
 @keyframes processing-spin{to{transform:rotate(360deg)}}
 @keyframes processing-enter{from{opacity:0;transform:translateY(8px) scale(.98)}to{opacity:1;transform:translateY(0) scale(1)}}
 @media(prefers-reduced-motion:reduce){.processing-dialog,.processing-spinner{animation:none}}
@@ -68,18 +68,18 @@
 .left-panel-content{display:flex;flex:1;min-height:0;flex-direction:column;overflow:auto}
 .settings-panel-content{display:flex;flex:1;min-height:0;flex-direction:column}
 .left-panel-content[hidden],.settings-panel-content[hidden],.side-mini[hidden],.exit-focus[hidden],.side-mini [hidden]{display:none}
-.panel-toggle{position:absolute;top:10px;right:10px;width:28px;height:28px;display:grid;place-items:center;border:1px solid #4c4752;border-radius:5px;color:#e0ceeF;background:#302c34}
-.panel-toggle:hover,.side-mini button:hover{background:#494050;color:#fff}.panel-toggle svg{width:16px;height:16px}.left-panel .panel-toggle svg{transform:rotate(180deg)}
+.panel-toggle{position:absolute;top:10px;right:10px;width:28px;height:28px;display:grid;place-items:center;border:1px solid var(--ui-control-border);border-radius:5px;color:var(--ui-text);background:var(--ui-surface)}
+.panel-toggle:hover,.side-mini button:hover{background:var(--ui-surface-hover);color:var(--ui-text)}.panel-toggle svg{width:16px;height:16px}.left-panel .panel-toggle svg{transform:rotate(180deg)}
 .left-collapsed .left-panel,.right-collapsed .settings-panel{padding:48px 4px 8px}.left-collapsed .left-panel .panel-toggle svg{transform:none}.right-collapsed .settings-panel .panel-toggle svg{transform:rotate(180deg)}
-.side-mini{display:flex;flex-direction:column;align-items:center;gap:8px}.side-mini button{width:36px;min-height:36px;display:grid;place-items:center;border:0;border-radius:5px;background:transparent;color:#d8c8e8;font-size:19px}.side-mini #mini-generate{margin-top:10px;background:#c9a8fb;color:#241b32}.mini-processing{font-size:9px;writing-mode:vertical-rl;color:#e3d2ff}
+.side-mini{display:flex;flex-direction:column;align-items:center;gap:8px}.side-mini button{width:36px;min-height:36px;display:grid;place-items:center;border:0;border-radius:5px;background:transparent;color:var(--ui-text);font-size:19px}.side-mini #mini-generate{margin-top:10px;background:var(--ui-accent);color:var(--ui-on-accent)}.mini-processing{font-size:9px;writing-mode:vertical-rl;color:var(--ui-text)}
 .workspace.focus-mode{grid-template-columns:minmax(0,1fr)}.workspace.focus-mode>.rail,.workspace.focus-mode>.left-panel,.workspace.focus-mode>.settings-panel{display:none}
-.canvas-section{position:relative}.exit-focus{position:absolute;right:25px;top:63px;z-index:3;border:1px solid #756785;border-radius:5px;background:#302b37e8;color:#f2e8ff;padding:7px 10px;font-size:11px}.exit-focus:hover{background:#4a3d57}
-#stroke-advanced>label:not(.check-row){display:flex;justify-content:space-between;font-size:12px;color:#d5d5d6;margin:16px 0 8px}
+.canvas-section{position:relative}.exit-focus{position:absolute;right:25px;top:63px;z-index:3;border:1px solid var(--ui-border);border-radius:5px;background:var(--ui-overlay);color:var(--ui-text);padding:7px 10px;font-size:11px}.exit-focus:hover{background:var(--ui-surface-hover)}
+#stroke-advanced>label:not(.check-row){display:flex;justify-content:space-between;font-size:12px;color:var(--ui-text);margin:16px 0 8px}
 @media(max-width:1100px){.workspace{--rail-width:52px;--left-width:205px;--right-width:255px}.workspace.left-collapsed{--left-width:48px}.workspace.right-collapsed{--right-width:48px}}
 @media(max-width:800px){
  .workspace{display:grid;position:relative;height:calc(100vh - 74px);min-height:480px;grid-template-columns:minmax(0,1fr)}
  .workspace>.canvas-section{grid-column:1;order:initial;height:100%;min-height:0}
- .workspace>.left-panel,.workspace>.settings-panel{position:absolute;top:56px;bottom:0;z-index:4;width:min(255px,80vw);padding:48px 15px 16px;box-shadow:0 0 20px #0008}
+ .workspace>.left-panel,.workspace>.settings-panel{position:absolute;top:56px;bottom:0;z-index:4;width:min(255px,80vw);padding:48px 15px 16px;box-shadow:0 0 20px var(--ui-shadow)}
  .workspace>.left-panel{left:0;border-right:1px solid var(--line)}.workspace>.settings-panel{right:0;border-left:1px solid var(--line)}
  .workspace.left-collapsed>.left-panel,.workspace.right-collapsed>.settings-panel{width:48px;padding:48px 4px 8px}
  .settings-content{overflow-y:auto}.layer-list{display:flex}
@@ -110,4 +110,4 @@
 }
 @media(prefers-reduced-motion:reduce){.workspace{transition:none}}
 
-.region-selection-toggle{position:absolute;top:12px;left:12px;z-index:4;display:grid;place-items:center;width:38px;height:38px;padding:0;border:1px solid #62516f;border-radius:6px;background:#252428ed;color:#e5d3fc;box-shadow:0 4px 16px #0004}.region-selection-toggle[hidden]{display:none}.region-selection-toggle:hover:not(:disabled){background:#4a3b56}.region-selection-toggle[aria-pressed=true]{background:#6b4e85;border-color:#d3b6ff;color:#fff}.region-selection-toggle:focus-visible{outline:2px solid #d3b6ff;outline-offset:3px}
+.region-selection-toggle{position:absolute;top:12px;left:12px;z-index:4;display:grid;place-items:center;width:38px;height:38px;padding:0;border:1px solid var(--ui-control-border);border-radius:6px;background:var(--ui-overlay);color:var(--ui-text);box-shadow:0 4px 16px var(--ui-shadow)}.region-selection-toggle[hidden]{display:none}.region-selection-toggle:hover:not(:disabled){background:var(--ui-surface-hover)}.region-selection-toggle[aria-pressed=true]{background:var(--ui-selected-bg);border-color:var(--ui-selection-border);color:var(--ui-text)}.region-selection-toggle:focus-visible{outline:2px solid var(--ui-focus);outline-offset:3px}
diff --git a/studio/static/index.html b/studio/static/index.html
index e4aadb0..b982a07 100644
--- a/studio/static/index.html
+++ b/studio/static/index.html
@@ -2,10 +2,12 @@
 <html lang="es">
 <head>
   <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
+  <script src="/static/studio-theme.js?v=1"></script>
   <title>Trazo Studio — tu dibujo, en movimiento</title>
-  <link rel="icon" type="image/svg+xml" href="/static/favicon.svg">
-  <link rel="stylesheet" href="/static/style.css"><link rel="stylesheet" href="/static/extras.css?v=20261129-region-selection-2">
-  <link rel="stylesheet" href="/static/studio-editor.css?v=7">
+  <link rel="icon" type="image/svg+xml" href="/static/brand/logo-symbol.svg">
+  <link rel="stylesheet" href="/static/theme.css?v=1">
+  <link rel="stylesheet" href="/static/style.css?v=20261130-identity"><link rel="stylesheet" href="/static/extras.css?v=20261130-identity">
+  <link rel="stylesheet" href="/static/studio-editor.css?v=20261130-identity">
 </head>
 <body>
 <svg class="icons" xmlns="http://www.w3.org/2000/svg">
@@ -22,11 +24,13 @@
  <symbol id="i-spark" viewBox="0 0 24 24"><path d="m12 2 2.5 7.5L22 12l-7.5 2.5L12 22l-2.5-7.5L2 12l7.5-2.5L12 2Z"/></symbol>
  <symbol id="i-brand" viewBox="0 0 24 24"><path d="M3 19c1.5 1.2 3.2 1.3 4.7.2l4.3-3.1"/><path d="m12 16 1-4 6.1-6.1 3 3L16 15l-4 1Z"/><path d="m17.5 7.5 3 3"/></symbol>
  <symbol id="i-focus" viewBox="0 0 24 24"><path d="M4 9V4h5m6 0h5v5M20 15v5h-5M9 20H4v-5"/></symbol>
+ <symbol id="i-sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.4 1.4m11.2 11.2L19 19M5 19l1.4-1.4M17.6 6.4 19 5"/></symbol>
+ <symbol id="i-moon" viewBox="0 0 24 24"><path d="M20.8 13A9 9 0 0 1 11 3.2 9 9 0 1 0 20.8 13Z"/></symbol>
 </svg>
 <header class="topbar">
- <div class="brand"><div class="brand-mark"><svg aria-hidden="true"><use href="#i-brand"/></svg></div><div><strong>trazo<span>studio</span></strong><small>EL ESTUDIO DE TU DIBUJO</small></div></div>
+ <div class="brand"><img class="brand-logo" src="/static/brand/logo-symbol.svg" alt="trazoStudio" width="42" height="42"><span class="brand-name" aria-hidden="true">trazoStudio</span></div>
  <div class="top-divider"></div><div class="project"><span>ESPACIO DE TRABAJO</span><strong id="project-name">Sin título</strong></div>
- <div class="top-actions"><span class="local-label"><span></span> Estudio local</span><button class="button ghost" id="focus-mode" type="button" title="Modo enfoque (F)" aria-label="Modo enfoque (F)" aria-pressed="false"><svg><use href="#i-focus"/></svg>Modo enfoque</button><button class="button ghost" id="open-top"><svg><use href="#i-upload"/></svg>Abrir imagen</button><button class="button export" id="download-all" disabled><svg><use href="#i-download"/></svg>Exportar capas originales</button></div>
+ <div class="top-actions"><span class="local-label"><span></span> Estudio local</span><div class="theme-switch" role="group" aria-label="Tema de la interfaz"><button type="button" class="theme-choice" data-theme-choice="light" aria-label="Tema claro" aria-pressed="false" title="Tema claro"><svg aria-hidden="true"><use href="#i-sun"/></svg><span class="theme-choice-label">Claro</span></button><button type="button" class="theme-choice" data-theme-choice="dark" aria-label="Tema oscuro" aria-pressed="false" title="Tema oscuro"><svg aria-hidden="true"><use href="#i-moon"/></svg><span class="theme-choice-label">Oscuro</span></button></div><button class="button ghost" id="focus-mode" type="button" title="Modo enfoque (F)" aria-label="Modo enfoque (F)" aria-pressed="false"><svg><use href="#i-focus"/></svg>Modo enfoque</button><button class="button ghost" id="open-top"><svg><use href="#i-upload"/></svg>Abrir imagen</button><button class="button export" id="download-all" disabled><svg><use href="#i-download"/></svg>Exportar capas originales</button></div>
 </header>
 <main class="workspace">
  <aside class="rail" aria-label="Herramientas"><button class="rail-button active" title="Estudio" aria-label="Estudio"><svg><use href="#i-layers"/></svg></button><button class="rail-button" id="open-rail" title="Abrir imagen" aria-label="Abrir imagen"><svg><use href="#i-image"/></svg></button><div class="rail-bottom"><span class="rail-dot">?</span></div></aside>
@@ -144,9 +148,9 @@
 <script src="/static/editor-document.js?v=3" defer></script>
 <script src="/static/stroke-selection.js?v=1" defer></script>
 <script src="/static/stroke-lasso.js?v=1" defer></script>
-<script src="/static/stroke-workspace.js?v=4" defer></script>
+<script src="/static/stroke-workspace.js?v=5" defer></script>
 <script src="/static/mask-raster.js?v=2" defer></script>
 <script src="/static/app.js?v=20261130-project-name-3" defer></script>
-<script src="/static/studio-editor.js?v=11" defer></script>
+<script src="/static/studio-editor.js?v=20261130-identity" defer></script>
 <script src="/static/animation-export.js?v=6" defer></script>
 </body></html>
diff --git a/studio/static/stroke-workspace.js b/studio/static/stroke-workspace.js
index dab3210..d0db731 100644
--- a/studio/static/stroke-workspace.js
+++ b/studio/static/stroke-workspace.js
@@ -156,6 +156,8 @@
       if(!$('#editor-show-zones').checked||o.mode()!=='traces'||!o.interactive())return;
       const doc=o.document();if(!doc.zoneGrid)return;
       const group=document.createElementNS(ns,'g');group.setAttribute('class','editor-zone-overlay');group.setAttribute('pointer-events','none');
+      // Zone tint is a viewing aid; never inherit the icon SVG stroke from the interface.
+      group.setAttribute('stroke','none');
       doc.zones.forEach(zone=>{if(!zone.path)return;const path=document.createElementNS(ns,'path');path.setAttribute('d',zone.path);path.setAttribute('transform',`scale(${doc.width/doc.zoneGrid.width} ${doc.height/doc.zoneGrid.height})`);path.setAttribute('fill',zoneColor(zone.id));path.setAttribute('fill-opacity','.14');path.setAttribute('fill-rule','evenodd');group.append(path);});o.surface.prepend(group);
     }
     return {renderControls,renderOverlay,geometry,analyze,reset,cancelLasso:lasso.cancel,isLassoActive:lasso.isActive};
diff --git a/studio/static/studio-editor.css b/studio/static/studio-editor.css
index dfa508a..1eb57dd 100644
--- a/studio/static/studio-editor.css
+++ b/studio/static/studio-editor.css
@@ -1,5 +1,5 @@
-/* A quiet workbench: graphite surfaces, lilac interaction, white artwork. */
-.manual-studio{--editor-accent:#c8a8fa;--editor-border:#3b3c41;--editor-muted:#b0b2b8;font-size:14px}
+/* A quiet workbench: themed chrome, unchanged artwork. */
+.manual-studio{--editor-accent:var(--ui-accent);--editor-border:var(--ui-border);--editor-muted:var(--ui-muted);font-size:14px}
 .manual-studio button,.manual-studio input,.manual-studio select{font:inherit}
 .manual-studio button:disabled{opacity:.4;cursor:not-allowed}
 .manual-studio [hidden]{display:none!important}
@@ -7,80 +7,80 @@
 .manual-studio .brand{min-width:135px}.manual-studio .brand small,.manual-studio .eyebrow,.manual-studio .project>span{display:none}
 .manual-studio .brand-mark{width:30px;height:30px}.manual-studio .brand strong{font-size:21px}
 .manual-studio .project{min-width:110px;max-width:280px}.manual-studio #project-name{display:block;min-width:90px;max-width:280px;padding:5px 7px;font-size:14px;border:1px solid transparent;border-radius:5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
-.manual-studio #project-name:hover{border-color:var(--editor-border)}.manual-studio #project-name:focus{outline:2px solid var(--editor-accent);white-space:normal}
+.manual-studio #project-name:hover{border-color:var(--editor-border)}.manual-studio #project-name:focus{outline:2px solid var(--ui-focus);white-space:normal}
 .manual-studio .project-dirty{font-size:11px;margin:1px 7px 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 .manual-studio .top-actions{gap:10px;margin-left:auto}.manual-studio .local-label{font-size:12px}.manual-studio .top-divider{height:26px}
 .editor-history-actions{display:flex;border:1px solid var(--editor-border);border-radius:6px;overflow:hidden;flex:none}
-.editor-history-actions button{border:0;border-radius:0;font-size:23px;line-height:1;padding:6px 11px;background:#292a2c;color:#eee}
+.editor-history-actions button{border:0;border-radius:0;font-size:23px;line-height:1;padding:6px 11px;background:var(--ui-surface);color:var(--ui-text)}
 .editor-history-actions button+button{border-left:1px solid var(--editor-border)}
 .editor-menu{position:relative;flex:none;font-size:13px}.editor-menu summary{list-style:none;cursor:pointer;padding:9px 12px;border-radius:6px;white-space:nowrap}.editor-menu summary::-webkit-details-marker{display:none}
-.editor-menu summary:hover,.editor-menu[open]>summary{background:#353139}.editor-export-menu>summary{background:var(--editor-accent);color:#20182b;font-weight:600}
-.editor-menu-items{position:absolute;top:calc(100% + 8px);left:0;z-index:20;min-width:230px;padding:7px;border:1px solid #53505b;border-radius:8px;background:#27272b;box-shadow:0 12px 35px #0007}
-.editor-export-menu .editor-menu-items{left:auto;right:0}.editor-menu-items button{display:flex;align-items:center;text-align:left;width:100%;border:0;border-radius:4px;padding:10px 12px;background:transparent;color:#ededed;cursor:pointer;white-space:nowrap;font-size:13px}
-.editor-menu-items button:hover:not(:disabled){background:#3b3347}.editor-menu-items svg{width:16px;height:16px;margin-right:8px;fill:none;stroke:currentColor}
+.editor-menu summary:hover,.editor-menu[open]>summary{background:var(--ui-surface-hover)}.editor-export-menu>summary{background:var(--editor-accent);color:var(--ui-on-accent);font-weight:600}.editor-export-menu>summary:hover,.editor-export-menu[open]>summary{background:var(--ui-accent-hover)}
+.editor-menu-items{position:absolute;top:calc(100% + 8px);left:0;z-index:20;min-width:230px;padding:7px;border:1px solid var(--ui-border);border-radius:8px;background:var(--ui-panel);box-shadow:0 12px 35px var(--ui-shadow)}
+.editor-export-menu .editor-menu-items{left:auto;right:0}.editor-menu-items button{display:flex;align-items:center;text-align:left;width:100%;border:0;border-radius:4px;padding:10px 12px;background:transparent;color:var(--ui-text);cursor:pointer;white-space:nowrap;font-size:13px}
+.editor-menu-items button:hover:not(:disabled){background:var(--ui-surface-hover)}.editor-menu-items svg{width:16px;height:16px;margin-right:8px;fill:none;stroke:currentColor}
 .editor-menu-items hr{border:0;border-top:1px solid var(--editor-border);margin:6px}.editor-menu-items>span{display:block;padding:7px 12px;color:var(--editor-muted);font-size:12px}
 .manual-studio .workspace{height:calc(100dvh - 64px);--rail-width:0px;--left-width:224px;--right-width:300px;grid-template-columns:var(--left-width) minmax(0,1fr) var(--right-width)}
 .manual-studio .workspace>.left-panel{grid-column:1;grid-row:1}.manual-studio .workspace>.canvas-section{grid-column:2;grid-row:1}.manual-studio .workspace>.settings-panel{grid-column:3;grid-row:1}
 .manual-studio .workspace.focus-mode>.canvas-section{grid-column:1}
 .manual-studio .rail{display:none}.manual-studio .workspace.left-collapsed{--left-width:44px}.manual-studio .workspace.right-collapsed{--right-width:44px}
 .manual-studio .workspace.focus-mode{grid-template-columns:minmax(0,1fr)}
-.manual-studio .left-panel,.manual-studio .settings-panel{padding:42px 18px 12px;background:#202123}
+.manual-studio .left-panel,.manual-studio .settings-panel{padding:42px 18px 12px;background:var(--ui-panel)}
 .manual-studio .panel-heading h2{font-size:15px;margin:0}.manual-studio .panel-heading p{font-size:12px;color:var(--editor-muted);margin-top:5px}
 .manual-studio .source-card{margin-top:17px}.manual-studio .project-actions:empty{display:none}.manual-studio .panel-rule{margin:22px 0}
 .manual-studio .layer{padding:11px 9px;border-radius:6px}.manual-studio .layer strong{font-size:13px}.manual-studio .layer span{font-size:12px}
 .manual-studio .canvas-section{padding:10px 12px 0;min-width:0;overflow:hidden;gap:0}
-.manual-studio .canvas-toolbar{min-height:47px;padding:0 12px;border:1px solid var(--editor-border);border-radius:8px 8px 0 0;background:#232426;gap:10px}
-.editor-modes{display:flex;align-self:stretch;gap:4px}.editor-modes button{border:0;border-bottom:2px solid transparent;background:transparent;color:#aeb0b7;padding:12px 15px;cursor:pointer;font-size:13px}
-.editor-modes button[aria-pressed=true]{color:#f4eaff;border-bottom-color:var(--editor-accent)}
+.manual-studio .canvas-toolbar{min-height:47px;padding:0 12px;border:1px solid var(--editor-border);border-radius:8px 8px 0 0;background:var(--ui-panel);gap:10px}
+.editor-modes{display:flex;align-self:stretch;gap:4px}.editor-modes button{border:0;border-bottom:2px solid transparent;background:transparent;color:var(--ui-muted);padding:12px 15px;cursor:pointer;font-size:13px}
+.editor-modes button[aria-pressed=true]{color:var(--ui-text);border-bottom-color:var(--ui-selection-border)}
 .manual-studio .toolbar-right{font-size:11px}.manual-studio #toggle-color-editor{display:none!important}
-.editor-comparison{display:flex;align-items:center;gap:14px;flex:none;min-height:41px;padding:7px 13px;background:#252628;border:1px solid var(--editor-border);border-top:0;font-size:12px;flex-wrap:wrap}
+.editor-comparison{display:flex;align-items:center;gap:14px;flex:none;min-height:41px;padding:7px 13px;background:var(--ui-panel);border:1px solid var(--editor-border);border-top:0;font-size:12px;flex-wrap:wrap}
 .editor-comparison label{display:flex;align-items:center;gap:7px;white-space:nowrap}.editor-comparison input[type=checkbox]{accent-color:var(--editor-accent)}
-.editor-comparison button{padding:4px 7px;border:1px solid #4c4b52;border-radius:4px;background:transparent;color:#ddd;font-size:12px;cursor:pointer}.editor-comparison button[aria-pressed=true]{border-color:var(--editor-accent);color:var(--editor-accent)}
+.editor-comparison button{padding:4px 7px;border:1px solid var(--ui-control-border);border-radius:4px;background:transparent;color:var(--ui-text);font-size:12px;cursor:pointer}.editor-comparison button[aria-pressed=true]{border-color:var(--ui-selection-border);color:var(--ui-accent-ink)}
 .editor-opacity input{width:65px;accent-color:var(--editor-accent)}.editor-opacity output{min-width:29px;color:var(--editor-muted)}
-#editor-pending{margin-left:auto;color:#a7c4b0;font-size:11px}#editor-pending.pending{color:#f4cc8a}
-.manual-studio .canvas-area{flex:1 1 auto;min-height:180px;border:1px solid var(--editor-border);border-top:0;background:#303133;padding:0;overflow:hidden}
-.manual-studio .canvas-area.result-stage{background:#303133}.manual-studio .canvas-area.result-checker{background:#303133;background-image:none}
-.manual-studio .artboard{flex:none;background:white;box-shadow:0 8px 35px #0003;transition:none;touch-action:none}
+#editor-pending{margin-left:auto;color:var(--ui-success);font-size:11px}#editor-pending.pending{color:var(--ui-warning)}
+.manual-studio .canvas-area{flex:1 1 auto;min-height:180px;border:1px solid var(--editor-border);border-top:0;background:var(--ui-bg);padding:0;overflow:hidden}
+.manual-studio .canvas-area.result-stage{background:var(--ui-bg)}.manual-studio .canvas-area.result-checker{background:var(--ui-bg);background-image:none}
+.manual-studio .artboard{flex:none;background:white;box-shadow:0 8px 35px var(--ui-shadow);transition:none;touch-action:none}
 .manual-studio .artboard.checker{background-color:#fff;background-image:linear-gradient(45deg,#ececec 25%,transparent 25%),linear-gradient(-45deg,#ececec 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#ececec 75%),linear-gradient(-45deg,transparent 75%,#ececec 75%);background-size:16px 16px;background-position:0 0,0 8px,8px -8px,-8px 0}
 #editor-reference{z-index:0;pointer-events:none}#editor-mask-canvas{z-index:2;touch-action:none}#editor-stroke-canvas{overflow:visible;touch-action:none}
-.editor-tools{position:absolute;top:14px;left:12px;z-index:6;display:flex;flex-direction:column;gap:4px;padding:5px;border:1px solid #55515e;border-radius:8px;background:#242329ee;box-shadow:0 4px 12px #0003}
-.editor-tools button{width:33px;height:34px;padding:7px;background:transparent;color:#ccc;border:1px solid transparent;border-radius:5px;cursor:pointer}
-.editor-tools button[aria-pressed=true]{background:#463653;color:#e2c9ff;border-color:#765993}.editor-tools button:hover{background:#3c3544}.editor-tools svg{display:block;width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
+.editor-tools{position:absolute;top:14px;left:12px;z-index:6;display:flex;flex-direction:column;gap:4px;padding:5px;border:1px solid var(--ui-border);border-radius:8px;background:var(--ui-overlay);box-shadow:0 4px 12px var(--ui-shadow)}
+.editor-tools button{width:33px;height:34px;padding:7px;background:transparent;color:var(--ui-text);border:1px solid transparent;border-radius:5px;cursor:pointer}
+.editor-tools button[aria-pressed=true]{background:var(--ui-selected-bg);color:var(--ui-text);border-color:var(--ui-selection-border)}.editor-tools button:hover{background:var(--ui-surface-hover)}.editor-tools svg{display:block;width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
 .editor-painting #editor-mask-canvas{cursor:none}.editor-panning,.editor-panning .artboard{cursor:grab}.editor-panning:active{cursor:grabbing}
 .editor-brush-cursor{position:fixed;pointer-events:none;z-index:40;border:1px solid #171819;border-radius:50%;box-shadow:0 0 0 1px #fff;transform:translate(-50%,-50%)}
-.manual-studio .canvas-footer{min-height:38px;padding:7px 0;font-size:11px;gap:8px}.manual-studio .footer-dot{display:none}.manual-studio #footer-text{color:#b5b5b9}.manual-studio .canvas-footer>span{min-width:0}
-.editor-sequence{display:flex;flex-direction:column;flex:none;border:1px solid var(--editor-border);border-top:0;background:#222325;max-height:40%;min-height:42px;overflow:hidden}
+.manual-studio .canvas-footer{min-height:38px;padding:7px 0;font-size:11px;gap:8px}.manual-studio .footer-dot{display:none}.manual-studio #footer-text{color:var(--ui-muted)}.manual-studio .canvas-footer>span{min-width:0}
+.editor-sequence{display:flex;flex-direction:column;flex:none;border:1px solid var(--editor-border);border-top:0;background:var(--ui-panel);max-height:40%;min-height:42px;overflow:hidden}
 #editor-sequence-body{display:flex;flex-direction:column;min-height:0;overflow:hidden;flex:1 1 auto}
-.editor-sequence-header{display:flex;flex:none;align-items:center;gap:10px;min-height:41px;padding:7px 11px;border-bottom:1px solid #34353a}
-.editor-sequence-header button{border:0;background:transparent;color:#ddd;font-size:12px;cursor:pointer;padding:4px}.editor-sequence-header strong{font-weight:600}.editor-sequence-header #editor-play{margin-left:auto;color:#e0c8ff;white-space:nowrap}
-#editor-sequence-count{color:#aeb0b7;font-size:11px}.editor-sequence-actions{display:flex;gap:6px;align-items:center;padding:8px 10px;flex-wrap:wrap}
-.editor-sequence-actions button,.editor-properties button,.editor-dialog button{border:1px solid #4a4652;border-radius:5px;background:#2e2c33;color:#e2d8ef;padding:7px 9px;font-size:12px;cursor:pointer}
-.editor-sequence-actions button:hover:not(:disabled),.editor-properties button:hover,.editor-dialog button:hover{background:#44374f}
-.editor-seek{display:flex;align-items:center;gap:8px;color:#b4b5bd;font-size:11px;margin-left:auto}.editor-seek input{width:100px;accent-color:var(--editor-accent)}
-#editor-sequence-list{max-height:140px;min-height:0;flex:1 1 auto;overflow:auto;padding:0 10px 9px;scrollbar-width:thin;scrollbar-color:#5c5268 transparent}
-.editor-sequence-row{border:1px solid transparent;border-radius:4px;margin:1px 0;cursor:grab}.editor-sequence-row button{display:block;width:100%;text-align:left;background:transparent;border:0;border-radius:3px;padding:6px 10px;color:#bcbec6;font-size:12px;cursor:pointer}
-.editor-sequence-row:hover{background:#2d2b32}.editor-sequence-row.selected{background:#3b3047;border-color:#79618d}.editor-sequence-row.selected button{color:#f0dfff}.editor-sequence-row.drop-before{border-top:2px solid var(--editor-accent)}
-.editor-sequence-group{padding:2px 0}.editor-sequence-group>summary{padding:6px 9px;color:#e2d4ee;cursor:grab;font-size:12px}.editor-sequence-group .editor-sequence-row{margin-left:16px}.editor-select-group,.editor-show-more{background:transparent;border:0;color:var(--editor-accent);cursor:pointer;font-size:11px;padding:4px 12px}.editor-empty{color:#aaa9b2;font-size:12px;margin:8px 6px}
+.editor-sequence-header{display:flex;flex:none;align-items:center;gap:10px;min-height:41px;padding:7px 11px;border-bottom:1px solid var(--ui-border)}
+.editor-sequence-header button{border:0;background:transparent;color:var(--ui-text);font-size:12px;cursor:pointer;padding:4px}.editor-sequence-header strong{font-weight:600}.editor-sequence-header #editor-play{margin-left:auto;color:var(--ui-accent-ink);white-space:nowrap}
+#editor-sequence-count{color:var(--ui-muted);font-size:11px}.editor-sequence-actions{display:flex;gap:6px;align-items:center;padding:8px 10px;flex-wrap:wrap}
+.editor-sequence-actions button,.editor-properties button,.editor-dialog button{border:1px solid var(--ui-control-border);border-radius:5px;background:var(--ui-panel);color:var(--ui-text);padding:7px 9px;font-size:12px;cursor:pointer}
+.editor-sequence-actions button:hover:not(:disabled),.editor-properties button:hover,.editor-dialog button:hover{background:var(--ui-surface-hover)}
+.editor-seek{display:flex;align-items:center;gap:8px;color:var(--ui-muted);font-size:11px;margin-left:auto}.editor-seek input{width:100px;accent-color:var(--editor-accent)}
+#editor-sequence-list{max-height:140px;min-height:0;flex:1 1 auto;overflow:auto;padding:0 10px 9px;scrollbar-width:thin;scrollbar-color:var(--ui-scrollbar) transparent}
+.editor-sequence-row{border:1px solid transparent;border-radius:4px;margin:1px 0;cursor:grab}.editor-sequence-row button{display:block;width:100%;text-align:left;background:transparent;border:0;border-radius:3px;padding:6px 10px;color:var(--ui-muted);font-size:12px;cursor:pointer}
+.editor-sequence-row:hover{background:var(--ui-surface-hover)}.editor-sequence-row.selected{background:var(--ui-selected-bg);border-color:var(--ui-selection-border)}.editor-sequence-row.selected button{color:var(--ui-text)}.editor-sequence-row.drop-before{border-top:2px solid var(--ui-focus)}
+.editor-sequence-group{padding:2px 0}.editor-sequence-group>summary{padding:6px 9px;color:var(--ui-text);cursor:grab;font-size:12px}.editor-sequence-group .editor-sequence-row{margin-left:16px}.editor-select-group,.editor-show-more{background:transparent;border:0;color:var(--ui-accent-ink);cursor:pointer;font-size:11px;padding:4px 12px}.editor-empty{color:var(--ui-muted);font-size:12px;margin:8px 6px}
 .manual-studio .settings-content{padding-right:3px}.manual-studio .settings-title{margin-bottom:18px}.manual-studio .settings-bottom{padding-top:14px}.manual-studio .settings-bottom>.individual-downloads{display:none}
 .manual-studio .settings-bottom>.button{font-size:13px}.manual-studio .settings-bottom p{font-size:11px}
 .manual-studio .mask-preview-panel,.manual-studio .color-groups-panel{position:static;width:auto;max-height:none;height:auto;overflow:visible;border:0;border-radius:0;padding:0;background:transparent;box-shadow:none;margin-bottom:20px;font-size:13px}
 .manual-studio .mask-preview-panel label,.manual-studio .mask-preview-panel select,.manual-studio .color-groups-panel label,.manual-studio .color-groups-panel select{font-size:13px}
-.manual-studio .mask-preview-panel p,.manual-studio .color-groups-panel p{font-size:12px;color:#b7b3bf;line-height:1.5}
+.manual-studio .mask-preview-panel p,.manual-studio .color-groups-panel p{font-size:12px;color:var(--ui-muted);line-height:1.5}
 .manual-studio .color-editor-heading>button{display:none}.manual-studio .region-selection-toggle{left:67px;top:14px}
 .editor-properties{border-bottom:1px solid var(--editor-border);padding:0 0 18px;margin:0 0 18px;font-size:13px}
-.editor-properties>strong{font-size:14px;font-weight:600}.editor-properties p{font-size:12px;color:#b7b3bf;line-height:1.5}.editor-properties label{display:flex;justify-content:space-between;font-size:13px;margin:12px 0 8px}.editor-properties input[type=range]{width:100%;accent-color:var(--editor-accent)}
-.editor-unit-input{display:flex;align-items:center;border:1px solid #4a4652;border-radius:5px;background:#2b2c2f;margin-bottom:10px}.editor-unit-input input{min-width:0;width:100%;background:transparent;color:white;border:0;padding:9px;font-size:13px}.editor-unit-input span{padding-right:12px;color:#aaa}
-.editor-properties button{width:100%}.editor-help{font-size:12px;color:#aaa;line-height:1.5}
-.editor-generation{border-top:1px solid var(--editor-border);padding-top:12px;margin-top:8px}.editor-generation>summary{font-size:13px;color:#c2b2d3;cursor:pointer;padding:8px 0}.editor-generation .settings-tabs{margin-top:12px;font-size:12px}.editor-generation .setting-section p{font-size:12px;margin-left:0;color:#b7b3bf}.editor-generation .setting-section label,.editor-generation .setting-section select{font-size:13px}.editor-generation .section-title{margin-bottom:12px}.editor-generation .setting-icon{display:none}
-.editor-color-downloads{margin-top:18px;border-top:1px solid var(--editor-border);padding-top:12px}.editor-color-downloads>summary{cursor:pointer;color:#cfb6ec;font-size:13px;padding:6px 0}.editor-color-downloads .color-downloads{padding-top:14px}.editor-color-downloads button{margin:5px 0}.editor-color-downloads .color-downloads>strong{display:block;margin:10px 0}
-.editor-dialog{width:min(440px,90vw);max-height:80vh;border:1px solid #62516e;border-radius:10px;padding:24px;background:#252428;color:#eee;overflow:auto;box-shadow:0 20px 80px #0008}.editor-dialog::backdrop{background:#0009}.editor-dialog h2{font-size:18px;margin:0 0 14px}.editor-dialog p{font-size:13px;color:#bcb5c6;line-height:1.6}.editor-dialog label{display:block;font-size:13px;margin-bottom:8px}.editor-dialog input{width:100%;border:1px solid #62566c;border-radius:5px;padding:10px;background:#303035;color:#fff}.editor-dialog-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:18px}.editor-dialog .editor-primary{background:var(--editor-accent);color:#251b30}.editor-version{display:block;width:100%;text-align:left;margin:8px 0}.manual-studio .exit-focus{top:105px;right:20px}
-.manual-studio button:focus-visible,.manual-studio summary:focus-visible,.manual-studio input:focus-visible{outline:2px solid #d3b6ff;outline-offset:2px}
+.editor-properties>strong{font-size:14px;font-weight:600}.editor-properties p{font-size:12px;color:var(--ui-muted);line-height:1.5}.editor-properties label{display:flex;justify-content:space-between;font-size:13px;margin:12px 0 8px}.editor-properties input[type=range]{width:100%;accent-color:var(--editor-accent)}
+.editor-unit-input{display:flex;align-items:center;border:1px solid var(--ui-control-border);border-radius:5px;background:var(--ui-surface);margin-bottom:10px}.editor-unit-input input{min-width:0;width:100%;background:transparent;color:var(--ui-text);border:0;padding:9px;font-size:13px}.editor-unit-input span{padding-right:12px;color:var(--ui-muted)}
+.editor-properties button{width:100%}.editor-help{font-size:12px;color:var(--ui-muted);line-height:1.5}
+.editor-generation{border-top:1px solid var(--editor-border);padding-top:12px;margin-top:8px}.editor-generation>summary{font-size:13px;color:var(--ui-text);cursor:pointer;padding:8px 0}.editor-generation .settings-tabs{margin-top:12px;font-size:12px}.editor-generation .setting-section p{font-size:12px;margin-left:0;color:var(--ui-muted)}.editor-generation .setting-section label,.editor-generation .setting-section select{font-size:13px}.editor-generation .section-title{margin-bottom:12px}.editor-generation .setting-icon{display:none}
+.editor-color-downloads{margin-top:18px;border-top:1px solid var(--editor-border);padding-top:12px}.editor-color-downloads>summary{cursor:pointer;color:var(--ui-text);font-size:13px;padding:6px 0}.editor-color-downloads .color-downloads{padding-top:14px}.editor-color-downloads button{margin:5px 0}.editor-color-downloads .color-downloads>strong{display:block;margin:10px 0}
+.editor-dialog{width:min(440px,90vw);max-height:80vh;border:1px solid var(--ui-border);border-radius:10px;padding:24px;background:var(--ui-panel);color:var(--ui-text);overflow:auto;box-shadow:0 20px 80px var(--ui-shadow)}.editor-dialog::backdrop{background:var(--ui-backdrop)}.editor-dialog h2{font-size:18px;margin:0 0 14px}.editor-dialog p{font-size:13px;color:var(--ui-muted);line-height:1.6}.editor-dialog label{display:block;font-size:13px;margin-bottom:8px}.editor-dialog input{width:100%;border:1px solid var(--ui-control-border);border-radius:5px;padding:10px;background:var(--ui-panel);color:var(--ui-text)}.editor-dialog-actions{display:flex;justify-content:flex-end;gap:8px;margin-top:18px}.editor-dialog .editor-primary{background:var(--editor-accent);color:var(--ui-on-accent)}.editor-dialog .editor-primary:hover{background:var(--ui-accent-hover)}.editor-version{display:block;width:100%;text-align:left;margin:8px 0}.manual-studio .exit-focus{top:105px;right:20px}
+.manual-studio button:focus-visible,.manual-studio summary:focus-visible,.manual-studio input:focus-visible{outline:2px solid var(--ui-focus);outline-offset:2px}
 @media(min-width:1500px){.manual-studio .workspace{--left-width:244px;--right-width:310px}.manual-studio .canvas-section{padding:12px 16px 0}}
 @media(max-width:1150px){.manual-studio .local-label{display:none}.manual-studio .topbar{gap:9px}.manual-studio .top-actions{gap:6px}.manual-studio .brand{min-width:120px}.manual-studio .workspace{--left-width:200px;--right-width:270px}.manual-studio .canvas-toolbar{padding:0 7px}.editor-modes button{padding:12px 10px}.manual-studio #canvas-dimensions{display:none}}
 @media(max-width:800px){.manual-studio .workspace{grid-template-columns:var(--left-width) minmax(0,1fr) var(--right-width);--left-width:min(190px,23vw);--right-width:min(250px,29vw);min-height:560px}.manual-studio .workspace>.left-panel{grid-column:1}.manual-studio .workspace>.canvas-section{grid-column:2}.manual-studio .workspace>.settings-panel{grid-column:3}.manual-studio .workspace.focus-mode{grid-template-columns:minmax(0,1fr)}.manual-studio .workspace.focus-mode>.canvas-section{grid-column:1}.manual-studio .topbar{padding:0 10px}.manual-studio .brand{min-width:0}.manual-studio .brand strong{font-size:19px}.manual-studio .brand-mark{display:none}.manual-studio .project{display:block;max-width:160px}.manual-studio .top-divider{display:none}.manual-studio #focus-mode{font-size:0;padding:8px}.manual-studio #focus-mode svg{width:17px;height:17px}.editor-comparison{gap:8px;padding:7px 8px}.editor-opacity{display:none!important}.manual-studio .left-panel,.manual-studio .settings-panel{padding-right:10px;padding-left:10px}.editor-sequence-actions{gap:4px}.editor-sequence-actions button{padding:6px}.editor-seek{display:none}.editor-sequence-header{flex-wrap:wrap;gap:5px}.editor-sequence-header #editor-play{margin-left:auto}}
-@media(max-width:600px){.manual-studio .topbar{height:60px;gap:6px}.manual-studio .brand strong{font-size:16px}.manual-studio .project{max-width:110px;min-width:40px}.manual-studio #project-name{max-width:110px;min-width:40px;font-size:12px;padding:5px 2px}.editor-file-menu>summary{padding:7px 5px}.editor-history-actions button{padding:6px 7px;font-size:20px}.manual-studio #editor-versions{padding:7px;font-size:11px}.manual-studio #focus-mode{display:none}.editor-export-menu>summary{padding:8px;font-size:12px}.manual-studio .workspace{height:calc(100dvh - 60px);display:grid;grid-template-columns:var(--mobile-left,0px) minmax(0,1fr) var(--mobile-right,0px);grid-template-rows:minmax(360px,1fr) auto auto;min-height:600px}.manual-studio .workspace>.canvas-section{grid-column:2;grid-row:1;height:auto;padding:7px 5px 0}.manual-studio .workspace>.left-panel,.manual-studio .workspace>.settings-panel{grid-column:1/-1;width:auto;height:min(280px,32vh);padding:40px 14px 10px}.manual-studio .workspace>.left-panel{grid-row:2}.manual-studio .workspace>.settings-panel{grid-row:3}.manual-studio .workspace.left-collapsed>.left-panel{grid-column:1;grid-row:1;height:auto;padding:44px 3px 7px}.manual-studio .workspace.right-collapsed>.settings-panel{grid-column:3;grid-row:1;height:auto;padding:44px 3px 7px}.manual-studio .canvas-toolbar{gap:2px}.editor-modes{gap:0}.editor-modes button{font-size:12px;padding:10px}.manual-studio .toolbar-right{gap:4px}.manual-studio .toolbar-right>span{display:none}.editor-comparison{gap:6px;font-size:11px}.editor-comparison button{font-size:11px}.editor-sequence{max-height:43%}.editor-sequence-header{padding:6px}.editor-sequence-header #editor-sequence-count{display:none}.manual-studio .canvas-footer .canvas-status,.manual-studio #footer-text,.manual-studio .canvas-footer .footer-dot{display:none}.manual-studio .canvas-footer{justify-content:flex-end}.manual-studio .workspace.focus-mode{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,1fr)}.manual-studio .workspace.focus-mode>.canvas-section{grid-column:1}.editor-dialog{padding:18px}}
-@media(max-width:380px){.manual-studio .brand{display:none}.manual-studio .top-actions{gap:4px}.manual-studio .project{max-width:85px}.manual-studio #project-name{max-width:85px}.editor-sequence-actions #editor-clear-selection{display:none}}
-@media(max-width:600px){.manual-studio #editor-versions{font-size:0;padding:6px 8px}.manual-studio #editor-versions::before{content:'◷';font-size:18px;line-height:1}.manual-studio .topbar{gap:5px}}
+@media(max-width:600px){.manual-studio .topbar{height:60px;gap:5px;padding:0 8px}.manual-studio .brand{flex:0 0 32px;min-width:32px;gap:0}.manual-studio .top-actions{flex:none;gap:4px}.manual-studio .brand strong{font-size:16px}.manual-studio .project{flex:1 1 28px;max-width:80px;min-width:24px}.manual-studio #project-name{width:100%;max-width:100%;min-width:0;font-size:12px;padding:5px 0}.editor-file-menu>summary{padding:7px 4px;font-size:12px}.editor-history-actions button{padding:5px;font-size:18px}.manual-studio #editor-versions{padding:7px;font-size:11px}.manual-studio #focus-mode{display:none}.editor-export-menu>summary{padding:8px 6px;font-size:12px}.manual-studio .workspace{height:calc(100dvh - 60px);display:grid;grid-template-columns:var(--mobile-left,0px) minmax(0,1fr) var(--mobile-right,0px);grid-template-rows:minmax(360px,1fr) auto auto;min-height:600px}.manual-studio .workspace>.canvas-section{grid-column:2;grid-row:1;height:auto;padding:7px 5px 0}.manual-studio .workspace>.left-panel,.manual-studio .workspace>.settings-panel{grid-column:1/-1;width:auto;height:min(280px,32vh);padding:40px 14px 10px}.manual-studio .workspace>.left-panel{grid-row:2}.manual-studio .workspace>.settings-panel{grid-row:3}.manual-studio .workspace.left-collapsed>.left-panel{grid-column:1;grid-row:1;height:auto;padding:44px 3px 7px}.manual-studio .workspace.right-collapsed>.settings-panel{grid-column:3;grid-row:1;height:auto;padding:44px 3px 7px}.manual-studio .canvas-toolbar{gap:2px}.editor-modes{gap:0}.editor-modes button{font-size:12px;padding:10px}.manual-studio .toolbar-right{gap:4px}.manual-studio .toolbar-right>span{display:none}.editor-comparison{gap:6px;font-size:11px}.editor-comparison button{font-size:11px}.editor-sequence{max-height:43%}.editor-sequence-header{padding:6px}.editor-sequence-header #editor-sequence-count{display:none}.manual-studio .canvas-footer .canvas-status,.manual-studio #footer-text,.manual-studio .canvas-footer .footer-dot{display:none}.manual-studio .canvas-footer{justify-content:flex-end}.manual-studio .workspace.focus-mode{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,1fr)}.manual-studio .workspace.focus-mode>.canvas-section{grid-column:1}.editor-dialog{padding:18px}}
+@media(max-width:380px){.manual-studio .brand{flex-basis:28px;min-width:28px}.manual-studio .brand-logo{width:28px;height:28px}.manual-studio .top-actions{gap:4px}.manual-studio .project{max-width:60px}.manual-studio #project-name{max-width:100%}.editor-sequence-actions #editor-clear-selection{display:none}}
+@media(max-width:600px){.manual-studio #editor-versions{font-size:0;padding:6px 5px}.manual-studio #editor-versions::before{content:'◷';font-size:18px;line-height:1}.manual-studio .topbar{gap:5px}}
 @media(max-width:600px){.manual-studio .project-dirty{font-size:0;margin:0 3px}.manual-studio .project-dirty::before{content:'●';font-size:8px}}
 @media(max-width:600px){.editor-sequence-actions{flex:none;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:thin}.editor-sequence-actions button{flex:none;white-space:nowrap}}
 
@@ -99,7 +99,7 @@
 .manual-studio[data-editor-mode=traces] .settings-content.editor-generation-open{overflow-y:auto}
 .settings-content.editor-generation-open>.editor-sequence{flex:none;height:280px}
 .editor-playback{display:flex;flex:none;align-items:center;gap:12px}
-.editor-playback #editor-play{padding:5px 9px;border:1px solid #51475c;border-radius:5px;background:transparent;color:#dfc7ff;white-space:nowrap;cursor:pointer;font-size:12px}
+.editor-playback #editor-play{padding:5px 9px;border:1px solid var(--ui-control-border);border-radius:5px;background:transparent;color:var(--ui-accent-ink);white-space:nowrap;cursor:pointer;font-size:12px}
 .editor-playback .editor-seek{margin-left:0}
 .manual-studio .canvas-footer{flex-wrap:wrap}
 .manual-studio #play-animation{display:none!important}
@@ -110,54 +110,64 @@
  .manual-studio[data-editor-mode=traces] .settings-content>.editor-sequence.is-collapsed{height:auto;min-height:0}
  .editor-playback{margin-right:auto}.editor-playback #editor-play{padding:5px 7px;font-size:11px}
 }
-.editor-brush-controls{display:flex;flex:none;align-items:center;gap:10px;flex-wrap:wrap;padding:9px 13px;background:#29262e;border:1px solid var(--editor-border);border-top:0;font-size:12px}
-.editor-brush-controls>strong{min-width:78px;color:#e0cbfa;font-weight:500}.editor-brush-controls label{font-size:12px;color:#ccc}
+.editor-brush-controls{display:flex;flex:none;align-items:center;gap:10px;flex-wrap:wrap;padding:9px 13px;background:var(--ui-surface);border:1px solid var(--editor-border);border-top:0;font-size:12px}
+.editor-brush-controls>strong{min-width:78px;color:var(--ui-text);font-weight:500}.editor-brush-controls label{font-size:12px;color:var(--ui-text)}
 .editor-brush-controls input[type=range]{width:140px;min-width:70px;accent-color:var(--editor-accent)}
-.editor-brush-controls input[type=number]{width:66px;padding:5px 7px;border:1px solid #665873;border-radius:5px;background:#242428;color:#fff;font-size:13px}
-#editor-brush-size-help{color:#aaa2b5;font-size:11px}
+.editor-brush-controls input[type=number]{width:66px;padding:5px 7px;border:1px solid var(--ui-control-border);border-radius:5px;background:var(--ui-surface);color:var(--ui-text);font-size:13px}
+#editor-brush-size-help{color:var(--ui-muted);font-size:11px}
 @media(max-width:800px){.editor-brush-controls{gap:7px;padding:8px}.editor-brush-controls input[type=range]{flex:1;min-width:60px;width:90px}#editor-brush-size-help{flex-basis:100%}}
 @media(max-width:400px){.editor-brush-controls>strong{min-width:72px}.editor-brush-controls input[type=number]{width:55px}.editor-brush-controls label{display:none}}
 
 /* Zones stay next to the artwork; sequence keeps the right inspector. */
-.editor-zones-panel{position:absolute;z-index:7;top:14px;left:68px;width:280px;max-width:calc(100% - 82px);max-height:calc(100% - 28px);display:flex;flex-direction:column;overflow:hidden;border:1px solid #63526f;border-radius:8px;background:#252428;box-shadow:0 6px 22px #0004;cursor:default;touch-action:pan-y}
+.editor-zones-panel{position:absolute;z-index:7;top:14px;left:68px;width:280px;max-width:calc(100% - 82px);max-height:calc(100% - 28px);display:flex;flex-direction:column;overflow:hidden;border:1px solid var(--ui-border);border-radius:8px;background:var(--ui-panel);box-shadow:0 6px 22px var(--ui-shadow);cursor:default;touch-action:pan-y}
 .editor-zones-header{display:flex;align-items:center;justify-content:space-between;gap:8px;flex:none;padding:11px 12px;border-bottom:1px solid var(--editor-border)}
-.editor-zones-header strong{display:block;color:#eee3f9;font-size:13px;font-weight:600}.editor-zones-header span{display:block;color:#b1a4bd;font-size:11px;margin-top:2px}
-.editor-zones-header button{flex:none;width:28px;height:28px;padding:0;border:1px solid transparent;border-radius:4px;background:transparent;color:#c6b8d2;font-size:21px;line-height:1;cursor:pointer}.editor-zones-header button:hover{background:#42334e}
+.editor-zones-header strong{display:block;color:var(--ui-text);font-size:13px;font-weight:600}.editor-zones-header span{display:block;color:var(--ui-muted);font-size:11px;margin-top:2px}
+.editor-zones-header button{flex:none;width:28px;height:28px;padding:0;border:1px solid transparent;border-radius:4px;background:transparent;color:var(--ui-muted);font-size:21px;line-height:1;cursor:pointer}.editor-zones-header button:hover{background:var(--ui-surface-hover)}
 .editor-zones-body{display:flex;flex:1 1 auto;flex-direction:column;min-height:0;overflow:hidden;padding:10px 12px}
 .editor-grouping-controls{flex:none;padding:0 0 9px}
-.editor-order-notice{flex:none;margin:0 0 10px;padding:10px;border:1px solid #62516f;border-radius:5px;background:#302a36}
-.editor-order-notice strong{display:block;font-size:12px;line-height:1.5;color:#e2cfed}.editor-order-notice p{font-size:11px;line-height:1.5;color:#c6b9ce;margin:4px 0 9px}
-.editor-order-notice button{display:block;width:100%;padding:7px 8px;border:1px solid #b796dc;border-radius:4px;background:#c8a8fa;color:#251b30;font-size:12px;cursor:pointer}.editor-order-notice button:hover:not(:disabled){background:#dbc1ff}
-.editor-order-notice.is-pending{border-color:#a17b46;background:#342d23}.editor-order-notice.is-pending strong{color:#f4cc8a}.editor-order-notice.is-pending p{color:#d9c5a6}
-.editor-comparison button.editor-order-pending,.editor-order-policies button.editor-order-pending[aria-pressed=true]{border-color:#c69b5e;color:#f4cc8a}
+.editor-order-notice{flex:none;margin:0 0 10px;padding:10px;border:1px solid var(--ui-border);border-radius:5px;background:var(--ui-surface)}
+.editor-order-notice strong{display:block;font-size:12px;line-height:1.5;color:var(--ui-text)}.editor-order-notice p{font-size:11px;line-height:1.5;color:var(--ui-muted);margin:4px 0 9px}
+.editor-order-notice button{display:block;width:100%;padding:7px 8px;border:1px solid var(--ui-selection-border);border-radius:4px;background:var(--ui-accent);color:var(--ui-on-accent);font-size:12px;cursor:pointer}.editor-order-notice button:hover:not(:disabled){background:var(--ui-accent-hover)}
+.editor-order-notice.is-pending{border-color:var(--ui-warning-border);background:var(--ui-warning-bg)}.editor-order-notice.is-pending strong{color:var(--ui-warning)}.editor-order-notice.is-pending p{color:var(--ui-warning)}
+.editor-comparison button.editor-order-pending,.editor-order-policies button.editor-order-pending[aria-pressed=true]{border-color:var(--ui-warning-border);color:var(--ui-warning)}
 .editor-order-policies{display:grid;flex:none;gap:4px;margin-bottom:10px;grid-template-columns:repeat(3,minmax(0,1fr))}
-.editor-grouping-controls button,.editor-order-policies button,.editor-lasso-controls button{border:1px solid #4a4652;border-radius:5px;background:#2e2c33;color:#cfc6da;padding:7px 5px;font-size:12px;cursor:pointer}
-.editor-order-policies button[aria-pressed=true],.editor-lasso-controls button[aria-pressed=true]{background:#453452;border-color:#87679e;color:#efddff}
+.editor-grouping-controls button,.editor-order-policies button,.editor-lasso-controls button{border:1px solid var(--ui-control-border);border-radius:5px;background:var(--ui-surface);color:var(--ui-muted);padding:7px 5px;font-size:12px;cursor:pointer}
+.editor-order-policies button[aria-pressed=true],.editor-lasso-controls button[aria-pressed=true]{background:var(--ui-selected-bg);border-color:var(--ui-selection-border);color:var(--ui-text)}
 .editor-zones-panel .editor-group-actions{flex:none;gap:5px;padding:0 0 8px}.editor-zones-panel .editor-group-actions button{font-size:11px;padding:6px 7px}
-#editor-groups-list{flex:1 1 auto;min-height:70px;overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:#695476 transparent}
+#editor-groups-list{flex:1 1 auto;min-height:70px;overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:var(--ui-scrollbar) transparent}
 .editor-zones-panel .editor-zone-properties{display:grid;flex:none;grid-template-columns:84px minmax(0,1fr);align-items:center;gap:7px;border-top:1px solid var(--editor-border);padding-top:10px;margin-top:9px}
-.editor-zone-properties label{font-size:11px;color:#c4b9cf}.editor-zones-panel .editor-group-choose[aria-pressed=true]{background:#453452;border-color:#87679e;color:#efddff}
-.editor-zone-actions{display:flex;align-items:center;gap:7px;flex-wrap:wrap}.editor-zone-actions label{font-size:11px;color:#bdb5c8;display:flex;gap:5px;align-items:center}
+.editor-zone-properties label{font-size:11px;color:var(--ui-muted)}.editor-zones-panel .editor-group-choose[aria-pressed=true]{background:var(--ui-selected-bg);border-color:var(--ui-selection-border);color:var(--ui-text)}
+.editor-zone-actions{display:flex;align-items:center;gap:7px;flex-wrap:wrap}.editor-zone-actions label{font-size:11px;color:var(--ui-muted);display:flex;gap:5px;align-items:center}
 .editor-zone-actions input{accent-color:var(--editor-accent)}
-#editor-grouping-status{font-size:11px;line-height:1.5;color:#b9a9c8;margin:9px 0 0;min-height:17px}
-.editor-groups-heading{font-size:10px;text-transform:uppercase;letter-spacing:.1em;color:#aba0b7;margin:15px 0 7px;font-weight:500}
+#editor-grouping-status{font-size:11px;line-height:1.5;color:var(--ui-muted);margin:9px 0 0;min-height:17px}
+.editor-groups-heading{font-size:11px;letter-spacing:0;color:var(--ui-muted);margin:15px 0 7px;font-weight:500}
 .editor-group-row{display:flex;gap:3px;align-items:stretch;margin:3px 0;min-width:0}
-.editor-group-row button{background:#2b2930;border:1px solid transparent;border-radius:4px;color:#d6cbdc;padding:8px 6px;cursor:pointer;font-size:12px}
-.editor-group-row button:hover{background:#3b3046;border-color:#705781}
+.editor-group-row button{background:var(--ui-surface);border:1px solid transparent;border-radius:4px;color:var(--ui-text);padding:8px 6px;cursor:pointer;font-size:12px}
+.editor-group-row button:hover{background:var(--ui-surface-hover);border-color:var(--ui-selection-border)}
 .editor-group-row .editor-group-choose{flex:1;min-width:0;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;border-left:3px solid var(--zone-color)}
 .editor-group-rename,.editor-group-remove{flex:none;width:28px}
-.editor-zone-handle{flex:none;align-self:center;color:#9d8daa;cursor:grab;font-size:17px;line-height:1;padding:0 2px;user-select:none}.editor-zone-dragging{opacity:.5}.editor-group-row.editor-zone-drop-before{box-shadow:0 -2px #c8a8fa}.editor-group-row.editor-zone-drop-after{box-shadow:0 2px #c8a8fa}.editor-zone-order-help{font-size:11px;line-height:1.5;color:#b6a7c3;margin:0 0 7px}
-.editor-zone-properties select,.editor-lasso-controls select{width:100%;min-width:0;color:#eee;background:#2c2b30;border:1px solid #51465d;border-radius:5px;padding:8px;font-size:12px}
-.editor-lasso-controls{display:flex;flex:none;align-items:center;gap:9px;flex-wrap:wrap;padding:8px 13px;background:#29262e;border:1px solid var(--editor-border);border-top:0;font-size:12px}
-.editor-lasso-controls>strong{color:#e0cbfa;font-weight:500}.editor-lasso-controls>div{display:flex;gap:3px}.editor-lasso-controls select{width:auto;max-width:185px}.editor-lasso-controls>span{color:#aba1b6;font-size:11px}
-.editor-lasso-outline{fill:#c8a8fa;fill-opacity:.12;stroke:#c8a8fa;stroke-width:1.5;stroke-dasharray:4 3;vector-effect:non-scaling-stroke}
-.editor-lasso-preview{stroke:#c8a8fa!important}
+.editor-zone-handle{flex:none;align-self:center;color:var(--ui-muted);cursor:grab;font-size:17px;line-height:1;padding:0 2px;user-select:none}.editor-zone-dragging{opacity:.5}.editor-group-row.editor-zone-drop-before{box-shadow:0 -2px var(--ui-focus)}.editor-group-row.editor-zone-drop-after{box-shadow:0 2px var(--ui-focus)}.editor-zone-order-help{font-size:11px;line-height:1.5;color:var(--ui-muted);margin:0 0 7px}
+.editor-zone-properties select,.editor-lasso-controls select{width:100%;min-width:0;color:var(--ui-text);background:var(--ui-surface);border:1px solid var(--ui-control-border);border-radius:5px;padding:8px;font-size:12px}
+.editor-lasso-controls{display:flex;flex:none;align-items:center;gap:9px;flex-wrap:wrap;padding:8px 13px;background:var(--ui-surface);border:1px solid var(--editor-border);border-top:0;font-size:12px}
+.editor-lasso-controls>strong{color:var(--ui-text);font-weight:500}.editor-lasso-controls>div{display:flex;gap:3px}.editor-lasso-controls select{width:auto;max-width:185px}.editor-lasso-controls>span{color:var(--ui-muted);font-size:11px}
+.editor-lasso-outline{fill:var(--ui-canvas-selection);fill-opacity:.12;stroke:var(--ui-canvas-selection);stroke-width:1.5;stroke-dasharray:4 3;vector-effect:non-scaling-stroke}
+.editor-lasso-preview{stroke:var(--ui-canvas-selection)!important}
 .manual-studio[data-editor-mode=traces] .settings-content{overflow-y:auto}
 .manual-studio .settings-content>.editor-sequence{min-height:370px;flex:1 0 370px}
 .settings-content #editor-sequence-list{min-height:110px}
-.manual-studio select:focus-visible{outline:2px solid #d3b6ff;outline-offset:2px}
+.manual-studio select:focus-visible{outline:2px solid var(--ui-focus);outline-offset:2px}
 @media(max-width:800px){.editor-lasso-controls{padding:7px;gap:6px}.editor-lasso-controls>span{flex-basis:100%}.editor-order-policies button{font-size:11px;padding:6px 2px}}
 @media(max-width:600px){.manual-studio[data-editor-mode=traces] .settings-content>.editor-sequence{height:400px;min-height:370px}.manual-studio .settings-content>.editor-sequence.is-collapsed{height:auto;min-height:0;flex:0 0 auto}}
 @media(max-width:800px){.editor-zones-panel{width:260px}.editor-zones-body{padding:8px 10px}.editor-zones-header{padding:9px 10px}}
 @media(max-width:600px){.editor-zones-panel{left:64px;top:10px;max-width:calc(100% - 74px);max-height:calc(100% - 20px)}.editor-zones-body{overflow-y:auto;overscroll-behavior:contain}#editor-groups-list{flex:none;max-height:180px;min-height:70px}.editor-zone-actions{gap:5px}.editor-zones-panel .editor-group-actions{flex-wrap:wrap;overflow:visible}}
 @media(max-height:750px){.editor-zones-body{overflow-y:auto;overscroll-behavior:contain}#editor-groups-list{flex:none;max-height:180px}}
+
+/* At narrow phone widths, keep every header control on two clear rows. */
+@media(max-width:360px){
+ .manual-studio .topbar{display:grid;height:auto;min-height:94px;grid-template-columns:28px auto minmax(0,1fr);grid-template-rows:auto auto;gap:6px 8px;padding:8px}
+ .manual-studio .brand{grid-column:1;grid-row:1}
+ .manual-studio .editor-file-menu{grid-column:2;grid-row:1}
+ .manual-studio .project{grid-column:3;grid-row:1;max-width:none;width:100%}
+ .manual-studio .top-actions{grid-column:1/-1;grid-row:2;justify-self:end;margin-left:0;gap:6px}
+ .manual-studio .workspace{height:calc(100dvh - 94px)}
+}
diff --git a/studio/static/studio-editor.js b/studio/static/studio-editor.js
index d7f0e38..171bc5d 100644
--- a/studio/static/studio-editor.js
+++ b/studio/static/studio-editor.js
@@ -124,7 +124,7 @@
     screen.setAttribute('viewBox',`0 0 ${doc().width} ${doc().height}`);screen.replaceChildren();
     const geometry=svgNode('g'),hits=svgNode('g');screen.append(geometry,hits);
     for(const s of doc().strokes){
-      const line=svgNode('path',{d:s.d,fill:'none',stroke:selected.has(s.id)?'#a779df':($('#highlight-outer').checked&&s.outer?'#d777ba':s.color),'stroke-width':s.width,'stroke-linecap':'round','stroke-linejoin':'round','data-drawing-id':s.id});
+      const line=svgNode('path',{d:s.d,fill:'none',stroke:selected.has(s.id)?'var(--ui-canvas-selection)':($('#highlight-outer').checked&&s.outer?'#d777ba':s.color),'stroke-width':s.width,'stroke-linecap':'round','stroke-linejoin':'round','data-drawing-id':s.id});
       geometry.append(line);
       const hit=svgNode('path',{d:s.d,fill:'none',stroke:'transparent','stroke-width':Math.max(s.width,10*doc().width/Math.max(1,artboard.getBoundingClientRect().width)),'pointer-events':'stroke','data-stroke-id':s.id});
       hits.append(hit);
@@ -132,9 +132,9 @@
       if(selected.has(s.id)){
         const length=line.getTotalLength(),a=line.getPointAtLength(0),b=line.getPointAtLength(length),near=line.getPointAtLength(Math.max(0,length-2));
         const radius=Math.max(2,doc().width/Math.max(1,artboard.getBoundingClientRect().width)*3);
-        geometry.append(svgNode('circle',{cx:a.x,cy:a.y,r:radius,fill:'#a779df',stroke:'white','stroke-width':radius/3}));
+        geometry.append(svgNode('circle',{cx:a.x,cy:a.y,r:radius,fill:'var(--ui-canvas-selection)',stroke:'white','stroke-width':radius/3}));
         const angle=Math.atan2(b.y-near.y,b.x-near.x),r=radius*2;
-        geometry.append(svgNode('path',{d:`M ${b.x} ${b.y} L ${b.x-r*Math.cos(angle-.5)} ${b.y-r*Math.sin(angle-.5)} L ${b.x-r*Math.cos(angle+.5)} ${b.y-r*Math.sin(angle+.5)} Z`,fill:'#a779df'}));
+        geometry.append(svgNode('path',{d:`M ${b.x} ${b.y} L ${b.x-r*Math.cos(angle-.5)} ${b.y-r*Math.sin(angle-.5)} L ${b.x-r*Math.cos(angle+.5)} ${b.y-r*Math.sin(angle+.5)} Z`,fill:'var(--ui-canvas-selection)'}));
       }
     }
     if(state.result&&doc().strokes.length){
diff --git a/studio/static/style.css b/studio/static/style.css
index 2f5a48e..4c7fcfd 100644
--- a/studio/static/style.css
+++ b/studio/static/style.css
@@ -1 +1 @@
-:root{color-scheme:dark;--bg:#171819;--panel:#202123;--line:#343537;--muted:#909297;--text:#ededed;--purple:#bd9cf5;--surface:#292a2d}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:14px/1.45 Inter,"Segoe UI",sans-serif}button,input,select{font:inherit}button{cursor:pointer}button:disabled{cursor:not-allowed;opacity:.4}svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}.icons{display:none}.topbar{height:74px;display:flex;align-items:center;padding:0 25px;gap:25px;background:#1d1e20;border-bottom:1px solid #353537}.brand{display:flex;align-items:center;gap:11px;min-width:185px}.brand-mark{width:32px;height:32px;background:#c4a2fa;border-radius:9px;color:#24202d;display:grid;place-items:center}.brand-mark svg{width:19px;height:19px;stroke-width:2}.brand strong{font-size:18px;letter-spacing:-1px}.brand strong span{color:#bfa1ed;font-weight:400}.brand small{display:block;color:#89878d;font-size:9px;font-weight:700;letter-spacing:1.2px}.top-divider{width:1px;height:34px;background:#39393b}.project span,.eyebrow{display:block;color:#929096;font-size:10px;font-weight:700;letter-spacing:1.35px}.project strong{font-size:13px;font-weight:500}.top-actions{margin-left:auto;display:flex;gap:11px;align-items:center}.local-label{color:#acadaf;font-size:12px;margin-right:13px}.local-label span,.canvas-status span:first-child,.footer-dot{display:inline-block;width:6px;height:6px;border-radius:50%;background:#93c9a6;margin-right:6px}.button{border:1px solid #48494b;border-radius:6px;background:#292a2c;color:#f4f4f4;padding:10px 14px;display:inline-flex;align-items:center;justify-content:center;gap:8px;font-weight:600;font-size:12px}.button svg{width:15px;height:15px}.button.ghost:hover{background:#353638}.button.export{background:#d3b6ff;color:#21182f;border-color:#d3b6ff}.workspace{height:calc(100vh - 74px);display:grid;grid-template-columns:58px 250px minmax(320px,1fr) 292px}.rail{background:#1d1e20;border-right:1px solid var(--line);display:flex;flex-direction:column;align-items:center;padding:18px 0;gap:7px}.rail-button{width:38px;height:38px;background:transparent;border:0;border-radius:6px;color:#86878a;display:grid;place-items:center}.rail-button:hover{background:#303033;color:white}.rail-button.active{color:#d3b6ff;background:#3c3448}.rail-bottom{margin-top:auto;color:#7e7f83}.rail-dot{border:1px solid #666;border-radius:50%;display:grid;place-items:center;width:20px;height:20px;font-size:12px}.left-panel,.settings-panel{background:#212224;overflow:auto}.left-panel{border-right:1px solid var(--line);padding:27px 18px;display:flex;flex-direction:column}.settings-panel{border-left:1px solid var(--line);padding:27px 20px;display:flex;flex-direction:column}.panel-heading{display:flex;justify-content:space-between;align-items:center}.panel-heading h2{font-size:16px;letter-spacing:-.3px;margin:7px 0 0}.muted-icon{color:#8d8e92;width:17px}.source-card{width:100%;margin-top:20px;padding:9px;display:flex;gap:10px;align-items:center;text-align:left;color:inherit;border:1px solid #444247;border-radius:7px;background:#2a2a2d}.source-card>svg{margin-left:auto;color:#9b9a9d;width:15px}.source-thumb{background:#eee;width:47px;height:48px;border-radius:4px;overflow:hidden;display:grid;place-items:center;flex:none}.source-thumb img{width:100%;height:100%;object-fit:contain}.source-info{min-width:0}.source-info strong,.layer strong{display:block;font-size:12px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.source-info span,.layer span{display:block;color:#9a999e;font-size:11px;margin-top:3px}.change-source{margin-top:12px;background:none;border:0;color:#be9df1;font-size:12px;text-align:left;padding:3px 0;display:flex;align-items:center;gap:5px}.change-source svg{width:14px}.panel-rule{height:1px;background:#393a3c;margin:28px 0}.counter{border:1px solid #454448;color:#aaa;font-size:10px;padding:3px 7px;border-radius:4px}.layer-list{margin-top:16px;display:flex;flex-direction:column;gap:4px}.layer{padding:9px 8px;display:grid;grid-template-columns:33px minmax(0,1fr) 24px;gap:9px;align-items:center;border:1px solid transparent;border-radius:6px}.layer.selected{background:#343039;border-color:#51475d}.layer.unavailable{opacity:.55}.layer-icon{height:32px;border-radius:5px;display:grid;place-items:center;background:#36363a;color:#c6b0e5}.layer-icon svg{width:15px}.layer-icon span{font-size:18px;color:inherit;margin:0}.color-icon{color:#dcb194}.shadow-icon{color:#aeb0bd}.eye{color:#888;border:0;background:transparent;padding:3px}.eye.on{color:#d3b6ff}.eye svg{width:16px}.left-note{display:flex;gap:10px;background:#2d2a31;border:1px solid #3d3743;border-radius:7px;padding:13px 10px;margin-top:auto}.note-icon{color:#d0aefa}.left-note strong{font-size:11px}.left-note p{font-size:11px;color:#aaa3ae;line-height:1.5;margin:5px 0 0}.canvas-section{min-width:0;display:flex;flex-direction:column;padding:29px 31px 0;background:#191a1c}.canvas-header{display:flex;align-items:flex-end;justify-content:space-between;gap:10px;margin-bottom:24px}.breadcrumb{font-size:10px;font-weight:700;letter-spacing:1.2px;color:#77777c}.breadcrumb span{margin:0 8px;color:#5d5d60}.breadcrumb b{color:#c5a7ef}.canvas-header h1{font-size:26px;letter-spacing:-.8px;margin:12px 0 3px;font-weight:600}.canvas-header h1 em{font-family:Georgia,serif;font-weight:400;color:#d1b2fa}.canvas-header p{margin:0;color:#99999e;font-size:13px}.canvas-status{font-size:11px;color:#acadaf;white-space:nowrap;padding-bottom:4px}.canvas-toolbar{height:45px;border:1px solid #3b3b3e;border-bottom:0;border-radius:7px 7px 0 0;background:#252628;display:flex;align-items:center;justify-content:space-between;padding:0 14px}.tabs{height:100%;display:flex;gap:22px}.tab{border:0;background:none;color:#96979a;font-size:12px;padding:0 2px;position:relative}.tab.active{color:#ece7f3}.tab.active:after{content:"";position:absolute;height:2px;background:#c4a3f7;bottom:0;left:0;right:0}.toolbar-right{display:flex;align-items:center;gap:12px;color:#9c9da0;font-size:11px}.toolbar-separator{width:1px;height:17px;background:#48494a}.checker-button{width:20px;height:20px;border:1px solid #666;border-radius:3px;background-color:#eee;background-image:linear-gradient(45deg,#bbb 25%,transparent 25%),linear-gradient(-45deg,#bbb 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#bbb 75%),linear-gradient(-45deg,transparent 75%,#bbb 75%);background-size:8px 8px;background-position:0 0,0 4px,4px -4px,-4px 0}.canvas-area{position:relative;flex:1;min-height:220px;display:flex;justify-content:center;align-items:center;overflow:auto;background:#303133;border:1px solid #3b3b3e;background-image:radial-gradient(#3b3b3d .7px,transparent .7px);background-size:12px 12px}.canvas-area.dragging{outline:2px dashed #c4a3f7;outline-offset:-8px}.artboard{position:relative;flex:none;height:min(78%,640px);max-width:85%;aspect-ratio:2/3;background:#fff;box-shadow:0 10px 40px #0005;transform-origin:center;transition:transform .15s ease}.artboard.checker{background-color:#eee;background-image:linear-gradient(45deg,#d5d5d5 25%,transparent 25%),linear-gradient(-45deg,#d5d5d5 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#d5d5d5 75%),linear-gradient(-45deg,transparent 75%,#d5d5d5 75%);background-size:20px 20px;background-position:0 0,0 10px,10px -10px,-10px 0}.canvas-layer{position:absolute;inset:0;width:100%;height:100%;object-fit:fill}.hidden{display:none!important}.drop-hint{display:none;position:absolute;inset:15px;place-items:center;background:#242128df;border:1px dashed #c4a3f7;color:#eadcff;font-size:16px}.dragging .drop-hint{display:grid}.canvas-footer{height:48px;display:flex;justify-content:space-between;align-items:center;color:#909195;font-size:11px}.footer-dot{background:#bea2e8;width:5px;height:5px}.zoom-controls{display:flex;align-items:center;gap:11px}.zoom-controls button{border:0;background:none;color:#a4a4a8;padding:4px;display:grid;place-items:center}.zoom-controls svg{width:14px;height:14px}.zoom-controls span{min-width:30px;text-align:center}.zoom-controls .toolbar-separator{min-width:1px}.fit-button{font-size:11px}.settings-title{align-items:flex-start}.settings-title p{font-size:12px;color:#999a9e;margin:7px 0 0}.setting-section{border-top:1px solid #3a3a3d;margin-top:24px;padding-top:20px}.section-title{display:flex;align-items:center;gap:10px;margin-bottom:19px}.setting-icon{width:33px;height:33px;border-radius:6px;display:grid;place-items:center;background:#3a3440;color:#d2b7f5;font-size:19px}.color-setting{background:#3c332d;color:#e7ba98}.shadow-setting{background:#33353d;color:#b5c3dd}.section-title strong{display:block;font-size:13px}.section-title div:nth-child(2) span{display:block;color:#999a9e;font-size:11px;margin-top:2px}.chev{margin-left:auto;color:#888}.setting-section>label:not(.check-row),#shadow-options label{display:flex;justify-content:space-between;font-size:12px;color:#d5d5d6;margin:16px 0 8px}.setting-section label>span,#shadow-options label span{color:#bca0e7;font-size:11px}.setting-section input[type=range]{width:100%;height:4px;accent-color:#c8a8fa;cursor:pointer}.range-labels{display:flex;justify-content:space-between;color:#77797d;font-size:10px;margin-top:5px}.check-row{display:flex;gap:8px;align-items:center;margin-top:13px;color:#aaa}.check-row input{accent-color:#c8a8fa}.check-row span{color:#aaa!important}.setting-section select{width:100%;background:#2b2c2f;border:1px solid #46464a;color:#dedee0;border-radius:5px;padding:9px;font-size:12px}.enabled-tag{margin-left:auto;font-size:9px;letter-spacing:.6px;color:#bda2e5}.color-section .section-title,.shadow-section .section-title{margin-bottom:10px}.color-section p{color:#96979a;font-size:11px;margin:0 0 0 43px;line-height:1.5}.switch{margin-left:auto;position:relative;width:33px;height:19px}.switch input{opacity:0;position:absolute}.switch span{display:block;width:33px;height:19px;border-radius:20px;background:#57565b;transition:background .15s}.switch span:after{content:"";display:block;width:13px;height:13px;border-radius:50%;background:white;position:absolute;top:3px;left:3px;transition:transform .15s}.switch input:checked+span{background:#b99ae9}.switch input:checked+span:after{transform:translateX(14px)}.settings-bottom{margin-top:auto;padding-top:24px}.button.primary{width:100%;background:#c9a8fb;border-color:#c9a8fb;color:#241b32;padding:13px}.button.primary:hover,.button.export:hover{background:#dfccff}.settings-bottom p{text-align:center;font-size:10px;color:#8a898e}.toast{position:fixed;left:50%;bottom:24px;transform:translate(-50%,20px);background:#473a51;color:#fff;padding:12px 18px;border:1px solid #72617e;border-radius:7px;opacity:0;pointer-events:none;transition:.2s;z-index:10;max-width:90vw}.toast.show{opacity:1;transform:translate(-50%,0)}.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}@media(max-width:1100px){.workspace{grid-template-columns:52px 205px minmax(280px,1fr) 255px}.left-panel{padding:24px 13px}.settings-panel{padding:24px 15px}.canvas-section{padding:25px 18px 0}.canvas-header h1{font-size:22px}.topbar{gap:14px}.brand{min-width:160px}}@media(max-width:800px){.topbar{padding:0 14px}.project,.top-divider,.local-label,.rail{display:none}.workspace{height:auto;min-height:calc(100vh - 74px);display:flex;flex-direction:column}.left-panel{order:1;border:0;padding:18px}.left-note{display:none}.panel-rule{margin:16px 0}.layer-list{display:grid;grid-template-columns:repeat(2,1fr)}.canvas-section{order:0;height:70vh;min-height:480px;padding:20px 14px 0}.settings-panel{order:2;border:0;padding:22px}.canvas-header h1{font-size:21px}.top-actions{gap:5px}.button{padding:9px}.brand{min-width:0}.brand small{display:none}.setting-section{margin-top:17px}.settings-bottom{padding-top:20px}}@media(max-width:470px){.topbar .ghost{font-size:0}.topbar .ghost svg{width:18px;height:18px}.canvas-status,.toolbar-right>span:first-child{display:none}.canvas-header p{font-size:11px}.artboard{max-width:90%}}
+*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:14px/1.45 "Segoe UI",sans-serif}button,input,select{font:inherit}button{cursor:pointer}button:disabled{cursor:not-allowed;opacity:.4}svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}.icons{display:none}.topbar{height:74px;display:flex;align-items:center;padding:0 25px;gap:25px;background:var(--ui-panel);border-bottom:1px solid var(--ui-border)}.brand{display:flex;align-items:center;gap:11px;min-width:185px}.brand-mark{width:32px;height:32px;background:var(--ui-accent);border-radius:9px;color:var(--ui-on-accent);display:grid;place-items:center}.brand-mark svg{width:19px;height:19px;stroke-width:2}.brand strong{font-size:18px;letter-spacing:-1px}.brand strong span{color:var(--ui-text);font-weight:400}.brand small{display:block;color:var(--ui-muted);font-size:9px;font-weight:700;letter-spacing:1.2px}.top-divider{width:1px;height:34px;background:var(--ui-surface)}.project span,.eyebrow{display:block;color:var(--ui-muted);font-size:11px;font-weight:600;letter-spacing:0}.project strong{font-size:13px;font-weight:500}.top-actions{margin-left:auto;display:flex;gap:11px;align-items:center}.local-label{color:var(--ui-muted);font-size:12px;margin-right:13px}.local-label span,.canvas-status span:first-child,.footer-dot{display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--ui-success);margin-right:6px}.button{border:1px solid var(--ui-control-border);border-radius:6px;background:var(--ui-surface);color:var(--ui-text);padding:10px 14px;display:inline-flex;align-items:center;justify-content:center;gap:8px;font-weight:600;font-size:12px}.button svg{width:15px;height:15px}.button.ghost:hover{background:var(--ui-surface-hover)}.button.export{background:var(--ui-accent);color:var(--ui-on-accent);border-color:var(--ui-accent)}.workspace{height:calc(100vh - 74px);display:grid;grid-template-columns:58px 250px minmax(320px,1fr) 292px}.rail{background:var(--ui-panel);border-right:1px solid var(--line);display:flex;flex-direction:column;align-items:center;padding:18px 0;gap:7px}.rail-button{width:38px;height:38px;background:transparent;border:0;border-radius:6px;color:var(--ui-muted);display:grid;place-items:center}.rail-button:hover{background:var(--ui-surface-hover);color:var(--ui-text)}.rail-button.active{color:var(--ui-text);background:var(--ui-selected-bg)}.rail-bottom{margin-top:auto;color:var(--ui-muted)}.rail-dot{border:1px solid var(--ui-control-border);border-radius:50%;display:grid;place-items:center;width:20px;height:20px;font-size:12px}.left-panel,.settings-panel{background:var(--ui-panel);overflow:auto}.left-panel{border-right:1px solid var(--line);padding:27px 18px;display:flex;flex-direction:column}.settings-panel{border-left:1px solid var(--line);padding:27px 20px;display:flex;flex-direction:column}.panel-heading{display:flex;justify-content:space-between;align-items:center}.panel-heading h2{font-size:16px;letter-spacing:-.3px;margin:7px 0 0}.muted-icon{color:var(--ui-muted);width:17px}.source-card{width:100%;margin-top:20px;padding:9px;display:flex;gap:10px;align-items:center;text-align:left;color:inherit;border:1px solid var(--ui-control-border);border-radius:7px;background:var(--ui-surface)}.source-card>svg{margin-left:auto;color:var(--ui-muted);width:15px}.source-thumb{background:#eee;width:47px;height:48px;border-radius:4px;overflow:hidden;display:grid;place-items:center;flex:none}.source-thumb img{width:100%;height:100%;object-fit:contain}.source-info{min-width:0}.source-info strong,.layer strong{display:block;font-size:12px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.source-info span,.layer span{display:block;color:var(--ui-muted);font-size:11px;margin-top:3px}.change-source{margin-top:12px;background:none;border:0;color:var(--ui-accent-ink);font-size:12px;text-align:left;padding:3px 0;display:flex;align-items:center;gap:5px}.change-source svg{width:14px}.panel-rule{height:1px;background:var(--ui-surface);margin:28px 0}.counter{border:1px solid var(--ui-border);color:var(--ui-muted);font-size:10px;padding:3px 7px;border-radius:4px}.layer-list{margin-top:16px;display:flex;flex-direction:column;gap:4px}.layer{padding:9px 8px;display:grid;grid-template-columns:33px minmax(0,1fr) 24px;gap:9px;align-items:center;border:1px solid transparent;border-radius:6px}.layer.selected{background:var(--ui-selected-bg);border-color:var(--ui-selection-border)}.layer.unavailable{opacity:.55}.layer-icon{height:32px;border-radius:5px;display:grid;place-items:center;background:var(--ui-surface);color:var(--ui-text)}.layer-icon svg{width:15px}.layer-icon span{font-size:18px;color:inherit;margin:0}.color-icon{color:var(--ui-text)}.shadow-icon{color:var(--ui-muted)}.eye{color:var(--ui-muted);border:0;background:transparent;padding:3px}.eye.on{color:var(--ui-accent-ink)}.eye svg{width:16px}.left-note{display:flex;gap:10px;background:var(--ui-surface);border:1px solid var(--ui-border);border-radius:7px;padding:13px 10px;margin-top:auto}.note-icon{color:var(--ui-accent-ink)}.left-note strong{font-size:11px}.left-note p{font-size:11px;color:var(--ui-muted);line-height:1.5;margin:5px 0 0}.canvas-section{min-width:0;display:flex;flex-direction:column;padding:29px 31px 0;background:var(--ui-bg)}.canvas-header{display:flex;align-items:flex-end;justify-content:space-between;gap:10px;margin-bottom:24px}.breadcrumb{font-size:10px;font-weight:700;letter-spacing:1.2px;color:var(--ui-muted)}.breadcrumb span{margin:0 8px;color:var(--ui-muted)}.breadcrumb b{color:var(--ui-accent-ink)}.canvas-header h1{font-size:26px;letter-spacing:-.8px;margin:12px 0 3px;font-weight:600}.canvas-header h1 em{font-family:Georgia,serif;font-weight:400;color:var(--ui-text)}.canvas-header p{margin:0;color:var(--ui-muted);font-size:13px}.canvas-status{font-size:11px;color:var(--ui-muted);white-space:nowrap;padding-bottom:4px}.canvas-toolbar{height:45px;border:1px solid var(--ui-border);border-bottom:0;border-radius:7px 7px 0 0;background:var(--ui-panel);display:flex;align-items:center;justify-content:space-between;padding:0 14px}.tabs{height:100%;display:flex;gap:22px}.tab{border:0;background:none;color:var(--ui-muted);font-size:12px;padding:0 2px;position:relative}.tab.active{color:var(--ui-text)}.tab.active:after{content:"";position:absolute;height:2px;background:var(--ui-surface);bottom:0;left:0;right:0}.toolbar-right{display:flex;align-items:center;gap:12px;color:var(--ui-muted);font-size:11px}.toolbar-separator{width:1px;height:17px;background:var(--ui-surface)}.checker-button{width:20px;height:20px;border:1px solid #666;border-radius:3px;background-color:#eee;background-image:linear-gradient(45deg,#bbb 25%,transparent 25%),linear-gradient(-45deg,#bbb 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#bbb 75%),linear-gradient(-45deg,transparent 75%,#bbb 75%);background-size:8px 8px;background-position:0 0,0 4px,4px -4px,-4px 0}.canvas-area{position:relative;flex:1;min-height:220px;display:flex;justify-content:center;align-items:center;overflow:auto;background:var(--ui-bg);border:1px solid var(--ui-border);background-image:radial-gradient(var(--ui-grid) .7px,transparent .7px);background-size:12px 12px}.canvas-area.dragging{outline:2px dashed var(--ui-focus);outline-offset:-8px}.artboard{position:relative;flex:none;height:min(78%,640px);max-width:85%;aspect-ratio:2/3;background:#fff;box-shadow:0 10px 40px var(--ui-shadow);transform-origin:center;transition:transform .15s ease}.artboard.checker{background-color:#eee;background-image:linear-gradient(45deg,#d5d5d5 25%,transparent 25%),linear-gradient(-45deg,#d5d5d5 25%,transparent 25%),linear-gradient(45deg,transparent 75%,#d5d5d5 75%),linear-gradient(-45deg,transparent 75%,#d5d5d5 75%);background-size:20px 20px;background-position:0 0,0 10px,10px -10px,-10px 0}.canvas-layer{position:absolute;inset:0;width:100%;height:100%;object-fit:fill}.hidden{display:none!important}.drop-hint{display:none;position:absolute;inset:15px;place-items:center;background:var(--ui-overlay);border:1px dashed var(--ui-selection-border);color:var(--ui-text);font-size:16px}.dragging .drop-hint{display:grid}.canvas-footer{height:48px;display:flex;justify-content:space-between;align-items:center;color:var(--ui-muted);font-size:11px}.footer-dot{background:var(--ui-surface);width:5px;height:5px}.zoom-controls{display:flex;align-items:center;gap:11px}.zoom-controls button{border:0;background:none;color:var(--ui-muted);padding:4px;display:grid;place-items:center}.zoom-controls svg{width:14px;height:14px}.zoom-controls span{min-width:30px;text-align:center}.zoom-controls .toolbar-separator{min-width:1px}.fit-button{font-size:11px}.settings-title{align-items:flex-start}.settings-title p{font-size:12px;color:var(--ui-muted);margin:7px 0 0}.setting-section{border-top:1px solid var(--ui-border);margin-top:24px;padding-top:20px}.section-title{display:flex;align-items:center;gap:10px;margin-bottom:19px}.setting-icon{width:33px;height:33px;border-radius:6px;display:grid;place-items:center;background:var(--ui-surface);color:var(--ui-text);font-size:19px}.color-setting{background:var(--ui-surface);color:var(--ui-text)}.shadow-setting{background:var(--ui-surface);color:var(--ui-muted)}.section-title strong{display:block;font-size:13px}.section-title div:nth-child(2) span{display:block;color:var(--ui-muted);font-size:11px;margin-top:2px}.chev{margin-left:auto;color:var(--ui-muted)}.setting-section>label:not(.check-row),#shadow-options label{display:flex;justify-content:space-between;font-size:12px;color:var(--ui-text);margin:16px 0 8px}.setting-section label>span,#shadow-options label span{color:var(--ui-text);font-size:11px}.setting-section input[type=range]{width:100%;height:4px;accent-color:var(--ui-accent);cursor:pointer}.range-labels{display:flex;justify-content:space-between;color:var(--ui-muted);font-size:10px;margin-top:5px}.check-row{display:flex;gap:8px;align-items:center;margin-top:13px;color:var(--ui-muted)}.check-row input{accent-color:var(--ui-accent)}.check-row span{color:var(--ui-muted)!important}.setting-section select{width:100%;background:var(--ui-surface);border:1px solid var(--ui-control-border);color:var(--ui-text);border-radius:5px;padding:9px;font-size:12px}.enabled-tag{margin-left:auto;font-size:9px;letter-spacing:.6px;color:var(--ui-accent-ink)}.color-section .section-title,.shadow-section .section-title{margin-bottom:10px}.color-section p{color:var(--ui-muted);font-size:11px;margin:0 0 0 43px;line-height:1.5}.switch{margin-left:auto;position:relative;width:33px;height:19px}.switch input{opacity:0;position:absolute}.switch input:focus-visible+span{outline:2px solid var(--ui-focus);outline-offset:3px}.switch span{display:block;width:33px;height:19px;border-radius:20px;background:var(--ui-toggle-off);transition:background .15s}.switch span:after{content:"";display:block;width:13px;height:13px;border-radius:50%;background:white;position:absolute;top:3px;left:3px;transition:transform .15s}.switch input:checked+span{background:var(--ui-accent)}.switch input:checked+span:after{background:var(--ui-on-accent);transform:translateX(14px)}.settings-bottom{margin-top:auto;padding-top:24px}.button.primary{width:100%;background:var(--ui-accent);border-color:var(--ui-accent);color:var(--ui-on-accent);padding:13px}.button.primary:hover,.button.export:hover{background:var(--ui-accent-hover)}.settings-bottom p{text-align:center;font-size:10px;color:var(--ui-muted)}.toast{position:fixed;left:50%;bottom:24px;transform:translate(-50%,20px);background:var(--ui-panel);color:var(--ui-text);padding:12px 18px;border:1px solid var(--ui-border);border-radius:7px;opacity:0;pointer-events:none;transition:.2s;z-index:10;max-width:90vw}.toast.show{opacity:1;transform:translate(-50%,0)}.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}@media(max-width:1100px){.workspace{grid-template-columns:52px 205px minmax(280px,1fr) 255px}.left-panel{padding:24px 13px}.settings-panel{padding:24px 15px}.canvas-section{padding:25px 18px 0}.canvas-header h1{font-size:22px}.topbar{gap:14px}.brand{min-width:160px}}@media(max-width:800px){.topbar{padding:0 14px}.project,.top-divider,.local-label,.rail{display:none}.workspace{height:auto;min-height:calc(100vh - 74px);display:flex;flex-direction:column}.left-panel{order:1;border:0;padding:18px}.left-note{display:none}.panel-rule{margin:16px 0}.layer-list{display:grid;grid-template-columns:repeat(2,1fr)}.canvas-section{order:0;height:70vh;min-height:480px;padding:20px 14px 0}.settings-panel{order:2;border:0;padding:22px}.canvas-header h1{font-size:21px}.top-actions{gap:5px}.button{padding:9px}.brand{min-width:0}.brand small{display:none}.setting-section{margin-top:17px}.settings-bottom{padding-top:20px}}@media(max-width:470px){.topbar .ghost{font-size:0}.topbar .ghost svg{width:18px;height:18px}.canvas-status,.toolbar-right>span:first-child{display:none}.canvas-header p{font-size:11px}.artboard{max-width:90%}}


## New file: studio/static/studio-theme.js
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else {
    root.StudioTheme = api;
    api.controller = api.bootstrap(root);
  }
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  const STORAGE_KEY = 'trazostudio.theme.v1';
  const validTheme = value => value === 'light' || value === 'dark';

  function readPreference(storage) {
    try {
      const value = storage?.getItem(STORAGE_KEY);
      return validTheme(value) ? value : null;
    } catch (_) { return null; }
  }

  function resolveTheme(storage, prefersDark) {
    return readPreference(storage) || (prefersDark ? 'dark' : 'light');
  }

  function createController({documentElement, storage, mediaQuery}) {
    let preference = readPreference(storage);
    let theme = preference || (mediaQuery?.matches ? 'dark' : 'light');
    let buttons = [], detachButtons = [];

    function render() {
      documentElement.dataset.theme = theme;
      documentElement.style.colorScheme = theme;
      for (const button of buttons) {
        const selected = button.dataset.themeChoice === theme;
        button.setAttribute('aria-pressed', String(selected));
        button.tabIndex = selected ? 0 : -1;
      }
    }

    function setTheme(value) {
      if (!validTheme(value)) return false;
      preference = theme = value;
      try { storage?.setItem(STORAGE_KEY, value); }
      catch (_) { /* The explicit choice still lasts for this session. */ }
      render();
      return true;
    }

    function disconnectButtons() {
      for (const detach of detachButtons) detach();
      detachButtons = [];
      buttons = [];
    }

    function connect(controls) {
      disconnectButtons();
      buttons = Array.from(controls).filter(button => validTheme(button.dataset.themeChoice));
      buttons.forEach((button, index) => {
        const click = () => setTheme(button.dataset.themeChoice);
        const keydown = event => {
          let next;
          if (event.key === 'ArrowRight' || event.key === 'ArrowDown') next = (index + 1) % buttons.length;
          else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') next = (index + buttons.length - 1) % buttons.length;
          else if (event.key === 'Home') next = 0;
          else if (event.key === 'End') next = buttons.length - 1;
          else return;
          event.preventDefault();
          setTheme(buttons[next].dataset.themeChoice);
          buttons[next].focus();
        };
        button.addEventListener('click', click);
        button.addEventListener('keydown', keydown);
        detachButtons.push(() => {
          button.removeEventListener('click', click);
          button.removeEventListener('keydown', keydown);
        });
      });
      render();
    }

    function systemChanged(event) {
      if (preference) return;
      theme = event.matches ? 'dark' : 'light';
      render();
    }
    if (mediaQuery?.addEventListener) mediaQuery.addEventListener('change', systemChanged);
    else mediaQuery?.addListener?.(systemChanged);
    render();
    return {setTheme, connect, getTheme:() => theme, destroy() {
      disconnectButtons();
      if (mediaQuery?.removeEventListener) mediaQuery.removeEventListener('change', systemChanged);
      else mediaQuery?.removeListener?.(systemChanged);
    }};
  }

  function bootstrap(host) {
    if (!host?.document) return null;
    let storage, mediaQuery;
    try { storage = host.localStorage; } catch (_) { /* Storage can be denied before getItem. */ }
    try { mediaQuery = host.matchMedia('(prefers-color-scheme: dark)'); } catch (_) { /* Default to light. */ }
    const controller = createController({documentElement:host.document.documentElement, storage, mediaQuery});
    const connect = () => controller.connect(host.document.querySelectorAll('[data-theme-choice]'));
    if (host.document.readyState === 'loading') host.document.addEventListener('DOMContentLoaded', connect, {once:true});
    else connect();
    return controller;
  }

  return {STORAGE_KEY, resolveTheme, createController, bootstrap};
});


## New file: studio/static/theme.css
/* Interface colors are independent of artwork, masks and zone colors. */
:root,
:root[data-theme="light"] {
  color-scheme: light;
  --ui-bg: #F5F3EE;
  --ui-panel: #FFFFFF;
  --ui-surface: #F5F3EE;
  --ui-surface-hover: #EAECE7;
  --ui-overlay: #FFFFFFF5;
  --ui-text: #142C35;
  --ui-muted: #52656D;
  --ui-border: #CDD4D3;
  --ui-control-border: #75878E;
  --ui-selected-bg: #FCE9D8;
  --ui-selected-text: #142C35;
  --ui-selection-border: #142C35;
  --ui-focus: #142C35;
  --ui-accent-ink: #142C35;
  --ui-warning: #875011;
  --ui-warning-bg: #FFF0D8;
  --ui-warning-border: #9B691F;
  --ui-success: #32674A;
  --ui-danger: #A92F35;
  --ui-scrollbar: #75878E;
  --ui-toggle-off: #667982;
  --ui-grid: #142C3514;
  --ui-shadow: #142C3526;
  --ui-backdrop: #0F202770;
}

:root[data-theme="dark"] {
  color-scheme: dark;
  --ui-bg: #0F2027;
  --ui-panel: #142C35;
  --ui-surface: #1C3741;
  --ui-surface-hover: #294751;
  --ui-overlay: #142C35F5;
  --ui-text: #F5F3EE;
  --ui-muted: #B1C0C5;
  --ui-border: #39515A;
  --ui-control-border: #66818C;
  --ui-selected-bg: #403D31;
  --ui-selected-text: #F5F3EE;
  --ui-selection-border: #F28C35;
  --ui-focus: #F28C35;
  --ui-accent-ink: #F28C35;
  --ui-warning: #FFCF8D;
  --ui-warning-bg: #3B3020;
  --ui-warning-border: #BC8C4E;
  --ui-success: #A8D9B8;
  --ui-danger: #FFB5AC;
  --ui-scrollbar: #66818C;
  --ui-toggle-off: #52656D;
  --ui-grid: #FFFFFF09;
  --ui-shadow: #00000066;
  --ui-backdrop: #071219BF;
}

:root {
  --ui-accent: #F28C35;
  --ui-accent-hover: #E57D25;
  --ui-on-accent: #142C35;
  --ui-canvas-selection: #A85815;
  --bg: var(--ui-bg);
  --panel: var(--ui-panel);
  --surface: var(--ui-surface);
  --line: var(--ui-border);
  --muted: var(--ui-muted);
  --text: var(--ui-text);
  --purple: var(--ui-accent-ink);
}

html { background: var(--ui-bg); }
::selection { background: var(--ui-selected-bg); color: var(--ui-selected-text); }

/* The supplied logo keeps its original colors on a white plate. */
.brand .brand-logo {
  display: block;
  flex: none;
  width: 42px;
  height: 42px;
  object-fit: contain;
  background: #FFFFFF;
  border-radius: 6px;
}
.brand .brand-name {
  color: var(--ui-text);
  font-size: 18px;
  font-weight: 650;
  letter-spacing: -.5px;
  white-space: nowrap;
}
.theme-switch {
  display: inline-flex;
  flex: none;
  gap: 2px;
  align-items: center;
  padding: 3px;
  border: 1px solid var(--ui-control-border);
  border-radius: 7px;
  background: var(--ui-panel);
}
.theme-switch .theme-choice {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  min-width: 32px;
  min-height: 30px;
  padding: 5px 7px;
  border: 1px solid transparent;
  border-radius: 4px;
  background: transparent;
  color: var(--ui-muted);
  font-size: 12px;
  font-weight: 600;
  line-height: 1;
  cursor: pointer;
}
.theme-switch .theme-choice:hover { background: var(--ui-surface-hover); color: var(--ui-text); }
.theme-switch .theme-choice[aria-pressed="true"] {
  border-color: var(--ui-selection-border);
  background: var(--ui-selected-bg);
  color: var(--ui-selected-text);
}
.theme-switch .theme-choice svg { flex: none; width: 16px; height: 16px; }
.theme-switch .theme-choice:focus-visible { outline: 2px solid var(--ui-focus); outline-offset: 2px; }
@media (max-width: 1150px) {
  .theme-choice-label { display: none; }
}
@media (max-width: 600px) {
  .brand .brand-logo { width: 32px; height: 32px; border-radius: 4px; }
  .brand .brand-name { display: none; }
  .theme-switch { gap: 1px; padding: 2px; border-radius: 5px; }
  .theme-switch .theme-choice { min-width: 27px; min-height: 28px; padding: 5px; }
  .theme-switch .theme-choice svg { width: 15px; height: 15px; }
}


## New file: tests/studio_theme.test.cjs
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {STORAGE_KEY, resolveTheme, createController, bootstrap} = require('../studio/static/studio-theme.js');

function storage(initial = null) {
  let value = initial;
  return {getItem(key) { assert.equal(key, STORAGE_KEY); return value; },
    setItem(key, next) { assert.equal(key, STORAGE_KEY); value = next; }, get value() { return value; }};
}
function media(matches) {
  const handlers = new Set();
  return {matches, addEventListener(type, fn) { assert.equal(type, 'change'); handlers.add(fn); },
    removeEventListener(type, fn) { handlers.delete(fn); },
    change(value) { this.matches = value; for (const fn of handlers) fn({matches:value}); },
    get listenerCount() { return handlers.size; }};
}
function button(choice) {
  const handlers = new Map();
  return {dataset:{themeChoice:choice}, attrs:{}, tabIndex:0, focusCount:0,
    setAttribute(key, value) { this.attrs[key] = value; },
    addEventListener(type, handler) { handlers.set(type, handler); },
    removeEventListener(type, handler) { if (handlers.get(type) === handler) handlers.delete(type); },
    focus() { this.focusCount++; }, click() { handlers.get('click')?.({}); },
    key(key) { let prevented = false; handlers.get('keydown')?.({key, preventDefault() { prevented = true; }}); return prevented; }};
}
function setup(initial, dark = false) {
  const store = storage(initial), query = media(dark), root = {dataset:{}, style:{}};
  const controller = createController({documentElement:root, storage:store, mediaQuery:query});
  return {store, query, root, controller};
}

test('a saved explicit theme overrides the system preference', () => {
  assert.equal(resolveTheme(storage('light'), true), 'light');
  assert.equal(resolveTheme(storage('dark'), false), 'dark');
});
test('first use and malformed preferences follow the system without writing storage', () => {
  for (const initial of [null, '', 'LIGHT', '{invalid}', 'system']) {
    const {root, store} = setup(initial, true);
    assert.equal(root.dataset.theme, 'dark');
    assert.equal(root.style.colorScheme, 'dark');
    assert.equal(store.value, initial);
    assert.equal(resolveTheme(storage(initial), false), 'light');
  }
});
test('the system is followed live until an explicit selection', () => {
  const {root, query, controller, store} = setup(null, false);
  query.change(true);
  assert.equal(root.dataset.theme, 'dark');
  assert.equal(store.value, null);
  controller.setTheme('light');
  query.change(true);
  assert.equal(root.dataset.theme, 'light');
  assert.equal(store.value, 'light');
});
test('selection updates both buttons, roving focus and persistence', () => {
  const {root, controller, store} = setup(null, false), buttons = [button('light'), button('dark')];
  controller.connect(buttons);
  assert.equal(buttons[0].attrs['aria-pressed'], 'true');
  assert.equal(buttons[1].tabIndex, -1);
  buttons[1].click();
  assert.equal(root.dataset.theme, 'dark');
  assert.equal(buttons[0].attrs['aria-pressed'], 'false');
  assert.equal(buttons[1].attrs['aria-pressed'], 'true');
  assert.equal(buttons[1].tabIndex, 0);
  assert.equal(store.value, 'dark');
  assert.equal(resolveTheme(store, false), 'dark');
});
test('arrow, home and end keys select and focus themes without scrolling', () => {
  const {controller, root} = setup('light', false), buttons = [button('light'), button('dark')];
  controller.connect(buttons);
  assert.equal(buttons[0].key('ArrowRight'), true);
  assert.equal(root.dataset.theme, 'dark');
  assert.equal(buttons[1].focusCount, 1);
  buttons[1].key('Home');
  assert.equal(root.dataset.theme, 'light');
  buttons[0].key('End');
  assert.equal(root.dataset.theme, 'dark');
  assert.equal(buttons[1].key('Escape'), false);
});
test('a blocked store does not prevent selection or make the system overwrite it', () => {
  const blocked = {getItem() { throw Error('blocked'); }, setItem() { throw Error('blocked'); }};
  const root = {dataset:{}, style:{}}, query = media(true);
  const controller = createController({documentElement:root, storage:blocked, mediaQuery:query});
  assert.equal(root.dataset.theme, 'dark');
  assert.doesNotThrow(() => controller.setTheme('light'));
  query.change(true);
  assert.equal(root.dataset.theme, 'light');
});
test('invalid choices do not modify the current preference', () => {
  const {controller, root, store} = setup('dark', false);
  assert.equal(controller.setTheme('sepia'), false);
  assert.equal(root.dataset.theme, 'dark');
  assert.equal(store.value, 'dark');
});
test('reconnecting controls and destroying do not leave duplicate events', () => {
  const {controller, query, root} = setup(null, false), buttons = [button('light'), button('dark')];
  controller.connect(buttons);
  controller.connect(buttons);
  assert.equal(query.listenerCount, 1);
  controller.destroy();
  assert.equal(query.listenerCount, 0);
  buttons[1].click();
  query.change(true);
  assert.equal(root.dataset.theme, 'light');
});
test('bootstrap tolerates denied localStorage access and missing media support', () => {
  const root = {dataset:{}, style:{}};
  const host = {document:{documentElement:root, readyState:'complete', querySelectorAll:() => []},
    get localStorage() { throw Error('blocked getter'); }, matchMedia() { throw Error('unavailable'); }};
  assert.doesNotThrow(() => bootstrap(host));
  assert.equal(root.dataset.theme, 'light');
});
test('browser bootstrap is loaded before styles and exposes a named theme selector', () => {
  const html = fs.readFileSync(path.join(__dirname, '../studio/static/index.html'), 'utf8');
  const script = html.match(/<script\b[^>]*src="\/static\/studio-theme\.js[^\"]*"[^>]*>/);
  assert.ok(script, 'early theme bootstrap must exist');
  assert.ok(script.index < html.indexOf('rel="stylesheet"'));
  assert.doesNotMatch(script[0], /\b(?:async|defer|type="module")\b/);
  assert.match(html, /aria-label="Tema de la interfaz"/);
  assert.match(html, /data-theme-choice="light"/);
  assert.match(html, /data-theme-choice="dark"/);
});


## New file: experiments/visual-identity-browser-check.js
// Run with Playwright browser_run_code_unsafe against the temporary Studio preview.
async (page) => {
  const root = 'C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/.worktrees/visual-identity/';
  const output = root + 'experiments/evidence-studio-editor/visual-identity/';
  const browser = page.context().browser(), checks = [], errors = [];
  const context = await browser.newContext({viewport:{width:1600,height:1050}, colorScheme:'dark'});
  const p = await context.newPage();
  p.on('pageerror', error => errors.push(error.message));
  const check = (name, pass) => { checks.push({name, pass:Boolean(pass)}); if (!pass) throw Error(name); };
  const theme = () => p.evaluate(() => document.documentElement.dataset.theme);
  const choose = value => p.locator(`[data-theme-choice="${value}"]`).click();
  try {
    await p.goto('http://127.0.0.1:8768');
    await p.waitForFunction(() => window.StudioEditor && state.file);
    check('first use follows a dark system', await theme() === 'dark');
    check('the dark panel uses the approved petroleum', await p.locator('.topbar').evaluate(n => getComputedStyle(n).backgroundColor) === 'rgb(20, 44, 53)');
    await p.emulateMedia({colorScheme:'light'});
    await p.waitForFunction(() => document.documentElement.dataset.theme === 'light');
    check('system changes are followed before an explicit choice', await theme() === 'light');
    check('following the system does not persist an explicit choice', await p.evaluate(() => localStorage.getItem(StudioTheme.STORAGE_KEY)) === null);
    await p.locator('[data-theme-choice="light"]').focus();
    await p.keyboard.press('ArrowRight');
    check('keyboard selects dark and moves focus', await p.locator('[data-theme-choice="dark"]').evaluate(n => n === document.activeElement && n.getAttribute('aria-pressed') === 'true'));
    await p.emulateMedia({colorScheme:'light'});
    check('an explicit choice overrides subsequent system changes', await theme() === 'dark');
    await p.reload();
    await p.waitForFunction(() => window.StudioEditor && state.file);
    check('the explicit theme survives reload', await theme() === 'dark');
    await choose('light');
    check('light mesa uses the supplied ivory', await p.locator('.canvas-section').evaluate(n => getComputedStyle(n).backgroundColor) === 'rgb(245, 243, 238)');
    check('the official logo is decoded', await p.locator('.brand-logo').evaluate(n => n.complete && n.naturalWidth > 0));

    await p.locator('#project-input').setInputFiles(root + 'docs/assets/tutorial-trazos/maniqui-ejemplo.trazo');
    await p.waitForFunction(() => state.result && StudioEditor.serialize().document.zones.length > 0);
    await p.locator('button[data-editor-mode="traces"]').click();
    if (!await p.locator('#editor-zones-panel').isVisible()) await p.locator('#editor-zones-toggle').click();
    await p.locator('#editor-show-zones').check();
    for (const value of ['light','dark']) {
      await choose(value);
      check(`zone overlays show translucent color without inherited outlines in ${value} theme`, await p.locator('.editor-zone-overlay path').evaluateAll(nodes =>
        nodes.length > 0 && nodes.every(node => getComputedStyle(node).stroke === 'none' && Number(getComputedStyle(node).fillOpacity) > 0 && Number(getComputedStyle(node).fillOpacity) < 1)));
    }
    await choose('light');
    await p.locator('#editor-sequence-list [data-selection-id]').first().click();
    const before = await p.evaluate(() => ({editor:StudioEditor.serialize(), svg:StudioEditor.svg(),
      files:state.result.files, dirty:state.dirty, zoom:state.zoom,
      selected:[...document.querySelectorAll('#editor-sequence-list [aria-pressed=true]')].map(n => n.dataset.selectionId)}));
    check('selected stroke uses a theme-independent canvas selection token', await p.locator('#editor-stroke-canvas [data-drawing-id]').first().getAttribute('stroke') === 'var(--ui-canvas-selection)');
    await p.screenshot({path:output + 'studio-light.png'});
    await choose('dark');
    await p.screenshot({path:output + 'studio-dark.png'});
    const after = await p.evaluate(() => ({editor:StudioEditor.serialize(), svg:StudioEditor.svg(),
      files:state.result.files, dirty:state.dirty, zoom:state.zoom,
      selected:[...document.querySelectorAll('#editor-sequence-list [aria-pressed=true]')].map(n => n.dataset.selectionId)}));
    check('changing theme preserves the document, selection, zoom, dirty state and exported bytes', JSON.stringify(before) === JSON.stringify(after));
    check('SVG export contains artwork colors and no interface tokens', !after.svg.includes('--ui-'));
    check('zone colors remain distinct', await p.locator('#editor-groups-list [data-zone-id]').count() > 1);
    await p.locator('.editor-file-menu > summary').click();
    await p.screenshot({path:output + 'file-menu-dark.png'});
    await p.locator('.editor-file-menu > summary').click();
    await p.locator('#editor-versions').click();
    check('versions dialog follows dark surfaces', await p.locator('#editor-versions-dialog').evaluate(n => getComputedStyle(n).backgroundColor) === 'rgb(20, 44, 53)');
    await p.screenshot({path:output + 'versions-dark.png'});
    await p.locator('#editor-versions-dialog form button').click();
    await p.locator('button[data-editor-mode="mask"]').click();
    await p.locator('[data-editor-tool="remove"]').click();
    await choose('light');
    check('mask brush controls remain available after theme change', await p.locator('.editor-brush-controls').isVisible());
    await p.screenshot({path:output + 'mask-light.png'});

    const mobile = await context.newPage();
    await mobile.setViewportSize({width:390,height:844});
    await mobile.goto('http://127.0.0.1:8768');
    await mobile.waitForFunction(() => window.StudioEditor && state.file);
    const bounds = await mobile.evaluate(() => {
      const selectors=['.brand','.editor-file-menu','.project','.theme-switch','#focus-mode','.editor-export-menu'];
      return {width:innerWidth, scroll:document.documentElement.scrollWidth,
        boxes:selectors.map(s=>{const r=document.querySelector(s).getBoundingClientRect();return {selector:s,x:r.x,right:r.right,width:r.width};})};
    });
    const brand=bounds.boxes[0], file=bounds.boxes[1];
    check('mobile header reserves visible space for the official logo', brand.width >= 30 && brand.right <= file.x);
    check('mobile header keeps controls inside the viewport', bounds.scroll <= bounds.width && bounds.boxes.every(b => b.x >= 0 && b.right <= bounds.width));
    await mobile.screenshot({path:output + 'mobile-light.png'});
    await mobile.getByRole('button',{name:'Tema oscuro',exact:true}).click();
    await mobile.screenshot({path:output + 'mobile-dark.png'});
    for (const width of [320,375,600,768,1024,1280]) {
      await mobile.setViewportSize({width,height:844});
      const fits = await mobile.evaluate(() => {
        const elements=['.brand','.editor-file-menu','.project','.theme-switch','.editor-export-menu'];
        return document.documentElement.scrollWidth <= innerWidth && elements.every(selector => {
          const node=document.querySelector(selector), r=node.getBoundingClientRect();
          return getComputedStyle(node).display !== 'none' && r.width > 0 && r.x >= 0 && r.right <= innerWidth;
        });
      });
      check(`header retains branding and controls without horizontal overflow at ${width}px`, fits);
      if (width === 320) await mobile.screenshot({path:output + 'mobile-320.png'});
    }
    await mobile.close();
    await p.evaluate(() => localStorage.setItem(StudioTheme.STORAGE_KEY, 'invalid-theme'));
    await p.emulateMedia({colorScheme:'dark'});
    await p.reload();
    await p.waitForFunction(() => window.StudioEditor && state.file);
    check('a malformed stored preference falls back to the system', await theme() === 'dark');

    const blockedContext = await browser.newContext({viewport:{width:1280,height:900},colorScheme:'dark'});
    try {
      await blockedContext.addInitScript(() => {
        Object.defineProperty(window, 'localStorage', {get() { throw new DOMException('Blocked', 'SecurityError'); }});
      });
      const blocked = await blockedContext.newPage();
      blocked.on('pageerror', error => errors.push(error.message));
      await blocked.goto('http://127.0.0.1:8768');
      await blocked.waitForFunction(() => window.StudioEditor && state.file);
      check('the real application starts when localStorage access is denied', await blocked.evaluate(() => document.documentElement.dataset.theme) === 'dark');
      await blocked.getByRole('button',{name:'Tema claro',exact:true}).click();
      await blocked.emulateMedia({colorScheme:'dark'});
      check('theme selection still works with blocked browser storage', await blocked.evaluate(() => document.documentElement.dataset.theme) === 'light');
    } finally { await blockedContext.close(); }
    check('browser execution has no uncaught errors', errors.length === 0);
    return {checks, errors};
  } finally { await context.close(); }
}
