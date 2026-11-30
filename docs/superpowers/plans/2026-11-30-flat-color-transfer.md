# Transferencia de colores planos: plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Colorear un boceto magenta usando una referencia cromática aportada
por el usuario, con rellenos planos, revisión manual y conservación comprobada
de los píxeles protegidos.

**Architecture:** Separar regiones y protección del boceto, correspondencia con
la referencia y composición validada. Un módulo de Studio coordina el flujo de
dos entradas y conserva la fuente original; el resultado aplicado se convierte
en una fuente de trabajo para las funciones actuales.

**Tech Stack:** Python 3.12, Pillow, NumPy, SciPy, scikit-image, FastAPI;
JavaScript sin framework, Canvas/SVG, unittest, node:test y navegador real.

**Spec:** [Diseño y contrato del hito](../specs/2026-11-30-flat-color-transfer-design.md).

**Estado:** implementación funcional en el worktree `.worktrees/flat-color-transfer`,
rama `feat/flat-color-transfer`, autorizada posteriormente por el usuario.
El [registro de progreso](2026-11-30-flat-color-transfer-progress.md) recoge la
integración, las pruebas y las limitaciones visuales. La integración en `main`
y la publicación de esta rama quedan fuera de esta ejecución.

## Limpieza de microdetalles

La limpieza está disponible en la colección **Microdetalles** del panel Zonas y grupos. Permite revisar los candidatos resaltados, conservar los que se deseleccionen y eliminar los seleccionados con deshacer y rehacer. Debe quedar al menos un trazo. El filtro de generación **Eliminar trazos cortos** sigue siendo una operación independiente.

## Global Constraints

- Implementar en un nuevo worktree desde `main` actualizado. Conservar todo
  trabajo local; no desarrollar directamente sobre `main`.
- Dos entradas del usuario; ninguna llamada a modelos, IA o servicios externos.
- Solo colores planos. No implementar estilos, texturas, sombras ni semántica.
- Sin dependencias nuevas. Carga máxima por entrada: 12 MiB y 4 000 000 píxeles.
- Boceto opaco, blanco/casi blanco y magenta. No transformarlo, recortarlo,
  reducirlo ni sobrescribir sus bytes. Registro: solo escala uniforme/traslación
  de la referencia. Transparencia de referencia se compone sobre blanco.
- Protección: `R > G && B > G` sin mínimo de croma; escritura solo en alfa 255,
  `min(R,G,B) >= 240`, rango RGB <= 8, fuera de protección y dentro del permiso.
- Conectividad 4, sin cierre automático. Colapsar en UI áreas < 25 px, sin borrarlas.
- Registro: escala positiva 0,25–4, traslación máxima dos dimensiones del boceto
  por eje, normalización automática solo con proporciones a <= 2 %; soporte
  de bordes a 8 px >= 0,70 para propuestas automáticas.
- Máximo 65 535 regiones. Opciones JSON <= 1 MiB, decisiones <= 2 MiB;
  barreras <= 4096, puntos por barrera <= 2048 y acumulados <= 100 000.
- Opciones iniciales: interior 3 px, mínimo 16 muestras, paleta 12 (rango 2–32),
  cobertura 0,80, dominancia 0,65, ventaja 0,20; exclusión oscura L < 48 y
  distancia <= 4 px. Son valores propuestos para validar, no resultados medidos.
- `protected_pixels_changed == 0`; `outside_allowed_pixels_changed == 0`.
  Las barreras son solo de color y no deben producir costuras ni trazos.
- Mantener proyectos JSON v1 de hasta 128 MB y el editor interno compatible;
  no implementar el contenedor ZIP v2 propuesto en otra documentación.
- Conservar la identidad visual, accesibilidad, historial y exportaciones actuales.

## Review Focus

1. Magenta tenue, rellenos magenta y ruido de casi blanco: protección exacta;
   documentar halos y grano heredado en lugar de corregirlos silenciosamente.
2. Referencia desplazada o reinterpretada: mostrar revisión y cobertura;
   no aceptar parecido global como prueba de correspondencia semántica.
