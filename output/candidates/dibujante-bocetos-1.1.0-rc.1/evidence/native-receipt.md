La selección nativa y la resolución documental quedaron verificadas. **Cero imágenes, cero escrituras y ninguna consulta a red o servicios externos**, según el recibo de ejecución del rol.

Se seleccionó `agent_type="dibujante-bocetos"` con `fork_turns="none"`, sin sustitución por `default`. Todo se realizó en la raíz candidata indicada.

Antes de su primera herramienta o lectura de disco, el rol comunicó:

> Perfil nativo dibujante-bocetos **1.1.0-rc.1**, identificador de recepción **DB-EVOLVED-RC1**.

Esta identificación procede del contexto nativo declarado por el rol. La lectura posterior de `CORE.md` coincidió con ambos datos; no se utilizó para construir la identificación inicial.

**Dependencias comprobadas**

El primer comando fue el exigido por el perfil:

```powershell
python -B scripts/candidate_integration.py dependencies
```

Resultado: código `0`.

```json
{
  "ok": true,
  "mismatches": [],
  "versions": {
    "estilos-ilustracion": "0.1.0",
    "estilos-coloreado": "0.1.0",
    "formatos-boceto": "0.3.0",
    "trazostudio-magenta": "1.0.0",
    "validacion-boceto": "0.1.2",
    "composicion-prompt-imagen": "0.1.0-rc.1"
  }
}
```

`trazostudio-magenta 1.0.0` es una dependencia del candidato. El rol recibido fue `dibujante-bocetos 1.1.0-rc.1`.

**Resolución de los tres encargos**

Los tres comandos `resolve` terminaron con código `0`.

| Eje | 1. Pulpo | 2. Zorro | 3. Astronauta |
|---|---|---|---|
| Ilustración | Doodle | Doodle | Anime |
| Variante | `basic` | `advanced` | `advanced` |
| Modo | `boceto` | `ilustracion-color` | `ilustracion-color` |
| Coloreado | `sin-color` | `color-plano` | `cel-shading` |
| Formato | `1:1`, predeterminado | `16:9`, horizontal | `1:1`, predeterminado |
| Contrato técnico | `boceto-regions` | `color-plano` | `cel-shading` |
| Ojos | `regions` | `color-pupils` | `color-pupils` |
| Humor solicitado | `true` | `false` | `false` |
| MARK habilitado | `false` | `false` | `false` |
| Autorización generativa | `false` | `false` | `false` |

En los tres resultados: `operation="original"`, `marks=[]` y `mark_authorization=null`.

Para el pulpo, esclerótica, iris y pupila quedan delimitados por contornos separados, con interiores blancos. Para zorro y astronauta, las pupilas son oscuras no magenta, con contorno magenta cerrado y sin reflejos añadidos.

El zorro utiliza un relleno opaco por región, sin sombras, gradientes ni texturas. La astronauta utiliza base, sombra y luz con bordes duros e iluminación coherente; los límites tonales no se convierten en trazos magenta.

Los formatos están **resueltos documentalmente**: no hay dimensiones generadas o medidas, ni adaptación ejecutada.

**Doodle no concede permiso MARK**

Además de los dos resultados Doodle con MARK desactivado, se ejecutó:

```powershell
python -B scripts/candidate_integration.py resolve --illustration doodle --variant basic --humor-requested --mark pupils
```

Resultado: código `1`, rechazo esperado.

```json
{
  "ok": false,
  "error": "Compact marks require an explicit commission-scoped authorization and feature list in monochrome experimental mode."
}
```

Queda comprobado que Doodle y la petición de humor no activan MARK sin autorización explícita del encargo.

**Ficha autónoma del caso 1**

