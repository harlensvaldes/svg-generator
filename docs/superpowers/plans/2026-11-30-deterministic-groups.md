# Deterministic Groups Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Deliver independent groups/zones, reversible drawing policies and freehand lasso selection.

**Architecture:** Upgrade the existing editor document without duplicating geometry. A bounded deterministic Python analysis proposes primary zones and roles from the applied mask and sampled SVG paths. Browser tools edit memberships and sequence independently; exports retain ordered SVG paths.

**Tech Stack:** Existing Python/NumPy/SciPy/scikit-image/Pillow/FastAPI, plain JS/CSS/SVG, unittest/node:test/Playwright.

**Spec:** `docs/superpowers/specs/2026-11-30-deterministic-groups-design.md`

## Global Constraints

- Worktree `.worktrees/deterministic-groups`, branch `feat/deterministic-groups`, base d10299a; no merge/push.
- Preserve source images, curve geometry, direction, existing manual edits and original exports.
- One primary zone per stroke; overlapping collections/groups; one occurrence per sequence.
- Analysis grid max 320; max 32 markers; geometry max 500000 samples; no random state or new dependencies.
- User authorizes design and immediate implementation; do not add an approval gate. Execute inline, then one focused independent review.

## Review Focus

- Interleaved and overlapping memberships must not reorder or duplicate exported paths.
- Old .trazo documents and stored versions must migrate before editing and retain exact manual order.
- Regeneration, pending mask edits and asynchronous analysis must never attach stale assignments to new geometry.
- Lasso must use length and correct image coordinates; cancellation, modifiers and multiple pointers must preserve selection.
- Disconnected objects, open contours, tiny circles and repeated mechanical details must yield finite, bounded, repeatable assignments rather than hundreds of automatic zones.

### Task 1: Independent document memberships and drawing policies

**Files:** Modify `studio/static/editor-document.js`, `tests/editor_document.test.cjs`; create `tests/editor_groups.test.cjs`.

**Interfaces:** `upgrade(doc)`, `group(doc,ids,name)`, `ungroup(doc,ids)`, `assignZone(doc,ids,zoneId)`, `createZone(doc,ids,name)`, `applyAnalysis(doc,result)`, `setOrderPolicy(doc,policy,geometry)`; immutable returned version-2 documents. `strokes` order is sequence; `groups[].members` independent. `manualOrder`, `orderPolicy`, `orderStale`, `zones` as specified.

- [x] RED: tests for grouping nonadjacent IDs without reordering, overlapping groups, moving a single member, legacy migration, invalid memberships, manual/policy round trip and geometry/direction preservation.
- [x] Implement strict upgrade/validation and independent membership operations. Keep existing path parsing, reversal, mask validation and history.
- [x] Implement policy sorting by zone/pass then deterministic endpoint proximity; save/restore manual IDs. Reclassification preserves sequence and marks automatic policy stale.
- [x] Run Node document tests; expected all pass, including updated old tests whose contiguous-group requirement is deliberately superseded.

### Task 2: Deterministic zone analysis and API

**Files:** Create `svg_generator/grouping.py`, `studio/grouping.py`, `tests/test_grouping.py`; modify `studio/app.py` for router registration.

**Interfaces:** `analyze_zones(rgb, ink_mask, strokes)` → `{version:1,grid:{width,height},zones:[{id,name,path,bounds}],assignments:{id:{zone,pass,exterior}},metrics}`. `POST /api/stroke-zones` accepts source file, generated mask PNG and JSON sampled `strokes`, plus ink_mode; returns 422 for invalid data. No original-image mutation.

- [x] RED: synthetic connected lobes, isolated objects, many small interiors, micro short-and-thin conjunction, reorder-invariant input, complete unique assignments and invalid geometry.
- [x] Implement bounded silhouette/marker/watershed proposal, deterministic merges/ties, dominant-length assignment, outer and pass classification.
- [x] Add API validation for dimensions, formats, upload/sample limits, IDs, finite coordinates/width/length and empty masks. Tests include a real endpoint request.
- [x] Calibrate against copied references; keep scalar parameters documented in module. Expected complete IDs, repeatable output and bounded zones on all 15; inspect overlays rather than infer semantic accuracy.

### Task 3: Lasso geometry and controller

**Files:** Create `studio/static/stroke-selection.js`, `studio/static/stroke-lasso.js`, `tests/stroke_selection.test.cjs`, `tests/stroke_lasso.test.cjs`.

**Interfaces:** pure `StrokeSelection.measure(points,polygon)` returns `{insideLength,totalLength,touches}`; `select(geometry,polygon,criterion)` returns IDs. `StrokeLasso.attach({...})` binds SVG pointer gestures using injected geometry/selection callbacks; returns cancel(). Geometry cache samples real SVG curves by uniform length for both lasso and backend analysis.

- [x] RED: majority vs touch, unequal segments, concave/self-crossing shapes, boundary-only contact, degenerate gestures, add/remove selection and cancellation/second-pointer protection.
- [x] Implement length-weighted polygon clipping and boundary intersections. Implement bounded native SVG sampling/cache and transformed pointer coordinates.
- [x] Implement live provisional highlight without rebuilding the whole document, pointer capture, Escape/Space cancellation and accessible modifier controls.
- [x] Run geometry/controller tests; expected literal fixtures pass and input geometry remains unchanged.

### Task 4: Studio integration, preservation and delivery

**Files:** Modify `studio/static/studio-editor.js`, `studio/static/studio-editor.css`, `studio/static/index.html`, `tests/editor_sequence_controls.test.cjs`; add UI request/migration regressions as needed; update README/guide. Create `experiments/grouping-reference-check.py` and corpus evidence in ignored `experiments/evidence-studio-editor`.

**Interfaces:** Analysis request captures source/result/sequence/revision and rejects stale responses. `applyAnalysis` updates classification only. Project/history/version restoration upgrades documents before rendering. SVG export/playback loops sequence exactly once.

- [x] RED/browser checks for interleaved group creation without order change, new lasso controls and old-project migration.
- [x] Replace contiguous group rendering/reorder restrictions with separate Groups/Sequence views. Add policy buttons, group rename/dissolution, zone assignment/creation, manual corrections and optional zone overlay. Maintain right sidebar and existing Mask/Color behavior.
- [x] Integrate lasso and guarded asynchronous analysis; disable analysis while mask edits are pending. Reuse sampled geometry; new grouping does not regenerate strokes.
- [x] Verify real corpus, zoom/pan/touch, undo/redo, applied-vs-pending mask behavior, version restore, .trazo round trip and ordered SVG/ZIP exports in browser. Desktop/mobile no overflow.
- [x] Run full Python and Node suites plus syntax/diff checks, then focused independent review. Reproduce/fix material findings RED→GREEN; no automatic merge or publication.
- [x] Record measured quality/limits and final test counts in progress ledger; retain new worktree for review and confirm main/previous worktree untouched.
