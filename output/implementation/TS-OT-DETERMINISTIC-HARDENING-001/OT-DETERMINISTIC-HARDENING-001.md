# OT-DETERMINISTIC-HARDENING-001

**2 de diciembre de 2026 · candidata `trazos-deterministas 0.1.0-rc.2`.**

**Recomendación: aceptar técnicamente el módulo para su integración posterior**, dentro del contrato acotado descrito aquí. Se reprodujeron los cinco hallazgos del arquitecto, se corrigieron los defectos demostrados y una revisión adicional de solo lectura confirmó el cierre de sus hallazgos. No se realizó integración, aceptación del Owner ni certificación de reapertura.

## Resultado y entregables

- [Paquete independiente rc.2](paquete/trazos-deterministas-0.1.0-rc.2.zip), con manifiesto y copia fijada de EditorDocument.
- [ZIP de evidencias](OT-DETERMINISTIC-HARDENING-001-evidencias.zip): informe, cambios, regresiones, resultados, scripts de comprobación, paquete idéntico y copias intactas de cabra/maniquí.
- [Inventario de modificaciones](module-changes.json), [diff frente a rc.1](module-changes.diff) y [comprobación de preservación](preservation.json).

Se comprobaron **10 417 archivos preexistentes**: 12 modificados, todos dentro del módulo; ningún archivo desaparecido y ningún cambio fuera del módulo. Se añadió `tests/rc2.test.cjs`. Los proyectos originales, EditorDocument, motor, UI, exportador, skills, perfil del dibujante y entregas anteriores permanecen intactos. HEAD permanece en `b6336ee921a8ec32fee76b9e4f00c9c6bd9f782e`, sin cambios preparados en el índice, commits ni push.

## Reproducción del arquitecto

Se usaron exactamente `tests/helpers.cjs`, `projectOf(drawing())`, `snapshot()` y `kit.integrity.compare()`. La versión recibida confirmó los cinco resultados descritos. Evidencias completas: [rc.1](reproduction-rc1.json), [rc.2](reproduction-rc2.json) y [script reproducible](reproduce-architect.cjs).

| Caso | Mutación | rc.1 consigo mismo | rc.1 D0 válido → alterado | rc.2 consigo mismo | rc.2 D0 válido → alterado |
|---|---|---|---|---|---|
| A | `project.version = 999` | PASS | FAIL | INDETERMINADO | FAIL |
| B | `project.source = {}` | PASS | FAIL | INDETERMINADO | FAIL |
| C | `editor.sourceStrokes = ''` | PASS | FAIL | INDETERMINADO | FAIL |
| D | `editor.sourceStrokes = 'not base64'` | PASS | FAIL | FAIL | FAIL |
| E | `result.files['trazos.svg'].type = 'text/plain'` | PASS | PASS | FAIL | FAIL |

En esos casos el documento de trazos no cambia: `documentVerdict` sigue PASS. El veredicto integral refleja los problemas del proyecto. Una versión desconocida o evidencia ausente no se presenta como validación; una contradicción demostrada o modificación protegida mantiene FAIL.

## Correcciones y alcance

La causa era doble: igualdad de valores presentes se confundía con evidencia suficiente, y el sobre completo de `trazos.svg` quedaba excluido de la conservación al tratarse como derivado.

