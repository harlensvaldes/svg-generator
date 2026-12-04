# TS-DB-QUALITY-POLICIES-CONSOLIDATION-001

Las tres políticas quedan consolidadas en la candidata operativa. El perfil TOML,
el CORE, sus dependencias y el paquete integrado coinciden byte a byte. No se
promueve ninguna versión a estable ni se acredita calidad artística con instalación.

| Componente instalado | Versión final |
| --- | --- |
| dibujante-bocetos | 1.2.0-rc.3 |
| trazostudio-magenta | 1.1.0-rc.2 |
| estilos-ilustracion | 0.2.0-rc.2 |
| estilos-coloreado | 0.2.0-rc.2 |
| formatos-boceto | 0.4.0-rc.2 |
| composicion-prompt-imagen | 0.2.0-rc.3 |
| validacion-boceto | 0.2.0-rc.2 |

## Políticas y coherencia

El [contrato común](../../dibujante-bocetos/quality-policies.md) distribuye MASTER
IMAGE QUALITY, MAGENTA COLOR SEPARATION y STROKE VISIBILITY AND EXTRACTABILITY.
Los seis skills mantienen su ámbito: dirección, color, formato, tinta, transmisión
y validación. El CORE exige leer ese contrato y conserva la precedencia por modo.

En básica se exige grosor uniforme y robusto; avanzada añade riqueza significativa
con principales dominantes, secundarios robustos y detalles finos visibles. MARK
no elimina separación cromática, visibilidad ni máscara; sigue sin habilitarse
en color. La reserva magenta alcanza bases, sombras, luces, reflejos, fondos y
efectos en todos los acabados, incluido Cel Shading. Las siete exigencias de trazo
se conservan al condensar. Los ejemplos históricos conservan su alcance documental.

La aceptación definitiva exige máscara oficial funcional; sin acceso directo se
delega al operador y permanece provisional. Se permite calibración documentada con
controles existentes sin contaminación significativa; después, regeneración
correctiva dentro del presupuesto. Agotado este con pérdidas relevantes, NO
CONFORME o producción PARCIAL. No se modifica el motor para aceptar un dibujo.

## Verificación focalizada

- Seis skills válidas mediante `quick_validate.py`, con Python de `.venv` y UTF-8.
- 21 pruebas de integración y 3 de empaquetado correctas. Cubren omisión de
  visibilidad, jerarquía avanzada, MARK, separación en color plano/Cel Shading,
  deriva de instalación, miembros extra y rechazo de sobrescritura de ZIP.
- Preflights de dependencias operativas y de extracción aislada: PASS. Siete ZIP
  verificados por CRC, manifiestos, inventarios, sumas y correspondencia instalada;
  el integrado contiene 83 archivos de payload. Los cinco ZIP no afectados por
  la revisión de portabilidad se reutilizaron sin cambios.
- Tres casos de composición documentales revisados: básica con MARK, avanzada
  Cel Shading y básica a color plano. El checker acredita estructura; la revisión
  semántica explícita del implementador contrasta las obligaciones con el texto
  efectivo. No demuestra equivalencia generativa ni competencia artística.
- Interfaces oficiales `MagentaInspection`, consulta/configuración, simulación,
  máscara, overlay y comparación importables desde `.venv`; conversión existente
  importable. Se comprobaron firmas, sin procesar imágenes ni validar máscaras reales.
- Registro del perfil y equivalencia TOML/CORE: PASS. Reconocimiento nativo rc.3:
  **NO DEMOSTRADO**; esta sesión anuncia aún el descriptor 1.2.0-rc.1. No se lanzó
  un agente ni se inventó telemetría de carga. Identificador esperado: DB-QUALITY-RC3.

La herramienta de imagen de la sesión expone prompt, transparencia y referencias;
no expone controles de calidad/resolución nativa. La política exige usar la mayor
capacidad real cuando esté disponible y registrar NO VERIFICADA cuando no lo esté.
No se generaron imágenes ni se inició una campaña. Las pruebas sin cambios de
fuente se reutilizaron; no se repitió la regresión general del producto.

## Distribución y preservación

[Siete paquetes finales](../../../output/releases/TS-DB-QUALITY-POLICIES-CONSOLIDATION-001/candidate-3/packages/MANIFEST.json),
[sumas](../../../output/releases/TS-DB-QUALITY-POLICIES-CONSOLIDATION-001/candidate-3/packages/SHA256SUMS.txt)
e [instalación](../../../output/releases/TS-DB-QUALITY-POLICIES-CONSOLIDATION-001/README.md).
SHA-256 del integrado:
`be1e884a6f09fbc032625fa4317e51580228c71b9706bd26829c6037d82d51e0`.

Las identidades cambiadas frente a los últimos ZIP se detallan en `versions.json`.
Una revisión de publicación detectó rutas personales heredadas en evidencia del
compositor; se preparó una copia portable con identidad nueva rc.3, preservando
los originales y ZIP ya emitidos. El examen final no detectó patrones de secretos
o rutas personales en la selección publicable. Ningún archivo nuevo supera 45 MiB.

Se comprobaron sin divergencias 79 ZIP históricos y 312 archivos conservados
localmente. Las exclusiones nuevas son individuales, inventariadas en
`artifact-selection.json`, con controles positivos y negativos; futuros mandatos
siguen visibles. La instalación previa está en `artifacts/backups/` y la evidencia
completa en `artifacts/evidence/`, bajo el identificador de este mandato. No se
ha establecido ni afirmado un respaldo externo. Las reglas compartidas no ignoran
carpetas generales de output ni código nuevo.

Los 17 metadatos obsoletos que ya estaban eliminados de la instalación activa se
conservan también como copias exactas del HEAD previo en la distribución. Las
modificaciones de finales de línea en catálogo de color, documentación del detector
y licencia preservan contenido y hacen coincidir Git con los bytes fijados.
El índice de los 83 archivos del integrado se verificó contra el paquete; sin
divergencias. No hay cambios en motor, detectores, reconstrucción cromática,
organizador, renderer o exportadores.

## Git y límites pendientes

Commit de implementación: `540115de0525699f3fa144ebc6fcdce860b74299`.
Paquetes, procedencia y cierre se consolidan en un segundo commit. El push ordinario
a `origin/main` está autorizado; la entrega final y el recibo local
`artifacts/evidence/TS-DB-QUALITY-POLICIES-CONSOLIDATION-001/publication-receipt.json`
registran el SHA final, la igualdad con remoto y el estado del árbol tras publicar.

Quedan pendientes el reconocimiento nativo de rc.3 y la competencia artística y
funcional en la siguiente producción real solicitada por el Owner. La consolidación
no autoriza iniciar esa producción. Se detiene el trabajo al confirmar publicación.
