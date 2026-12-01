# Ejemplos de peticiones y contratos resueltos

Generado por `tools/run_examples.py` con el skill candidato; cada contrato completo está en su JSON.

| Petición | Estado | Preset | Relación | Objetivo de entrega | Alcanzable hoy | Cumplimiento |
|---|---|---|---|---|---|---|
| Quiero una tortuga karateka en formato YouTube Shorts | resolved | youtube-shorts | 9:16 | 1080×1920 (trazo_preset) | 360×640 | partial |
| Para un Reel de Instagram | resolved | instagram-reels | 9:16 | 1080×1920 (trazo_preset) | 360×640 | partial |
| Para TikTok | resolved_with_assumption | tiktok-video | 9:16 | 1080×1920 (trazo_preset) | 360×640 | partial |
| Para una publicación de LinkedIn | resolved | linkedin-image-post | 1:1 | 1080×1080 (official_recommended) | — | meets |
| Para una miniatura de YouTube | resolved | youtube-thumbnail | 16:9 | 3840×2160 (official_recommended) | — | unverified |
| Para una presentación | resolved | presentation-16x9 | 16:9 | 1920×1080 (trazo_preset) | — | unverified |
| En formato cuadrado | resolved | generic-square | 1:1 | 1080×1080 (trazo_preset) | — | unverified |
| Vertical para móvil | resolved | generic-vertical | 9:16 | 1080×1920 (trazo_preset) | — | unverified |
| Quiero un MP4 Full HD | resolved | youtube-video-fullhd | 16:9 | 1920×1080 (official_recommended) | 640×360 | partial |
| En 4K | resolved | youtube-video-4k | 16:9 | 3840×2160 (official_recommended) | 640×360 | partial |
| 1080 por 1920 | resolved_custom | custom | 9:16 | 1080×1920 (user_preference) | — | unverified |
| Escoge el formato más adecuado | resolved_custom | custom | 3:4 | — | — | unverified |
| Para YouTube Shorts en 1920x1080 | resolved | youtube-shorts | 16:9 | 1920×1080 (user_preference) | 640×360 | conflict |
| Para YouTube Shorts en 4K | resolved | youtube-shorts | 9:16 | 2160×3840 (user_preference) | 360×640 | conflict |
| Para Mastodon | unresolved | — | — | — | — | unresolved |
| Para un banner de LinkedIn | resolved | linkedin-banner-profile | 4:1 | 1584×396 (official_recommended) | — | unverified |

## Boceto real: tortuga karateka para YouTube Shorts (17)

- Original 1024×1536 RGBA aplanado sobre blanco (derivado `turtle-flat.png`); lienzo adaptado 1026×1824 (offset [1, 144]).
- Hash original aplanado: `862545b57e6c5294721c5ea3e33ce4e779ee972bc57373acef99fb6db476488f`; derivado: `c7489e541f805a58e14a86313b18373a8460adc8678391c272bb2dbf5d112ba2`.
- Envolvente de tinta medida en el lienzo adaptado: [95, 360, 921, 1532] px → normalizada [0.0926, 0.1974, 0.8977, 0.8399].
- Rectángulo seguro efectivo (recomendación TrazoStudio, no oficial): [0.11, 0.14, 0.89, 0.65].
- Resultado: dentro = False; exceso en px = {'left': 18, 'right': 8, 'top': 0, 'bottom': 346}.
- Estado global: partial (['export_resolution:partial', 'fps_exporter:partial', 'catalog_verification:unverified', 'canvas_adaptation:meets', 'envelope_in_safe_zone:partial']).
