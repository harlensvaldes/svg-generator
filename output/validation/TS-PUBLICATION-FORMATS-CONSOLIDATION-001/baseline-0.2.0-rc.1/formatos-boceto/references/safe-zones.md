# Zonas seguras de publicación

Las plataformas superponen botones, descripciones, nombre de usuario, subtítulos, controles de
reproducción o elementos publicitarios. Las zonas del catálogo indican dónde colocar lo esencial.

## Representación
`safe_zone_library` de `assets/publication-presets.json` guarda cada zona como rectángulos
normalizados `[x0, y0, x1, y1]` sobre el lienzo completo (origen arriba a la izquierda, 0 a 1), por
tanto independientes de la resolución. `safe_rect` es el área segura y `unsafe` las franjas ocupadas.
Si la fuente dio píxeles, `reference_canvas` registra el lienzo sobre el que se declararon.

## Qué zona se aplica
| Campo | Regla |
|---|---|
| `context: organic` | Se aplica a la publicación orgánica |
| `context: ad` | Referencia únicamente; nunca se aplica a una publicación orgánica |
| `basis: official` | La plataforma la publica (texto, diagrama o plantilla); `source` la identifica |
| `basis: trazo_recommendation` | Recomendación de TrazoStudio, declarada como tal; no es norma de la plataforma |

El contrato (`composition.safe_zones`) separa `applied`, `reference_only_ads` y
`effective_safe_rect` (intersección de las zonas orgánicas aplicadas). `official_organic_zone` indica
si alguna zona aplicada es oficial. Sin zona oficial orgánica el agente puede usar la recomendación
interna y debe decir que lo es. Las plantillas de anuncios solo sirven para entender el riesgo.

## Uso
- Coloca el sujeto esencial, el texto y los rasgos que no pueden taparse dentro de `effective_safe_rect`.
- Combínalo con los márgenes experimentales de `formatos-y-composicion`; no son umbrales de aprobación.
- Los extremos protegidos del encuadre (cabeza, pies, accesorios) deben caber en el área segura, o
  declararse como corte intencional. Si no caben, reduce el sujeto antes de recortar.
- Las zonas reales varían con dispositivo, versión de la aplicación y subtítulos; una zona no garantiza
  que nada se tape.

## Referencias visuales
`scripts/render_safe_zones.py` genera un SVG por zona en `assets/safe-zones/` (rojo: no seguro;
verde continuo: orgánica; naranja discontinuo: solo anuncios). Son dibujos deterministas del
catálogo, no imágenes generadas, y se regeneran cuando cambia la zona.

## Límites
Varias cifras en píxeles se midieron sobre plantillas o diagramas oficiales (`derivation` lo indica,
con tolerancia de unos pocos píxeles). Si una fuente no declara el lienzo, la zona lo anota como
supuesto. No se publicó zona orgánica oficial para la mayoría de plataformas verticales.
