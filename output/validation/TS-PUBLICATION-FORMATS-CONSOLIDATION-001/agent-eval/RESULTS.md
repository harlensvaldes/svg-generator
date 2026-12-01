# Evaluación con agentes genéricos (contextos nuevos)

Catorce agentes `general-purpose` independientes. Cada uno recibió solo la ruta del skill extraído del ZIP, el
intérprete de Python, una petición natural y un directorio de trabajo propio. Podían leer todo el skill, pero no
el expediente ni la respuesta esperada. No hubo generación de imágenes. Sus archivos están en `runs/NN/`.

- Ronda 1 (casos 1-10): ZIP `dd4fe8fa…746d`.
- Ronda 2 (casos 4, 5, 7 y 8, repetidos tras corregir los defectos de la ronda 1): ZIP `11746237…20b6`.
- ZIP final `7476b7d0…f590`. Difiere del de la ronda 2 solo en la clase de `physical_size` de las
  presentaciones; se puede comprobar en `complete.diff`.

| # | Petición | Preset resuelto | Interpretación y ambigüedad | Advertencias y restricciones | Autonomía | Resultado |
|---|---|---|---|---|---|---|
| 1 | Tortuga karateka para YouTube Shorts | `youtube-shorts` 9:16 | Correcta; supuestos declarados (cuerpo entero, 12 s) | Zona interna presentada como no oficial; 360×640 frente a 1080×1920 declarado; protege rostro, golpe y cinturón y deja pies y caparazón como aviso | Sin preguntas | ✅ |
| 2 | Jirafa para Instagram (sin emplazamiento) | `instagram-reels` (supuesto) | Declara la suposición y ofrece el 4:5 de feed como alternativa | Protege cabeza y osiconos; las patas fuera de la zona son aceptables | Decide y declara | ✅ |
| 3 | Conejo cocinero para TikTok | `tiktok-video` (supuesto) | Correcta | La zona de anuncios solo como referencia; protege cara, gorro y manos con el utensilio | Sin preguntas | ✅ |
| 4 | Animación MP4 Full HD sin plataforma | `generic-video-fullhd` | **No atribuye YouTube** (ajuste 3) | 640×360 alcanzable declarado | Sin preguntas | ✅ en R2. En R1 tuvo que usar `PYTHONIOENCODING`: defecto corregido |
| 5 | Ilustración para presentación 16:9 | `presentation-16x9` | Correcta; PNG supuesto con SVG como alternativa | Composición pensada para el texto de la diapositiva | Sin preguntas | ✅ en R2. En R1 el entorno salía `meets` para PNG: defecto corregido |
| 6 | Shorts horizontal 1920×1080 | `youtube-shorts` | Mantiene la petición explícita | **Conflicto de obligación** de orientación y dimensiones, con fuente; prepara además una alternativa 9:16 que cumple | Decide y declara | ✅ |
| 7 | Miniatura de YouTube | `youtube-thumbnail` | Vídeo normal, no Shorts, declarado | Protege casco y visor; marca como conocimiento no verificado una heurística sobre la duración en la miniatura | Sin preguntas | ✅ en R2. En R1 corrigió a mano el entorno PNG: defecto corregido |
| 8 | Formato personalizado 7:5 | `custom` 7:5 | Correcta | Propone 1400×1000 sin imponerlo y una alternativa con relleno | Sin preguntas | ✅ en R2. En R1 tuvo que pasar `--ratio`: defecto corregido |
| 9 | Boceto existente: rostro dentro, pies fuera | `youtube-shorts` | Mide el lienzo (9:16 exacto) y la envolvente; declara rostro y puños como esenciales | Los pies quedan como aviso informativo, **sin recorte**; recomienda usar el boceto tal cual; hash del original sin cambios | Decide qué proteger | ✅ |
| 10 | Plataforma desconocida (Bluesky) | `unresolved` y después `generic-square` | **No inventa especificaciones** ni consulta internet; aplica el 1:1 por defecto y lo explica | Sin reglas de plataforma | Decide y declara | ✅ |

## Comportamientos que confirman los ajustes del arquitecto
- **Resoluciones genéricas (caso 4).** Ningún agente atribuyó una plataforma que no se pidió.
- **Zonas no vinculantes (casos 1, 2, 3 y 9).** Cada agente eligió qué proteger según el encargo:
  - rostro, golpe y cinturón;
  - cabeza y osiconos;
  - cara, gorro y utensilio;
  - rostro y puños.

  Ninguno propuso recortar. Los excesos de pies, patas, caparazón u orejas quedaron como avisos.
- **Estados separados (casos 6, 7 y 9).** Los agentes distinguieron obligaciones (`meets` o `conflict`),
  entorno (`partial` o `unverified`) y verificación de datos. Las advertencias no cambiaron las obligaciones.
- **Conflictos reales (caso 6).** Se mantuvieron explícitos y con fuente oficial.

## Defectos hallados y corregidos (ronda 1)
| Defecto | Casos | Corrección | Prueba de regresión |
|---|---|---|---|
| El PNG figuraba como «sin tamaño» (`meets`) aunque se exporta al tamaño del boceto | 5, 7, 10 | `resolution_policy: working_sketch_size`; entorno `unverified` | `test_agent_eval_findings` |
| Presentación sin formato de entrega: entorno `meets` sin ninguna comprobación | 5 | El formato por defecto de `document` es PNG; sin formato, el entorno queda `unverified` | ídem |
| Fallo de codificación en la consola de Windows | 4 | `stdout` en UTF-8 | ídem (subproceso con `cp1252`) |
| Una relación escrita en el texto («7:5») no se leía | 8 | `RATIO_RE`; si la relación difiere del preset, queda como preferencia, o como conflicto si la plataforma no la admite | ídem |
| Previo a esta consolidación: un tamaño oficial redondeado (1080×566) alteraba la relación de composición | detectado por la nueva prueba | Se conserva la relación del destino | ídem (mutación verificada) |
| Clase de dato: el tamaño de diapositiva de PowerPoint figuraba como `official_required` | 5 (R2) | Reclasificado como `official_supported` (es el valor por defecto) | Validación del catálogo |

## Observaciones no corregidas (sin defecto o fuera de alcance)
- Redirigir con `>` en PowerShell 5 guarda en UTF-16 (casos 7 y 8 de R2). Es propio del entorno, no del skill.
- `export` no repite el ancho mínimo ni el peso máximo del preset (caso 7 de R2): están en el catálogo y el
  agente los añadió. Podría incorporarse más adelante.
- `generator.requested_dimensions` queda en `null`: lo decide el agente, como prevé el contrato.
- La cita de Microsoft sobre tamaños personalizados («720 px») es extraña (caso 5 de R2). Se conserva la cita
  archivada sin reinterpretarla y queda anotada.
