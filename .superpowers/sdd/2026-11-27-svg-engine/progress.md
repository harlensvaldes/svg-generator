# SDD ledger — plan: docs/superpowers/plans/2026-11-27-svg-engine.md

Spec: docs/superpowers/specs/2026-11-27-svg-engine-design.md
Authorization: user selected “Aprobar e implementar”. Native execution.

Ruling: Work in place on feat/svg-engine because the repository is unborn and all existing project files are uncommitted; a linked worktree would require committing those prior files first. Preserve them and do not fabricate a base commit. Cost if wrong: branch isolation does not isolate the filesystem; only this executor will edit product code.
Ruling: Track task status here without commit-range helpers because HEAD does not exist and this plan has no commit steps. Keep final evidence in examples/unicorn/engine. Cost if wrong: review must inspect working files, not a Git commit range.
Pre-flight Task 1 -> Task 2: options/prepared mask are consumed by conversion; public errors and dimensions remain consistent.
Pre-flight Task 2 -> Task 3: result exposes strokes, SVG and serializable statistics; ordering/CLI do not own image normalization.
Baseline: no existing product Python package or tests. Accepted reference SVG hash 080eff774f2d27f36da635db1838f7a8eaa1db2083ed13625e592bed417aeb5e preserved.

Task 1: in progress — tests before preparation implementation.
Task 1: complete — 8 expected failures before code, then 8/8 preparation tests passed. Command: .venv/Scripts/python.exe -m unittest discover -s tests -p test_image.py -v.
Task 2: in progress — general graph, widths and SVG conversion tests first.
Task 2: complete — expected conversion failures first; corrected covered cap spurs and off-center skeleton bias, and verified style-only changes do not alter geometry. Full suite: 18/18 passing.
Task 3: in progress — deterministic ordering, CLI IO and full reference regression.
Task 3: complete — CLI converts the reference and a distinct drawing; deterministic ordering improves baseline pen travel. Final suite: 34/34 passing. Real Chromium SVG rendering and comparison passed; source reference SVG unchanged.

Final review: fresh reviewer on gpt-6.2-astra, read-only. Original verdict requires corrections; no retrospective PASS and no second independent review.
Final: fixed output data loss — test_report_failure_preserves_existing_svg and test_failed_second_replace_restores_both_previous_files RED→GREEN.
Final: fixed diagonal X and isolated diagonal fragmentation — corresponding conversion regressions RED→GREEN, including X widths 2/3/4/5/7/9.
Final: fixed semitransparency and 16-bit grayscale decoding — corresponding image/engine regressions RED→GREEN.
Final: fixed tiny-width serialization and collapsed loops — corresponding exported-SVG regressions RED→GREEN.
Final: fixed visual over-thinning and false multicolor warning found during actual rendering — added ink-area acceptance and antialiasing regression RED→GREEN.
Final suite: 34/34. CLI unicorn result 133 paths, approximately 300 ms; Chromium comparison coverage 99.973%, support 100%, ink area ratio 0.917. Exact report and hashes in examples/unicorn/engine/.
Final: minor (deferred): ordering performance with thousands of strokes; optimization remains quadratic.
Final: minor (deferred): explicit warning for width-driven stroke splits is not yet emitted; paths/count and README disclose it.
Final: Ruling: VideoScribe execution remains a separate pending user-side check under the approved spec. Cost if wrong: the new SVG's actual animation is not proven by the successful prior agent sample.
Final: Ruling: Retain this plan's workspace because no Git commits were created; deleting it would remove the only detailed execution ledger and red-test logs. Cost if wrong: ignored local evidence occupies disk space.
