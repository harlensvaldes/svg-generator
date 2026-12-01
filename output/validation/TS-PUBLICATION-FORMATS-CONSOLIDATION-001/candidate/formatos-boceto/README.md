# formatos-boceto

Versión: **0.3.0-rc.1** (candidata). Estado: **experimental**, sin aprobación funcional.
Sustituye al candidato `0.2.0-rc.1` (catálogo de publicación) y al staging previo del mismo número
(adaptador); el adaptador conserva su número interno `0.2.0-rc.1` porque no ha cambiado.

## Responsabilidad
Resolver geometría del lienzo y composición espacial de bocetos raster: relación de aspecto,
orientación, dimensiones, encuadre y márgenes, y los **destinos de publicación**
(plataformas, formatos de archivo y resoluciones) mediante un catálogo verificable.
La interpretación del sujeto, estilo, pose y expresión corresponde al agente. Las variantes básica y
avanzada pertenecen a trazostudio-magenta. La política de evaluación pertenece al consumidor y el
coloreado definitivo queda fuera del ámbito.

## Contenido
| Ruta | Función |
|---|---|
| `SKILL.md` | Instrucciones operativas compactas |
| `references/formatos-y-composicion.md` | Catálogo geométrico y composición (sin cambios) |
| `references/adaptacion-lienzo.md` | Adaptación conservadora del lienzo |
| `references/publication-formats.md` | Política: clases de dato, alias, ambigüedad, conflictos, entrega |
| `references/safe-zones.md` | Zonas seguras: representación y uso |
| `references/output-contract.md` | Contrato de salida compartido |
| `assets/publication-presets.json` | Catálogo declarativo de presets, alias y zonas seguras |
| `assets/platform-sources.json` | Registro de fuentes con citas, clasificación y fecha de acceso |
| `assets/exporter-capabilities.json` | Lo que el exportador de TrazoStudio hace hoy y lo que es objetivo futuro |
| `assets/safe-zones/*.svg` | Referencias visuales deterministas de las zonas |
| `scripts/resolve_format.py` | Resolución de alias, geometría, contrato y validación del catálogo |
| `scripts/canvas_adapter.py` | Adaptador de lienzo (candidato existente, sin cambios) |
| `scripts/render_safe_zones.py` | Regenera los SVG de zonas seguras |
| `tests/` | Pruebas independientes (sin generar imágenes) |

## Uso
```
python scripts/resolve_format.py validate
python scripts/resolve_format.py list
python scripts/resolve_format.py resolve "Quiero una tortuga karateka en formato YouTube Shorts" --format mp4 --duration 20
python scripts/resolve_format.py resolve "Para YouTube Shorts" --image boceto.png --adapted-out boceto-9x16.png --max-pixels 4000000
python scripts/resolve_format.py resolve "Para YouTube Shorts" --canvas 1026,1824 --ink-bbox 95,360,921,1532 --essential rostro=375,360,735,700
python -m unittest discover -s tests
```
El catálogo se actualiza editando los JSON; no requiere cambiar `SKILL.md` ni el código. Los scripts
usan solo la biblioteca estándar; el adaptador requiere además Pillow.

## Sin herramientas
El agente puede leer los JSON directamente, aplicar la política y declarar el contrato «no ejecutado».
Sin acceso al archivo o a mediciones fiables no se pueden afirmar dimensiones obtenidas, márgenes
reales, contenido de píxeles ni conservación de tinta.

## Reutilización
Distribuye esta carpeta completa conservando sus rutas relativas. No requiere una instalación de
TrazoStudio, un proveedor de IA, un runtime de agentes ni una ubicación de disco concreta.

## Limitaciones
- Los datos se verificaron el 2026-12-01 en documentación oficial; las plataformas cambian sus
  especificaciones. Reverifica antes de citar un dato como vigente y actualiza la fecha de acceso.
- Para varias plataformas no existe especificación oficial orgánica (zonas seguras, resolución
  recomendada, relaciones): esos valores son presets TrazoStudio o `unverified` y así se marcan.
- Las zonas seguras oficiales de anuncios son solo referencia; las cifras en píxeles tomadas de
  plantillas o diagramas se midieron con tolerancia de unos píxeles.
- El exportador de la revisión registrada en `exporter-capabilities.json` limita GIF y MP4 a 640 px en el
  lado mayor, 6/12/20 s y 10 fps (GIF) o 30 fps solicitados (MP4); las resoluciones de publicación mayores
  son objetivo futuro, no capacidad. Si los archivos del exportador cambian, hay que reinspeccionarlo.
- La recomendación interna de zona vertical y los objetivos del 5 % y 3 % son referencias no vinculantes
  pendientes de evaluación empírica.
- El adaptador solo admite PNG RGB o RGBA opaco, no escala y no recorta tinta.
- No está funcionalmente aprobado ni validado en otros entornos.
