# Contrato de salida

Contrato estructurado compartido por los especialistas. Lo produce
`scripts/resolve_format.py resolve` y cada agente usa solo los campos de su especialidad. Es una
versión (`contract_version`) evolutiva, no un esquema definitivo. Un campo desconocido o no medido
se deja `null`/«unknown»; nunca se rellena por inferencia.

## Capas que no deben confundirse
| Sección | Contenido |
|---|---|
| `request` | Texto original y preferencias explícitas extraídas (dimensiones, formato, duración, fps) |
| `resolution` | Estado de la resolución, método, preset, candidatos, suposiciones, conflictos |
| `destination` | Preset, plataforma, emplazamiento, contexto (orgánico o anuncio), verificación y fuentes |
| `composition` | Relación (la efectiva y la del destino), orientación, política de lienzo, zonas seguras |
| `generator` | Dimensiones pedidas al generador y capacidades nativas **confirmadas** (por defecto «unknown») |
| `generated` | Dimensiones realmente obtenidas y si se midieron |
| `adapted_canvas` | Lienzo adaptado: estado y evidencia del adaptador (hashes, relleno, comprobaciones) |
| `export` | Destino de entrega: formato, `target`, `achievable_now`, duración y fps de plataforma y de producción |
| `constraints` | Restricciones particulares del destino |
| `environment` | Origen y fecha de las capacidades del exportador |
| `compliance` | Estado global y comprobaciones |

`composition.canvas_policy` fija: conservar el original, permitir relleno blanco, no recortar, no
deformar y no escalar el raster maestro.

## Estado de cumplimiento
Cada comprobación es `meets`, `unverified`, `partial`, `conflict` o `blocked`; el estado global es el
peor presente (`blocked` > `conflict` > `partial` > `unverified` > `meets`), o `unresolved` si no hay
formato. `partial` significa que el objetivo supera lo que el exportador actual produce;
`conflict`, que una preferencia contradice el destino; `blocked`, que algo no puede ejecutarse.

## Quién usa qué
- **Dibujante de bocetos:** `composition`, `generator`, `generated`, `adapted_canvas`.
- **Organizador de trazos:** `composition.aspect_ratio`, `adapted_canvas` (el sistema de coordenadas del
  formato de trabajo se conserva) y el encargo.
- **Colorista:** dimensiones y alineación de capas del formato de trabajo.
- **Animador y exportador (futuros):** `export` (resolución final, duración, fps, formato) y `constraints`.

## Cómo rellenar
1. `resolve` con la petición y las preferencias; revisa `resolution` y `compliance`.
2. Tras confirmar el generador y medir la imagen, anota `generator` y `generated` (lo realmente obtenido).
3. Con una imagen en disco, `--image`, `--adapted-out` y `--max-pixels` ejecutan el adaptador sin
   modificarlo y registran su evidencia en `adapted_canvas`.
4. Declara en la entrega la diferencia entre `export.target` y `export.achievable_now`.

Ejemplos de peticiones y contratos resueltos: expediente de TS-PUBLICATION-FORMATS-001 (`examples/`).
