# trazostudio-magenta · 1.0.0-rc.2

Release candidate propuesta para FINAL-INTEGRATION-001; sin aprobación funcional. Versión definitiva únicamente tras evaluación del arquitecto y decisión del Owner. C0/C1 son tratamientos experimentales, no versiones semánticas anteriores.

Conserva los prompts comunes y variantes: solicitan magenta y blanco exactos. La aceptación cromática se evalúa por finalidad con evidencia suficiente, sin tolerancias universales ni relajar cierres, grosores, separación o prohibiciones de relleno. No habilita MARK sólidos.

Se distribuye con `validacion-boceto` en carpeta hermana; el enlace relativo permite su uso si está disponible. Si se transporta únicamente esta carpeta, la referencia local de validación cubre la inspección mínima y exige declarar límites; no fingir que se usó el validador ausente. Visión, píxeles y recortes requieren herramientas disponibles; el proveedor de IA es intercambiable. Las referencias positivas no son dependencias obligatorias ni se cargan automáticamente.

La [matriz de evidencia](../../../output/validation/TS-DB-SKILLS-CONSOLIDATION-001/evidence-map.md) documenta procedencia y límites de C0/C1, primitivas, assets y revisiones. Es complementaria y puede faltar al transportar la carpeta. No se incluyen copias de imágenes ni expedientes previos en el skill; el runtime no depende de abrirlos.

La aceptación documental y el comportamiento favorable con reservas de `validacion-boceto` v0.1.0 no certifican esta propuesta ni prueban nuevas generaciones, coloreado o animación. AGENT-INTEGRATION-001 integra documentalmente las dependencias en `dibujante-bocetos` 1.0.0-rc.1; no ejecuta generaciones ni pruebas integradas y no certifica el agente.
