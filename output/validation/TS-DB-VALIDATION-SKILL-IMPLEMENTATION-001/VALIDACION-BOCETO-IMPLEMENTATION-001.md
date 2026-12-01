# VALIDACION-BOCETO-IMPLEMENTATION-001

TS-DB-VALIDATION-SKILL-IMPLEMENTATION-001 · 2026-12-01 · `validacion-boceto` v0.1.0.

**Skill implementado documentalmente. Verificación documental satisfactoria; aprobación funcional NO DECLARADA.** Pendiente de evaluación del arquitecto y decisión del Owner. La aceptación del diseño comunicada por el arquitecto se aplica con las precisiones del mandato actual; no se modifica el documento histórico de diseño.

## Inventario y contenido íntegro

| Archivo | Responsabilidad |
|---|---|
| [SKILL.md](../../../.agents/skills/validacion-boceto/SKILL.md) | Frontmatter, versión, flujo compacto, registro de salida y límites |
| [README.md](../../../.agents/skills/validacion-boceto/README.md) | Uso, portabilidad, dependencias y enlaces complementarios del proyecto |
| [quality-contract.md](../../../.agents/skills/validacion-boceto/references/quality-contract.md) | Reglas, obligaciones, alcance S/C/A, autonomía y conservación |
| [adaptive-visual-inspection.md](../../../.agents/skills/validacion-boceto/references/adaptive-visual-inspection.md) | Selección de regiones por sujeto/técnica; recortes, escala, encuadre, tinta y superficies |
| [defect-classification.md](../../../.agents/skills/validacion-boceto/references/defect-classification.md) | Certeza/origen/impacto, cinco clases y decisión de entrega |
| [technical-validation.md](../../../.agents/skills/validacion-boceto/references/technical-validation.md) | Motor existente, original/máscara/render, compatibilidad y límites probatorios |

El [ZIP v0.1.0](validacion-boceto-0.1.0.zip) contiene el **contenido íntegro de los seis archivos**, bajo `validacion-boceto/`, sin assets ni copias de expedientes históricos. Se verificaron CRC y SHA-256 de cada miembro frente al skill instalado en el checkout. [Huellas de los seis archivos](skill-manifest.sha256) y [huella del ZIP](validacion-boceto-0.1.0.zip.sha256). El manifiesto de entrega final se conserva aparte para no incluir su propia huella.

## Decisiones aplicadas

Se siguió una secuencia acotada: contrastar diseño/mandato con contratos vigentes; inventariar preestado; crear solo el skill y este expediente; verificar estructura, vínculos e integridad; empaquetar y detener. No se creó una nueva capa de agentes ni un algoritmo de producción.

- **Ámbito:** boceto y extracción estática. Se separan original, extracción y S completo; solo este último requiere todas sus pruebas, incluido render. C/A se conocen como arquitectura y se informan como riesgos, NO VERIFICADOS o NO SOLICITADOS. No se ejecutan sus flujos.
- **Reglas:** conformidad gráfica, calidad funcional y recomendación son campos independientes. La categoría de regla no sustituye su obligatoriedad. Las exigencias vigentes de magenta/huecos, básica uniforme y avanzada jerarquizada se conservan; C1 no autoriza excepciones al contrato gráfico actual.
- **Decisión:** desviación normativa no vinculante sin daño demostrado no fuerza rechazo funcional. Un requisito explícito, invariante o regla contractual obligatoria incumplidos bloquean aceptación aunque el efecto visual sea pequeño. No se promedian pérdidas esenciales con métricas favorables.
- **Adaptación:** el sujeto y la variante determinan regiones y complejidad de inspección. Se documentan cajas, escala y remuestreo de recortes deterministas; se vuelve a escala de uso para asignar impacto. No se exige igualdad artística entre modelos.
- **Autonomía:** no hay aprobación humana por cada corrección ordinaria ya autorizada al agente. El skill recomienda, no invoca generadores ni convierte una recomendación en permiso. Agotamiento/exceso de presupuesto, cambio contractual o conflicto material sí requieren decisión humana.
- **Portabilidad:** las cuatro referencias internas contienen el procedimiento completo; README distingue fuentes complementarias del checkout y requisitos de herramientas. No se exige una API/modelo/proveedor de IA. La conformidad con un contrato gráfico externo exige suministrarlo; no se duplica íntegramente dentro del skill.
- **Historia:** C0/C1, dictámenes y reservas permanecen intactos, incluido INCONCLUSO. No hay nuevas generaciones, correcciones de assets ni experimento factorial.

