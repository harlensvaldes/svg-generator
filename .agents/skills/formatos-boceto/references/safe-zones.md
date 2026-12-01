# Zonas seguras y capas de composición

Las plataformas superponen botones, descripciones, nombre de usuario, subtítulos, controles de
reproducción o elementos publicitarios. El contrato separa seis capas que no deben confundirse.

| Capa (`composition.layers`) | Vinculante | Quién la define |
|---|---|---|
| `canvas_bounds` | Sí: límite físico; el raster maestro nunca se recorta, escala ni deforma | El lienzo |
| `compositional_margins` | No: objetivos experimentales de `formatos-y-composicion` | Este skill |
| `official_safe_zones.organic` | No vinculante, pero publicada por la plataforma para publicaciones orgánicas | Plataforma |
| `official_safe_zones.ads_reference_only` | Nunca se aplica a publicaciones orgánicas | Plataforma (anuncios) |
| `internal_recommendations` | No: referencia conservadora de TrazoStudio, declarada como tal | TrazoStudio |
| `essential_regions` | Las declara el agente según la finalidad del encargo | Agente |
| `ink_envelope` | Medida, no objetivo: la envolvente completa de tinta | Medición |

## Representación
`safe_zone_library` de `assets/publication-presets.json` guarda cada zona como rectángulos
normalizados `[x0, y0, x1, y1]` sobre el lienzo completo (origen arriba a la izquierda, 0 a 1),
independientes de la resolución. `safe_rect` es el área segura y `unsafe` las franjas ocupadas.
Si la fuente dio píxeles, `reference_canvas` registra el lienzo sobre el que se declararon y
`derivation` cómo se obtuvieron (texto, diagrama o plantilla medida).

## Uso
- Decide qué necesita protección según la finalidad: normalmente rostro, texto y acción clave. No se exige
  que toda la anatomía, los accesorios ni la envolvente de tinta quepan en una zona.
- `--essential nombre=x0,y0,x1,y1` registra esas regiones; `--ink-bbox` registra la envolvente medida.
  Ambas se comparan con cada capa y solo producen `composition_warnings`:
  - `info`: la envolvente supera márgenes o zonas (es normal cuando hay extremidades o accesorios);
  - `advisory`: una región esencial supera la recomendación interna;
  - `warning`: una región esencial supera una zona oficial orgánica.
- Una advertencia nunca degrada obligaciones, entorno ni verificación de datos.
- No recortes contenido para satisfacer una zona. Si un elemento esencial debe quedar visible y no cabe,
  la alternativa es recomponer en un nuevo boceto (posición o escala del sujeto) o aceptar el riesgo declarado.
- Las zonas reales varían con dispositivo, versión de la aplicación y subtítulos; ninguna garantiza que nada se tape.

## Referencias visuales
`scripts/render_safe_zones.py` genera un SVG por zona en `assets/safe-zones/` (rojo: no seguro; verde
continuo: orgánica; naranja discontinuo: solo anuncios). Son dibujos deterministas del catálogo.

## Límites
Varias cifras en píxeles se midieron sobre plantillas o diagramas oficiales (tolerancia de unos píxeles).
Si una fuente no declara el lienzo, la zona lo anota como supuesto. La mayoría de plataformas verticales no
publican zona orgánica oficial; la recomendación interna está pendiente de evaluación empírica.
