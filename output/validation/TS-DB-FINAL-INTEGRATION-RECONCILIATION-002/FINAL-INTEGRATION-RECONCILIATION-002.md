# FINAL-INTEGRATION-RECONCILIATION-002

**Estado: reconciliado y verificado en staging; instalación pendiente de aprobación del Owner.** El mandato condiciona la instalación a esa aprobación. El paquete anterior de FINAL-INTEGRATION-001 no debe instalarse: incluye formatos-boceto 0.2.0-rc.1.

## Estado comprobado y reconciliación

El expediente [PUBLICATION-FORMATS-ADOPTION-001](../TS-PUBLICATION-FORMATS-ADOPTION-001/PUBLICATION-FORMATS-ADOPTION-001.md) identifica la instalación autorizada de `formatos-boceto 0.3.0-rc.1` y el cambio en la dependencia del agente RC1. Sus **25 archivos instalados coinciden por SHA-256 con el manifiesto**, y el TOML activo coincide con el hash registrado por la adopción. No hay archivos adicionales o ausentes dentro del skill, excluyendo cachés de Python.

De los 102 archivos protegidos inventariados en FINAL-INTEGRATION-001, las únicas cuatro diferencias son los tres documentos de formatos y el TOML registrados en la adopción; también se identifican sus 21 archivos nuevos. [Inventario de cambios autorizados](authorized-changes.json). El estado actual completo examinado de formatos, ambos skills pendientes, organizador, motor, `studio`, baselines, agente y los once originales queda en [hashes de preinstalación](preinstallation-hashes.json): 161 archivos. El estado Git incluye además archivos de trabajo preexistentes y el organizador no rastreado; no se modificaron ni se descartaron.

El adaptador instalado y el preparado por Codex en la RC2 anterior son idénticos byte a byte; SHA-256 `91c4e9a7b0100dcc2ba17d22eee8e02a1fcb9d841b83b162d95226e613507b7b`. No se ha modificado ni reinstalado formatos-boceto.

La propuesta conserva los cambios de contrato y autonomía de la RC2 preparada, sustituye su dependencia de formatos por `0.3.0-rc.1` y añade al TOML la invocación del skill y `resolve_format.py` cuando la petición incluya destino, plataforma, resolución o tipo de archivo. El agente usa el catálogo y el contrato de publicación 2.0 sin duplicarlos; distingue resolución del boceto de la publicación y no promete exportación no acreditada. El [diff contra los archivos activos](changes.diff) es revisable.

## Versiones

| Componente | Activa | Preparada |
|---|---|---|
| dibujante-bocetos | 1.0.0-rc.1 | 1.0.0-rc.2 |
| formatos-boceto | 0.3.0-rc.1 | 0.3.0-rc.1, copia idéntica para distribución |
| trazostudio-magenta | 1.0.0-rc.1 | 1.0.0-rc.2 |
| validacion-boceto | 0.1.1 | 0.1.2-rc.1 |

## Verificaciones y limitaciones

- [Pruebas unitarias](unit-tests.txt): 60 ejecutadas, 58 aprobadas y dos omitidas. Las omisiones corresponden a la disponibilidad del archivo de investigación y a una prueba que busca el repositorio a profundidad fija; la adopción verificó separadamente la revisión del exportador. No se convierte una prueba omitida en aprobada.
- Los tres skills pasan la validación estructural de `skill-creator`; el TOML se analiza, sus versiones coinciden con los metadatos de los skills y los tres prompts generativos permanecen idénticos a los activos. La validación estructural no demuestra comportamiento artístico.
- El catálogo pasó `validate`; una ejecución de prueba del resolver preparado resolvió YouTube Shorts y devolvió `contract_version: 2.0`, distinguiendo las capacidades parciales del entorno. No se generaron imágenes ni se probó exportación nueva.
- [Verificación estructurada](verification.json) y [manifiesto](manifest.json): el ZIP contiene 39 archivos del paquete más su manifiesto, y sus bytes se comprobaron uno a uno. Los 161 archivos protegidos no cambiaron durante la preparación.

## Paquete y siguiente paso

[Paquete RC2 reconciliado, aún no instalado](dibujante-bocetos-1.0.0-rc.2-reconciled-staged.zip) · [SHA-256](dibujante-bocetos-1.0.0-rc.2-reconciled-staged.zip.sha256):

`17bc6c8e151ca609f1e428e3c931f2c1d10f2f959c23530d8f935ea071ece335`

Tras la aprobación del Owner, comprobar de nuevo los hashes del inventario y los destinos nuevos, detenerse ante cualquier cambio ajeno y aplicar solo los archivos de `trazostudio-magenta`, `validacion-boceto` y el TOML reconciliado. Verificar de nuevo las versiones y los hashes instalados, preservando formatos-boceto íntegro. La RC2 sigue siendo candidata sin aprobación funcional; no se inició campaña final, ni se cambió motor, exportador, organizador o baselines, ni se creó commit.
