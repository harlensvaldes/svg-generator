# Circular pupils implementation plan

> **For agentic workers:** implement inline with superpowers:executing-plans.

**Goal:** Reconstruct detected pupils as exact circular discs with white highlights.

**Architecture:** An optional detector separates compact pupil components before
general tracing. Export pupil/highlight pairs as basic circular stroked paths.

**Tech Stack:** Python 3.12, numpy, scipy, scikit-image; existing dependencies.

**Spec:** `docs/superpowers/specs/2026-11-27-circular-pupils-design.md`

## Global Constraints

- Default `pupils='trace'` preserves current SVG bytes.
- Preserve the source raster and all existing user files.
- Exact circles use two A commands, fill none, positive path length and width.
- White highlights follow their dark discs; never reorder across that dependency.
- Shadows consume the original raster and remain independent.
- No publication or dependency installation.

## Review Focus

- Nearby decorative dots/buttons should not be interpreted as pupils.
- A white highlight must be contained in its disc and painted after it.
- An open eye outline may need support from a neighboring enclosed eye.
- Reported ordering metrics must use matching scopes.
- Large/fragmented images need bounded candidate work and honest warnings.

## Task 1: Detection and circle export

Files: `svg_generator/pupils.py`, `models.py`, `svg.py`, `tests/test_pupils.py`,
`tests/fixtures/pupils-small.png`.

Interface: `reconstruct_pupils(prepared) -> PupilResult(mask, strokes, report, warnings)`.
`Stroke.circle` is optional `(cx,cy,r)` for the central circular trajectory.

- [x] Write real-image and synthetic tests, and observe RED.
- [x] Implement compact component detection, eye-context support, fitting and highlights.
- [x] Add exact circle geometry and serializer branch; run focused tests.

## Task 2: Integration and validation

Files: `svg_generator/engine.py`, `__main__.py`, `README.md`,
`examples/diagnostics/indiana-eye/`.

- [x] Add optional API/CLI mode and truthful counters/travel scopes.
- [x] Verify real CLI and shadow independence, plus full regression suite.
- [x] Render the final SVG in Chromium; inspect both pupils and white highlights.
- [x] Request a fresh read-only review and fix important findings with RED/GREEN.

The user's circle-and-highlight choice authorizes this local implementation.
Keep the prior raster conversion as the default and deliver a separate example.