1. **`contexto.evidencia`, regla adicional de ámbito proyecto:** comprueba ambos lados por sección. Reconoce versiones proyecto/editor v1, estructura básica de fuente y opciones, dimensiones del resultado, base64, recuento entero no negativo, máscara mediante EditorDocument, ajustes aplicados y legibilidad estructural de ambos SVG. Informa presencia/suficiencia, estructura, versión o coherencia, sin mezclarlo con la comparación de contenido.
2. **Conservación:** solo `trazos.svg.data` es derivado. Su tipo y cualquier metadato desconocido permanecen protegidos. Se comprueba `mime`, usado por los proyectos reales, y se conserva compatibilidad con `type`, usado por los fixtures/ejemplos rc.1. Si ambos aparecen, ambos deben declarar `image/svg+xml`.
3. **Coherencia derivada final:** sigue contrastando el SVG de Df con su documento, por IDs, orden, geometría, apariencia y lienzo. Los grosores deben tener sintaxis numérica SVG; no se aceptan literales JavaScript como `0x2`.
4. **Lector restringido SVG:** exige separación de atributos mediante los cuatro espacios XML permitidos y rechaza residuos ilegibles. No interpreta un documento mal formado como evidencia válida.
5. **Grupos:** la forma de sus identificadores y metadatos se comprueba reutilizando EditorDocument. Miembros, duplicados y referencias mantienen sus comprobaciones existentes.

No se amplió la lista de campos organizativos ni se relajaron las invariantes. Se mantienen inversiones explícitas, comparación geométrica exacta por ID, FAIL ante pérdidas/duplicados, inyección de EditorDocument, independencia de la UI y distribución sin dependencias externas. El módulo continúa siendo de solo lectura. No se modificó `geometry.js` ni la implementación de inversión.

**Límite esencial:** estas reglas no son un validador completo de archivos del Studio. No decodifican imágenes ni verifican todos los controles de opciones, estados de color, versiones históricas o el ZIP de capas. Esas secciones se conservan; ello no acredita su validez completa. Un PASS de transición no certifica que el archivo pueda abrirse ni que se haya reabierto. El contrato y README rc.2 explicitan esa separación. Los fixtures mínimos tampoco se presentan como archivos certificados para reapertura.

## Revisión independiente de 16–18

La revisión de Codex partió del módulo recibido y del informe de Opus. Después de las correcciones se solicitó otra revisión a un agente distinto, con acceso de solo lectura, sin heredar la historia del implementador ni modificar archivos. Sus reproducciones y el cierre se incorporaron a las regresiones.

| Hallazgo previo | Revisión realizada | Resultado final |
|---|---|---|
| **16 · SVG y atributos obligatorios** | Eliminación individual de atributos de path/raíz; namespace; grosores `0x2`, `0b10`, `0o2`; atributos contiguos; NBSP, VT y FF como separadores. Positivos con espacios XML, `+2`, `2.0`, `2e0`. | Los casos inválidos no obtienen PASS; los positivos siguen pasando. Se detectaron y corrigieron dos insuficiencias adicionales del lector. |
| **17 · Grupos mal formados** | Nulos, IDs ausentes/numéricos/vacíos/con espacios, nombres vacíos, miembros inválidos y grupos legítimos. | La corrección previa no cubría todos los IDs inválidos en la regla específica; ahora produce FAIL mediante la validación existente. |
| **18 · Radios extremadamente pequeños** | Oráculo analítico circular, radios `1e-200`, `1e-160`, `1e-20`, `1`, arcos menor/mayor, ambos sentidos, rotación y reversión. Se mantienen pruebas de escalado y rechazo de valores no finitos. | Corrección previa confirmada para estos casos. No se encontró un nuevo defecto que exigiera modificar geometría o EditorDocument. |

La revisión adicional detectó también que D0 podía carecer de `resultado.paths` y seguir pasando hacia un Df completo. Se corrigió presencia/tipo en ambos lados; un SVG ilegible en D0 tampoco acredita evidencia. No se certifica retrospectivamente su coherencia histórica.

**Dictamen del revisor adicional:** favorable para aceptación técnica dentro del alcance revisado, sin pendientes de sus tres hallazgos. No constituye aceptación humana ni prueba de ausencia de cualquier defecto.

## Verificación

