# PUBLICATION-FORMATS-CONSOLIDATION-001 — expediente compacto

**Estado: candidato `formatos-boceto 0.3.0-rc.1`, sin instalar ni promover.** Queda pendiente de la evaluación del arquitecto y de la decisión del Owner.

Paquete: [formatos-boceto-0.3.0-rc.1.zip](formatos-boceto-0.3.0-rc.1.zip)
- SHA-256: `7476b7d0f92691dec281e22c15e0dbeff47651423dbae991af66736f9fb7f590`
- Tamaño: 83 397 bytes; 25 archivos; ZIP reproducible.
- Verificación: [.sha256](formatos-boceto-0.3.0-rc.1.zip.sha256), [manifiesto](manifest.json), [inventario del expediente](inventory.json).

## Cambios aplicados
| Ajuste | Cambio |
|---|---|
| 1. Versionado | `0.3.0-rc.1` en metadata, `VERSION` del resolvedor, README, pruebas y paquete. Contrato `2.0` (estructura de estados nueva). Catálogo `2026.12.01-rc.2`. El adaptador no se modifica y conserva su número interno. |
| 2. Zonas seguras | `composition.layers` separa seis capas: `canvas_bounds` (única vinculante), `compositional_margins`, `official_safe_zones` (orgánicas, y anuncios solo como referencia), `internal_recommendations`, `essential_regions` (las declara el agente con `--essential`) e `ink_envelope` (`--ink-bbox`). Los excesos son solo `composition_warnings` (`info`, `advisory`, `warning`). Ningún mensaje sugiere recortar; todos recuerdan que el maestro no se recorta ni se deforma. La recomendación 14/35/11/11 se mantiene como referencia conservadora no vinculante. |
| 3. Resoluciones genéricas | Cuatro presets nuevos `generic-video-{hd,fullhd,qhd,4k}`. Los presets de YouTube pierden los alias sueltos («4k», «full hd»…), y el validador rechaza que se reintroduzcan. Con una plataforma nombrada se usa su preset de la misma resolución y se aplican sus restricciones. «Full HD vertical» da 1080×1920. Las dimensiones de los presets existentes no cambian (comprobado por prueba). |
| 4. Estados | `compliance` se divide en: `obligations` (límites `official_required`/`official_supported` y requisitos técnicos del formato), `environment` (exportador, con `exporter_revision`), `data_verification`, `composition_warnings` y `preferences`. Ya no hay estado global. Superar un preset o un valor recomendado va a `preferences` y no degrada las obligaciones. Los conflictos reales siguen explícitos y con fuente. El máximo «1080p» se compara por lado corto y largo, sin depender de la orientación. |
| 4. Revisión del exportador | `exporter-capabilities.json` queda ligado al commit `086453633ee2…` y a los *blob ids* de los cuatro archivos inspeccionados. Una prueba los compara con `git hash-object` cuando el repositorio está disponible. Las capacidades no se amplían; solo se describe que el PNG sale al tamaño del boceto. |

La evaluación con agentes sacó a la luz otros cinco defectos, ya corregidos y cubiertos por pruebas de regresión (detalle en [agent-eval/RESULTS.md](agent-eval/RESULTS.md)):
- El entorno de un PNG salía como «sin tamaño».
- Una presentación sin formato de entrega daba un entorno `meets` vacío.
- La salida fallaba en consolas de Windows con código de página antiguo.
- Una relación escrita en el texto («7:5») no se leía.
- Un tamaño oficial redondeado alteraba la relación de composición (defecto previo a esta consolidación).

También se reclasificó el tamaño de diapositiva de PowerPoint de `official_required` a `official_supported`, porque es el valor por defecto. Se usó la misma fuente; no se repitió la investigación.

## Diff
[complete.diff](complete.diff) · [diff-stat.txt](diff-stat.txt): 10 archivos, +775/−285 frente al candidato 0.2.0-rc.1 (copia en [baseline-0.2.0-rc.1/](baseline-0.2.0-rc.1/)).

