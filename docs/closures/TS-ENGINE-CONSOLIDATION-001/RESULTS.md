# TS-ENGINE-CONSOLIDATION-001 — consolidación

4 de diciembre de 2026. Etapa cerrada conforme al mandato del Owner. Se consolidan diagnóstico, edición geométrica controlada, persistencia, candidatos de microtrazos y reproducción aceptada. No se desarrollaron funciones, no se reabrieron investigaciones, no se cambió ningún default aprobado y no se realizó push.

## Auditoría y separación

Se revisó el árbol completo, partiendo de `15916f0`. Había **302 archivos pendientes**: 33 rastreados modificados y 269 sin seguimiento. La clasificación por archivo, tamaño, SHA-256, procedencia, sensibilidad, necesidad de versionado y conservación está en [pending-inventory.json](pending-inventory.json).

| Grupo | Tratamiento |
| --- | --- |
| 101 archivos iniciales | Versionados: runtime, toolkit/visor, pruebas mantenidas, contratos, planes/cierres revisados, candidatos y cinco paquetes con sus metadatos |
| 201 archivos iniciales, 25.508.139 bytes | Conservados íntegros en sus rutas originales; exclusiones locales individuales en `.git/info/exclude`, sin reglas de carpetas ni extensiones |
| Documentación de esta consolidación | Añadida explícitamente: arquitectura, hoja de ruta, actualización de uso, revisión seleccionada, inventario y resumen de comprobaciones |

Los 201 locales incluyen los dos experimentos congelados completos, los originales de `experiments/mosquitos-test/` y `experiments/test-micros/`, siete drivers de evidencia de sesión y dos harnesses de navegador. Estos últimos dependen de entradas/entornos locales; uno contiene un destino histórico que no debe reejecutarse contra originales. No se presentan como pruebas portables mantenidas. La utilidad de empaquetado y sus tests sí se versionan.

Se conservaron los **302 archivos iniciales byte a byte**, incluidos código, originales, paquetes y experimentos. Ningún archivo se borró ni trasladó. Las comprobaciones de exclusión abarcan los 201 positivos y 11 controles negativos: producción, tests, agentes, skills, documentación y nuevos archivos de futuros mandatos siguen visibles. Las exclusiones locales no viajan a otro clon ni constituyen backup externo.

Los expedientes que ya estaban ignorados permanecen en `artifacts/evidence/`, `artifacts/backups/` y demás almacenes definidos en la [política existente](../../governance/artifact-management.md). No se normalizaron ni reescribieron históricos FAIL, reservas, paquetes, manifests o pins.

## Coherencia y reservas

- Toolkit puro para diagnóstico y preparación/simulación de eliminación y fusión; fachada local para guardas, aplicaciones explícitas, recibos e historial. Los diagnósticos nunca autorizan automáticamente cambios.
- EditorDocument y extractor/detector permanecen sin cambios. Contratos actuales comprobados: pin EditorDocument coincidente y **23 métodos** anunciados por la fachada.
- Modal, preview, vista anterior y exportación usan el renderer compartido. Nuevos adoptan reveal o la preferencia del navegador; históricos ausentes, draw sin materializar; explícitos, su modalidad persistida. No se cambió código durante esta consolidación.
- Se corrigió documentación de uso desfasada: README y guía aún describían MP4 sin color. Ahora reflejan el comportamiento ya integrado. La [hoja de ruta](../../hoja-ruta-2026-12-04.md) y el [estado arquitectónico](../../estado-arquitectonico-2026-12-04.md) separan lo cerrado, lo candidato y lo suspendido.
- Candidatos **organizador-trazos 1.1.0-rc.1** y **optimizacion-geometrica 0.1.0-rc.1** conservados sin promoción. Los tres skills previos mantienen sus versiones. Cinco ZIP revisados, máximo 120.014 bytes: no requieren nueva regla LFS por tamaño. Paquetes y 35 rutas de candidato/distribución comprobados byte a byte también en el índice.
- **Reserva vigente:** el verificador del candidato contra Studio actual devuelve **FAIL**, porque su snapshot congelado anterior al revelado fija otra huella de `animation-export.js`. No se reparan pins ni se reconstruyen paquetes históricos. CRC/manifests PASS certifica integridad del distribuible, no compatibilidad actual. El próximo uso del candidato debe respetar ese rechazo hasta una revisión de dependencias con alcance propio.
- La evaluación operativa interrumpida sigue sin demostrar competencia práctica de eliminación/fusión. El prototipo de grosor variable sigue suspendido, conservando su regresión localizada. No se repitió el experimento A/B ni se reinterpretó la aceptación perceptiva del Owner.

La revisión independiente de integración **PASS** se conserva como [copia exacta seleccionada](../TS-ANIMATION-MICROSTROKE-REVEAL-INTEGRATION-001/INDEPENDENT-REVIEW.md). Su alcance técnico y sus límites siguen siendo los originales; no se presenta la auditoría de consolidación como una nueva revisión independiente.

## Regresión final

| Suite | Resultado fresco |
| --- | --- |
| `python -m unittest discover -s tests -p test_*.py` con `.venv` | **339 PASS**, 0 fallos; 32,569 s de suite |
| `node --test` sobre suites `tests/*.test.cjs` y `studio/herramientas/trazos-deterministas/tests/*.test.cjs` | **489 ejecutables: 488 PASS, 1 SKIP, 0 FAIL**; 8,512 s |
| Total aprobado | **827** |
| Paquetes existentes | **5 ZIP PASS**, 136 entradas de manifiesto, 141 checksums, 71 archivos instalados |
| `git diff --check` / revisión exacta del índice | PASS; para fuentes con `-text` se reconoce CRLF mediante `core.whitespace=cr-at-eol`, preservando sus bytes |

La omisión histórica es `cabra paracaidista: inventory, self-consistency and detection on a real document`, con motivo `archivo no disponible`. No se cambió su ruta ni se convirtió en PASS. Los tests del prototipo suspendido y los drivers de campañas históricas no forman parte de esta regresión de producción y no se ejecutaron.

El detalle verificable y huellas de evidencia local están en [verification.json](verification.json). Expediente nuevo: `artifacts/evidence/TS-ENGINE-CONSOLIDATION-001/`, con estado inicial, logs, contratos, comprobación real del candidato, pruebas de exclusión y preservación.

## Commits y estado de publicación

1. `a52d3c29cf90e5c38c9b27831be4b01936f1df33` — toolkit determinista, visor, CLI, contratos geométricos y regresiones.
2. `1dd7559b3021f40f2fff7b01faa99f95c6d742e8` — Studio: edición/fachada, persistencia, revelado, contratos de uso y regresiones.
3. `ab4f5a7918bb04000fb6d95c7c4ae19d251cdba6` — candidatos y paquetes inmutables, utilidad y pruebas de distribución.
4. Commit contenedor de este cierre — documentación histórica revisada, inventario, arquitectura, hoja de ruta y uso actualizado. Su hash se entrega después de crearlo; `git log --oneline 15916f0..HEAD` identifica los cuatro sin autorreferencia circular.

Rama `main`, commits locales. El cierre exige `git status --porcelain=v1 -uall` vacío y ausencia de modificaciones rastreadas; se verifica después del cuarto commit y se registra en `artifacts/evidence/TS-ENGINE-CONSOLIDATION-001/final-state.json`. Los 201 artefactos ignorados permanecen locales, conservados e inventariados. **Push no realizado ni autorizado en este mandato.**
