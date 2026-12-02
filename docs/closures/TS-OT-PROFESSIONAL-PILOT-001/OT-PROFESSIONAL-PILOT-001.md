# OT-PROFESSIONAL-PILOT-001 — Evaluación del primer caso

**Publicación posterior autorizada:** véase [PUBLICACION.md](PUBLICACION.md) para el paquete portable disponible en Git. El texto y los veredictos de cierre siguientes conservan su alcance histórico; las referencias locales también se incluyen dentro de ese paquete.

2 de diciembre de 2026. **Piloto ejecutado; entrega con FAIL de contexto, sin conformidad global ni promoción estable.** El agente nativo organizador-trazos produjo y revisó una organización propia de la cabra paracaidista. El controlador confirmó la conservación documental y la reapertura real. La aceptación artística definitiva corresponde al arquitecto y al Owner.

## Entrega y dictamen

- [A: documento inicial guardado](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/comparacion/A-D0.trazo).
- [B: propuesta geométrica Por objeto](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/comparacion/B-automatico.trazo).
- [C: proyecto final del especialista](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/especialista/Cabra-paracaidista-organizada-final.trazo).
- [C reabierto y guardado por el controlador](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/comparacion/C-reabierto-control.trazo).
- [Comparación visual y etapas](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/COMPARACION.md), [nota del especialista](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/especialista/NOTA-PROFESIONAL.md) y [resultados independientes completos](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/validacion/resumen-controlador.json).

| Dimensión | Resultado | Evidencia y límite |
|---|---|---|
| Documento A → C | **PASS** | 166 IDs únicos; mismo conjunto y cardinalidad; geometría literal salvo dos inversiones acreditadas; grosor, color, lienzo y campos protegidos conservados. Referencias y fijaciones válidas. |
| Proyecto A → C | **FAIL** | 18 reglas PASS y una FAIL: dos registros adicionales en flatColor.records. Ninguna otra sección protegida difiere. [Informe](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/validacion/A_C.json). |
| Documento guardado → reapertura real | **PASS** | El controlador abrió el archivo final desde disco en otro contexto del Studio, esperó «Proyecto abierto», tomó la captura oficial y lo volvió a guardar. Igualdad exacta de todo el documento, incluidos zonas, grupos, miembros, pasadas, fijaciones, manualOrder y política. |
| Proyecto guardado → reabierto y guardado | **FAIL** | Se añade otro registro en flatColor.records; el documento permanece exactamente igual. [Informe](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/validacion/C_reapertura_guardada.json). La captura viva aislada solo da INDETERMINADO de contexto, no PASS de proyecto. |
| Arte, observación del controlador | **PASS limitado a este caso** | Progresión inspeccionada y comparación favorable en construcción de contornos y soporte de detalles. Persisten las limitaciones de recorridos mixtos descritas abajo. No sustituye aceptación del arquitecto/Owner. |
| A → B | **PASS de documento y proyecto** | 19 reglas PASS. [Informe](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/validacion/A_B.json). No acredita calidad artística. |

C tiene seis zonas, dos grupos, 124 trazos main y 42 detail, ninguno sin zona, sin zonas/grupos vacíos y sin orden pendiente. La política es Manual y manualOrder coincide con la secuencia completa. Las zonas son: Campana del paracaídas (15), Suspensión y orejas (12), Cabeza y cuernos (63), Tronco, brazos y arnés (51), Cola y cadera izquierda (5), Patas y pezuñas (20). Los grupos son «Suspensión y arnés» y «Expresión del rostro». Limpiar vacías estaba desactivado porque no había entidades vacías; no se atribuye una limpieza inexistente.

## Referencia inicial y conservación

El origen conservado es `output/implementation/TS-OT-STUDIO-INTEGRATION-001/casos/cabra.trazo`, SHA-256 `382abe6a7b4c1879077f0ba8808a0da91dccbde5f1c3d1b0e70a906c0bdd8ec4`. Su secuencia organizada histórica no se presentó como extracción original ni como automática.

Antes de preparar A, el inspector oficial cotejó sourceStrokes por ID: **166 geometrías idénticas, cero inversiones, cero diferencias de apariencia y cero IDs ausentes/adicionales**. El orden era distinto del histórico. [Cotejo completo](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/control/correspondencia-sourceStrokes.json). A recupera ese orden conservado y elimina únicamente la organización especializada en una copia: zonas/grupos vacíos, asignaciones/fijaciones restablecidas, pasada detail predeterminada sin fijar, orden Manual y sin pendiente. No se generó una extracción. Geometría y apariencia se conservaron; el SVG derivado se tomó de sourceStrokes. El historial de versiones ya estaba vacío. Se guardó la copia con el Studio actual. [Preparación](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/control/preparacion.json).

