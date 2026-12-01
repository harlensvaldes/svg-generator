# Contratos resueltos (0.3.0-rc.1)

Generado por `tools/run_examples.py`; cada contrato completo está en su JSON.

| # | Petición | Estado | Preset | Relación | Objetivo | Alcanzable hoy | Obligaciones | Entorno | Datos | Avisos | Prefs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Una tortuga karateka para YouTube Shorts | resolved | youtube-shorts | 9:16 | 1080×1920 (trazo_preset) | 360×640 | meets | partial | partially_verified | 0 | 0 |
| 2 | Una jirafa para Instagram | resolved_with_assumption | instagram-reels | 9:16 | 1080×1920 (trazo_preset) | 360×640 | meets | partial | partially_verified | 0 | 1 |
| 3 | Un conejo cocinero para TikTok | resolved_with_assumption | tiktok-video | 9:16 | 1080×1920 (trazo_preset) | 360×640 | meets | partial | partially_verified | 0 | 1 |
| 4 | Una animación MP4 Full HD | resolved | generic-video-fullhd | 16:9 | 1920×1080 (trazo_preset) | 640×360 | meets | partial | internal | 0 | 0 |
| 5 | Una ilustración para una presentación 16:9 | resolved | presentation-16x9 | 16:9 | 1920×1080 (trazo_preset) | tamaño del boceto | meets | unverified | partially_verified | 0 | 0 |
| 6 | Un personaje para YouTube Shorts en formato horizontal 1920×1080 | resolved | youtube-shorts | 16:9 | 1920×1080 (user_preference) | 640×360 | conflict | partial | partially_verified | 0 | 0 |
| 7 | Una miniatura de YouTube | resolved | youtube-thumbnail | 16:9 | 3840×2160 (official_recommended) | tamaño del boceto | meets | unverified | verified | 0 | 0 |
| 8 | Una ilustración con formato personalizado 7:5 | resolved_custom | custom | 7:5 | — | — | meets | unverified | internal | 0 | 0 |
| 9 | Una tortuga karateka para YouTube Shorts (rostro dentro, pies fuera) | resolved | youtube-shorts | 9:16 | 1080×1920 (trazo_preset) | 360×640 | meets | partial | partially_verified | 2 | 0 |
| 10 | Una publicación para Mastodon | unresolved | — | — | — | — | not_evaluated | not_evaluated | not_evaluated | 0 | 0 |
| 11 | Un vídeo 4K | resolved | generic-video-4k | 16:9 | 3840×2160 (trazo_preset) | 640×360 | meets | partial | internal | 0 | 0 |
| 12 | MP4 Full HD para YouTube | resolved | youtube-video-fullhd | 16:9 | 1920×1080 (official_recommended) | 640×360 | meets | partial | verified | 0 | 0 |
| 13 | Full HD vertical | resolved | generic-video-fullhd | 9:16 | 1080×1920 (trazo_preset) | 360×640 | meets | partial | internal | 0 | 1 |
| 14 | Un Reel de Instagram 1080x1080 | resolved | instagram-reels | 1:1 | 1080×1080 (user_preference) | 640×640 | meets | partial | partially_verified | 0 | 1 |

## Caso 9: rostro dentro, pies fuera

Fixture existente `TS-PUBLICATION-FORMATS-001/examples/turtle-9x16.png` (1026×1824). Regiones declaradas: rostro [375, 360, 735, 700], pies [95, 1380, 921, 1532].

- `ink_envelope_vs_internal_recommendation` (info): the full ink envelope exceeds the internal recommendation by {'left': 18, 'right': 8, 'top': 0, 'bottom': 346} px. This is expected when anatomy or accessories extend beyond it; check essential regions instead. Cropping or deforming the master raster is not allowed; decide whether the element needs protection.
- `essential_pies_vs_internal_recommendation` (advisory): essential region 'pies' exceeds the internal recommendation by {'left': 18, 'right': 8, 'top': 0, 'bottom': 346} px; it may be covered by the interface. Recompose in a new sketch if it must stay visible. Cropping or deforming the master raster is not allowed; decide whether the element needs protection.

Obligaciones: **meets**, sin cambios por las advertencias.