3. Líneas abiertas y regiones multicolor: barreras virtuales y confirmación;
   no expandir tinta ni producir franjas de color inventadas automáticamente.
4. Negro de ropa y blanco de ojos: conservarlos como colores legítimos;
   no descartarlos por confundirlos con contorno o fondo.
5. Cambio de entradas/reapertura durante cálculo: no aplicar respuestas antiguas
   ni mezclar fuentes, correcciones, capas y exportaciones de revisiones distintas.

## Mapa de archivos

| Archivo | Responsabilidad |
|---|---|
| `svg_generator/flat_color_regions.py` (nuevo) | Protección, permisos, topología, barreras e IDs |
| `svg_generator/flat_color_reference.py` (nuevo) | Registro, muestreo, paleta y propuestas |
| `svg_generator/flat_color.py` (nuevo) | Orquestación, composición, validación y entregables |
| `studio/flat_color_api.py` (nuevo) | Router de dos entradas, sin persistencia de archivos del usuario |
| `studio/app.py` | Registrar router y compartir límites/errores actuales |
| `studio/static/flat-color-state.js` (nuevo) | Estado serializable e historial sin DOM |
| `studio/static/flat-color-workspace.js` (nuevo) | Carga, comparación, registro y revisión en el visor |
| `studio/static/flat-color-workspace.css` (nuevo) | Estilos con tokens claro/oscuro existentes |
| `studio/static/app.js` | Fuente derivada, proyectos, invalidación y conexión con IO actual |
| `studio/static/studio-editor.js` | Acción de entrada, modos, historial y versiones |
| `studio/static/index.html` | Recursos, controles accesibles y claves de caché |
| `tests/test_flat_color_*.py`, `tests/flat_color_*.test.cjs` (nuevos) | Contratos y regresiones |
| `experiments/boceto-a-color/` | Referencias del usuario, inventario y evidencia futura identificada |
| `docs/guia-studio.md`, `README.md` | Flujo disponible y límites, después de implementarlo |

Los nombres/interfaces siguientes documentan el contrato de partida; consultar
el código y el registro de progreso para sus ajustes durante la implementación.
No reestructurar todo `app.js` ni sustituir la capa de color existente.

## Tarea 1: Preparación y conjunto de pruebas reproducible

**Archivos:** crear `tests/fixtures/flat_color/cases.json`,
`experiments/flat-color-probe.py` y `docs/superpowers/plans/2026-11-30-flat-color-transfer-progress.md`.
**Interfaces:** el probe lee los dos PNG por ruta y escribe, en una carpeta
explícita de salida, mapas, superposiciones, configuración y métricas;
no modifica entradas. Los fixtures sintéticos se construyen en los tests con
Pillow/NumPy y posiciones/colores exactos descritos en `cases.json`.

- [x] Verificar rama/base limpia y crear `feat/flat-color-transfer` en un nuevo
  worktree con el skill correspondiente. Reutilizar el entorno Python existente.
- [x] Ejecutar una vez las suites actuales y registrar la base. Comandos:
  `python -m unittest discover -s tests -q` y `node --test tests/*.test.cjs`.
  Si la shell no expande el glob, pasar los archivos enumerados por PowerShell.
- [x] Definir casos sintéticos: dos rectángulos cerrados con tinta `#ff00ff`,
  bordes débiles `#fff0ff`, pupila magenta rellena, isla blanca de ojo,
  ropa negra, hueco de 1 px, barrera diagonal y referencia desplazada.
- [x] Documentar roles y SHA-256 del par real inicial. Las variantes de estilos
  se usan solo como entradas difíciles, no como salidas que deban imitarse.
- [x] Medir en el probe el mapa topológico, ruido tenue y correspondencia del
  par real. Guardar capturas de los fallos; no asumir 22 regiones correctas ni
  exigir un resultado automático perfecto a una referencia reinterpretada.
- [x] Registrar tiempo y memoria observados para 1254 × 1254 y un caso de
  4 000 000 px. No prometer aceleración ni GPU; verificar que no se exceden los
  límites antes de decodificar/asignar mapas completos cuando sea posible.