B se obtuvo de A con los controles «Proponer zonas» y «Aplicar por objeto»: diez zonas geométricas, sin correcciones semánticas ni inversiones. El especialista recibió únicamente A y los requisitos operativos, no B ni la solución histórica.

Se conservan el [original histórico](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/originales/cabra-historica.trazo), su [primer guardado histórico](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/originales/cabra-primer-guardado-historico.trazo) y la [reserva anterior](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/originales/reserva-flatColor-historica.json). El paso histórico → A dio PASS documental y FAIL de contexto por un registro adicional de flatColor; el primer guardado del especialista y los guardados posteriores añadieron otros. **La sección flatColor ya existía: no se incorporó por primera vez ni se ha probado una migración.** Se mantienen todos los FAIL y referencias, sin borrar campos ni sustituir silenciosamente D0. [Resumen del especialista](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/especialista/resumen-reserva-flatColor.json).

## Invocación, decisiones y autonomía

Invocación nativa: `agent_type=organizador-trazos`, tarea `/root/piloto_organizador`, `fork_turns=none`. Agente 1.0.0-rc.1; skills inspeccion-trazos 0.1.0-rc.1, organizador-estudio 2.0.0-rc.1 y validacion-secuencia 0.1.0-rc.1. Dependencia trazos-deterministas 0.1.0-rc.3, contrato 1; pin de EditorDocument compatible. El identificador del modelo efectivo no fue expuesto por el mecanismo nativo: herencia declarada, sin atribuir un modelo supuesto. [Entorno y herramientas](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/control/invocacion-entorno.json), [encargo exacto](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/control/encargo-nativo.txt).

El especialista eligió construir desde la campana hacia la cabra, agrupar semánticamente y usar orden manual. Decidió invertir 0052 y 0102 para hacer descender las cuerdas exteriores. El [registro](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/especialista/inversiones.json) contiene una acción sobre ambos IDs y capturas reales antes/después; el validador confirmó las inversiones exactas de la dependencia fijada. No se reconstruyó retrospectivamente una paridad.

Su revisión corrigió por iniciativa propia el soporte del cuello (0097), la relación cola/cadera (0156) y la apertura de la pierna derecha (0043 antes de la estructura interior 0049). Hay evidencias anteriores y corregidas. **Cero instrucciones artísticas y cero operaciones de organización del controlador sobre C.** El controlador preparó A/B y examinó el resultado; no completó operaciones fallidas del especialista.

Hubo intervención de infraestructura: el Owner liberó inicialmente el navegador; el controlador arrancó el Studio actual en 8766 porque el servidor anterior devolvía 404 para el inspector rc.3. La contención de perfiles impidió al especialista usar Playwright MCP; CUA tampoco tenía canal disponible. El especialista resolvió el acceso con Playwright ya instalado y Chrome en contextos propios. El controlador solicitó cerrar su navegador tras rechazos de la revisión automática por posible pérdida de estado; el Owner autorizó después de resolverse el acceso, y el cierre no fue necesario. No se creó un puente ni se modificaron herramientas.

## Experiencia operativa y observación artística

Razonamiento profesional observado: reconocer recorridos que abarcan varias partes, relacionar IDs con elementos visuales, elegir construcción/agrupaciones, orientar dos recorridos, revisar el avance y corregir transiciones. Trabajo compensatorio: resolver la conexión del navegador, localizar controles y realizar movimientos individuales porque no existe una API general de organización. El registro contiene **98 movimientos UI de la ordenación principal**; no es el total de clics ni incluye todas las correcciones. La ventana entre creación de la copia del especialista y cierre de su nota fue **27,94 minutos** según metadatos de archivos; incluye preparación, esperas e incidencias, y no mide tiempo activo. [Método y límites](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/control/metricas-observadas.json).

Se usaron Studio, selección explícita, controles de zonas/grupos/pasadas/orden/dirección, Playwright, node_repl, CLI oficial inspect/render/validate/capture-script y visualización de capturas. Las copias, inventarios, mapas y registros son auxiliares de este caso. El especialista informa de dos reinicios de node_repl antes de la edición definitiva y ajustes de localizadores; se conservaron sus limitaciones. No se implantaron capacidades nuevas.

