# Gestión de artefactos

Política permanente adoptada en TS-REPOSITORY-HYGIENE-001. Git conserva los elementos necesarios para desarrollar, comprender, probar e instalar TrazoStudio. Los archivos generados se conservan según su valor y sensibilidad; un cierre debe declarar explícitamente el estado del árbol de trabajo.

## Qué versionar

| Material | Destino y criterio |
|---|---|
| Código y pruebas | Directorios de implementación y `tests/`; incluir scripts reproducibles de utilidad permanente. |
| Skills y agentes | `.agents/skills/` y `.codex/agents/`; cambios explícitos, versiones y manifiestos coherentes. |
| Contratos y documentación estratégica | `docs/`, contratos de componentes y documentación de producto; visibles para revisión. |
| Informes de cierre | `docs/closures/<mandato>/`; resultado, límites, referencias, hashes, pruebas, commits y estado de publicación. |
| Fixtures necesarios | `tests/fixtures/` o fixtures del componente; mínimos, reproducibles cuando sea posible y sin información privada. |
| Distribuibles | Paquetes revisados en `output/releases/<release>/packages/` o ubicación documentada del componente, con versión, inventario, SHA-256, licencia e instalación. Revisar tamaño y LFS antes de publicar binarios grandes. |
| Evidencia seleccionada | Solo la necesaria para reproducir o revisar una decisión, con autorización, sin secretos ni rutas privadas. El informe enlaza los archivos versionados y las huellas de los conservados localmente. |

No se versionan indiscriminadamente carpetas completas de trabajo. Una copia de código dentro de un ZIP extraído o un respaldo no es la fuente canónica. Un script de sesión solo pasa al repositorio si se revisa como herramienta mantenible, con rutas portables y documentación.

## Dónde generar y conservar

Las siguientes ubicaciones locales están ignoradas mediante reglas ancladas en `.gitignore`:

- `artifacts/generated/<mandato>/`: resultados reproducibles, renders, capturas de trabajo, archivos intermedios y paquetes extraídos para pruebas.
- `artifacts/evidence/<mandato>/`: expedientes históricos completos y evidencias inmutables de conservación local.
- `artifacts/private/<mandato>/`: registros con información privada, rutas de máquina, datos de usuario o acceso restringido.
- `artifacts/backups/<mandato>/`: respaldos previos a cambios y copias de recuperación.
- `artifacts/tmp/<mandato>/`: temporales de ejecución y perfiles descartables. Ignorado no significa autorizado para borrar.

Estas carpetas son almacenes de artefactos; no son destinos de código canónico, nuevos skills, contratos, pruebas mantenidas o informes de cierre. No se ignoran `output/`, `docs/`, extensiones como `.py`/`.md`/`.zip`, ni futuros mandatos bajo `output/` de forma general. Si una herramienta genera en otra ubicación, el cierre debe revisar cada archivo antes de excluirlo o incorporarlo.

Los 840 archivos históricos encontrados en este mandato permanecen en sus rutas originales bajo `output/`. Se excluyen **individualmente** en `.git/info/exclude`, como decisión local documentada. No se trasladan ni eliminan. La lista detallada y sus hashes se guardan en `artifacts/evidence/TS-REPOSITORY-HYGIENE-001/inventory.json`. Las exclusiones locales no se propagan a otro clon; el resumen y las reglas compartidas sí. Antes de excluir artefactos históricos en otro equipo, inventariar ese equipo.

## Conservación, sensibilidad e integridad

Cada expediente conservado debe registrar procedencia, utilidad, sensibilidad, necesidad de versionado, reproducibilidad y conservación, además de ruta relativa, tamaño y SHA-256 por archivo. Detectar duplicados por contenido sirve para reconocer copias; no autoriza a borrarlas. Mantener la estructura y las referencias históricas. Antes de trasladar: crear una copia, registrar origen/destino y verificar todos los hashes; conservar los originales hasta autorización expresa.

Los artefactos marcados como privados o pendientes de revisión se mantienen locales. `.gitignore` no cifra ni protege permisos. No almacenar credenciales en evidencias; si se encuentran, restringir el acceso y gestionar su retirada/rotación con autorización. Antes de publicar, revisar contenido textual UTF-8/UTF-16, archivos comprimidos y metadatos relevantes, no solo nombres o extensiones. Un escaneo automático favorable no sustituye la revisión de sensibilidad.

Los paquetes publicados son inmutables. Verificar CRC, inventario, manifiestos y sumas, y comprobar correspondencia entre fuente candidata y distribución. Una corrección posterior se identifica con su commit; si corresponde distribuirla, preparar una nueva revisión autorizada con nuevos manifiestos. No reescribir un paquete histórico para hacerlo coincidir retrospectivamente con el árbol actual. Los FAIL y reservas históricos se conservan bajo su alcance original.

El SHA-256 demuestra integridad, no es una copia de seguridad. Antes de depender de una conservación externa deben comprobarse destino, acceso y restauración. Este mandato conserva todos los archivos locales existentes; no afirma haber establecido un respaldo externo.

## Comprobación obligatoria de cierre

1. Inspeccionar `git status --porcelain=v1 -uall` y clasificar todo pendiente; distinguir trabajo propio, ajeno y generado.
2. Seleccionar explícitamente qué se publica. No usar `git add -A` como sustituto de revisión.
3. Preservar evidencia con inventario y hashes. No borrar, desversionar ni ocultar cambios rastreados con `assume-unchanged` o `skip-worktree`.
4. Probar reglas con `git check-ignore -v --no-index`, incluyendo controles negativos de código, tests, skills, agentes, contratos, documentación y nuevos mandatos de `output/`. Una regla local solo puede cubrir archivos inventariados.
5. Verificar `git diff --check` y el contenido exacto del índice; ejecutar las pruebas pertinentes al cambio. No repetir campañas cerradas sin causa.
6. Si hay publicación autorizada, comprobar destino/base, crear commits delimitados, hacer push ordinario y verificar igualdad entre HEAD y remoto.
7. Declarar estado final: limpio mediante `git status --porcelain` vacío, o lista explícita de excepciones con motivo y decisión pendiente. Declarar también dónde permanecen los artefactos ignorados. La limpieza de Git no implica ausencia de archivos locales.

Las exclusiones no desversionan archivos ya rastreados. Todo cambio a esta política se revisa con la misma comprobación de visibilidad y preservación.
