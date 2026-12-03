# TS-DB-EVOLVED-CANDIDATE-IMPLEMENTATION-001

Se implementa **dibujante-bocetos 1.1.0-rc.1** como entorno candidato aislado en `output/candidates/dibujante-bocetos-1.1.0-rc.1`. Conserva el nombre del especialista; no añade otro agente con responsabilidades duplicadas. El perfil/configuración del proyecto habitual, skills instalados, motor, organizador y dictámenes históricos no se sustituyeron.

## Utilización

Abrir la carpeta candidata como proyecto Codex en una conversación nueva y pedir: **«Usa dibujante-bocetos de este entorno candidato. Confirma 1.1.0-rc.1 / DB-EVOLVED-RC1 antes de trabajar. Dibuja un pulpo Doodle humorístico básico.»**

La vía CLI explícita usa `Start-Candidate.ps1 -Encargo '<pedido>'`, desde la carpeta candidata, y el override del perfil solo durante ese proceso. `-SoloDocumental` prohíbe imágenes. [USO.md](../../candidates/dibujante-bocetos-1.1.0-rc.1/USO.md) documenta ejemplos, disponibilidad de herramientas, diferencias y vuelta al proyecto habitual sin restaurar archivos. No se afirma que una conversación ya abierta recargue perfiles nuevos.

## Implementación

- Seis dependencias existentes copiadas con versión, procedencia y SHA-256 en `dependencies.lock.json`; compositor 0.1.0-rc.1 preservado byte por byte.
- Catálogo de ilustración candidato 0.1.0-doodle-v2.1-rc.1: incorpora dirección artística aceptada; demás estilos y catálogo cromático se reutilizan. Resolver de estilos y resolver de formatos conservados sin cambios.
- CORE candidato y adaptador TOML iguales en contenido: interpretación → ejes → dirección artística → contrato → prompt → obligaciones → parámetros → generación autorizada → validación. El especialista toma las decisiones abiertas; no se añade un generador algorítmico de personajes.
- Contrato de boceto regional, color plano y cel-shading. MARK requiere permiso específico y rasgos enumerados; Doodle no lo activa. Recoloreado y transformación fotográfica no se incorporan.
- Guardas de integración para impedir contradicciones de modo/ojos, parámetros inventados, vacío de prompt, obligaciones omitidas y trazabilidad rota. La revisión semántica sigue siendo responsabilidad del agente; los checks no prueban equivalencia generativa.
- Plan de comprobación posterior de separación cromática con original, máscara real, SVG y render del motor existente. No se ejecutó ni se declara demostrado.

## Evidencia y límites

17 pruebas nuevas de integración pasan; tres registros documentales de ejemplo (boceto, plano y cel-shading) pasan el checker; tres comandos reales del wrapper resuelven estilos/modo y formato; dependencias sin discrepancias; igualdad CORE/perfil y sintaxis del lanzador verificadas. No se repitieron campañas históricas ni suites ajenas a esta integración. [verification.json](verification.json) y `check-*.txt` conservan resultados.

La [revisión independiente](review.md) detectó cinco defectos estructurales/documentales que se corrigieron y cubrieron con pruebas; su revisión final no dejó hallazgos pendientes dentro del delta examinado. Se registran 348 archivos protegidos sin cambios, además de la comprobación de paquetes históricos en el cierre previo.

La primera inicialización CLI dentro del sandbox falló antes de inferencia por TLS `UnknownIssuer`; el intento fallido se conserva. La llamada de solo lectura en entorno normal mantiene TLS, credenciales, modelo, proveedor y políticas; no desactiva verificaciones ni cambia confianza. El recibo nativo y sus límites se adjuntan por separado. Su autodeclaración de versión antes de disco es testimonio del especialista, no telemetría interna independiente del prompt inyectado. La verificación externa de perfil, rutas, dependencias y comandos se mantiene separada.

**Invocación real verificada:** la sesión nueva terminó con código 0, seleccionó nativamente `dibujante-bocetos` con contexto nuevo y recibió 1.1.0-rc.1 / DB-EVOLVED-RC1. Comprobó dependencias, resolvió los tres encargos, rechazó MARK sin permiso y creó una ficha y payload específicos para un pulpo ceremonioso cuyos brazos imitan una pajarita. Identificó `image_gen__imagegen` en su inventario sin invocarla. [Recibo íntegro](native-receipt.md). El agente no ejecutó el checker porque su prueba era de solo lectura sin crear registros; posteriormente el ejecutor conservó ese payload **sin modificarlo**, ensambló su trazabilidad y obtuvo PASS documental en [native-record-check.json](native-record-check.json). Son evidencias separadas; no se atribuye ese PASS al agente nativo.

La copia extraída en otra carpeta pasó dependencias, resolución de cel-shading y control de un registro: [portable-smoke.json](portable-smoke.json). El lanzador recalcula las rutas desde su ubicación; no hay una ruta de equipo incrustada en el perfil.

Fuentes de compatibilidad Codex: CLI local `0.173.0-alpha.4.1` (`exec --help`, configuración y prueba real) y [documentación oficial de subagentes](https://learn.chatgpt.com/docs/agent-configuration/subagents). La documentación web describe archivos standalone; la compatibilidad del override `config_file` se evalúa en el CLI instalado, sin extrapolar a todos los clientes.

No se declara conformidad gráfica general, calidad generativa ni independencia de modelo. Cada encargo real necesita validación individual y herramienta de imagen disponible; su presencia en inventario no demuestra una nueva generación. Separación cromática funcional, extracción, coloreado E2E y animación permanecen NO VERIFICADOS por esta implementación. Cero imágenes generadas, sin promoción, cambios globales MARK, commits ni push. Fin del alcance al entregar paquete y recibo.
