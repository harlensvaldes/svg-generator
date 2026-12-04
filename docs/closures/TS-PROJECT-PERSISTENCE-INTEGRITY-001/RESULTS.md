# TS-PROJECT-PERSISTENCE-INTEGRITY-001

4 de diciembre de 2026. **Corrección implementada y verificada; pendiente de evaluación del arquitecto y del Owner.** Sin commit ni push. La recuperación de la cabra obtiene **PASS global, 19/19 reglas**, sin repetir su organización artística.

## Diagnóstico de las siete propiedades

En la baseline conservada, `studio/static/app.js:960-962`, `validateProject` añadía las siete claves al objeto leído durante **validación/carga**. `openProject` hidrataba después la interfaz y `projectOptions` enumeraba todos sus controles al **serializar**. `saveProject` escribía esos valores. La organización no participaba. También había cuatro defaults anteriores sometidos al mismo mecanismo: min-path-length, stroke-order, color-fill-under-ink y color-smooth.

| Ruta exacta | Valor incorporado | Finalidad funcional | Consecuencia de conservar/omitir el default inicialmente ausente |
|---|---|---|---|
| `$.options["magenta-sensitivity"]` | `"50"` | Sensibilidad del detector magenta clásico | Efecto efectivo igual; la ausencia histórica usa 50 en memoria. |
| `$.options["neutral-sensitivity"]` | `"50"` | Tolerancia de selección de tinta negra/gris | Efecto efectivo igual; la ausencia usa 50. |
| `$.options["magenta-detector"]` | `"classic"` | Selección entre detector clásico y V2 | La ausencia mantiene clásico; no debe activar V2. |
| `$.options["magenta-amplitude"]` | `"15"` | Amplitud cromática de V2 | La ausencia usa 15 cuando V2 se seleccione; inactivo con clásico. |
| `$.options["magenta-minimum"]` | `"20"` | Diferencia cromática mínima de V2 | La ausencia usa 20; inactivo con clásico. |
| `$.options["magenta-luminance-enabled"]` | `false` | Activación del umbral de luminosidad de V2 | La ausencia mantiene el filtro desactivado. |
| `$.options["magenta-luminance"]` | `"128"` | Valor del umbral de luminosidad de V2 | La ausencia usa 128; se envía al motor solo al activar ese control. |

**Origen común:** valores existentes en `studio/static/index.html`, `stroke-presets.js` y la validación de apertura; correspondencias del motor en `svg_generator/models.py`. Las solicitudes se construyen en `StrokePresets.strokeRequestValues`; ni detectores ni sus defaults fueron modificados. Los siete nacían al cargar y se materializaban al guardar. No había cambio de versión ni contrato de migración que justificara incorporarlos automáticamente.

**Necesidad de persistencia, para cada fila:** conservarla si existía y guardar una elección/modificación explícita; no materializar una ausencia intacta. Eliminar un valor legítimo, especialmente no predeterminado, perdería intención/configuración y podría cambiar el procesamiento siguiente. Se conservan también valores legítimos de controles inactivos. La prueba con el proyecto experimental ya materializado acredita que sus siete claves no se eliminan.

El antecedente [TS-PROJECT-FLATCOLOR-PERSISTENCE-001](../TS-PROJECT-FLATCOLOR-PERSISTENCE-001/TS-PROJECT-FLATCOLOR-PERSISTENCE-001.md) tenía **otra causa**: notificar una generación cromática nueva durante la restauración de capas guardadas. Su guardia permanece; no se deduplican registros ni se reclasifican sus FAIL.

## Política y corrección

[Contrato aplicado](../../project-persistence.md). La validación deriva defaults efectivos sin mutar el objeto. La hidratación no hereda valores de una sesión anterior. Se conserva fuente literal y baseline de controles; el guardado superpone elecciones explícitas/cambios efectivos y conserva extensiones compatibles. Proyecto nuevo guarda todas sus opciones. La restauración de versiones emplea la misma política. Las firmas funcionales leen controles efectivos, no la representación persistida.

Se modificaron solo `app.js`, tres puntos de persistencia/firma en `studio-editor.js`, cache tags, pruebas y documentación. `tests/color_editor.test.cjs` adapta el harness a las dependencias reales sin debilitar sus aserciones. Se verificaron **222 archivos protegidos sin cambios**: toolkit/validador/operaciones geométricas, svg_generator, skills y agentes. Se preservó el trabajo local anterior antes de editar.