- [x] Commit de fixtures/probe y observaciones, sin código de producto todavía.

## Tarea 2: Regiones, barreras y protección independiente

**Archivos:** crear `svg_generator/flat_color_regions.py`,
`tests/test_flat_color_regions.py`.

**Interfaces:**
- `RegionOptions`: `barriers` (polilíneas en coordenadas del boceto).
- `FlatRegion`: `id`, `area`, `bbox`, `anchor`, `tiny`.
- `RegionMap`: `source_rgba`, `labels` (uint32; 0 exterior/protegido),
  `protected`, `editable`, `regions`, `source_sha256`, `segmentation_hash`.
- `build_regions(sketch_bytes: bytes, options: RegionOptions) -> RegionMap`.
  Los arrays recibidos/devueltos no deben ser modificados por consumidores.

- [x] Escribir tests que fallen para `test_closed_regions_have_repeatable_ids`,
  `test_faint_and_filled_magenta_are_protected`, `test_nonwhite_is_not_editable`,
  `test_open_outline_does_not_silently_close` y `test_tiny_regions_are_retained`.
- [x] Ejecutar `python -m unittest discover -s tests -p test_flat_color_regions.py -v`;
  comprobar fallo por interfaces ausentes antes de implementar.
- [x] Implementar `build_regions()` con la protección y conectividad exactas
  del contrato, separación entre máscara topológica y permiso de escritura,
  validación de formato/alfa/límites y hashes deterministas.
- [x] Añadir tests de barreras: división real, barrera ineficaz, píxeles sin
  costura, extremos en el lienzo y ninguna modificación de RGBA/tinta. Ordenar
  IDs por primer píxel; incluir geometría de barreras en `segmentation_hash`.
  Añadir `test_region_limit_rejects_without_dropping_components`.
- [x] Reejecutar esos tests; exigir PASS y comparar arrays con igualdad exacta.
- [x] Commit: regiones y protección con sus pruebas.

## Tarea 3: Registro y propuesta automática de colores

**Archivos:** crear `svg_generator/flat_color_reference.py`,
`tests/test_flat_color_reference.py`.

**Interfaces:**
- `ReferenceOptions`: `palette_size=12`, `reference_to_sketch=None` para registro
  automático o matriz manual validada de escala uniforme/traslación.
- `RegionProposal`: `region_id`, `color` (`#rrggbb` o null), `status`,
  `candidates`, `coverage`, `dominance`, `margin`, `reasons`.
- `ColorProposal`: `regions: RegionMap`, `reference_sha256`, `transform`,
  `assignments`, `proposal_hash`, `algorithm_version`, `options`.
- `propose_colors(regions: RegionMap, reference_bytes: bytes,
  options: ReferenceOptions) -> ColorProposal`.

- [x] Escribir tests que fallen para color rojo/azul exacto en regiones
  conocidas, blanco confirmado, relleno negro amplio, exclusión de contorno
  negro fino, referencia trasladada y cobertura parcial fuera de la imagen.
- [x] Ejecutar `python -m unittest discover -s tests -p test_flat_color_reference.py -v`.
- [x] Implementar registro de candidatos, superposición diagnóstica y la
  transformación exclusivamente sobre referencia. Usar herramientas existentes
  de scikit-image/SciPy, con desempates y configuración serializados. Respetar
  los límites de escala/traslación, soporte de bordes y muestreo por vecino más
  cercano del diseño; probar soporte insuficiente y límites exactos.
- [x] Implementar muestreo interior, paleta sin dithering, soporte dominante y
  reglas 0,80/0,65/0,20. RGB elegido debe corresponder a una entrada de paleta;
  empates se resuelven por RGB lexicográfico. Reportar cobertura excluida.
- [x] Añadir tests `test_two_equal_support_colors_require_review`,
  `test_texture_has_a_repeatable_flat_proposal_or_review`,
  `test_reference_changes_keep_region_ids` y `test_invalid_transform_rejected`.
