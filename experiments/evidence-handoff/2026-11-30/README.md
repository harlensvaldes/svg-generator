# Registros históricos conservados para continuar desde otro equipo

Esta carpeta conserva cinco archivos de trabajo que estaban ignorados en
worktrees locales al solicitar el usuario publicar todo lo pendiente.
Son documentación y registros históricos, no instrucciones de ejecución ni
pruebas nuevas de la versión actual.

- `deterministic-groups/plan-path`: referencia al plan utilizado en ese trabajo.
- `visual-identity/progress.md`: notas de progreso de la identidad visual.
- `visual-identity/review-package.md`: paquete histórico de revisión con diffs y
  código de comprobación. No aplicarlo como parche sobre el producto actual.
- `visual-identity/tool-logs/`: dos registros de intentos de previsualización;
  conservan errores de favicon/CORS de esos intentos, sin alterar su resultado.

`manifest.json` identifica origen, destino, tamaño y SHA-256 de cada copia.
Los cinco archivos se preservan byte por byte mediante `.gitattributes`;
los originales locales se conservan. Otras 58 evidencias ignoradas ya coinciden
con archivos versionados y no se duplican aquí. Los entornos, cachés y copias
de respaldo de publicación permanecen fuera del contenido del proyecto.

El pendiente **Limpieza** está registrado en el
[plan del hito cromático](../../../docs/superpowers/plans/2026-11-30-flat-color-transfer.md).
