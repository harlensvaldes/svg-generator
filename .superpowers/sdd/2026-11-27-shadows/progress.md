# SDD ledger — plan: docs/superpowers/plans/2026-11-27-shadows.md

Base: dde75473108764dfbb4ba9e0fe356fd98ec14339. Working branch feat/svg-engine.
Preexisting user files: Designer.png, examples/avion 1945/, resultado.svg.
User added sombreado.png during execution. Preserve all of them.

Ruling: user said to try the proposed relief approach with an independent --shadows
option; implement locally without another routine permission question. No publication.
Ruling: use existing feature checkout and narrow file edits; no branch/worktree mutation.
Ruling: switch default to fine dark ascending hatching after the user's second
reference; existing line art must remain unchanged. Convex volume shading only;
contact and ground shadows still need scene/depth inference.

Task 1: tests written first. Eight new tests RED because TraceOptions lacks shadows;
then eight GREEN. Default unicorn hash preserved. CLI test RED on unrecognized
arguments, then GREEN. Style test RED on light blue-gray color, then GREEN after
changing width, direction, tone thresholds and color. Ten shadow tests GREEN.

Task 2: initial Designer render inspected in Chromium. First gray-blue prototype
had 1016 drawing paths and 2025 hatches. Superseded by the dark style; regenerate
all demonstration artifacts before delivery. Independent review pending.

Task 1: complete, 13 shadow tests and 34 original tests GREEN (47 total).
Task 2: complete, CLI generates final Designer examples. 1016 drawing paths
preserved exactly plus 1719 shadow paths; repeated SVG exact. Final Chromium
render has no invalid/clipped paths and zero overlap with source dark ink.

Final: fixed source pixel loss in reduction - dedicated clipping_barrier test
RED then GREEN with conservative boolean pooling.
Final: fixed tightly cropped closed regions - tightly_cropped test RED then
GREEN with padded closing and actual edge connectivity.
Final: fixed unequal report metric scopes - report_compares test RED then GREEN,
drawing optimization and total travel now separate. Full suite 47/47 GREEN.
Final: minor (deferred): exactly reaching the path cap can conservatively flag
truncation even if all strokes fit. No effect on current sample below the cap.
Final: gap repair convention documented as a user-visible limitation.
Final: reviewer did not judge aesthetic acceptance or actual VideoScribe behavior;
these are explicitly pending rather than inferred from the browser render.

User files dino.png and dino.svg appeared during execution; left untouched.
No git staging, commit, push or cleanup was performed for this feature.