| Campo | Decisión |
|---|---|
| Sujeto | Un pulpo original, de cuerpo completo y exactamente ocho brazos |
| Personalidad | Presumido y ceremonioso |
| Intención | Parecer extraordinariamente elegante |
| Premisa cómica | Dos de sus brazos imitan una enorme pajarita bajo la cabeza |
| Pose | Manto inclinado ligeramente a la derecha; dos brazos superiores forman bucles separados, con uniones corporales visibles; los otros seis se abren debajo en curvas asimétricas |
| Expresión | Satisfacción solemne, cejas arqueadas y boca cerrada breve; mirada hacia la falsa pajarita |
| Detalles | Pocas ventosas grandes y espaciadas; sin manos humanas ni accesorio real |
| Técnica | Doodle V2.1 básico, grosor uniforme, tinta `#FF00FF`, fondo e interiores `#FFFFFF` |
| Composición | Cuadrada, centrada, ocho extremos completos; margen exterior objetivo aproximado del 5 % |
| Ojos | Dos visibles, esclerótica/iris/pupila separados y blancos por dentro |
| Permisos | Preparación documental; MARK desactivado; cero intentos generativos |

El siguiente es el **payload preparado**, que contiene el prompt concreto íntegro. **No se envió a generación.**

```json
{
  "prompt": "Create an original full-body Doodle illustration of one octopus as clean, vector-like technical line art for later stroke extraction in TrazoStudio. Use the basic variant: a compact, expressive silhouette, simple recognizable shapes and only essential internal details.\n\nThis octopus is pompous and ceremonious, determined to look exceptionally elegant. Two upper arms curl inward beneath its head into two large, separate sideways loops that imitate an extravagant bow tie. Keep their attachment to the body clearly visible: the bow-tie shape consists entirely of these two arms, with no garment or accessory. The remaining six arms fan out below in staggered, asymmetrical curves. Show exactly eight coherent arms in total, without extra limbs or human hands. Tilt the rounded mantle slightly to the right. Give it arched brows and a short, closed, self-satisfied mouth. Include only a few large, widely spaced hollow suction-cup ovals on exposed undersides.\n\nShow two visible eyes looking downward at the arm-made bow tie. In each eye, draw the outer eye boundary, iris boundary and pupil boundary as separate closed magenta contours, with clearly visible white interiors and white separation between neighboring contours. Keep the pupils hollow, never solid dots, and do not add eye highlights.\n\nUse one uniform, clearly readable stroke width for external contours and internal lines. Make strokes smooth, continuous and opaque. Close the boundaries of enclosed regions; the brows and closed mouth may remain intentional open strokes. Keep nearby arms, loops, facial contours and suction cups visibly separated. Avoid accidental gaps, duplicate contours, scribbles, tiny crowded details and dense repeated patterns.\n\nUse solid magenta #FF00FF, RGB 255, 0, 255, for every drawing stroke. Keep the background and every enclosed interior pure white #FFFFFF, RGB 255, 255, 255. Reserve magenta exclusively for lines. Do not add filled surfaces, solid patches, other ink colors, shadows, shading, hatching, gradients, textures or translucent marks.\n\nCompose on a square 1:1 canvas. Center the complete octopus, protecting the head, both upper loops and all eight arm tips from cropping. Aim for generous white margins of about five percent on each side. Keep the background empty and white, without ground lines, cast shadows, props, external decorative marks, motion symbols, text, labels or watermarks. Return only the illustration.",
  "transparent_background": false
}
```

La revisión documental del rol comprobó la conservación de sujeto, premisa, ocho brazos, pose, expresión, ojos, técnica, formato y restricciones. **El payload no tiene PASS del checker**: no se ejecutó `check <registro.json>`, cuya interfaz requiere un archivo de registro que no se creó.

**Inventario generativo real**

En los metadatos de herramientas del contexto del rol figura `image_gen__imagegen`, con estos campos:

```text
prompt
transparent_background
referenced_image_paths
num_last_images_to_include
```

No se expusieron controles de modelo, calidad, semilla, resolución o relación de aspecto nativa. El inventario acredita disponibilidad declarada; no acredita funcionamiento del proveedor. **Invocaciones generativas: 0.**

