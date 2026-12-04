# Microstroke reveal production integration plan

Goal: make the Owner-approved reveal behavior available immediately in Studio, with conventional default, explicit persisted selection and structured access. No commit/push or repeat of the accepted A/B experiment.

Owner addendum (supersedes the original universal default below): historical
projects without the property always execute `draw` and preserve absence;
new projects use `reveal`, configurable for future creations through the
existing browser-preference mechanism. The existing configuration panel hosts
one compact future-project preference. Local key `trazostudio.playback.v1`;
getNewPlaybackDefaults()/setNewPlaybackDefaults({microstrokes}) do not modify
current project mode, dirty state or history. Explicit project modes persist
and always override preferences. Structured current-project get/set is unchanged.

Architecture: one production AnimationRenderer owns the pure path schedule plus SVG/Canvas presentation adapters. Modal, floating preview, legacy animation view and exports consume it. App project-options tracking owns one runtime/persisted mode; UI and structured API call the same setter. Classification is supplied by stroke ID from the existing editor document, never inferred from size or new SVG attributes.

Spec: TS-ANIMATION-MICROSTROKE-REVEAL-INTEGRATION-001 (Owner mandate in this session); accepted evidence is experiments/TS-ANIMATION-MICROSTROKE-REVEAL-001/REPORT.md and measurements.json. Those artifacts and the suspended variable-width prototype are protected and must not be rerun or changed.

## Global constraints

- Preserve preexisting local work. No extractor, detector magenta, EditorDocument, geometry, color/classification or document-format changes; no remove/merge, Drawing Units, agents/skills changes, commits/push or new experimental campaign.
- Work in the active checkout because uncommitted current runtime dependencies are part of the production feature baseline; 562 file hashes and exact source backups are in artifacts/evidence/TS-ANIMATION-MICROSTROKE-REVEAL-INTEGRATION-001. Never reset/stash/rebase or broadly stage.
- Frozen runtime pins in agents/skills stay frozen. Do not claim those candidates revalidated/promoted after production sources change.
- Default conventional, `draw`; opt-in `reveal`. Persist only `options['animation-microstrokes']` through existing project-options tracking. Historical absence must survive untouched load/save, including old versions. Present invalid values/null reject.
- Never introduce playback settings into extraction option signatures or geometric commits/history. Explicit selecting even the effective default must materialize the option and mark project configuration dirty.
- No accepted A/B/video experiment rerun. Unit/functional regression and fresh disposable browser save/reopen fixtures are authorized. Do NOT run tests/browser/project_persistence.cjs unchanged: it overwrites accepted originals/evidence.

## Decisions and edge cases

- Existing `pass === 'micro'` only; no thresholds. Mixed reveal: micro span0, same semantic sequence, proportional nonmicro duration redistribution, no hand target on micro. Consecutive micro share the same instant, leading micro at0, trailing at1. Conventional preserves existing max(length,.001) pacing and hand behavior exactly.
- No-micro reveal equals conventional. All-micro reveal has no hand target; because there is no nonmicro duration to redistribute, retain original cumulative length start positions solely as reveal timestamps over configured duration. This explicit fallback preserves temporal order instead of revealing the entire all-micro document at once. No classification or document mutation.
- Production renderer supports deterministic progress in either direction of seeking; mode changes replan at current normalized progress without regenerating extraction. Color/fade clock remains separate and coherent; mode does not modify speed/duration settings.
- Field exists only in `.player-settings`: label `Animación de microtrazos`; choices `Dibujar con la mano` (`draw`), `Revelar sin desplazamiento de la mano` (`reveal`). No new panel.
- App state-backed `getPlaybackSettings()` returns `{microstrokes:'draw'|'reveal'}` without relying on modal DOM. `setPlaybackSettings({microstrokes})` is shared explicit setter. Hydration uses a non-explicit path. Read/hydrate/validate special-case the mode field so pre-modal and VM calls remain safe.
- Structured `StudioEditor.organization.getPlaybackSettings()` / `setPlaybackSettings({microstrokes})`, announced by getCapabilities with strict enum/schema and configuration effect. Additive capability, existing base contract identity unchanged; no fake organization transaction, geometry expected token, or E.commit. Invalid shape/value rejects with no effect.
- Player/preview adapters receive ID→pass maps directly from editor closure. Legacy/export may use a narrow read-only StudioEditor playback-pass getter. Plan caches include mode AND classification, since SVG text can be unchanged when only pass changes.
- Exports use the same selected mode and schedule. Preserve existing cadence/fade behavior when conventional; ensure any color snapshot present is composed coherently by the shared renderer for supported formats, without silently stripping color from the new mode.