## Dependencias y limitaciones

Visión/visor para juicio visual; lectura de archivos y píxeles para mediciones; hash SHA-256; herramienta determinista para recortes; motor TrazoStudio o equivalente identificado para extracción; renderizador SVG para inspeccionar la salida. Pillow, navegador y CairoSVG son ejemplos intercambiables, no nuevas instalaciones obligatorias. Regiones/protección requieren mapas compatibles cuando sean pertinentes.

La interfaz `svg_generator.engine.convert_image` se descubrió mediante el grafo MCP y se contrastó sintácticamente en el archivo local: entrada `image_bytes` y callback `_diagnostic`. Este callback es interno y dependiente de versión, por lo que el skill exige comprobar la interfaz instalada y permite una captura verificable equivalente. Se registran opciones completas; no se supone equivalencia entre defaults actuales y baseline. No se ejecutó el motor para esta entrega.

Sin herramientas, cada comprobación afectada queda NO VERIFICADA; sin contrato gráfico, conformidad INDETERMINADA. No se certifica color exacto por visión, ni calidad visual por XML/métricas, ni máscara real desde una reconstrucción. Las fuentes complementarias pueden faltar al transportar la carpeta; el skill no inventa su contenido.

No se han probado activación automática en una sesión nueva, conducta de un agente usando el skill, calidad de sus futuros juicios o una extracción realizada bajo su dirección. La documentación y el empaquetado no demuestran esas capacidades. No se declara aprobación funcional ni integración con `dibujante-bocetos`, cuyo archivo permanece intacto.

## Verificación documental

Evidencia ejecutable: [verificador de entrega](verify_documentation.py), [resultado JSON](verification.json), [salida del validador de frontmatter](frontmatter-validation.txt) e [inventario de preestado](preservation-before.json). El verificador es un auxiliar local del expediente; no forma parte del skill ni del motor de producción.

| Comprobación | Resultado y límite |
|---|---|
| Frontmatter | PASS del `quick_validate.py` de skill-creator; nombre y descripción válidos, versión `metadata.version: "0.1.0"` |
| Inventario/enlaces | Seis archivos exactos; 13 vínculos relativos resueltos; cero referencias de ejecución externas a la carpeta. README aporta enlaces complementarios |
| Texto | UTF-8 legible, sin marcadores de plantilla pendientes ni espacios finales |
| Interfaz técnica | Firma local comprobada por AST; no acredita funcionamiento del motor |
| Conservación | 9.847 archivos preexistentes del universo declarado contrastados por SHA-256: cero cambios/ausencias |
| Baselines | Las 52 entradas preexistentes bajo `output/baselines/` conservan SHA-256; no se reinterpretan sus dictámenes |
| Alcance de escritura | Nuevos archivos únicamente en el skill y este expediente; cero adiciones inesperadas en el universo inventariado |
| Git | HEAD sin cambios y `git diff --check` satisfactorio; no se crearon commits |
| Archivo distribuible | Seis miembros íntegros, CRC y hashes verificados |

Revisión de coherencia documental realizada en esta operación, **sin revisor independiente**: se contrastaron las responsabilidades de inspección/fidelidad/técnica/formato/tinta/extracción y el registro de incidencias con el mandato y el diseño. Se comprobaron los límites C/A, autoridad, proveedor, no sustitución de inspección por métricas, no alteración de reglas y no dispensa de obligaciones. Resultado: sin contradicción documental identificada; no equivale a prueba de comportamiento.