Siguen idénticos byte a byte el adaptador, sus pruebas, `formatos-y-composicion.md`, `adaptacion-lienzo.md`, el renderizador y los 10 SVG.

## Pruebas
- **60 pruebas superadas** ([tests-result.txt](tests-result.txt)):
  - Se conservan las 50 existentes. En 12 se adaptaron las aserciones al nuevo contrato (estados separados, capas, ids de conflicto, resoluciones genéricas, versión); el comportamiento verificado es el mismo.
  - 10 nuevas, limitadas a los ajustes y a los hallazgos de los agentes.
- **Copia portátil:** extraída en una ruta con espacios, 58 superadas y 2 omitidas justificadamente (archivo de investigación y repositorio git ausentes). También funciona con un intérprete sin Pillow.
- **Mutaciones:** se detectan las 15 mutaciones dirigidas a los ajustes ([mutation-results.json](mutation-results.json)).
- **Otras comprobaciones:** `validate` ok (56 presets, 99 fuentes, 10 zonas); `quick_validate.py`: *Skill is valid!*

## Comportamiento de agentes
Se lanzaron 14 agentes genéricos en contextos nuevos: las 10 peticiones del mandato y 4 repeticiones tras las correcciones. Detalle en [agent-eval/RESULTS.md](agent-eval/RESULTS.md).

Las 10 resueltas correctamente, sin preguntas innecesarias y con las suposiciones declaradas:
- **MP4 Full HD:** genérico, sin plataforma atribuida.
- **Instagram sin emplazamiento:** Reels supuesto, con el 4:5 de feed como alternativa.
- **Shorts horizontal:** conflicto de obligación con fuente, más una alternativa 9:16 que cumple.
- **Plataforma desconocida:** no se inventan especificaciones; se aplica el 1:1 por defecto.
- **Rostro dentro, pies fuera:** el agente midió el boceto, declaró como esenciales el rostro y los puños, dejó los pies como aviso y recomendó usarlo tal cual, **sin recortar**.

En las 4 repeticiones desaparecieron las correcciones manuales que exigían los defectos.

## Ejemplos de contratos resueltos
[examples/README.md](examples/README.md) contiene 14 contratos: las 10 peticiones del mandato y 4 de resoluciones genéricas, plataforma con resolución y preferencias.

El caso 9 usa el boceto existente de la tortuga (fixture; no se generó ninguna imagen):
- **rostro:** sin avisos;
- **pies:** `advisory`;
- **envolvente:** `info`;
- **obligaciones:** `meets`.

## Limitaciones
- **Datos y zonas:** los datos son de 2026-12-01. La recomendación vertical interna y los márgenes 5/3 % siguen sin evaluación empírica. Las regiones esenciales las declara el agente; el skill no las detecta.
- **Entorno:** la evaluación depende de la revisión registrada del exportador. Si cambian sus archivos, la prueba de revisión falla y hay que volver a inspeccionarlo. El PNG queda `unverified` hasta medir el lienzo adaptado.
- **Contrato:** `export` no copia el ancho mínimo ni el peso máximo del preset; siguen en el catálogo. `generator.requested_dimensions` lo decide el agente. La cita de Microsoft «720 px» se conserva tal como se archivó.
- **Evaluación:** se hizo con agentes de un solo modelo y una ejecución por caso, así que la variabilidad entre modelos no está medida. No hay aprobación funcional.

## Restricciones
- **Trabajo aislado:** todo se hizo en `output/validation/TS-PUBLICATION-FORMATS-CONSOLIDATION-001/`. Se leyó del expediente anterior (investigación archivada y fixture) sin modificarlo: 0 cambios en sus 67 archivos.
- **Archivos protegidos:** 0 cambios en los 212 archivos de `.agents`, `.codex`, `svg_generator`, `studio`, `tests` y `docs` ([protected-compare.json](protected-compare.json)). Por tanto no se tocaron skills, agentes, motor, exportador, interfaz ni baselines.
- **Sin investigación nueva** y **cero llamadas generativas de imágenes**.
- Sin commits; nada instalado ni promovido.
