---
name: formatos-boceto
description: Use when resolving canvas geometry, aspect ratio, orientation, dimensions, framing or safety margins for raster sketches, or when the request names a publication destination such as YouTube Shorts, Reels, TikTok, LinkedIn, a presentation or an MP4/GIF/SVG/PNG deliverable.
metadata:
  version: "0.2.0-rc.1"
---

# Formatos de boceto

Resuelve lienzo y composición espacial a partir de la interpretación del agente.
No decide sujeto, estilo, pose, expresión, variantes ni aprobación del boceto.

## Entrada
Recibe formato y dimensiones solicitados, destino de publicación, encuadre, geometría
descrita por el agente, extremos protegidos y cortes intencionales. Cuando exista una
imagen, recibe su identificación y las dimensiones medidas disponibles.

## Resolver
Lee [formatos y composición](references/formatos-y-composicion.md).
Prioriza la petición explícita y el destino indicado. Selecciona automáticamente
solo por delegación del usuario; en otro caso, sin formato indicado, usa 1:1.
Distingue formato solicitado, capacidades nativas confirmadas del generador,
formato obtenido y formato de entrega. Una instrucción de prompt no demuestra
soporte nativo. Declara contradicciones y limitaciones sin resolverlas mediante
redondeos o cambios silenciosos.

Protege los extremos exigidos por el encuadre, incluidos accesorios. Distingue
bordes protegidos y cortes intencionales. Los márgenes exteriores del 5 % y la
separación del 3 % son objetivos experimentales, no umbrales de aprobación.

## Destinos de publicación
Si la petición nombra una plataforma, emplazamiento, resolución o tipo de archivo,
entiende la intención y resuélvela con el catálogo, nunca de memoria:
`python scripts/resolve_format.py resolve "<petición>" [--preset id] [--format mp4] [--duration s] [--fps n]`.
La política (alias, ambigüedad, conflictos, preferencias) está en
[formatos de publicación](references/publication-formats.md); el resultado, en
[contrato de salida](references/output-contract.md); las zonas, en [zonas seguras](references/safe-zones.md).

- Los datos viven en `assets/publication-presets.json` y se actualizan sin tocar este archivo.
  Cada dato lleva clase: oficial obligatorio, admitido o recomendado; preset TrazoStudio;
  preferencia del usuario; no verificado. Un preset TrazoStudio nunca se presenta como norma de la plataforma.
- Los anuncios no se trasladan a publicaciones orgánicas. Sin zona oficial orgánica,
  usa la recomendación TrazoStudio declarándola como tal.
- Resolución del boceto de trabajo ≠ resolución final de publicación. Declara también lo que
  el exportador actual puede entregar (`export.achievable_now`); no declares implementada
  una capacidad que no existe.
- La composición se adapta al destino; el criterio artístico sigue siendo del agente.
- Sin Python, lee el JSON directamente y declara el contrato «no ejecutado».

## Adaptación condicionada
Conserva siempre el original. Si procede estudiar un derivado, lee
[adaptación del lienzo](references/adaptacion-lienzo.md).
Para ampliar a proporción exacta, usa si está disponible [el adaptador](scripts/canvas_adapter.py)
con presupuesto explícito de píxeles (`resolve_format.py resolve ... --image ... --adapted-out ... --max-pixels ...`
lo invoca y registra su evidencia). Requiere Python y Pillow; sin ellos o ante entradas no
soportadas, entrega la propuesta geométrica y declara la operación no ejecutada. Nunca sobrescribas el original.

## Salida
Registra formato solicitado, destino, capacidades confirmadas y su fuente, dimensiones
obtenidas y de entrega, encuadre, bordes protegidos, márgenes objetivo y medidos,
y limitaciones. Usa «desconocido» o «no medido» cuando falte evidencia.
Para un derivado, añade original padre, hashes, operaciones, transformación y
resultado comprobado de conservación. No declares una verificación no ejecutada.

Producción y diagnóstico tienen la misma exigencia de calidad y comprobaciones;
solo cambia el detalle documental. La interpretación artística, las variantes,
la política de evaluación y el coloreado son responsabilidades externas.
