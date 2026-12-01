# SKILLS-CONSOLIDATION-001

TS-DB-SKILLS-CONSOLIDATION-001 · 2026-12-01 · Consolidación documental y propuesta para el agente dibujante.

**Aplicado:** aclaraciones operativas autorizadas de `validacion-boceto` v0.1.1, en tres archivos. **Propuesto, sin instalar:** `trazostudio-magenta` 1.0.0-rc.1. Sus cinco invariantes y los bloques común/básico/avanzado conservan el contenido vigente. No se aplica ningún cambio material de obligaciones gráficas ni se integra todavía el agente.

## Cambios mínimos y antes/después

| Materia | Antes | Después y estado |
|---|---|---|
| G04: obligación y gravedad | Tabla MAYOR y bloqueo por obligaciones separados, con ambigüedad práctica observada | **Aplicado:** una obligación puede bloquear entrega sin demostrar daño significativo. MAYOR identifica consecuencia observada, finalidad afectada e importancia a escala de uso. No se reclasifica G04 |
| Diversidad de juicio | Admite interpretaciones distintas | **Aplicado:** conservar juicios, finalidades, escalas y evidencia; no forzar consenso ni mayoría |
| Documentación de validación | Un registro extenso sin modalidades explícitas | **Aplicado:** trabajo ordinario compacto por defecto; evaluación experimental exhaustiva solo bajo mandato. Mismos criterios y comprobaciones; no exigir expediente/ZIP/matriz exhaustiva por cada boceto |
| Planificación magenta | Plantilla común + variante | **Solo candidata:** plan por sujeto, rasgos, superficies, extremos y complejidad por variante. Adaptar campos e instrucciones específicas conservando íntegros los bloques normativos |
| STROKE/MARK/REGION | No usa expresamente las clases | **Solo candidata:** STROKE como recorrido, REGION como superficie delimitada; MARK como categoría experimental, **sin permiso de sólidos en ninguna variante** |
| Básica/avanzada | Uniformidad y simplificación / jerarquía y detalle | Sin cambio de obligación: archivos de ambas variantes idénticos por SHA-256. No imponer igual densidad de detalle a todo sujeto |
| Superficies para futuro coloreado | Reglas de blanco y contornos | **Solo candidata:** relacionarlas con intención de superficies independientes y separación local, sin certificar editabilidad E2E |
| Assets | Sin carga automática en el skill vigente | **Solo candidata:** uso positivo condicionado a suministro/autorización, variante, función y procedencia. No copiar biblioteca ni cargar diagnósticos humanos; mantener reserva de dientes |
| Validación y corrección magenta | PASS/FAIL visual; corrección genérica hasta dos intentos; salida solo ilustración si pasa | **Solo candidata, cambio operativo pendiente:** conformidad/calidad/entrega separados, mínimo remedio en etapa responsable, presupuesto autorizado con techo de dos intentos adicionales, observaciones compactas pertinentes. No relaja reglas gráficas |
| Extracción y C/A | Generación no certifica SVG | **Solo candidata:** inspección estática autorizada con herramientas existentes/evidencia compatible y límites explícitos; no generar para ocultar pérdidas posteriores, ni ejecutar/certificar pintura o animación |

El [diff íntegro](before-after.diff) distingue cambios activos del validador y cambios únicamente propuestos para magenta. Las [copias anteriores](before/) y [propuestas completas](proposal/) permiten revisión sin sobrescribir las fuentes históricas.

## Fundamentación y conservación de obligaciones

La [matriz de evidencia](evidence-map.md) enlaza primitivas, C0/C1, assets positivos, revisión de 22 casos y prueba del validador, con sus límites. Se reutilizan sus conclusiones; no se vuelven a ejecutar extracciones, generaciones, factorial, rasterización o inspecciones experimentales.

Recomendación conservadora: mantener la prohibición de rellenos, pupilas/fosas/cavidades huecas, magenta/blanco, cierres pertinentes y tratamientos de grosor. Que algunas desviaciones conserven legibilidad no demuestra que esas obligaciones puedan eliminarse en todos los usos. La propuesta no adopta C1 ni transfiere sus permisos de MARK. Las prohibiciones de sombras, degradados, texturas, grandes rellenos y fondos complejos siguen en el prompt común intacto; ninguna ausencia de prueba se transforma en autorización.

Las clases ayudan a planificar, no permiten renombrar un relleno indebido después de observarlo. La adaptación del prompt opera sobre sujeto, pose, expresión, rasgos y recomendaciones pertinentes dentro de invariantes. Dos agentes pueden resolver el encargo de modo distinto y ambos ser válidos. La uniformidad básica sigue siendo del tratamiento de trazo; no se exige homogeneidad cognitiva ni identidad de ilustraciones.

Preparar un boceto para coloreado no equivale a desarrollar el colorista: se preservan interiores, separaciones y original, y se informan riesgos. Tampoco una estructura de paths certifica animación. S/C/A y los requisitos explícitos mantienen el alcance ya aceptado.

## Inventario y versiones

