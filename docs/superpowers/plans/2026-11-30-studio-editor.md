# Studio Editor Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans to implement this plan task-by-task. Execution is authorized by the user; do not request routine confirmation again.

**Goal:** Deliver an isolated, functional studio for mask correction and manual drawing sequence.

**Architecture:** A pure editor document/history module owns manual operations. A browser controller connects it to existing generation, SVG rendering, projects and downloads. A bounded server-side mask-edit adapter applies the same image-coordinate brush operations to the tracing mask without modifying original color or shadow preparation.

**Tech Stack:** Existing Python 3.12/FastAPI, Pillow/NumPy, browser JavaScript, Node test runner; no frontend framework migration.

**Spec:** ../specs/2026-11-30-studio-editor-design.md

## Global Constraints

- All changes in .worktrees/studio-editor on feat/studio-editor, based on e96f94fb4941a08398c83df898196bcee08e9fd7.
- Preserve main and its existing untracked examples/prompt-sketch-drawing.md and output/imagegen/.
- Preserve existing .trazo projects, color editing, shadows and exports.
- No free geometry splitting/joining, publication, merge or commit requested.

## Review Focus

- Mask coordinates stay correct after zoom, pan and pointer leaving the canvas.
- Malformed imported edits, oversized payloads and non-finite coordinates fail before replacing a project.
- Canceled or failed generation preserves the previous result and its manual edits.
- Exported stroke order/direction matches the edited preview, including edited color ZIPs.
- Small screens, keyboard selection and long stroke lists remain usable.

## Task 1 — Editor document and history

**Files:** create studio/static/editor-document.js and tests/editor_document.test.cjs.
**Interfaces:** EditorDocument.create(width,height), validate(document), commit(history,label,next), undo(history), redo(history), move(document,ids,target), group(document,ids,name), reversePath(d). Documents contain stroke records, named groups and mask operations; history entries represent whole gestures.

- [x] Write behavioral tests for grouped moves, reversals, undo branches and validation; run RED.
- [x] Implement the pure module, run GREEN.

## Task 2 — Editable mask in real generation

**Files:** create svg_generator/mask_edits.py and tests/test_mask_edits.py; modify svg_generator/engine.py and studio/app.py.
**Interfaces:** apply_mask_edits(mask,edits) returns an independent boolean mask; optional mask_edits on conversion/job/preview routes. Manual edits apply after automatic preparation and before pupil reconstruction.

- [x] Write tests for add/remove gesture geometry, invalid data, original preservation and preview/generation parity; run RED.
- [x] Implement validation and optional integration; run targeted tests and the Python suite.

## Task 3 — Studio workspace, persistence and exports

**Files:** create studio/static/studio-editor.js and studio/static/studio-editor.css; modify studio/static/index.html and studio/static/app.js; extend studio/app.py for edited-stroke archives.
**Interfaces:** StudioEditor lifecycle hooks: loaded, generated, changedView, maskRequest, serialize, restore, validateProject. Edited SVG is shared by rendering, animation and downloads; original generated result remains recoverable.

- [x] Add tests at the document/export boundaries for manual order and archive coherence; run RED.
- [x] Implement the approved workspace, selection, drag/keyboard reorder, groups, brush, history and versions.
- [x] Persist editor state and versions in optional validated project data, keeping legacy version-1 compatibility.
- [x] Run relevant suites and real browser workflows on a separate worktree server port.

## Task 4 — Verification, documentation and review

- [x] Complete Python/Node suites and browser checks for edited SVG/ZIP, mask, undo/redo, projects, versions, color and responsive layout.
- [x] Request an independent whole-change review and resolve actionable findings.
- [x] Update README/Studio guide with demonstrated behavior and limitations.
- [x] Confirm original main HEAD/status are unchanged; report worktree, branch, tests and remaining limitations.