La comparación usa 24 capturas principales: ocho estados por variante, con viewport 1440 × 1000, el mismo lienzo visible de 654,291687 × 654,291687 px, panel de zonas cerrado y Ajustar. Hay además seis transiciones específicas de C. Cada captura se tomó después de comprobar el valor de Avance, 166 paths y dos frames de actualización; nunca en paralelo con cambios de avance. Se observó también avance automático con Reproducir para A, B y C. La escala es longitud de tinta, no tiempo ni recuento de trazos.

A atraviesa fragmentos de campana, cabeza y lado derecho del cuerpo antes de cerrar las estructuras. B hace legible el paracaídas, pero aparecen cuernos detallados y fragmentos sin la cabeza completa. C abre con un contorno continuo reconocible de la campana (0053), desarrolla la suspensión, construye la cabeza antes de su expresión y enlaza cola/cadera antes de las piernas. A 56,6 % de recorrido se observa el soporte facial sin rasgos interiores; a 65,3 % la expresión ya está construida sobre ese soporte. El cierre en pezuñas es comprensible. Estas consecuencias visibles sustentan el juicio favorable; el número de zonas y las distancias no son una nota artística.

Reserva visual: las orejas preceden a la cabeza porque 0052/0102 incluyen cuerda y oreja, y otros recorridos mezclan nervadura/cuerda, cara/cuello o cola/cadera. Persisten breves fragmentos parciales durante la construcción del torso. No se afirma que la secuencia sea óptima ni que esta estrategia sirva para otras ilustraciones. No se demostraron redundancias geométricas; tampoco se hizo una detección exhaustiva. Conservar D0/Df **no certifica su ausencia**.

Incidencias del controlador preservadas: primera serie A con panel superpuesto/encuadre distinto, reemplazada para comparación por A2/B2; un intento de apertura utilizó el checkpoint intermedio antes de seleccionar el archivo «final». La captura intermedia permanece identificada y excluida del dictamen. La reapertura, los cotejos y todas las imágenes C de comparación corresponden al SHA final.

## Identidad, archivos y estado del repositorio

SHA-256 del archivo C: `8e2658190ca15493d3a89af0e1c5d13787fd9d64fd2cac07df41d000dc880fe0`. Huella completa del documento C, su reapertura y la revisión posterior: `28f2ddb68f99c10faaf6f7c3f27ae95cfd0f5b9fcfd75f9934f3cd7ea77618d9`. El documento restaurado y el vuelto a guardar son exactamente iguales. [Identidad](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/especialista/identidad-entrega.json).

Los **241 archivos protegidos inventariados antes del trabajo permanecen con el mismo SHA-256**, incluidos código, skills, adaptador, dependencia y referencias históricas seleccionadas. [Comprobación](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001/control/protected-after.json). El árbol ya tenía siete archivos modificados y archivos no rastreados de la integración anterior; se preservan. Este piloto añade únicamente su informe de cierre visible en docs/closures y artefactos locales. El índice permanece vacío. `git diff --check` señala cinco líneas con whitespace en el README del skill organizador-estudio, preexistentes y no tocadas; no se declara un árbol limpio ni se corrigen skills fuera de alcance. Las reglas de artifacts/evidence y generated se comprobaron, junto con controles negativos de código, tests, skills, agentes, docs y output.

Expediente y ZIP se conservan localmente conforme a docs/governance/artifact-management.md; hay rutas de máquina y metadatos de ejecución, sin publicación autorizada. MANIFEST.json registra tamaño, SHA-256, procedencia, utilidad, sensibilidad y conservación; SHA256SUMS.txt permite verificar el contenido. Los mapas auxiliares quedan además en artifacts/generated/TS-OT-PROFESSIONAL-PILOT-001/especialista. No hubo cambios de producto, commits, push, nuevas extracciones, imágenes generativas, exportaciones multimedia ni promoción estable.

El primer caso queda entregado para evaluación del arquitecto y del Owner. No se inicia otro caso ni se corrigen los problemas del producto dentro de este mandato.

[ZIP de evidencias con manifiesto SHA-256](../../../artifacts/evidence/TS-OT-PROFESSIONAL-PILOT-001-evidencias.zip).