| Localización | Archivos y responsabilidad | Estado |
|---|---|---|
| `.agents/skills/validacion-boceto/` | `SKILL.md`: v0.1.1 y modos documentales; `references/defect-classification.md`: aclaración G04/diversidad; `README.md`: versión, alcance y procedencia | **Tres archivos activos modificados**. Las otras tres referencias no cambian |
| `.agents/skills/trazostudio-magenta/` | SKILL y cuatro referencias actuales | **Ningún archivo activo modificado** |
| [Candidata magenta](proposal/trazostudio-magenta/SKILL.md) | SKILL; README; referencias común, básica, avanzada, validación y planificación gráfica | Siete archivos de propuesta; los tres bloques de prompt son copias exactas. No instalados |
| [Snapshot validador](proposal/validacion-boceto/SKILL.md) | Seis archivos completos de v0.1.1, iguales a la carpeta activa | Copia para revisión/distribución, sin segunda modificación |
| Este expediente | Informe, evidencia, copias anteriores, diff, inventarios, verificador y huellas | Auxiliares documentales; no código de producción ni nuevos assets |

**Versiones propuestas para integración:** `validacion-boceto` **0.1.1**, aclaración documental compatible con el contrato de calidad v0.1.0 conservado; `trazostudio-magenta` **1.0.0**, representado aquí como **1.0.0-rc.1** hasta decisión del Owner. El magenta activo no declara versión semántica: no se le inventa una versión histórica. C0/C1 continúan siendo tratamientos experimentales.

La evidencia de comportamiento favorable con reservas corresponde a `validacion-boceto` v0.1.0. La verificación de v0.1.1 y del candidato magenta es documental; no se declara una nueva aceptación funcional ni se extiende automáticamente el resultado a un agente integrado.

## Decisiones pendientes del Owner

1. Adoptar o revisar la candidata magenta conservadora y sus cambios operativos de planificación, validación, corrección y documentación; confirmar la versión final 1.0.0. Nada de ello se instala por este informe.
2. Evaluar con el arquitecto la aclaración v0.1.1 como versión propuesta de validación para la futura integración. Los desacuerdos anteriores siguen preservados.
3. Decidir, si procede en la integración posterior, qué referencias positivas se habilitan y bajo qué mecanismo de suministro. La recomendación es ninguna carga automática; las reservas y eficacia no demostrada siguen visibles.
4. Autorizar en otra operación la modificación de `dibujante-bocetos` y su integración definitiva. La aceptación de esta consolidación no equivale a prueba nativa de invocación ni a demostración de la cadena integrada.

No se propone ahora aprobar excepciones MARK ni eliminar restricciones. Si más adelante se desea cambiar una obligación gráfica, deberá presentarse su texto exacto, comparación e impacto al arquitecto y Owner **antes de aplicarla**. No se abren nuevas investigaciones o presupuestos generativos con esta consolidación.

## Verificación documental y límites

[Resultado verificable](verification.json), [verificador local](verify_consolidation.py), [inventario/huellas de cambios](change-inventory.json), [huellas de evidencia reutilizada](source-hashes.json) y [manifiesto distribuible](delivery-manifest.sha256).

La verificación comprueba frontmatter de ambas versiones, enlaces operativos relativos, separación de responsabilidades, correspondencia de versiones, integridad de los tres bloques normativos e invariantes, alcance exacto de las tres modificaciones activas, conservación de archivos preexistentes fuera de esa lista, baselines y HEAD. Se genera un diff del contenido completo, no una comparación basada solo en palabras clave. El contraste semántico con el mandato y las evidencias es documental y se expone arriba; los chequeos mecánicos no prueban comportamiento.

Resultado documental: **PASS**. Del inventario previo de **10.342 archivos**, **10.339** conservan sus bytes y solo cambian los **tres archivos autorizados** de validación. Las **52 entradas de baselines**, magenta activo, formatos, agente, motor y expedientes históricos permanecen intactos. HEAD no cambia. El universo incluye archivos de raíz y `.agents`, `.codex`, `docs`, `output`, `svg_generator`, `studio`, `tests`, `experiments`, `examples` y `Diseno-landing`; excluye metadatos Git, entorno virtual, worktrees, `.work`, `.playwright-mcp` y cachés del nivel raíz. No se afirma comprobación de todo el disco.

El README del snapshot portátil de validación conserva sus enlaces complementarios del checkout; pueden no resolver al moverlo, como ya declara el propio skill. Sus cuatro referencias operativas internas sí resuelven. La candidata magenta tiene una referencia relativa opcional al validador hermano; su comprobación local cubre el caso de ausencia y obliga a declarar límites. No se introducen dependencias obligatorias de imágenes, proveedor o acceso al expediente histórico para ejecutar el flujo documental.

No se repite VALIDACION-BOCETO-TEST-001 ni se corrigen sus informes; tampoco los dictámenes C0/C1, el INCONCLUSO o la reserva de dientes. No se modifican formatos, agente, motor, assets de origen o baselines. Cero llamadas generativas y ningún commit. **Consolidación finalizada; detenerse y esperar evaluación del arquitecto y decisión del Owner.**
