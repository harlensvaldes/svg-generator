# PUBLICATION-FORMATS-ADOPTION-001: expediente compacto

**Estado:** `formatos-boceto 0.3.0-rc.1` está instalado en `.agents/skills/formatos-boceto/` con aprobación del Owner (instalación y edición mínima del dibujante). Es un release candidate: no tiene aprobación funcional ni certificación universal. Queda pendiente la evaluación del arquitecto y del Owner.

## Versión instalada
| Componente | Antes | Después |
|---|---|---|
| formatos-boceto | 0.1.0 (4 archivos) | **0.3.0-rc.1** (25 archivos, idénticos al manifiesto aceptado) |
| dibujante-bocetos | 1.0.0-rc.1 | **1.0.0-rc.1** (sin promoción; solo cambia la línea de dependencia) |
| trazostudio-magenta | 1.0.0-rc.1 | 1.0.0-rc.1 (sin cambios) |
| validacion-boceto | 0.1.1 | 0.1.1 (sin cambios) |

Paquete de origen: `TS-PUBLICATION-FORMATS-CONSOLIDATION-001/formatos-boceto-0.3.0-rc.1.zip`, SHA-256 `7476b7d0f92691dec281e22c15e0dbeff47651423dbae991af66736f9fb7f590`, comprobado antes de extraer. Los archivos se extrajeron a una carpeta temporal y se compararon uno a uno con el manifiesto antes de sustituir el skill. Para evitar trabajo ajeno, la instalación solo procedía si los 4 archivos activos coincidían con los hashes de la 0.1.0.

## Dependencias actualizadas
Se cambió solo la línea 18 de `.codex/agents/dibujante-bocetos.toml` ([agent.diff](agent.diff)), conservando los saltos LF:

`- .agents/skills/formatos-boceto/SKILL.md — 0.1.0, versión en su README.` → `… — 0.3.0-rc.1, versión en su metadata.`

`trazostudio-magenta` y `validacion-boceto` no declaran versión de formatos-boceto. El único enlace cruzado (`validacion-boceto/README.md` → `formatos-y-composicion.md`) apunta a un archivo que no cambia.

## Inventario de modificaciones
[modifications.json](modifications.json): de 212 archivos protegidos se pasa a 233.
- **4 modificados:** `formatos-boceto/README.md`, `SKILL.md`, `references/adaptacion-lienzo.md` y el toml del dibujante.
- **21 añadidos:** assets, referencias nuevas, scripts y pruebas de formatos-boceto.
- **0 eliminados.**
- **0 cambios fuera del alcance.**

La lista de 102 archivos protegidos de la integración RC2 (motor, baselines, originales, skills y agente) solo muestra cambios en esos mismos 4 archivos ([rc2-protected-compare.json](rc2-protected-compare.json)). Las versiones anteriores se conservan íntegras en [previous/](previous/): la 0.1.0 y el toml original.

## Verificaciones ejecutadas
Con [verify_adoption.py](verify_adoption.py), en el entorno real ([verification.json](verification.json)):
- El toml se analiza correctamente. Las dependencias declaradas coinciden con las versiones instaladas en los tres skills.
- `quick_validate.py` da *Skill is valid!* para formatos-boceto, trazostudio-magenta y validacion-boceto.
- Se comprobaron 30 enlaces Markdown de los tres skills; ninguno está roto.
- La revisión del exportador declarada (`086453633ee2…`) es igual a HEAD, y los cuatro *blob ids* coinciden con `git hash-object`.
- **Skill instalado:** 58 pruebas superadas y 2 omitidas ([installed-tests.txt](installed-tests.txt)). Una es el archivo de investigación, que no forma parte del paquete. La otra es la prueba de revisión del exportador, que busca el repositorio a una profundidad fija; esa comprobación se hizo aparte (punto anterior) y es correcta.
- `validate`: 56 presets, 99 fuentes, 10 zonas, sin errores. Las pruebas no dejaron `__pycache__` en el skill instalado.

Resolución y adaptador desde el skill instalado ([real-env/](real-env/)), sin generar imágenes, sobre bocetos existentes:

| Caso | Resultado |
|---|---|
| Tortuga para Shorts con `--image` | `youtube-shorts`, 9:16. Adaptador ejecutado: 1024×1536 → 1026×1824. Píxeles, relleno y proporción verificados. Original sin cambios. Derivado `c7489e…` idéntico al de la consolidación (determinista). Obligaciones `meets`, entorno `partial` (alcanzable 360×640) |
| Rostro y pies declarados | `pies`: `advisory`; envolvente: `info`; rostro sin aviso; obligaciones `meets` |
| MP4 Full HD | `generic-video-fullhd`; no se atribuye plataforma |
| Miniatura de YouTube | Entorno `unverified`: el PNG sale al tamaño del boceto |
| Plataforma desconocida | `unresolved`; no se inventa ninguna especificación |
| PNG RGBA transparente | Rechazado (`Transparent input is not supported`); no se crea derivado |
| Destino ya existente | `FileExistsError`; no se sobrescribe |

## Compatibilidad con el dibujante
El contrato operativo del dibujante 1.0.0-rc.1 sigue siendo compatible con 0.3.0-rc.1:
- Las prioridades 1:1 y la selección delegada se conservan, porque `formatos-y-composicion.md` es idéntico.
- Se mantiene la exigencia de «herramienta ejecutable y verificación» para adaptar el lienzo; ahora el skill la cumple con el adaptador incluido.
- Se mantiene la prohibición de recortar, deformar o escalar.
- Se mantiene la distinción entre lo solicitado, lo nativo, lo obtenido y lo entregado.

Cada especialista usa solo su parte del contrato: el dibujante usa composición, generador, lienzo adaptado y advertencias; el exportador futuro, `export` y `environment`.

## Huellas SHA-256
- [inventory.json](inventory.json) cubre todo el expediente.
- [installed-files.json](installed-files.json) cubre los 25 archivos instalados y el toml.
- toml después: `19442f24a7aff1f85612245048dfd7cb6d83227804f0584ab36c6fefc6b757f5`; toml antes: `929fd007b3226d4385f8e52f4c8c8d2403a9676797b161ad40fc1725958fdfc8`.

## Limitaciones pendientes
1. **RC2 obsoleta en staging.** `TS-DB-FINAL-INTEGRATION-001` empaqueta `formatos-boceto 0.2.0-rc.1` y un agente rc.2 que lo declara. Instalarla tal cual haría retroceder el skill. Su procedimiento compara los hashes activos y se detendrá ante estos 4 cambios. Hay que rebasarla sobre 0.3.0-rc.1 antes de cualquier instalación; esta operación no la modificó.
2. La prueba de revisión del exportador se omite en la ubicación instalada porque localiza el repositorio por profundidad fija. La verificación equivalente se ejecutó aparte. Se puede corregir en una revisión futura del paquete.
3. Las capacidades del exportador valen solo para la revisión `0864536`. Hoy GIF y MP4 llegan a 640 px como máximo y PNG sale al tamaño del boceto; 1080 px o más es un objetivo futuro.
4. La recomendación vertical interna y los márgenes del 5 % y 3 % siguen sin evaluación empírica. Los datos de plataformas son del 2026-12-01.
5. No ha habido un ensayo integrado del dibujante con generación real tras la adopción, porque está prohibido generar imágenes. El comportamiento de agentes se evaluó en la consolidación, con un solo modelo.
6. El dibujante no se promueve a 1.0.0 y el skill no queda certificado universalmente.

## Restricciones
Sin generar imágenes, sin ampliar el exportador, sin tocar motor ni baselines, sin agentes nuevos, sin investigación nueva y sin commits.
