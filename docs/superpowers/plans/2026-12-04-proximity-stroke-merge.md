# Proximity stroke merge implementation plan

**Goal:** Extend the accepted merge service with explicit straight connectors, preserving exact merge and the movable inspector card.
**Spec:** Owner mandate copied verbatim to artifacts/evidence/TS-ENGINE-STROKE-MERGE-PROXIMITY-001/mandate-original.txt.
**Architecture:** Same kit.merge, parser/reversal, comparison, structured facade, transactor/history and UI workflow. Node/browser UMD, no new dependencies. MCP graph has no JS symbols; current sources audited directly.

## Shared contracts and rulings

- Config adds `mode: 'exact'|'proximity'` (default exact), `maxGap:1` px, `maxTangentAngle:30` degrees, `maxConnectorAngle:30` degrees, `maxIntersectionChecks:20000`. Angles inclusive 0–180; maxGap positive finite. These are starting settings, not optimal thresholds. No automatic parameter search. Existing proximity remains the candidate query radius; proximity-mode query uses maxGap.
- Backward compatible `prepare(document,ids,reverseIds=[],policyOrConfig)` accepts the old junctionPolicy string or full config object. Facade must pass full config. Existing exact policies and guards remain unchanged, including exact coincident endpoints under mode proximity: zero new segments, qualified as exact.
- Exactly two adjacent open paths, coherent manual order, compatible opaque round attributes/membership/references. Explicit reverseIds. Retain earliest sequence ID. Preserve oriented original segments exactly; nonzero gap adds one L with exact source endpoints. No movement, smoothing or implicit reversal. Do not waive compact/branching/reference guards.
- Candidate adds mode, connector (null for exact), connector angles/length/width ratio, intersectionAssessment. Geometry includes mode, connector, addedSegments/addedLength and zero removedSegments/removedLength. Connector has start,end,d,length,width,angles:{incoming,outgoing},distanceWidthRatio,intersectionAssessment. Parameters/evidence/mapping/inversions appear in simulation and receipt.
- Refuse new third-party crossings/touches or unresolved checks; no crossing override in this milestone. Use conservative curve bounds/subdivision and explicit budgets, not a sampled no-crossing claim. Inform centerline/ink/topology limitations. Intentional openings cannot be inferred: warn and require explicit choice, never connect automatically.
- Reuse compareDocuments for full before/after and a local connector probe: connectorCoverage reports whole connector ink area versus exclusive area relative to UNION of the whole original drawing. No invented zeros on incomplete sampling. A separate highlighted connector render must never contaminate the native raster comparison before/after.
- Additional renders `originalA`, `originalB`, `connector` (new segment highlighted), preserving before/after/difference. UI may show additional render entries via the existing shared workflow; no second inspector or comparison algorithm.
- Preserve accepted uncommitted local work and main/HEAD; no commits/push or destructive worktree changes. A protected-source prestate and baseline copies are recorded. Original files, EditorDocument/lock, vectorization, magenta, permanent agents/skills untouched. Derived captures/difference maps only, no new artwork.

## Ownership and checks

- [x] Core worker: src/merge.js and toolkit tests/merge*.test.cjs only. Test missing behavior first; geometry/intersections/coverage and strict compatibility, invariants, budgets/cancellation. May add a merge-specific helper module only if necessary; coordinate load tags with root.
- [x] Facade worker: studio/static/structured-organization.js, tests/stroke_merge_facade.test.cjs only. Dynamic schema, full config prepare, structured receipt evidence, existing one transactor and idempotency/concurrency/undo preserved.
- [x] UI worker: src/merge-panel.js, src/deletion-panel.js, tests/merge_panel.test.cjs only. Existing movable card host untouched. Explicit mode/numeric inputs, stale guards and shared views/raster. No direct mutation.
- [x] Coordinator: real 469-orientation audit, representative simulations/copies/raster/playback/save/reopen/color, docs/cache tags, complete Node/Python regression, originals/hash verification and integration.
- [x] Independent reviewer (not implementers): source/spec/synthetic/real evidence, exact-mode regression, deterministic geometry, unresolved topology rejection, transactional/raster semantics. Resolve findings before delivery.

## Review focus

Preserve tiny deliberate gaps as user decisions; proximity zero gap does not add L; reverseIds/parameters cannot go stale; blocked or indeterminate topology never commits; new segment highlight excluded from raster metrics; sampled connector area and exclusive ink are distinct; exact-policy receipts remain truthful; partial never equals equivalence.

## Delivery ledger

Core/facade/UI integrated into existing card. Full regression800pass(468Node+332Python),0fail,1historicalskip. Independent65focusedpass plus200 topologyoracles; numeric tiny/subnormal/zero-angle corrections verified. Finalbrowserrecapturepassed on labeledsyntheticcopy; realbar was simulatedonly. See docs/stroke-merge-proximity.md and closure RESULTS.md. No originals/HEAD/staging mutations, commits or push.
