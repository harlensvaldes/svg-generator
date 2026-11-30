# Mask Color and Performance Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Rebuild color under manually erased ink and make mask brushing local and responsive.

**Architecture:** Share one corrected color selection across raster/vector generation and palette analysis. Cache a binary base mask in the browser and rasterize edits locally with the same pixel geometry as Python. Measure local editing before deciding whether WebGPU is warranted.

**Tech Stack:** Python unittest, NumPy/SciPy/Pillow, FastAPI; JavaScript typed arrays, Canvas 2D, node:test, Playwright.

**Spec:** `docs/superpowers/specs/2026-11-30-mask-color-performance-design.md`

## Global Constraints

- Work only in `.worktrees/studio-editor`, branch `feat/studio-editor`; preserve existing uncommitted work. No commit, merge or push.
- No new dependencies. Preserve source PNG/JPEG and old projects. Existing fill-under-ink remains optional.
- Brush geometry: circular capsules, pixel centers (x+0.5,y+0.5), radius size/2, source-image coordinates, clipping at image borders; sizes 1-256.
- Palette analysis consumes corrections from the generated result, not unapplied edits.
- Measure actual durations and request counts; no GPU or speedup claim without evidence.

## Review Focus

- Add/remove overlap and undo must not leave a stale color repair or uncommitted local ink.
- Erasing a silhouette or crossing intentional white areas must not spread color into exterior transparency.
- Pending mask edits must not alter the palette of the last generated result.
- Rapid detection changes, new uploads and generation must invalidate outdated base-mask responses.
- Local and server masks must agree at fractional coordinates, tiny/large brush sizes and canvas edges.

### Task 1: Localized erased-ink color reconstruction

**Files:**
- Create `svg_generator/mask_color.py`, `tests/test_mask_color.py`.
- Modify `studio/app.py`, `studio/static/app.js`, `studio/static/index.html`.

**Interfaces:**
- Produces `edited_color_selection(prepared, edits, *, selection=None)` returning the existing 5-element color-selection tuple, without mutation.
- `_color_group_variants(..., mask_edits=None)` and `/api/color-groups` accept ordered mask edits. Missing edits mean the existing behavior.
- `_convert` includes `color_group_options.mask_edits` as an applied snapshot and uses the repaired selection for both PNG and SVG.
- `analyzeColorGroups()` posts `state.result.color_group_options.mask_edits`.

- [x] Write failing `unittest` cases for an erased mouth filled with exact flat skin RGB, unchanged outer/background/white areas, remaining ink, added-only edits, overlapping add/remove, magenta and no valid neighboring sample.
- [x] Run `python -m unittest discover -s tests -p test_mask_color.py -v`; expect the new missing interface or unrepaired pixel to fail.
- [x] Implement selection reconstruction with interior non-ink samples, applying repair only to net erased original ink. Reuse original foreground/alpha and immutable selection copies.
- [x] Integrate conversion, API palette analysis and the generated snapshot. Add regression checks for PNG/SVG/palette pixel agreement and legacy requests without edits.
- [x] Run focused mask/color tests and Node palette network tests. Expected: all pass.

### Task 2: Canonical local mask rasterization and performance

**Files:**
- Create `studio/static/mask-raster.js`, `tests/mask_raster.test.cjs`, shared brush fixtures and a Python parity test.
- Modify `svg_generator/mask_edits.py`, `studio/static/studio-editor.js`, `studio/static/app.js`, `studio/static/index.html`, `tests/mask_preview.test.cjs`.

**Interfaces:**
- UMD `MaskRaster.paint(mask, width, height, edit)` mutates a binary Uint8Array and returns a clipped dirty rectangle or null. `MaskRaster.apply(mask, width, height, edits)` returns a copy with ordered operations applied.
- Python `apply_mask_edits(mask, edits)` retains its signature and validation, sharing the documented capsule geometry.
- `StudioEditor.refreshMaskPreview(force=false)` returns true only when it can render from a matching cached base. `StudioEditor.localMaskPreview` advertises that server preview requests must omit edits; `maskPreview(encoded)` stores a decoded base and applies current edits.
- Cache validity covers source identity and mask-affecting controls. Undo/cancel/restore rebuild locally. Generation remains authoritative in Python.

- [x] Measure current gesture-to-preview duration and request count on a real image; save evidence in the ignored worktree evidence directory.
- [x] Write failing geometry fixtures for disks, diagonals, polylines, fractional positions, clipping and ordered operations; assert identical Python/JS binary pixels and immutable inputs for apply.
- [x] Implement the canonical rasterizers. Apply only new edits and dirty pixels during normal brushing; rebuild from base when history diverges.
- [x] Make matching cache hits avoid the request and the 300 ms wait. Keep existing abort/sequence protection on cache misses and settings changes. Add tests for stale responses, history, pending settings and pointer cancellation.
- [x] Browser-check parity between local preview and generated mask, undo/redo, zoom/pan, reopening, palette repair and exports. Measure local gestures and representative raster operations; inspect GPU availability without requiring it.
- [x] Run full Python and Node suites, syntax checks, diff checks and focused independent review. Update README/guide with color repair and measured limits; confirm main's original status.

## Completion

Keep the worktree and all reviewable changes. Record results in
`docs/superpowers/plans/2026-11-30-mask-color-performance-progress.md`.
Execution is authorized by the user's explicit instruction to plan and then begin;
no additional approval or implementation-method question is required.
