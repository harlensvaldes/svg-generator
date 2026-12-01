# Contrato de salida

Contrato estructurado compartido por los especialistas. Lo produce
`scripts/resolve_format.py resolve` y cada agente usa solo los campos de su especialidad. Es una
versión (`contract_version`) evolutiva, no un esquema definitivo. Un campo desconocido o no medido
se deja `null`/«unknown»; nunca se rellena por inferencia.

## Capas que no deben confundirse
| Sección | Contenido |
|---|---|
| `request` | Texto original y preferencias explícitas extraídas (dimensiones, orientación, resolución, formato, duración, fps) |
| `resolution` | Estado, método, preset, candidatos, suposiciones y conflictos reales |
| `destination` | Preset, plataforma, emplazamiento, contexto (orgánico o anuncio), verificación y fuentes |
| `composition` | Relación efectiva y del destino, orientación, política de lienzo y las seis [capas](safe-zones.md) |
| `generator` | Dimensiones pedidas al generador y capacidades nativas **confirmadas** (por defecto «unknown») |
| `generated` | Dimensiones realmente obtenidas y si se midieron |
| `adapted_canvas` | Lienzo adaptado: estado y evidencia del adaptador (hashes, relleno, comprobaciones) |
| `export` | Formato, `target`, `achievable_now`, duración y fps de plataforma y de producción |
| `constraints` | Restricciones particulares del destino |
| `environment` | Revisión del exportador y fecha de inspección de sus capacidades |
| `compliance` | Estados separados (abajo) |

`composition.canvas_policy` fija: conservar el original, permitir relleno blanco, no recortar, no
deformar y no escalar el raster maestro.

## Estados separados (`compliance`)
| Dimensión | Valores | Qué la determina |
|---|---|---|
| `obligations` | `meets`, `conflict`, `blocked` | Requisitos y límites que la plataforma exige o declara admitir, y requisitos técnicos del formato de archivo |
| `environment` | `meets`, `partial`, `unverified`, `blocked` | Lo que la revisión actual del exportador puede ejecutar (`exporter_revision`) |
| `data_verification` | `verified`, `partially_verified`, `unverified`, `internal` | Clase de los datos del catálogo usados |
| `composition_warnings` | lista: `info`, `advisory`, `warning` | Márgenes, zonas, regiones esenciales y envolvente; nunca obligaciones |
| `preferences` | lista | Preferencias aplicadas, suposiciones y desviaciones de presets o recomendaciones |

Un límite de clase `official_required` u `official_supported` superado es un conflicto en
`obligations`. Un valor recomendado o un preset TrazoStudio superado va a `preferences` y no degrada
las obligaciones. No hay estado global único: comunica cada dimensión por separado. Sin formato
resuelto, todas valen `not_evaluated`. Un PNG se exporta al tamaño del boceto de trabajo: su
`export_resolution` queda `unverified` hasta que el lienzo adaptado mida el objetivo.

## Quién usa qué
- **Dibujante de bocetos:** `composition`, `generator`, `generated`, `adapted_canvas`, `composition_warnings`.
- **Organizador de trazos:** `composition.aspect_ratio`, `adapted_canvas` (el sistema de coordenadas del
  formato de trabajo se conserva) y el encargo.
- **Colorista:** dimensiones y alineación de capas del formato de trabajo.
- **Animador y exportador (futuros):** `export`, `constraints` y `compliance.environment`.

## Cómo rellenar
1. `resolve` con la petición y las preferencias; revisa `resolution` y `compliance`.
2. Tras confirmar el generador y medir la imagen, anota `generator` y `generated`.
3. Con una imagen en disco, `--image`, `--adapted-out` y `--max-pixels` ejecutan el adaptador sin
   modificarlo y registran su evidencia en `adapted_canvas`.
4. Con el boceto medido, `--canvas`, `--ink-bbox` y `--essential` registran la composición.
5. Declara en la entrega la diferencia entre `export.target` y `export.achievable_now`.
