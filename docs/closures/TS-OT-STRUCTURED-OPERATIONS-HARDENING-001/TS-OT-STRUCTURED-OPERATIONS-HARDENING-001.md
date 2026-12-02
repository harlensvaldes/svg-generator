# TS-OT-STRUCTURED-OPERATIONS-HARDENING-001 · entrega candidata

2 de diciembre de 2026. **Defecto referencial corregido y persistencia flatColor resuelta como operación diferenciada.** Candidata studio-organization **0.1.0-rc.2**, contrato 1; pendiente de evaluación del arquitecto y del Owner. No se añaden operaciones ni se cambia el esquema persistente.

## Identidad transaccional

La reproducción exacta del arquitecto sobre la fuente rc.1 conservada produce `applied`, grupo `group-1` llamado Wrong target y una entrada de historial. La misma petición sobre rc.2 devuelve **rejected**, documento idéntico al inicial y **cero entradas**. [Antes](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/architect-before.json) · [Después](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/architect-after.json).

La preparación del lote mantiene conjuntos de IDs reservados por tipo, inicializados con las entidades del documento. Los IDs creados siguen reservados aunque la entidad se elimine. Crear después recibe un ID que no se ha usado en ese lote. Los helpers existentes de creación se reutilizan; si proponen un ID que estuvo en uso, se asigna el reservado y se actualizan las referencias de zona en la copia, antes de validar o hacer commit.

deleteGroup, deleteZone y pruneEmpty retiran tanto los IDs eliminados como todos sus aliases. El nombre de alias sigue declarado y no se puede redeclarar. La resolución rechaza referencias retiradas de forma explícita; un alias viejo no queda unido a una entidad nueva. Los recibos solo exponen aliases activos. Estas reservas existen exclusivamente durante la transacción: no se añade un modelo documental, un esquema persistente o un registro global de identidades. Entre transacciones sigue siendo obligatorio consultar el documento vigente y sus tokens de concurrencia.

## Persistencia diferenciada

No había cierre previo de TS-PROJECT-FLATCOLOR-PERSISTENCE-001. Se comprobó el defecto antes de corregir: mostrar las capas de un proyecto guardado notificaba una generación y añadía una revisión cromática sin edición de color. `StudioEditor.generated` mantiene la hidratación de trazos, pero llama a `flatWorkspace.generated()` únicamente cuando no está restaurando un proyecto. La generación real conserva su comportamiento. El [informe separado de flatColor](../TS-PROJECT-FLATCOLOR-PERSISTENCE-001/TS-PROJECT-FLATCOLOR-PERSISTENCE-001.md) registra causa, alcance, versiones, pruebas y límites.

No se borra ni normaliza ningún registro previo, no se modifica el serializador o el modelo cromático y no se debilita el validador. Los FAIL anteriores siguen en sus archivos y distribuciones originales, con sus mismas huellas. Los nuevos PASS corresponden a nuevas comprobaciones de esta operación.

## Verificación

| Caso | Antes | Después |
|---|---|---|
| Ejemplo exacto del arquitecto | applied; Wrong target; 1 entrada | **rejected; documento intacto; 0 entradas** |
| Regresiones nuevas de identidad | 18 FAIL, 1 PASS | **19 PASS**, incluidas zonas/grupos, aliases/literales, entidades iniciales y nuevas, delete, pruneEmpty y vaciado previo |
| Lote rechazado con rama redo existente | No se garantizaba la identidad | **PASS**: historial completo, selección, revisión y dirty intactos; redo y undo conservados |
| Recreación válida con alias nuevo | Reutilizaba ID | **PASS**: ID distinto, referencias válidas, un commit y undo/redo exactos |
| Regresiones referenciales en Studio real | Defecto reproducido | **8 PASS**, documento e historial inalterados |
| C histórico → documento activo → guardado → reabierto | Identidad documental comprobada | **Igualdad exacta**, nombres, pertenencias, permutación y dos inversiones |
| A → C organizado y guardado | FAIL global por flatColor | **PASS global, 19 reglas PASS** |
| Guardado → reabierto y guardado | FAIL global por flatColor | **PASS global, 19 reglas PASS** |
| Dos ciclos de persistencia de A y dos de C | Añadía registros | **PASS**, A 3→3 y C 5→5, flatColor completo idéntico |
| Proyecto sin editor y versión con referencia cromática histórica | Compatibilidad que conservar | **PASS**; trazos editables y versiones/registros íntegros |
| Suite completa de aplicación y dependencia | Base anterior | **334 pruebas: 333 PASS, 0 FAIL, 1 SKIP** |

