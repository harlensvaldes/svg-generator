# PUBLICATION-FORMATS-001 — expediente compacto

**Estado: candidato `formatos-boceto 0.2.0-rc.1`, sin instalar ni promover.** Esperando evaluación del arquitecto y decisión del Owner.
Paquete: [formatos-boceto-0.2.0-rc.1.zip](formatos-boceto-0.2.0-rc.1.zip) · SHA-256 `21f6facca3d8fd3ed92f71ad6508d202d9f9afe43dcb80e4aa7221c6d342aea3` ([.sha256](formatos-boceto-0.2.0-rc.1.zip.sha256), [manifiesto](manifest.json), [inventario del expediente](inventory.json)).

## Resumen
El skill entiende ahora destinos de publicación («tortuga karateka en formato YouTube Shorts») sin que el usuario conozca dimensiones. El agente interpreta la intención; `scripts/resolve_format.py` resuelve alias contra un catálogo, hace la aritmética, comprueba conflictos y emite un contrato con diez capas separadas. No se creó agente ni skill nuevo.

| Entregable | Dónde |
|---|---|
| Investigación oficial (archivo bruto + lagunas) | [research-raw/](research-raw/) (4 JSON con 262 afirmaciones o búsquedas sin resultado, citadas, y 4 notas de discrepancias y lagunas) |
| Catálogo de formatos | `assets/publication-presets.json` (52 presets, 197 alias + 22 de plataforma + 11 compartidos, 10 zonas) |
| Registro de fuentes con cita y fecha | `assets/platform-sources.json` (99 fuentes: 92 oficiales, 4 estándares W3C, 2 de implementación, 1 interna) |
| Capacidades reales del exportador | `assets/exporter-capabilities.json` |
| Contrato de salida | `references/output-contract.md` + salida de `resolve` |
| Zonas seguras y referencias visuales | `references/safe-zones.md`, `assets/safe-zones/*.svg` (10, deterministas) |
| Skill actualizado | `SKILL.md` (compacto), `README.md`, `references/publication-formats.md` |
| Herramientas deterministas | `scripts/resolve_format.py`, `scripts/render_safe_zones.py`; adaptador **reutilizado sin cambios** |
| Pruebas y resultados | `tests/` (50 pruebas), [tests-result.txt](tests-result.txt), [catalog-validation.txt](catalog-validation.txt) |
| Ejemplos de peticiones y contratos | [examples/README.md](examples/README.md) (16 peticiones + boceto real) |
| Generación reproducible | [tools/](tools/) (`build_catalog.py`, `run_examples.py`, `package.py`) |

## Hallazgos de la investigación que cambian el comportamiento
1. **1080×1920 no es una norma orgánica de YouTube Shorts.** La ayuda de subida solo exige «hasta 3 minutos, relación cuadrada o vertical» y un máximo de 1080p; 1080×1920 sale de la especificación de Google Ads. El catálogo lo marca `trazo_preset`. Comprobé yo mismo las páginas 12779649 (duración y relación) y 72431 (miniatura de Short 9:16).
2. **No existe zona segura orgánica oficial** para Shorts, Reels, Stories, TikTok, Snapchat ni Facebook; las cifras oficiales (Meta 14/35/6 %, TikTok, Snap, Google Ads) son de anuncios. Solo LinkedIn (vídeo vertical), Pinterest (Pin a pantalla completa) y el banner de YouTube publican una zona orgánica. Las de anuncios se guardan como referencia (`context: ad`) y el contrato nunca las aplica a una publicación orgánica.
3. Para los verticales sin zona oficial se añadió una **recomendación TrazoStudio** etiquetada como tal (unión de las zonas oficiales publicadas: 14 % arriba, 35 % abajo, 11 % a los lados). No es una norma.
4. Discrepancias oficiales registradas, no resueltas en silencio: duración de Reels (20 min en la app, 15 min por API), rango de relaciones de foto de Instagram (ayuda frente a API), portada de Facebook (16:9 y 851×315 en la misma página), peso de miniaturas (orgánico 50 MB, anuncios 2 MB).
5. Valores no verificables en documentación oficial: organicos de Reddit y WhatsApp Status, feed orgánico de Facebook, cabecera de X, portada de tablero de Pinterest, tamaños en píxeles de Google Slides, resolución recomendada de TikTok y de Reels/Stories orgánicos. Quedan `unverified` o `trazo_preset`; no se usaron blogs de terceros.