## Review focus

1. Same SVG with changed mode/pass-map must invalidate the schedule, not regenerate strokes.
2. Explicit `draw` on historical absence is a real configuration edit; passive load must not persist it.
3. Seek backward, zero/all micro, trailing zero spans and mode changes cannot leave stale visible ink/hand.
4. DOM and Canvas/export must agree on fractions/reveal events, final raster and color composition.
5. Version restore, color snapshot/contexts and extraction pending state remain independent of playback mode.

## Task 1 — shared production integration (one implementation owner)

Ownership: studio/static/animation-renderer.js, animation-player.js, animation-preview.js, animation-export.js, app.js, studio-editor.js, structured-organization.js, index.html; narrowly scoped playback CSS if needed; root tests and usage docs animation-playback.md, organization-api.md, project-persistence.md. Do not edit excluded modules or frozen artifacts. Root separately owns new browser verification and evidence.

- [ ] Write targeted failing Node tests first for schedule/renderer mode edges, shared DOM/Canvas behavior, strict API, absence/present/explicit default persistence and option-signature exclusion. Preserve existing tests; if their VM slices depend on removed duplicated algorithms, inject the actual shared renderer and update the assertion to its meaningful equivalent, never add fallback pacing code just for tests.
- [ ] Implement shared schedule/kernel in AnimationRenderer, preserve legacy public create/load/render calls with optional settings. Make production DOM and Canvas adapters consume that kernel; no duplicate scheduling algorithms in preview, app or export. Node export/pure helper surface may be added for tests.
- [ ] Wire cached ID→pass classification and mode through all consumers. Reorder/cache-bust changed script assets. Keep pause/resume/restart/seek/rate/duration/fade coherent through the existing timeline; do not mutate geometry.
- [ ] Add single modal select and shared state-backed app config hydration/explicit setter. Exclude new field from studio-editor.optionsKey. Use the existing absence/source/baseline/touched persistence mechanism, not normalization or new schema version.
- [ ] Add strict structured get/set settings and capability schema in all facade/attach adapter lists. Set only configuration, preserve document fingerprint/history/selection and color. Getter is read-only.
- [ ] Update use/API/persistence documentation around actual behavior and all-micro fallback; mention frozen candidate pins remain untouched when relevant, without claiming their new compatibility.
- [ ] Run targeted tests, report changes/tests and any material concern. No git commits.

## Task 2 — full regression, live verification and independent review

Root ownership: tests/browser/microstroke_reveal.cjs (fresh outputs only), artifacts/evidence/TS-ANIMATION-MICROSTROKE-REVEAL-INTEGRATION-001 and compact closure report. Reviewer owns independent review only.

- [ ] Run all Python tests (`.venv/Scripts/python.exe -m unittest discover -s tests -p test_*.py`) and explicit root/toolkit *.test.cjs file lists, excluding frozen experiments. Baseline:339 Python PASS;481 Node tests,480 PASS/1 existing SKIP.
- [ ] Fresh browser session against live127.0.0.1:8765; verify served source bytes match current files/cache-busters. Do not kill/restart existing user sessions/backend unnecessarily.
- [ ] Real Studio UI/API: conventional default, set reveal without extraction, selection persisted; old absent property remains absent on untouched save/reopen; explicit draw persists; invalid present data rejected; document/color deep equality and histories unchanged. Save only distinct copies under new evidence folder.
- [ ] Verify playback controls, edge fixtures, preview/export shared mode and final DOM/Canvas raster equality with identical progress/color/hand config. Use existing file/recording exports where available with disposable fixtures; no repeat of accepted20s A/B experiment.
- [ ] Independent reviewer reads prestate→candidate diff, plan, test evidence and live browser proof. Fix material findings in authorized scope, preserve any failures/limitations, do not turn Owner approval into automated technical PASS.
- [ ] Verify excluded file hashes, no commits/push, runtime freshness and available control; deliver compact report/docs links and stop with production feature ready for Owner.
