# Formatos de publicación

Política para convertir una petición con destino («para YouTube Shorts», «un Reel», «MP4 Full HD»)
en un contrato verificable. El agente interpreta la intención; el código resuelve alias y
geometría. Los valores concretos (dimensiones, duraciones, fps, límites) están solo en
`assets/publication-presets.json`; no los copies a instrucciones ni los recuerdes de memoria.

## Datos y su clase
Cada dato numérico lleva `class` y `source` (registro en `assets/platform-sources.json`, con cita
copiada de la documentación y fecha de acceso):

| Clase | Significado |
|---|---|
| `official_required` | Requisito o límite duro declarado por la plataforma o un estándar |
| `official_supported` | Formato, relación o valor que la plataforma dice admitir |
| `official_recommended` | Ajuste que la plataforma recomienda |
| `trazo_preset` | Recomendación de TrazoStudio; no es norma de la plataforma |
| `user_preference` | Fijada por el usuario en la petición; nunca se guarda en el catálogo |
| `unverified` | Sin fuente oficial hallada o sin confirmar |

Un preset es `verified`, `partially_verified`, `unverified` o `internal`. Un preset `verified` no
puede contener datos `trazo_preset` ni `unverified`. Que una plataforma admita varias resoluciones
no la reduce a una: el preset da una resolución recomendada y alternativas, cada una con su clase.

## Resolver una petición
1. Identifica la intención semántica. Con un `id` de preset claro, úsalo (`--preset`).
2. En otro caso el resolvedor compara alias sin distinguir acentos ni mayúsculas, con la coincidencia
   más larga. Estados: `resolved`, `resolved_with_assumption` (solo se nombró la plataforma o un alias
   compartido: declara la suposición, no preguntes), `ambiguous`, `resolved_custom` y `unresolved`.
3. Dimensiones explícitas («ancho por alto»), razón («4:5»), orientación («horizontal»), palabra de
   resolución («4K») y archivo («MP4») son preferencias del usuario y se aplican sobre el preset.
4. Una palabra de resolución u orientación **sin plataforma** resuelve a un preset genérico
   (`generic-video-*`, `generic-vertical`…): no se atribuye una plataforma que el usuario no pidió. Si se
   nombra una plataforma, gana su preset (de la misma resolución si existe) y se aplican sus restricciones;
   la palabra genérica queda como preferencia.
5. «Elige el formato más adecuado» es delegación: usa la preferencia de `formatos-y-composicion`
   (compacto 1:1, vertical 3:4, horizontal 4:3) y justifica cualquier formato más extremo.
6. Destino desconocido: no inventes un preset. Razona si equivale a uno existente y pásalo con
   `--preset`; si no, formato personalizado o, sin ningún dato, 1:1.

## Conflictos y preferencias
Prevalece la petición explícita (regla de `formatos-y-composicion`), pero nada se corrige en silencio.
Es **conflicto** (en `resolution.conflicts` y `compliance.obligations`) solo una incompatibilidad real con
un dato `official_required` u `official_supported`: orientación o dimensiones no admitidas, resolución por
encima del máximo oficial, duración o fps fuera del rango admitido, formato de archivo no admitido;
también las dimensiones impares para MP4. Apartarse de un preset TrazoStudio o de un valor solo
recomendado se registra en `compliance.preferences` y no degrada las obligaciones.

## Composición adaptativa
El destino influye en encuadre, tamaño relativo del sujeto, márgenes, orientación, legibilidad en
pantalla pequeña, espacio reservado para texto y posición de lo esencial. Úsalo como restricción
técnica, no como plantilla: cada sujeto conserva su razonamiento artístico. Tú decides qué necesita
protección; las capas de [zonas seguras](safe-zones.md) orientan y sus excesos son advertencias.

## Boceto de trabajo frente a entrega
El boceto de trabajo (lo que pide el generador y lo que se mide) no es la resolución final. La
relación exacta se obtiene con [el adaptador](adaptacion-lienzo.md), que solo añade blanco y no
escala. Cambiar a la resolución final es una operación posterior sobre un derivado.
`assets/exporter-capabilities.json` describe lo que el exportador de TrazoStudio hace hoy;
`export.target` es el objetivo del destino y `export.achievable_now` lo que hoy puede producirse.
Una diferencia se declara como `partial`; los objetivos futuros no son capacidades.

## Duración y fps
Se separan los requisitos de plataforma (`export.duration_s.platform`, `export.fps.platform`) de las
decisiones de producción (`production_default`, `production_options`, `requested`). Los valores por
defecto de producción están en el catálogo con clase `trazo_preset`.

## Mantener el catálogo
Edita los JSON (o regenera con el script de construcción del expediente), ejecuta
`python scripts/resolve_format.py validate` y `python -m unittest discover -s tests`, y actualiza la
fecha de acceso de cada fuente que reverifiques. Si la fecha de verificación es antigua para el uso
que se hace del dato, vuelve a comprobarlo en la documentación oficial antes de citarlo como vigente.
