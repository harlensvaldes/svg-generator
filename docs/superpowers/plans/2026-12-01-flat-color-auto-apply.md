# Flat Color Auto-Apply Implementation Plan

**Goal:** Apply reference colors to the project automatically when the user presses “Proponer colores,” without per-region confirmation.

**Architecture:** Keep analysis as the user-triggered operation. Normalize each available best-candidate color into an applicable decision, preserve the original for regions with no candidate or no editable pixels, then render and apply after analysis succeeds. Associate applied output with the state revision that produced it. Keep confidence reasons and manual correction controls informational/optional.

**Tech Stack:** Existing browser JavaScript workspace/state model, existing FastAPI color endpoints, existing SVG/PNG renderer.

**Spec:** `docs/superpowers/specs/2026-12-01-flat-color-auto-apply-design.md`

## Global Constraints

- Apply the candidate color even when the proposal marks a region for review, if a candidate exists.
- Preserve original pixels for regions without an available candidate or without editable pixels.
- Keep proposal/source hash checks and protected-pixel validation.
- Never count a previous output as the result of a newer state revision.
- Reference selection remains separate from analysis so alignment and barriers can be adjusted first.
- Do not add or execute tests; update existing expectations to match the changed behavior.

## Review Focus

- Low-confidence region with a non-null candidate: the candidate is applied, while its reasons remain visible.
- Region with no candidate: it remains unchanged and does not prevent other regions from applying.
- Region with zero editable area: it remains locked and unchanged.
- Reference or sketch changes while analysis is running: stale results are discarded.
- Render/API failure after analysis: the project is not marked as successfully applied.
- Previous successful output followed by a new reference or manual decision: the previous render is not reported as the current result.

---

### Task 1: Make proposal decisions directly applicable

**Files:**
- Modify: `studio/static/flat-color-state.js`

**Interfaces:**
- Keep the existing persisted decision statuses and `canApply(state)` interface for compatibility with saved projects and the renderer.
- Make `acceptProposal(state, proposal, revision)` convert every non-null assignment color to an applicable `confirmed` decision automatically; assignments without a color remain locked to preserve the original.

- [x] Update proposal normalization so `review` is informational and a candidate color is immediately applicable.
- [x] Keep validation of proposal IDs, hashes, region counts, colors, and revision matching unchanged.
- [x] Ensure `canApply` succeeds after accepting a valid proposal whose regions are all either colored or locked.

### Task 2: Analyze, render, and apply as one user action

**Files:**
- Modify: `studio/static/flat-color-workspace.js`

**Interfaces:**
- Preserve the existing `analyze()`, `apply()`, `export()`, callbacks, and workspace snapshot contracts.
- After a successful analysis has been committed to state and the analysis request has finished, start the existing render request automatically.

- [x] Chain the render only after analysis has completed successfully and pending state has cleared.
- [x] Preserve cancellation, serial/revision checks, and source/reference identity checks so changed inputs cannot apply stale results.
- [x] Preserve the existing protected-pixel report checks before recording the applied asset.
- [x] Record `appliedRevision` after a successful render and consider output current only while it matches the state's `revision`.
- [x] Keep manual region corrections available as optional follow-up actions; they must not gate the initial render.
- [x] Update status and decision labels so an automatically applied candidate is not presented as user-confirmed.

### Task 3: Remove confirmation-only interface steps

**Files:**
- Modify: `studio/static/flat-color-workspace.js`
- Modify: `studio/static/index.html` (both flat-color script cache keys)
- Modify: `tests/flat_color_state.test.cjs` (existing expectations only)
- Modify: `tests/flat_color_workspace.test.cjs` (existing expectations only)
- Modify: `tests/browser/flat_color.py` and `tests/browser/paint_export.py` (existing flows only)

- [x] Remove the “Confirm automatic proposals” action and per-region confirmation wording from the review interface.
- [x] Keep confidence explanations and region inspection available without requiring an action before application.
- [x] Read confidence cues from `proposal.assignments`; disable manual fill controls when `editable_area === 0`.
- [x] Keep the existing apply action available only for optional manual corrections or repeat rendering; it is no longer required after analysis.
- [x] Update the panel status so successful application is distinguishable from a proposal that has not yet been rendered.
- [x] Bump both flat-color script cache keys so browsers load the new behavior.
- [x] Update existing unit and browser expectations to cover auto-apply; do not add or execute tests.

## Completion Review

- Confirm the flow from “Proponer y aplicar colores” reaches analysis, candidate normalization, render, and applied-project state in order.
- Confirm error and stale-request paths do not set an applied result.
- Confirm regions without a candidate or editable pixels remain unchanged.
- Review the resulting diff without running tests.