## Decisiones materiales (con justificación)
- **Datos fuera de las instrucciones.** `SKILL.md` y las referencias de comportamiento no contienen cifras de plataformas (una prueba lo comprueba). El catálogo se edita solo y `validate` verifica su coherencia y trazabilidad.
- **Cada dato lleva clase y fuente.** `official_required/supported/recommended`, `trazo_preset`, `user_preference`, `unverified`. El validador rechaza un dato oficial sin fuente oficial, un preset «verified» con datos TrazoStudio y una zona oficial sin fuente oficial.
- **Fichero extra `exporter-capabilities.json`** (fuera de la estructura orientativa): separa lo que la aplicación hace hoy de lo que pide cada plataforma, para no declarar implementado lo que no existe. Su modelo de redimensionado se contrastó con la función real de `animation-export.js` ejecutada en Node en 10 casos, sin discrepancias ([exporter-js-crosscheck.json](exporter-js-crosscheck.json)).
- **Verificación de encaje (`--ink-bbox`).** No pedido, pero las zonas no sirven si no se pueden comparar con el boceto medido. La comparación es numérica; la medición de la tinta sigue siendo del agente o del validador.
- **Alias ambiguos resueltos por tabla** (`reel`, `story`, `feed`, `banner`…): se estrechan por plataforma y, si queda ambigüedad, se declara una suposición o `ambiguous`; no se pregunta de más.
- **El catálogo distribuido es la fuente de verdad.** `tools/build_catalog.py` es el registro de procedencia (lee las citas del archivo bruto); regenerar sobrescribe ediciones manuales del JSON.
- **Adaptador reutilizado.** `canvas_adapter.py` es byte a byte el candidato ya preparado en `TS-DB-FINAL-INTEGRATION-001/staging` (SHA-256 `91c4e9a7…7b`, comprobado por prueba). `resolve --image` lo invoca; no hay segundo algoritmo.

## Validación (sin generar imágenes)
- 50 pruebas pasan: [tests-result.txt](tests-result.txt). Cubren exactitud aritmética de relaciones y excepciones declaradas, validador, trazabilidad de fuentes, zonas dentro del lienzo y anuncios nunca aplicados, 23 alias en lenguaje natural, conflictos, personalizados, ambigüedad, delegación, destino desconocido, realidad del exportador, independencia del catálogo, compatibilidad con el adaptador y portabilidad.
- **Pruebas de mutación**: 10 mutaciones deliberadas distintas (duración de Shorts, resolución del preset, estrechamiento por plataforma, anuncios tratados como orgánicos, redondeo par del exportador, exportador sobrestimado, dato TrazoStudio presentado como oficial, conflicto silenciado, MP4 de dimensiones impares, presupuesto de píxeles del adaptador) hacen fallar las pruebas; dos sobrevivieron al principio (estrechamiento por plataforma y redondeo par) y se añadieron pruebas que las matan.
- **Portabilidad**: el ZIP extraído en una ruta con espacios pasa las pruebas, valida y resuelve; `resolve` y `validate` también funcionan con un intérprete sin Pillow. El ZIP es reproducible (mismo hash al reconstruir). `quick_validate.py` del skill-creator: *Skill is valid!*
- Compatibilidad con contratos actuales: `formatos-y-composicion.md` idéntico al activo; los nueve formatos de su catálogo siguen resolviéndose; prioridades (petición explícita, 1:1 por defecto, delegación) conservadas. Diferencias frente al skill activo 0.1.0: [diff-vs-active-stat.txt](diff-vs-active-stat.txt).

