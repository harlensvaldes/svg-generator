Verificación documental completada mediante selección **nativa** de `dibujante-bocetos`, con contexto nuevo, sin override ni sustitución.

Antes de leer disco, el agente declaró: **1.1.0-rc.1 / DB-EVOLVED-RC1**, raíz operativa `C:\0.-REPOSITORIOS-DESARROLLO\0003. EN DESARROLLO\trazoStudio`.

**Resultado: `DOCUMENTARY_READY`.**

- Dependencias: `ok:true`, `mismatches:[]`.
- Leídos núcleo `CORE.md`, contratos `modes.md`, `record.md`, `doodle-v2.1.md`, skills instaladas, catálogos y referencias del compositor.
- `image_gen__imagegen`: presente por inventario; **sin llamada**.
- Cero imágenes, escrituras, modificaciones y llamadas a servicios externos.

| Encargo | Resolución | Formato | Ojos |
|---|---|---|---|
| Cerdito Doodle gracioso básico | `doodle / basic / boceto / sin-color` | 1:1, sujeto completo | `boceto-regions / regions` |
| Zorro Toon básico a color | `toon / basic / ilustracion-color / color-plano` | 1:1, sujeto completo | `color-plano / color-pupils` |
| Astronauta Anime avanzada cel-shading | `anime / advanced / ilustracion-color / cel-shading` | 1:1, sujeto completo | `cel-shading / color-pupils` |

El agente resolvió el acabado abierto del zorro como **color plano**. Los tres casos conservaron `marks_enabled:false`, `marks:[]`, autorización MARK nula y `generation_authorized:false`.

Comandos ejecutados desde la raíz:

```powershell
python -B scripts/candidate_integration.py dependencies
python -B scripts/candidate_integration.py resolve --illustration doodle --variant basic --humor-requested
python -B scripts/candidate_integration.py resolve --illustration toon --variant basic --mode ilustracion-color --coloring color-plano
python -B scripts/candidate_integration.py resolve --illustration anime --variant advanced --mode ilustracion-color --coloring cel-shading
python -B scripts/candidate_integration.py resolve --illustration doodle --variant basic --eye-representation dot-eyes
```

Los cuatro primeros devolvieron código **0**. La petición no autorizada de dot-eyes devolvió código **1**, sin sustituirla silenciosamente:

```json
{"ok":false,"error":"Compact marks require an explicit commission-scoped authorization and feature list in monochrome experimental mode."}
```

**Ficha artística del cerdito:** cerdito rechoncho, solemne y confiado, convencido de su elegancia como bailarín. Barriga adelantada, barbilla alta, una pata posterior apoyada y otra elevada; delanteras curvas a distinta altura. Boca cerrada, mirada hacia la pezuña elevada, hocico grande, dos orejas y cola rizada.

El compositor produjo un registro en memoria del proceso con ficha, fuentes/hash, **31 obligaciones y cinco cláusulas**. Se importó mediante `sys.path.insert(0,'scripts'); import candidate_integration` y se ejecutó `check_record(record)`:

```json
{"ok":true,"errors":[],"scope":"structural integration only; not semantic certification or generative equivalence"}
```

Un primer intento de importación falló al localizar `resolve_style_catalogs`; se corrigió el `sys.path` únicamente dentro del proceso. Todas las ejecuciones Python usaron `-B`, sin bytecode ni persistencia del registro.

**Límites:** resultado documental con validación `agent_only`. No acredita calidad gráfica, personalidad realizada, RGB obtenido, dimensiones nativas, extracción, máscaras, SVG, coloreabilidad ni equivalencia generativa. No promueve el candidato.

Payload concreto del compositor, **no ejecutado**:

```json
{
  "prompt": "Create one funny basic Doodle piglet as a clean, uncolored, vector-like technical line illustration for later stroke extraction. Give the plump little performer the solemn confidence of a ballet star: belly proudly forward, chin lifted, one hind hoof supporting the body on its tip, the other hind leg lifted sideways, and the two forelegs curved outward at different heights. Keep all four legs distinct with coherent joints and recognizable hooves. Use a compact expressive silhouette, a large oval snout, two ears and a small curled tail; a tiny closed pursed mouth reinforces its exaggerated seriousness.\n\nShow two visible anatomical eyes looking toward the raised hind hoof. Outline each eye, iris and pupil as separate closed magenta contours with clearly readable white regions; do not replace eyes or pupils with solid dots. Outline both nostrils as closed hollow shapes with white centers, large enough to remain readable.\n\nUse only essential contours and internal details, with one uniform, clearly readable stroke width throughout. Draw every line in solid opaque #FF00FF; leave every enclosed interior and the background #FFFFFF. Use smooth continuous strokes, close enclosed shapes, keep intentional expression lines open, separate adjacent contours and small white interiors, and avoid accidental gaps, duplicate contours, scribbles and merged ink masses.\n\nUse a square 1:1 canvas with the entire piglet centered, including both ears, all four hooves and the curled tail. Leave generous white space on every side, aiming for about 5 percent outer margins without cropping any extremity.\n\nKeep the background empty. Add no props, accessories, ground line, cast shadow, text, watermark, decorative symbols or motion marks. Add no solid filled areas of any color, shading, hatching, gradients, textures or translucent marks; no black, gray or other drawing ink.",
  "transparent_background": false
}
```