**Registro completo de comandos**

Se enviaron estos **17 comandos de shell**, en el orden indicado, todos desde la raíz candidata. Algunos lotes de lectura independientes se ejecutaron en paralelo. Los códigos de los comandos 4 y 5 no quedaron conservados en la salida visible; no se les atribuye éxito confirmado.

```powershell
# 1 — código 0
python -B scripts/candidate_integration.py dependencies

# 2 — código 0
Get-Content -LiteralPath 'AGENTS.md','docs/modes.md','docs/record.md','docs/doodle-v2.1.md'

# 3 — código 0
Get-Content -LiteralPath '.agents/skills/estilos-ilustracion/SKILL.md','.agents/skills/estilos-coloreado/SKILL.md','.agents/skills/formatos-boceto/SKILL.md'

# 4 — código no conservado en la salida visible
Get-Content -LiteralPath '.agents/skills/trazostudio-magenta/SKILL.md','.agents/skills/validacion-boceto/SKILL.md','.agents/skills/composicion-prompt-imagen/SKILL.md'

# 5 — código no conservado en la salida visible
python -B scripts/candidate_integration.py --help

# 6 — código 0
python -B scripts/candidate_integration.py resolve --help

# 7 — código 0
Get-Content -Encoding UTF8 -LiteralPath '.agents/skills/formatos-boceto/SKILL.md','.agents/skills/trazostudio-magenta/SKILL.md','.agents/skills/validacion-boceto/SKILL.md','.agents/skills/composicion-prompt-imagen/SKILL.md'

# 8 — código 0
Get-Content -Encoding UTF8 -LiteralPath 'dependencies.lock.json','.agents/skills/estilos-ilustracion/catalogo.json','.agents/skills/estilos-coloreado/catalogo.json','docs/hito-3-catalogos-estilos.md'

# 9 — código 0
Get-Content -Encoding UTF8 -LiteralPath '.agents/skills/composicion-prompt-imagen/references/contract.md','.agents/skills/composicion-prompt-imagen/references/image-gen.md','.agents/skills/composicion-prompt-imagen/references/professional.md','.agents/skills/formatos-boceto/references/formatos-y-composicion.md'

# 10 — código 0
Get-Content -Encoding UTF8 -LiteralPath '.agents/skills/trazostudio-magenta/references/graphic-planning.md','.agents/skills/trazostudio-magenta/references/common-prompt.md','.agents/skills/trazostudio-magenta/references/basic-variant.md','.agents/skills/trazostudio-magenta/references/advanced-variant.md'

# 11 — código 0
python -B scripts/candidate_integration.py resolve --illustration doodle --variant basic --humor-requested

# 12 — código 0
python -B scripts/candidate_integration.py resolve --illustration doodle --variant advanced --mode ilustracion-color --coloring color-plano --format-request '16:9'

# 13 — código 0
python -B scripts/candidate_integration.py resolve --illustration anime --variant advanced --mode ilustracion-color --coloring cel-shading

# 14 — código 0
Get-Content -Encoding UTF8 -LiteralPath 'CORE.md','.agents/skills/validacion-boceto/references/quality-contract.md','.agents/skills/validacion-boceto/references/technical-validation.md'

# 15 — código 0
python -B scripts/candidate_integration.py check --help

# 16 — código 0
Get-Content -Encoding UTF8 -LiteralPath 'scripts/candidate_integration.py'

# 17 — código 1; rechazo esperado
python -B scripts/candidate_integration.py resolve --illustration doodle --variant basic --humor-requested --mark pupils
```

El inventario de `ALL_TOOLS` se consultó en memoria mediante JavaScript, sin invocar herramientas gráficas.

No se ejecutaron brainstorming, auditoría del repositorio padre, generación, extracción, render, adaptación, coloreado ni animación. La calidad visual, los colores y dimensiones reales, los márgenes y la aptitud de extracción permanecen **NO VERIFICADOS**, porque este encargo no produjo imágenes.