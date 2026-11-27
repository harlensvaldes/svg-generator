# SVG Engine Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans for native implementation task by task. Steps use checkbox syntax for tracking.

**Goal:** Convert PNG/JPEG line drawings into ordered centerline SVG through general Python code, including a full automatic conversion of the unicorn reference.

**Architecture:** A Python library accepts image bytes and options, normalizes ink, extracts skeleton graphs, builds width-aware curves, orders strokes and exports a self-contained SVG. A thin CLI handles disk IO and optional JSON reporting. No per-image coordinates, semantic annotations or manual paths enter production code.

**Tech Stack:** Python 3.12, Pillow, NumPy, SciPy, scikit-image; standard-library unittest for tests. Existing requirements remain the runtime source.

**Spec:** `docs/superpowers/specs/2026-11-27-svg-engine-design.md`.

**Execution authorization:** The user explicitly approved the design and implementation. Execute natively in this session; a second implementation permission is unnecessary. Do not publish remotely. Preserve the existing uncommitted project files and the accepted reference SVG.

## Global Constraints

- Run and install dependencies only in `.venv`; keep global Python unchanged.
- PNG/JPEG dark single-color line drawings on white or transparent backgrounds; preserve oriented dimensions and use a transparent SVG background.
- Export one continuous subpath per movement, `fill="none"`, finite positive stroke widths and explicit colors. Honor the project SVG skill.
- Default conversion must be deterministic and retain small details and intentional holes.
- CLI must reject source/output collisions and invalid inputs without writing misleading success output.
- User-confirmed VideoScribe behavior applies only to the existing agent sample. New engine output remains pending real VideoScribe testing.

## Review Focus

- Fully transparent RGB noise must not become ink: test in Task 1.
- Fully opaque white background must not become a filled rectangle: test in Task 1 and integration in Task 3.
- Tiny isolated ink and holes in thick shapes must survive: test in Task 2.
- Degree-two nodes and regular crossings must not fragment or duplicate drawing: test in Task 2.
- Width changes and raster border proximity must not produce invalid widths or clipped SVG: test in Task 2 and final browser verification in Task 3.

## File structure

- `svg_generator/__init__.py`: public `convert_image`, options, result and errors.
- `svg_generator/models.py`: immutable options, strokes and result/report types.
- `svg_generator/image.py`: decoding, alpha/background handling, mask and representative ink color.
- `svg_generator/tracing.py`: skeleton graph, continuation pairing and width-aware stroke extraction.
- `svg_generator/geometry.py`: polyline simplification and bounded curve geometry.
- `svg_generator/ordering.py`: deterministic ordering and orientation without changing geometry.
- `svg_generator/engine.py`: orchestration and result statistics.
- `svg_generator/svg.py`: SVG serialization with explicit basic strokes.
- `svg_generator/__main__.py`: CLI and safe file IO.
- `tests/`: behavior tests and a copy of the user-provided reference PNG in `fixtures/`.
- `README.md`: installation, CLI/library examples, supported input and measured limitations.

## Task 1 — Decode and prepare ink

**Files:** `svg_generator/models.py`, `svg_generator/image.py`, `tests/test_image.py`.

**Interfaces:** `TraceOptions` validates threshold, positive optional width, hex color, nonnegative simplification tolerance and `max_pixels=16_000_000`. `prepare_image(image_bytes, options)` returns oriented dimensions, foreground mask, grayscale/alpha information and representative color. Invalid options or input raise a public `ConversionError` or `ValueError`, with a descriptive message.

- [x] Write failing behavior tests for opaque white vs transparent ink, hidden RGB under transparency, known color, invalid/blank bytes and size/options limits. Assert masks, dimensions and failures, not internal helper structure.
- [x] Run `.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_image.py -v` and confirm the expected missing behavior.
- [x] Implement the smallest preparation layer that passes those tests. Use existing pinned dependencies and install them into `.venv` through uv if required.
- [x] Run the preparation tests and record their outcome.

## Task 2 — Build general centerline strokes and export

**Files:** `svg_generator/tracing.py`, `svg_generator/geometry.py`, `svg_generator/svg.py`, `svg_generator/engine.py`, `svg_generator/__init__.py`, `tests/test_engine.py`.

**Interfaces:** `convert_image(image_bytes: bytes, options: TraceOptions | None = None) -> TraceResult`. Each stroke exposes stable ID, geometry, width, color and measurable endpoints/length. Result exposes SVG text, ordered strokes, dimensions and a serializable report. Exact private types may be settled during implementation.

- [x] Write failing conversion tests for a single straight line, curve, loop, equal-width crossing, disconnected lines, small dot, thick ring and a changing-width stroke. Assert continuity, absent invented connectors, supported geometry and retained holes.
- [x] Confirm failures before implementing those behaviors.
- [x] Implement skeletonization and graph traversal with each edge used once; pair continuations through crossings from local geometry. Handle isolated ink through positive-length strokes.
- [x] Estimate widths generally; split only when width variation requires it. Preserve topology and bound simplification/curve displacement with configurable tolerance.
- [x] Export explicit SVG paths with no raster, fill or font dependencies; verify finite values and bounds, including stroke extent.
- [x] Run all behavior tests. Add or refine tests only for actual failed cases discovered during conversion.

## Task 3 — Ordering, CLI and reference evidence

**Files:** `svg_generator/ordering.py`, `svg_generator/__main__.py`, `tests/test_ordering_cli.py`, `tests/test_reference.py`, `tests/fixtures/unicorn.png`, `README.md`, separate output/evidence under `examples/unicorn/engine/`.

**Interfaces:** CLI `python -m svg_generator INPUT --output OUTPUT [--report REPORT]`, options for threshold, color, width and tolerance. Report includes dimensions, paths, drawn length, pen-up distance and warnings. Conversion itself stays independent of disk IO.

- [x] Write failing tests for deterministic conversion, ordering distance no worse than stable raster ordering, nearest-endpoint choice on an unambiguous fixture, invalid CLI input and input/output collision.
- [x] Run tests and confirm expected failures.
- [x] Implement deterministic ordering/orientation and CLI IO, preserving geometry and keeping source files intact. Support JSON reports and nonzero failure status.
- [x] Add the original PNG as a reproducible fixture; do not overwrite the existing accepted SVG.
- [x] Run a default full conversion of the unicorn and additional distinct generated drawings. Compare masks and inspect details using a labeled geometric renderer for automated checks and actual Chromium SVG rendering for final evidence.
- [x] Require the reference default conversion to reach both 97% coverage/support at square tolerance 2 px, grayscale ink threshold 150. Inspect eye whites; do not solve failures with reference-specific code.
- [x] Run `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` and the real CLI. Verify final SVG rendering, paths, widths and bounds in Chromium. Preserve reports with output hashes.
- [x] Write concise README examples, supported scope and observed limitations, including the separate pending VideoScribe check.
- [x] Review the final diff and request an independent code review before claiming the motor complete. Correct material findings and rerun affected checks.

## Plan self-review

The tasks cover the approved scope and its acceptance checks. Setup belongs to the first working component; no standalone scaffolding task is needed. API and web implementation stay outside this change. Synthetic cases test generality, and the fixed source/reference pair measures the real sample without supplying production shortcuts. Local repository isolation and source preservation must be checked before implementation.