## Compatibilidad real con TrazoStudio (inspeccionada, no ampliada)
Hoy el exportador entrega GIF y MP4 con **lado mayor ≤ 640 px**, 6/12/20 s, GIF a 10 fps y MP4 con 30 fps solicitados (no garantizados), solo trazos en MP4; SVG vectorial y PNG de capas al tamaño de trabajo. Por tanto el contrato de Shorts dice: objetivo 1080×1920, **alcanzable hoy 360×640** (coincide con el MP4 real exportado en la sesión del 2026-12-01), cumplimiento `partial`. 1080 px o más, fps garantizados, miniaturas de alta resolución y un exportador que lea el contrato son objetivos futuros, declarados como tales.

## Ejemplo real
El boceto de la tortuga karateka (1024×1536 RGBA, aplanado sobre blanco) pasó por el adaptador sin cambios a 1026×1824 (9:16 exacto, offset 1,144, píxeles y relleno verificados). Frente a la recomendación TrazoStudio para vídeo vertical, su envolvente de tinta **no encaja**: los pies quedan 346 px por debajo del área segura, y 18 px y 8 px fuera por izquierda y derecha ([ejemplo 17](examples/17-turtle-shorts-real-sketch.json), [superposición](examples/turtle-9x16-safe-zone-overlay.png)). Es una advertencia sobre una recomendación interna, no un suspenso de plataforma; sirve para decidir si encuadrar más pequeño.

## Restricciones cumplidas
Trabajo aislado en `output/validation/TS-PUBLICATION-FORMATS-001/`. Comparados 212 archivos protegidos (`.agents`, `.codex`, `svg_generator`, `studio`, `tests`, `docs`) antes y después: **0 cambios** ([protected-compare.json](protected-compare.json)). No se modificaron skills activos, agentes, motor, interfaz ni baselines; no se creó exportador; no se generaron imágenes con IA (las del ejemplo son derivados de píxeles del boceto existente y dibujos SVG/PIL deterministas); no hay commits; nada instalado. La investigación se delegó en cuatro subagentes de investigación sobre documentación oficial; sus salidas están archivadas con hash y se contrastaron dos afirmaciones clave directamente.

## Limitaciones
- Datos verificados el 2026-12-01; las plataformas cambian. Varias cifras de píxeles de zonas se midieron sobre plantillas o diagramas oficiales (±unos píxeles) y una zona (Pinterest) no declara su lienzo; el banner de YouTube infiere la posición centrada. Todo ello está anotado en `derivation`.
- 30 presets son `partially_verified` y 4 `unverified` (más 3 internos); 32 datos son presets TrazoStudio y 1 `unverified`; los 15 `verified` no contienen ninguno.
- `resolve` es determinista pero no entiende semántica libre: el agente debe interpretar y, ante duda, usar `--preset`. Los alias en español e inglés cubren los casos de la petición, no todo el vocabulario posible.
- La versión `0.2.0-rc.1` coincide con la etiqueta del `formatos-boceto` ya preparado en `TS-DB-FINAL-INTEGRATION-001` (adaptador + pruebas, sin catálogo): este paquete lo **contiene y amplía**; no deben instalarse ambos.
- No hay aprobación funcional; el comportamiento de un agente con el skill no se ha ensayado (solo pruebas de las herramientas y de la documentación).

## Decisiones que quedan para el arquitecto y el Owner
1. ¿Aceptar la recomendación interna de zona segura vertical (14/35/11/11 %) o prefieren umbrales distintos o ninguno hasta evaluarla empíricamente?
2. ¿Renombrar la versión para distinguirla del staging `0.2.0-rc.1` (por ejemplo `0.3.0-rc.1`), dado que este paquete lo supera?
3. ¿Se incorpora un exportador a 1080 px (objetivo declarado) en un mandato posterior?
4. ¿Se instala el candidato (con el agente `dibujante-bocetos` RC2) o se evalúa antes con ensayos de agente?
