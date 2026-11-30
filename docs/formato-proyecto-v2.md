# Proposed design for version 2 `.trazo` projects

Status: **design, not implemented**. Studio still saves version 1 JSON and opens those files. Version 1 duplicates base64 data across layers, previews, and ZIPs; the goal of version 2 is to store necessary data once.

## Container and contents

Proposal: a conventional ZIP with a versioned JSON manifest and binary resources identified by safe internal names. Example contents:

```text
manifest.json
source/original.png
layers/trazos.svg
layers/color-completo.png
layers/color.svg
layers/sombras.png
diagnostics/mascara.png
```

The manifest would store the source name and type, dimensions, current settings, last generation options, view state, export format, and, for a cropped PNG, its rectangle within the original canvas. Only existing resources would be stored. The cropped PNG could be regenerated from the full-canvas PNG using that rectangle. The delivery ZIP could be built on opening or export without storing it again inside the project. Reconstruction must preserve delivery file contents and names; identical ZIP container bytes are not promised because compression can vary.

Implementation must decide whether packaging takes place locally in the browser or on the server. It must preserve the privacy of the local workflow and establish limits for uncompressed size, entry count, dimensions, names, types, XML, and integrity. It must not extract arbitrary paths to disk.

## Compatibility and migration

1. Detect v1 JSON or v2 by signature and version before reading resources.
2. Open v1 without modifying the original file; apply documented defaults to missing options and preserve any valid layer.
3. Save a v2 copy only after validating data and completing conversion. On error, keep the session open and preserve the original.
4. Reject unknown versions with a clear message without replacing the session.

Before adopting v2, browser tests are needed for projects without layers, with PNG, SVG, and shadows, pending settings, masks, live exterior width, corrupt files, and migration from v1. Export size and content must also be compared before and after migration.