| Comprobación | Resultado y evidencia |
|---|---|
| Módulo recibido rc.1 | 95 PASS, 0 FAIL, 0 omitidas en Node 22.17.0; [registro](module-rc1.tap). La cabra está disponible aquí. |
| Regresiones | 15 pruebas nuevas. Se conservaron los fallos esperados anteriores a las correcciones: [primera tanda](regressions-red.tap), [revisión adicional](review-regressions-red.tap), [separadores XML](xml-whitespace-red.tap). |
| **Módulo rc.2 completo** | **110 PASS, 0 FAIL, 0 omitidas**; [registro final](module-final.tap). |
| Node existente | **158 PASS**, sin modificar pruebas; [registro](existing-node.tap). |
| Python existente pertinente | **35 PASS**, con `.venv/Scripts/python.exe -m unittest tests.test_grouping tests.test_ordering_cli tests.test_outer_strokes tests.test_editor_export -v`; [registro](existing-python-unittest.txt). |
| Proyectos reales | Cabra: 166 trazos; maniquí: 138. Ambos pasan autocotejo, inventario y los controles existentes. Se repitió su lectura con el paquete externo: [resultado](real-cases-portable.json). Copias íntegras en `casos/`; los originales no cambiaron. |
| Visor distribuido | Chrome 158, contexto aislado, copia extraída fuera del repositorio. Carga de ambos proyectos; clic por ID real; zona de 46 trazos; trazo 0003; grupo de 4 trazos; rechazo de documento inválido; 0 excepciones de página. [Resultado](pruebas/visor/comprobacion-final.json), [script](pruebas/visor/playwright-check.js). Sin capturas ni exportaciones de imágenes. |
| Portabilidad | Paquete externo: **109 PASS, 0 FAIL, 1 omitida** porque el maniquí no forma parte del módulo; luego ambos archivos reales se comprobaron explícitamente como entradas externas. Usa `vendor/editor-document.js`, con huella fijada coincidente. [Informe](portability.json), [suite](portable-tests.tap). |
| Ejemplos y empaquetado | Códigos/veredictos 0/PASS, 2/INDETERMINADO, 0/PASS y 1/FAIL, según caso. CRC, 48 entradas del manifiesto del módulo y 49 sumas correctos; 50 entradas ZIP. Dos construcciones dan bytes idénticos. [Reproducibilidad](reproducibility.json). |

SHA-256 del módulo rc.2: `bcad0566b7e463b6805ba8d50aef74538022b2964aaa435f11ee4dad938a0275`.

Se conservan los intentos fallidos y resultados intermedios. El Python global carecía de NumPy y el entorno del proyecto no contiene pytest; la ejecución válida usó unittest en su `.venv`, sin instalar dependencias. El control previo del visor por CDP terminó en timeout de `Runtime.enable`; el conector bloqueó `file://`. La comprobación final usó localhost HTTP temporal y la copia fijada del paquete. Los 404 de búsqueda inicial de EditorDocument y favicon no son excepciones de página; la carga utilizó correctamente `vendor/`. El servidor temporal y la pestaña de prueba quedaron cerrados. No se acredita en esta operación la apertura directa por `file://`.

## Reproducción y límites restantes

Tras extraer el paquete, `node --test` ejecuta sus pruebas. Los casos reales son opcionales en la suite; `node real-cases.cjs <carpeta-del-modulo-extraido>` desde las evidencias comprueba ambas copias incluidas. `node reproduce-architect.cjs <carpeta-del-modulo>` reproduce A–E; `python verify_package.py` verifica rc.2 fuera del repositorio. `build_evidence.py` reconstruye y comprueba CRC/manifiestos del ZIP de evidencias.

No se certifica la organización original de la cabra, su intención artística ni su reapertura en Studio. El mayor proyecto real revisado tiene 166 trazos; los arcos extremos son fixtures, no casos reales. No se probaron Firefox/Safari ni otro runtime Node en esta operación. Las limitaciones conocidas de EditorDocument permanecen, incluido el recorrido cerrado sin segmentos; no se intentó corregirlo.

No se implementaron `pruneEmpty`, unidades de dibujo, fusiones, divisiones, agentes, skills ni elementos adicionales del backlog. No se generaron ilustraciones o animaciones. **Trabajo detenido: integración y aceptación del arquitecto/Owner quedan como pasos posteriores.**
