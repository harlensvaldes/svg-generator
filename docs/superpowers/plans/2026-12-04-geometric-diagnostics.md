# Geometric diagnostics implementation plan

Goal: extend the existing inspector with read-only A–H diagnostics.
Spec: ../specs/2026-12-04-geometric-diagnostics-inspector-audit.md and Owner approval/precisions of 2026-12-04.

Constraints: no agents/skills changes, vectorization changes, document mutations, commits or push. Execute inline. Keep all existing local files.

- [x] Core: synthetic oracle tests first, then UMD diagnostics.js bound through the existing toolkit; spatial candidates, directional centerline/ink metrics, stable findings, limits/cancellation and explicit partial status.
- [x] Consumers: existing CLI and structured organization facade; shared diagnostic presentation within both existing inspectors, using existing render/selection/frame.
- [x] Evidence: real bar/mannequin/goat/Doodle results, visual interaction, source hashes and measured performance.
- [x] Regression and review: current Node/Python suites, diagnostic edge cases, no mutation and unchanged originals; document usage and limitations.

Review focus: zero-length and compact marks; curve sampling is approximate; crossing versus overlap; stale UI results; dense cases must remain bounded and report partial results. Wall-clock time is telemetry, excluded from stable finding IDs. No independent reviewer is spawned because the Owner prohibits agents.

Final verification: 371 Node PASS, 1 historical SKIP; 332 Python PASS. Independent review closed mandatory findings. Browser evidence in functional/. No commit/push. Owner later authorized temporary development subagents; geometry, browser and independent final review were delegated with file ownership. Permanent specialists and skills untouched.
