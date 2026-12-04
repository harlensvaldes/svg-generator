---
name: formatos-boceto
description: Use when resolving canvas geometry, aspect ratio, orientation, dimensions, framing or safety margins for raster sketches, or when the request names a publication destination such as YouTube Shorts, Reels, TikTok, LinkedIn, a presentation or an MP4/GIF/SVG/PNG deliverable.
metadata:
  version: "0.4.0-rc.2"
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
`python scripts/resolve_format.py resolve "<petición>" [--preset id] [--format mp4] [--duration s] [--fps n]`;
con un boceto medido, añade `--canvas W,H --ink-bbox x0,y0,x1,y1 --essential nombre=x0,y0,x1,y1`.
Política en [formatos de publicación](references/publication-formats.md); resultado en
[contrato de salida](references/output-contract.md); capas y zonas en [zonas seguras](references/safe-zones.md).

- Los datos viven en `assets/publication-presets.json` y se actualizan sin tocar este archivo.
  Cada dato lleva clase: oficial obligatorio, admitido o recomendado; preset TrazoStudio;
  preferencia del usuario; no verificado. Un preset TrazoStudio nunca se presenta como norma de la plataforma.
- Una resolución sin plataforma («MP4 Full HD», «4K») es un formato genérico: no atribuyas una plataforma
  no solicitada. Si se nombra una plataforma, se aplican sus restricciones.
- Los anuncios no se trasladan a publicaciones orgánicas. Sin zona oficial orgánica, la recomendación
  TrazoStudio es una referencia conservadora no vinculante.
- Tú decides qué elementos necesitan protección según la finalidad (rostro, texto, acción clave). No se exige
  que toda la anatomía, los accesorios o la envolvente de tinta quepan en una zona; un exceso es una
  advertencia. Nunca recortes ni deformes el raster maestro para satisfacer una zona.
- El contrato separa obligaciones, capacidades del entorno, verificación de datos, advertencias compositivas
  y preferencias: informa cada una por separado y mantén los conflictos reales explícitos.
- Resolución del boceto de trabajo ≠ resolución final. Declara lo que el exportador actual puede entregar
  (`export.achievable_now`); no declares implementada una capacidad que no existe.
- Sin Python, lee el JSON directamente y declara el contrato «no ejecutado».

## Adaptación condicionada
Conserva siempre el original. Si procede estudiar un derivado, lee [adaptación del lienzo](references/adaptacion-lienzo.md).
Para ampliar a proporción exacta, usa si está disponible [el adaptador](scripts/canvas_adapter.py) con presupuesto
explícito de píxeles (`resolve ... --image ... --adapted-out ... --max-pixels ...` lo invoca y registra su evidencia).
Requiere Python y Pillow; sin ellos o ante entradas no soportadas, entrega la propuesta geométrica y declara la
operación no ejecutada. Nunca sobrescribas el original.

## Salida
Registra formato solicitado, destino, capacidades confirmadas y su fuente, dimensiones obtenidas y de entrega,
encuadre, bordes protegidos, márgenes objetivo y medidos, y limitaciones. Usa «desconocido» o «no medido»
cuando falte evidencia. Para un derivado, añade original padre, hashes, operaciones, transformación y
resultado comprobado de conservación. No declares una verificación no ejecutada.

Producción y diagnóstico tienen la misma exigencia de calidad y comprobaciones; solo cambia el detalle
documental. La interpretación artística, las variantes, la política de evaluación y el coloreado son externas.

## Resolución de imagen maestra
Conservar siempre el original nativo, sin reducción innecesaria. Investigar el esquema real del generador en cada entorno: elegir la mayor resolución nativa soportada entre las opciones reales compatibles con formato y presupuesto, y la máxima calidad razonablemente disponible para el encargo. Nunca inventar opciones; sin controles expuestos, registrar capacidad NO VERIFICADA en vez de afirmar una selección máxima. Para 16:9, 1680×945, 1920×1080, 2560×1440 y 3840×2160 son referencias orientativas, no mínimos ni capacidades demostradas; adaptar el criterio a otras proporciones. Registrar opciones realmente expuestas, resolución solicitada cuando proceda y dimensiones medidas del original, distinguiendo adaptación o escalado posterior. Una instrucción textual de tamaño no es un parámetro nativo ni evidencia de resultado. Proteger extremos y texto según el encuadre; cortes artísticos explícitos son válidos. Usar el adaptador oficial cuando proceda, sin deformar y conservando el original.
