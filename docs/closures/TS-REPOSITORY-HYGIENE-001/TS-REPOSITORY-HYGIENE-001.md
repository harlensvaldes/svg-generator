# TS-REPOSITORY-HYGIENE-001

Fecha: 2026-12-02. Higiene documental y de Git, sin cambios funcionales. El estado inicial real es `c04b73d`, con **840 archivos sin seguimiento y cero modificaciones rastreadas**: la corrección que originaba el pendiente número 841 se publicó antes de este mandato. Destino autorizado: `origin/main`, `https://github.com/harlensvaldes/trazoStudio.git`.

## Inventario y preservación

Los 840 archivos ocupan **182.560.169 bytes**. Se clasificaron por archivo: naturaleza, procedencia, tamaño, utilidad futura, sensibilidad, necesidad de versionado, reproducibilidad y conservación. El inventario completo queda local en `artifacts/evidence/TS-REPOSITORY-HYGIENE-001/inventory.json`, con SHA-256 `de914c8ffa577af60fb52b594a0ba9cacfa160e55ab1bad1f9be82df8b2c3454`. El resumen publicable está en `inventory-summary.json`.

| Naturaleza | Archivos |
|---|---:|
| Copias extraídas o preparadas para distribución | 245 |
| Producción y evidencia visual | 181 |
| Herramientas de sesión o copias de fuente | 179 |
| Datos y evidencias estructuradas | 86 |
| Documentos históricos o copias | 61 |
| Registros de ejecución | 50 |
| Respaldos | 20 |
| Copias de proyectos o fixtures | 10 |
| Expedientes comprimidos | 5 |
| Snapshots de cambios | 3 |

Se detectaron **83 grupos duplicados**, con 329 archivos y 23.685.472 bytes redundantes. Detalle local: `duplicates.json`, SHA-256 `151fe3ae48aa504716384318b791faebc420649e5b4eb8b51ae969609404d8e6`. No se elimina ninguna copia. Cuarenta archivos o ZIP contienen indicadores de rutas privadas; el resto conserva revisión de publicación pendiente, incluyendo revisión visual de medios. El escaneo no se presenta como certificación de ausencia de información sensible.

Todos los originales permanecen en sus rutas y conservan sus hashes. **Cero archivos borrados, cero trasladados**. No fue necesario crear otro archivo comprimido ni duplicar los expedientes: la evidencia se conserva donde ya estaba y se añade inventario verificable. Los 9.835 archivos rastreados previos, salvo `.gitignore` autorizado, también mantienen sus bytes durante esta operación. No se desversiona ningún archivo.

## Política y exclusiones

Se adopta [artifact-management.md](../../governance/artifact-management.md). Código canónico, pruebas, skills, agentes, contratos, documentación estratégica, informes de cierre, fixtures necesarios y distribuibles revisados siguen sujetos a seguimiento ordinario.

Cinco reglas compartidas, ancladas en la raíz, reservan `artifacts/generated/`, `artifacts/evidence/`, `artifacts/private/`, `artifacts/backups/` y `artifacts/tmp/` para futuros artefactos locales. No hay reglas globales por extensión ni exclusión general de `output/`.

Para el legado local se añaden exactamente **840 reglas de archivo**, sin comodines de directorio, en `.git/info/exclude`. Cada regla corresponde a un archivo del inventario. Se conserva el contenido previo, incluida la exclusión de worktrees. El bloque aplicado y la copia anterior se guardan en la evidencia local (`exclude-addition.txt`, `exclude-before.txt`). Un archivo nuevo de código o documentación incluso dentro de un mandato histórico de `output/` sigue visible. Las exclusiones locales no se propagan a otros clones; estos deben clasificar sus propios artefactos.

## Corrección documental del dibujante

`quality-contract.md` no tiene modificación pendiente. El commit independiente **`c04b73d7782ab96243a5bf85649c205b802f2687`** cambió exactamente `?` (U+003F) por `ó` (U+00F3) en «versión», corrigiendo una errata según la autorización anterior. Archivo local y HEAD coinciden.

El paquete histórico 1.0.0 y sus manifiestos conservan el texto anterior «versi?n». Existe por tanto una divergencia documental de un carácter entre fuente actual y distribución histórica; no se afirma igualdad byte a byte. El texto normativo y el comportamiento no cambian. Se informa explícitamente y no se modifica ni reconstruye una distribución inmutable en este mandato. No procede otro commit de la misma corrección, ni ocultarla mediante flags del índice. Una futura distribución corregida requiere su revisión y manifiestos propios.

## Verificación y cierre

`verification.json` registra:

- 840 comprobaciones positivas con `git check-ignore --no-index`, una por archivo histórico.
- Cinco comprobaciones positivas para los nuevos destinos de artefactos.
- Quince controles negativos: fuente, motor, pruebas, fixtures, nuevos skills/agentes, contratos, documentación y nuevos archivos de mandatos históricos y futuros en `output/`, todos visibles.
- Preservación de los 840 hashes originales y de los archivos rastreados fuera del alcance.
- `git diff --check` satisfactorio. No se usan `assume-unchanged`, `skip-worktree`, `git clean`, borrados ni desversionado.

No se ejecutan suites funcionales ni campañas artísticas: solo cambian reglas de seguimiento y documentación. La comprobación pertinente es de visibilidad, integridad y estado Git. Se revisan explícitamente los archivos del índice antes de cada commit.

Se consolidan política/reglas e informe/verificaciones en commits delimitados, con push ordinario. Las huellas de los commits y la igualdad entre HEAD y remoto se entregan en el recibo final local `artifacts/evidence/TS-REPOSITORY-HYGIENE-001/final-receipt.json`. El cierre exige `git status --porcelain` vacío después de consolidar y publicar; no hay excepciones de higiene que requieran decisión del Owner. Los 840 archivos permanecen locales, ahora ignorados individualmente, y el inventario los identifica para recuperación y futuras revisiones.
