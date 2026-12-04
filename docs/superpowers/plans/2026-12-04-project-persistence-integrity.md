# TS-PROJECT-PERSISTENCE-INTEGRITY-001

Execution authorized by the Owner's supplied mandate; no commit/push. Existing local changes are preserved in the task baseline and are not reverted.

## Demonstrated cause and policy

`validateProject` adds defaults to the parsed `options`, including nested version options. `projectOptions` enumerates UI controls and `saveProject` reconstructs the container, materializing defaults and dropping compatible unknown fields. This is separate from the historical flatColor generation-on-restore defect.

Use the existing project read/write path. Derive a nonmutating effective options view with fixed historical defaults. Retain the literal source options and extensions. Persist existing values, explicit UI choices, and actual programmatic control changes; do not materialize untouched absent defaults. New projects retain complete initial settings. Internal version restore uses the same effective view and literal source tracking. Preserve compatible container extensions through overlays of current known values. No migration/version bump or validator relaxation is needed.

## Tasks

1. Preserve the baseline; reproduce historical open/save FAIL using original app scripts in an isolated browser. Save before evidence.
2. Regression RED then GREEN in `tests/project_persistence.test.cjs`; modify only persistence orchestration in `app.js` and internal version option hydration in `studio-editor.js`. Preserve existing detector and geometry behavior. Refresh cache tags.
3. Run `tests/browser/project_persistence.cjs`: historical no edit, recorded organization replay, authorized deletion/merge on disposable copies, explicit option/default choice, repeated actual reopen, undo/redo, compatible extensions and historical version restore, and a project created through current UI without generating layers/images.
4. Validate recovered cabra with the unmodified deterministic validator. Require 166 identical paths/attributes, identical recorded Df order and color data, and global PASS. Keep previous experimental FAIL unchanged.
5. Run all JS root/toolkit tests and all Python tests. Independent source/evidence review. Resolve demonstrated findings, retain limitations, deliver compact report and stop for Architect/Owner evaluation.

## Review focus

Absent versus null; unchanged noncanonical strings; events emitted during restore; presets and V2 reset without per-control events; version-specific absent defaults/unknown options; new image reset; rejected/stale opens; unrelated unknown container fields; no changes to validator, detector or vectorization.