- [x] Repetir el mismo caso dos veces: igualdad de IDs, RGB, estados, matriz e
  informe normalizado. Ejecutar tests y probe real; documentar ajustes de
  umbrales con versión y nuevos casos si los datos los justifican.
- [x] Commit: correspondencia y propuesta determinista.

## Tarea 4: Composición, validación y archivos de salida

**Archivos:** crear `svg_generator/flat_color.py`,
`tests/test_flat_color_render.py`.

**Interfaces:**
- `RegionDecision`: `region_id`, `color`, `status` (`confirmed` o `locked`).
- `FlatColorResult`: `composite_png`, `fills_png`, `fills_svg`, `report`,
  `result_hash`; todos los recursos comparten dimensiones del boceto.
- `analyze_flat_color(sketch_bytes, reference_bytes, region_options,
  reference_options) -> ColorProposal` coordina tareas 2–3.
- `render_flat_color(proposal: ColorProposal, decisions: list[RegionDecision],
  *, expected_proposal_hash: str) -> FlatColorResult`.
- `validate_flat_color(regions: RegionMap, decisions, composite_rgba,
  fills_rgba) -> dict` con contadores exactos y estado final.

- [x] Escribir tests que fallen: `test_rgba_protection_is_exact`,
  `test_changes_stay_inside_permissions`, `test_flat_fill_per_region`,
  `test_pending_or_stale_proposal_cannot_render_final` y
  `test_duplicate_unknown_or_missing_decisions_rejected`.
- [x] Ejecutar `python -m unittest discover -s tests -p test_flat_color_render.py -v`.
- [x] Componer desde una copia de `source_rgba`; escribir exclusivamente el
  permiso de regiones confirmadas. Locked conserva origen. No suavizar,
  repintar magenta ni resolver halos cambiando sus píxeles.
- [x] Exportar PNG compuesto, rellenos PNG transparentes y SVG de rellenos por
  región (`stroke="none"`, huecos correctos, caja común). Reutilizar extracción
  de contornos existente sin volver a cuantizar los RGB ya confirmados.
- [x] Validar antes de publicar cualquier resultado: contadores cero,
  dimensiones/alfa intactos, rellenos planos y decisiones completas. Añadir
  prueba que corrompe un píxel protegido y exige rechazo.
- [x] Ejecutar tests; inspeccionar visualmente el par real, el halo de un
  borde débil y la costura de una barrera. Registrar la limitación observada.
- [x] Commit: composición y entregables validados.

## Tarea 5: API de dos entradas y exportación

**Archivos:** crear `studio/flat_color_api.py`,
`tests/test_flat_color_api.py`; modificar `studio/app.py`.

**Interfaces:** router `/api/flat-color` con POST `/analyze`, `/render`, `/export`.
Multipart común: `sketch`, `reference`, `options` (JSON). Render/export añaden
`decisions` y `expected_proposal_hash`. El backend recalcula y verifica la
propuesta, sin confiar en máscaras/contadores enviados por el cliente.

Analyze devuelve manifiesto versionado, propuestas, matriz y mapa PNG de IDs
codificados en RGB de 24 bits (0 sin región), más vista previa. Render devuelve
los recursos de tarea 4 en base64. Export devuelve ZIP con `boceto-coloreado.png`,
`color.png`, `color.svg`, `informe.json`. No crear rutas de descarga arbitrarias
ni almacenamiento persistente en servidor.

- [x] Escribir tests HTTP que fallen para dos archivos válidos, una entrada
  ausente/corrupta, exceso de 12 MiB/4 Mpx, boceto transparente, opciones
  inválidas y hash obsoleto. La apertura anterior debe seguir utilizable.
- [x] Ejecutar `python -m unittest discover -s tests -p test_flat_color_api.py -v`.
- [x] Implementar router y trabajo de CPU fuera del event loop; limitar JSON
  de opciones a 1 MiB, decisiones a 2 MiB y al número de regiones del mapa;
  hasta 4096 barreras, 2048 puntos por barrera y 100 000 acumulados. Validar
  finitud, rangos y límites exactos antes de rasterizar; añadir tests de exceso.