## Verificación y recuperación

| Prueba funcional con copias | Resultado |
|---|---|
| Histórico: abrir y guardar sin editar | PASS global; opciones ausentes permanecen ausentes; defaults efectivos correctos. |
| Archivo actual con capas y siete opciones ya presentes | PASS global; no se elimina ninguna opción legítima. |
| Organización registrada del piloto + undo/redo + guardado | PASS global; misma transacción semántica, con identidad/tokens de sesión nuevos. |
| Eliminación autorizada en copia de prueba | PASS específico de retirada, 165 recorridos; opciones y color intactos; reapertura real. |
| Fusión autorizada en copia del bar, 1739+1740 | PASS específico de fusión exacta; opciones y color intactos; reapertura real. |
| Elección explícita de default y cambio a 63 | Persisten y se reabren; las diferencias autorizadas no se presentan como integridad de opciones inalteradas. |
| Guardado/reapertura repetidos | Dos ciclos adicionales de la recuperación con PASS global. |
| Datos desconocidos/versiones y proyecto creado por la UI actual | PASS en los contenedores probados; versión histórica hidratada; proyecto nuevo guardado/reabierto sin generar capas ni imágenes. |

La copia **[Cabra-paracaidista-piloto-002-recuperada.trazo](../../../artifacts/evidence/TS-PROJECT-PERSISTENCE-INTEGRITY-001/functional/Cabra-paracaidista-piloto-002-recuperada.trazo)** se generó desde D0 con las operaciones conservadas en `organization-proposal.json`, mediante `simulateOrganization`/`applyOrganization`, y se descargó mediante Guardar proyecto. Se abrió realmente y se comparó el documento completo; su orden y documento coinciden exactamente con el Df experimental. Son los mismos 166 IDs, geometrías, atributos, colorEditor y flatColor. No hay propiedades protegidas añadidas injustificadamente. No es un piloto nuevo ni acredita mejora artística.

**Regresión completa:** 480 JavaScript PASS de 481, cero fallos, una omisión histórica; 332 Python PASS. **Total: 812 aprobadas**, frente a las 800 de referencia. El SKIP sigue siendo `cabra paracaidista: inventory, self-consistency and detection on a real document` por su antigua ruta de fixture no disponible; no se elevó a PASS. Hay 12 nuevas regresiones mantenidas/autosuficientes. Se conservan RED/GREEN y dos fallos intermedios de harness ya corregidos. La revisión independiente detectó y verificó la corrección de un falso pending en proyectos/versiones sin appliedOptions.

## Evidencia y límites

Todo el expediente está en `artifacts/evidence/TS-PROJECT-PERSISTENCE-INTEGRITY-001/`: baseline/diffs, `before/default-reproduction.json` y FAIL anterior, `regression-red-selfcontained.txt`, `runtime-signature-red.txt`, logs completos de suites, `functional/results.json` (8 casos), invocaciones/recibos, descargas, captura de reapertura, `recovered-global-integrity.json` y **[revisión independiente](../../../artifacts/evidence/TS-PROJECT-PERSISTENCE-INTEGRITY-001/independent-review.md)**. Se verificaron SHA de D0 y del piloto experimental anterior: intactos. El FAIL histórico permanece en su expediente original.

Límites preexistentes conservados: firmas appliedOptions antiguas pueden marcar pendientes por representación diferente; esta corrección no reescribe esas firmas. Las extensiones de color se prueban en el contenedor activo y en versiones conservadas sin edición; trasladar extensiones específicas al activar otra versión de color no está acreditado universalmente por esta matriz. El proyecto nuevo de la UI se prueba sin generación de capas; la matriz con capas usa proyectos existentes. Los PASS específicos de eliminación/fusión no son una certificación de geometría D0/Df inalterada ni de mejora perceptiva. No queda un bloqueo identificado en el delta revisado, ni se afirma garantía universal o aceptación final del Owner.

Trabajo detenido para evaluación; sin cambios de originales, vectorización, detectores, reglas de integridad, skills ni agentes permanentes; sin imágenes nuevas, commits o push.
