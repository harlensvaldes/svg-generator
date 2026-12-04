# Candidate runtime reconciliation plan

**Goal:** TS-IA-RUNTIME-RECONCILIATION-001: install and distribute optimizacion-geometrica 0.1.0-rc.2, organizador-trazos 1.1.0-rc.2 and dibujante-bocetos 1.1.0-rc.2 against consolidated runtime 1c1ff7d, without changing methods, artistic instructions, runtime or historical packages.

**Architecture:** keep existing exact-byte dependency verifiers. Refresh the organizer's LF source snapshot after functional contract checks. For the drawing candidate, pin the exact compositor archive bytes already validated by its own checksum inventory; retain those CRLF/LF bytes in ZIPs, do not normalize at verification time. Version-only edits in professional instructions; packaging and installation metadata carry the reconciliation.

## Constraints

- No renderer/extractor/EditorDocument, competencies, artistic instructions or skill methodology changes; no stable promotion, image, production run, push or full regression.
- Back up current installed candidates and inventory all runtime, dependencies, archives and frozen experiments before edits.
- New archives only under output/releases/TS-IA-RUNTIME-RECONCILIATION-001/packages/. Fail if output exists; no rebuild of historic releases.
- Preserve existing strict preflights. A line-ending flip, semantic edit, missing file or runtime-source mismatch must still reject.

## Tasks

- [x] Record RED preflights and archive/normalized-content equivalence before writing locks.
- [x] Add focused packaging tests: exact compositor provenance, version-only instruction differences, negative tamper/EOL checks and immutable output.
- [x] Reconcile installed version metadata, source snapshot and drawing lock; build new distributions with licenses/manifests/checksums and install instructions preserving unrelated configuration.
- [x] Extract fresh isolated installations, run all three preflights and existing contract/mutation/playback/persistence-focused tests; inspect live discovery/schemas and harmless read/simulation availability without modifying projects.
- [x] Obtain compact independent technical review; verify preserved artifacts/runtime and deliver packages and operational report. No production or push.
