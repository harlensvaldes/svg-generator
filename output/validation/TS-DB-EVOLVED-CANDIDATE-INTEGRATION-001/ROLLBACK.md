# Restaurar la instalación anterior

El respaldo conserva la instalación realmente encontrada: base dibujante 1.0.0 con ampliaciones experimentales Hito 3, sus skills, configuración y agentes presentes. No es una reinstalación de la distribución histórica pura 1.0.0.

Desde la raíz habitual de TrazoStudio:

```powershell
python output/validation/TS-DB-EVOLVED-CANDIDATE-INTEGRATION-001/rollback.py --check
python output/validation/TS-DB-EVOLVED-CANDIDATE-INTEGRATION-001/rollback.py --apply
python output/validation/TS-DB-EVOLVED-CANDIDATE-INTEGRATION-001/rollback.py --verify-restored
```

`--check` no modifica archivos. `--apply` restaura los bytes anteriores de los dos archivos modificados y elimina únicamente los 34 archivos añadidos por esta integración que aún coincidan con su hash instalado. Verifica primero todas las condiciones y respaldos; si cualquier archivo afectado tiene una edición posterior, detiene la operación antes de escribir. No hay opción force. Conservar esa edición y decidir su reconciliación antes de repetir. No borra directorios recursivamente; pueden quedar carpetas vacías sin efecto operativo.

La operación es idempotente: un archivo ya restaurado no se vuelve a modificar. No sobrescribe otros archivos del proyecto, no toca Git ni elimina evidencias. Rechaza rutas redirigidas por enlaces/junctions. Si el entorno Codex requiere autorización de escritura para .codex/.agents, se aplica esa autorización normal; no se deshabilitan controles ni se cambian permisos.

Respaldo de archivos: `backup/`. Copia comprimida: `backup-installed-before.zip`. Inventario y hashes: `prestate.json`, `backup/SHA256SUMS.json`, `changes.json`. El ZIP tiene CRC comprobado y 68 hashes verificados. El rollback usa la carpeta backup; no extraer el ZIP indiscriminadamente sobre el proyecto porque contiene archivos no afectados.

Después de restaurar, abrir una **nueva conversación de Codex en TrazoStudio**. El nombre habitual volverá al perfil anterior mediante el mismo registro .codex/config.toml, que no se modificó. Una conversación ya iniciada puede conservar instrucciones anteriores.

Prueba realizada sobre copias: instalación completa, rollback, igualdad de los 68 archivos respaldados, conservación de un archivo ajeno modificado después del respaldo y rechazo de una edición posterior en el perfil afectado. No se ejecutó rollback sobre el proyecto principal tras una instalación aceptada.