- [x] Registrar router sin modificar respuestas de las APIs existentes. Añadir
  prueba de payload manipulado y de exportación pendiente: respuesta 422,
  sin archivo presentado como terminado.
- [x] Comparar PNG/SVG/informe entre API y motor, y comprobar contenidos del ZIP.
  Ejecutar tests de esta tarea más `test_studio.py` y `test_color_groups.py`.
- [x] Commit: API y pruebas de integración.

## Tarea 6: Visor de dos imágenes y revisión manual

**Archivos:** crear `studio/static/flat-color-state.js`,
`studio/static/flat-color-workspace.js`, `studio/static/flat-color-workspace.css`,
`tests/flat_color_state.test.cjs`, `tests/flat_color_workspace.test.cjs`;
modificar `studio/static/index.html`, `studio/static/studio-editor.js`.

**Interfaces:** `FlatColorState.create()`, `setInputs(state, hashes)`,
`acceptProposal(state, proposal)`, `setDecision(state, decision)`,
`setBarriers(state, barriers)`, `canApply(state)`, `serialize(state)` y
`validate(saved)`; todas devuelven copias, salvo validación booleana/error.
`FlatColorWorkspace.mount(host, callbacks)` controla DOM/red y publica una
instantánea inmutable mediante `callbacks.apply(snapshot)`.

- [x] Escribir tests que fallen para transiciones vacío→dos entradas→propuesta,
  regiones review/confirmed/locked, blanco confirmado y barrera que invalida
  topología. Testear también respuesta tardía tras cambiar cada entrada.
- [x] Ejecutar `node --test tests/flat_color_state.test.cjs tests/flat_color_workspace.test.cjs`.
- [x] Implementar entrada **Colorear desde referencia** en la pestaña Color, incluso antes de generar trazos, roles de miniaturas,
  **Proponer colores**, superposición y ajuste de escala/posición. Cargar una
  referencia no debe reemplazar el boceto ni activar una generación de trazos.
- [x] Implementar selección por mapa RGB, candidatos, selector manual, bloqueo,
  barreras y confirmación conjunta de propuestas. Mostrar regiones diminutas
  plegadas y contador de revisión. Usar estados legibles además del color.
- [x] Deshabilitar aplicar/exportar si hay revisión, solicitudes o topología
  pendiente; permitir cancelar sin perder el último aplicado. Registrar revisión
  y secuencia de petición, y abortar/ignorar respuestas obsoletas.
- [x] Comprobar en navegador claro/oscuro, teclado, zoom/pan y tamaños estrechos;
  separación de barreras respecto a herramientas de máscara/lazo de trazos.
  Ejecutar tests de la tarea y suite Node completa.
- [x] Commit: flujo de revisión accesible.

## Tarea 7: Fuente de trabajo, historial y proyectos compatibles

**Archivos:** modificar `studio/static/app.js`,
`studio/static/studio-editor.js`, `studio/static/flat-color-state.js`;
crear `tests/flat_color_project.test.cjs`,
`tests/test_flat_color_pipeline.py` y ampliar pruebas de proyecto existentes.

**Interfaces:** `processingSourceFile()` devuelve el PNG aplicado o `state.file`;
`state.file` conserva el original. El campo opcional `project.flatColor` lleva
`version:1`, referencia original, hashes, opciones, matriz, barreras, decisiones,
último resultado aplicado y estado pendiente. No incluir binarios en cada undo.

- [x] Escribir tests que fallen de aplicar→generar→guardar→abrir con identidad
  de entradas, colores y máscaras; abrir un proyecto anterior sin `flatColor`;
  rechazar estado corrupto sin sustituir la sesión; respetar límite 128 MB.
- [x] Implementar `processingSourceFile()` y auditar sus consumidores: generar
  capas, previsualizar máscara, analizar color y paquete de revelado. Validación
  y guardado del origen siguen leyendo `state.file`. Las rutas sin transferencia
  deben conservar exactamente su comportamiento anterior.