El skip es el caso histórico del módulo que busca la cabra en su antigua ruta local; esta operación prueba la cabra a partir de las copias del expediente publicado. La dependencia rc.4 se vuelve a ejecutar como parte de la suite completa y no cambia. Las regresiones de workspace existentes verifican conservación de activos y propuestas y rechazo de datos corruptos. No se ejecuta otra campaña artística. La serpiente sigue sin estar disponible y no se atribuye cobertura a ese caso.

La reproducción de C usa **una llamada applyOrganization con 21 operaciones y una entrada de historial**: seis zonas, dos grupos, pertenencias literales, pasadas, fijaciones, inversiones 0052/0102 y permutación exacta. La prueba repite undo/redo, rechazo de lote inválido, propuesta obsoleta, simulación sin cambios, idempotencia y fallo posterior al commit. La integridad global se comprueba sobre proyectos realmente descargados, abiertos y vueltos a guardar en Edge headless, con cero pageErrors; no se sustituye por funciones puras aisladas.

[Resultados seleccionados](verification.json), [suite antes](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/identity-before.txt), [suite después](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/identity-after.txt), [regresiones de navegador](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/identity-browser-regressions.json), [recibo completo de C](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/full-batch-receipt.json), [integridad A/final](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/project-A-final-integrity.json) y [reapertura](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/project-reopen-integrity.json).

## Versiones, paquetes y conservación

Se actualizan únicamente la integración de organización a **0.1.0-rc.2**, el coordinador de persistencia a **20261202-persistence-rc1**, sus marcas de caché, contrato, pruebas y herramientas de evidencia afectadas. Contrato de operaciones 1 y parámetros conservados. EditorDocument formato 2, trazos-deterministas **0.1.0-rc.4** y lock SHA-256 LF `fb490ce214052d3dc700c4dd114da8ece72e808f96c229904565697beccff59d` **sin cambios**. No se reconstruye ni sobreescribe la distribución rc.4. La integración rc.1 y todos los paquetes previos permanecen intactos.

El paquete nuevo es una candidata de integración de fuentes, con licencia, manifiesto, inventario y SHA-256; no es una instalación independiente ni una promoción estable. [Versiones y paquete](versions.json) · [inventario de modificaciones](modifications.json) · [contrato actual](../../organization-api.md).

La conservación coteja **9176 archivos** protegidos contra la baseline inicial, incluidos originales de output, skills/agentes, referencias, validador, dependencia completa, fuentes cromáticas, serializador y expediente/distribuciones de la entrega anterior. El nuevo trabajo se conserva bajo `artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/` y `artifacts/generated/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/`; las fuentes y documentos mantenidos permanecen visibles fuera de artifacts. [Comprobación de conservación](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/preservation.json).

El árbol ya estaba modificado por la candidata anterior. Se conserva ese trabajo y los archivos no rastreados preexistentes; no se declara un árbol limpio. Estado exhaustivo [antes](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/worktree-before.txt) y [después](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001/worktree-after.txt). Índice vacío, `git diff --check` correcto, ningún commit ni push. No se modifican skills, agente organizador, extracción, exportador, MCP, REST o Drawing Units. El expediente puede incluir rutas locales en diagnósticos y permanece local, sin publicación autorizada.

[ZIP de evidencias](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001-evidencias.zip) · [SHA-256 del ZIP](../../../artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001-evidencias.zip.sha256).

## Reproducción mantenida

```powershell
node --test tests/structured_organization_identity.test.cjs
node --test tests/*.test.cjs studio/herramientas/trazos-deterministas/tests/*.test.cjs
node tests/helpers/organization_identity_reproduction.cjs
# Con Studio de este árbol iniciado en un puerto libre:
node tests/browser/structured_organization.cjs --url http://127.0.0.1:8773 --evidence artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001 --playwright <modulo-playwright> --browser <navegador>
node tests/browser/flat_color_persistence.cjs --url http://127.0.0.1:8773 --evidence artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-HARDENING-001 --playwright <modulo-playwright> --browser <navegador>
```

El helper de reproducción acepta `--source` para comparar una fuente conservada de rc.1 sin sustituir el código actual. La preparación de la evidencia se ejecuta una sola vez antes de editar; su baseline no se reinicia. La finalización usa `python scripts/structured_operations_hardening_evidence.py finalize` después de conservar las salidas de prueba. No se ejecuta de nuevo el generador del expediente anterior.

Trabajo detenido al finalizar, pendiente de evaluación del arquitecto y del Owner.