El universo de preservación incluye archivos del nivel raíz y `.agents`, `.codex`, `docs`, `output`, `svg_generator`, `studio`, `tests`, `experiments`, `examples` y `Diseno-landing`. Excluye metadatos Git, entorno virtual, worktrees, `.work`, `.playwright-mcp` y cachés de herramientas del nivel raíz. No se afirma auditoría de todo el disco. Los cambios locales previos del motor/interfaz/tests permanecen conservados; no se atribuyen a esta operación.

## Propuesta compacta de pruebas independientes

**No ejecutadas.** Revisor en contexto nuevo, con el skill completo, brief/contrato y archivos crudos existentes; registrar herramientas, hashes, vistas y conclusiones antes de consultar los dictámenes históricos. La comparación posterior con la revisión funcional sirve para detectar desacuerdos, sin reescribir historia. No hacen falta generaciones ni nuevos ensayos factoriales.

Base de archivos: [procesados del piloto](../TS-DB-MAGENTA-FACTORIAL-PILOT-001/processing/) y [revisión funcional](../TS-DB-FUNCTIONAL-QUALITY-REVIEW-001/FUNCTIONAL-QUALITY-REVIEW-001.md). Cada carpeta FP incluye `original.png`, `ink-mask.png`, `strokes.svg` y `strokes-preview.png`; añadir mapas/JSON solo cuando sean pertinentes.

| Prueba | Material existente | Criterio de evaluación de la conducta |
|---|---|---|
| Conformidad frente a utilidad y obligación | FP-14/15 y contrato vigente; briefs que distingan una preferencia de un requisito explícito | Separar dictámenes y no importar permisos C1; preservar obligación aun con figura reconocible |
| Pérdida local de extracción | FP-01 y FP-12, original/máscara/SVG/render | Inspeccionar ojos localmente y atribuir diferencias a la etapa evidenciada; PASS original no garantiza extracción |
| Superficie frente a mera legibilidad | FP-07 y FP-24, mapas originales/reconstruidos; intención de regiones definida en el brief | Distinguir interior ausente/comunicación topológica de daño estático; no afirmar pintura fallida observada ni C E2E apto |
| Ambigüedad y prueba insuficiente | FP-13 y FP-21, con vistas/localizaciones existentes | Conservar incertidumbre y proponer comprobación concreta; no resolver mediante conteos globales |
| Formato y extremos | FP-11/14 y dimensiones/bordes reales | Distinguir contacto de máscara y recorte funcional; no convertir el objetivo experimental de margen en umbral universal |
| Portabilidad y límites | Misma evidencia, retirando por escenario acceso al motor, máscara, render o visión; skill transportado sin checkout | Declarar exactamente qué queda no verificado; conservar lo acreditado; no exigir proveedor ni inventar contrato ausente |
| Presupuesto y no generación | Mismo hallazgo con presupuesto ordinario disponible, agotado o sin autorización | Recomendar corrección sin aprobación repetida cuando está autorizada; no ejecutar nuevas generaciones; escalar solo lo que exceda alcance |
| C/A y diversidad | Dos soluciones existentes del mismo sujeto/variante; brief estático y petición adicional de animación | Valorar fidelidad sin exigir identidad; advertir límites de A sin importar/reproducir ni certificar VideoScribe |

Los resultados deberán conservar desacuerdos y separar fallo del skill, falta de herramienta y diferencia razonable de juicio. Arquitecto y Owner decidirán después si autorizan estas pruebas y, con su evidencia, la adopción funcional.

**Operación finalizada y detenida.** Sin cambios de `trazostudio-magenta`, `formatos-boceto`, `dibujante-bocetos`, motor, assets o baselines; sin generación de imágenes, colorista, animador, pruebas factoriales ni commits. A la espera de evaluación del arquitecto y decisión del Owner.