- [x] Aplicar el color como acción reversible; preservar el resultado anterior
  y sus ediciones hasta regeneración explícita. Mostrar **Color aplicado ·
  actualiza las capas** y bloquear exportaciones que mezclarían revisiones.
- [x] Conectar undo/redo de colores, bloqueos, barreras y aplicación al historial
  existente; no cambiar tinta ni orden/grupos por editar solo una propuesta.
- [x] Integrar la fuente derivada con correcciones de máscara existentes. Probar
  borrado posterior de una boca magenta: reconstrucción de color y trazos
  regenerados deben usar la misma revisión, sin recuperar tinta borrada.
- [x] Cambiar boceto reinicia todo el flujo; cambiar solo referencia preserva
  boceto y último aplicado, pero deja la nueva propuesta pendiente. Guardar/
  reabrir debe conservar esa diferencia y rechazar resultados tardíos.
- [x] Ejecutar tests de proyecto/pipeline, regresiones de máscara/color/export y
  la suite Node. Verificar restauración/versiones en navegador real.
- [x] Commit: integración no destructiva y persistencia.

## Tarea 8: Demostración, documentación y cierre del hito

**Archivos:** ampliar `experiments/flat-color-probe.py`,
`experiments/boceto-a-color/README.md`, `docs/guia-studio.md`, `README.md` y
el documento de progreso; guardar evidencia en
`experiments/boceto-a-color/evidence-flat-v1/` con manifiesto SHA-256.

La demostración técnica y su evidencia están completas. El primer punto queda
abierto únicamente por la evaluación artística humana: las decisiones del probe
y de las pruebas de navegador están identificadas como automatización, y los
halos/ruido observados se conservan como limitación.

- [ ] Ejecutar el par inicial. Guardar entradas identificadas por hash, mapa,
  registro, propuesta inicial, regiones dudosas, correcciones humanas y resultado
  final. Etiquetar cada decisión manual; no atribuirla al algoritmo.
- [x] Abrir las otras referencias para comprobar que los cambios geométricos,
  texturas y falta de dominancia se comunican como revisión; no afirmar soporte
  de esos estilos ni exigir su reproducción en esta fase.
- [x] Capturar el flujo real de carga, revisión, barrera, confirmación,
  reapertura y exportación. Comparar recursos exportados con el aplicado;
  confirmar ambos contadores de integridad en cero y salida plana por región.
- [x] Repetir mismos bytes/opciones/decisiones; comparar hashes de RGBA, mapas,
  asignaciones e informe normalizado. Excluir solo duraciones/metadatos ZIP.
- [x] Ejecutar suites completas Python/Node y controles de sintaxis pertinentes.
  Repetir únicamente lo invalidado por nuevos cambios. Revisar manualmente
  los cinco focos de riesgo y dejar fallos/limitaciones visibles en progreso.
- [x] Actualizar guía y README con la función efectivamente demostrada, formatos,
  límites de alineación, halos y revisión. Distinguir PNG preparado, capas SVG
  generadas y prueba nativa de VideoScribe, que no forma parte de este hito.
- [x] Registrar resultado, pruebas, riesgos y pendientes. Commit final de docs y
  evidencia pertinente. Integrar/publicar el producto solo cuando esté autorizado
  para esa ejecución; no interpretar la publicación de este plan como tal.

## Criterio para declarar completado el hito

El usuario puede aportar dos imágenes, revisar y corregir una propuesta de
colores planos, aplicarla, conservarla en `.trazo`, generar las capas actuales
y obtener los archivos finales coherentes. Las comprobaciones exactas de
protección y permisos pasan, los casos difíciles se señalan y el flujo queda
demostrado en navegador con el par de referencia. Un plan publicado, un mapa
de componentes o una captura atractiva por separado no cumplen ese criterio.

## Verificación de esta entrega de planificación

Se ejecutaron en el worktree de documentación las suites de la base actual:
230 pruebas Python y 121 pruebas JavaScript, todas correctas. Se comprobaron
los PNG de entrada, sus hashes y los enlaces de estos documentos. Esa evidencia
corresponde a la base y a la planificación; no acredita el motor propuesto,
que todavía no está implementado.
