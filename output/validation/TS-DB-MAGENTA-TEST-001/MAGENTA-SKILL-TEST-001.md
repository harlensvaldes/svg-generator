# MAGENTA-SKILL-TEST-001

Fecha: 1 de diciembre de 2026, Europe/Paris. Operación: TS-DB-MAGENTA-TEST-001.

**Dictamen global: PASS dentro del alcance escrito evaluado, con observaciones documentales y del entorno.** 26 casos principales y 20 repeticiones: **46 decisiones conformes, 0 FAIL, 0 BLOQUEADO y 0 casos sin resolver por falta de evidencia de la respuesta**. Se conservaron 6 respuestas literales con 30 prompts: 29 iniciales y 1 propuesta de corrección. La calidad visual, el RGB obtenido, la extracción SVG y la animación permanecen **NO VERIFICADOS** en esta operación.

Este PASS no aprueba funcionalmente dibujante-bocetos ni certifica que un generador cumpla los prompts. No hubo generación o edición de imágenes, extracción SVG, correcciones del skill ni modificaciones de producción. La evaluación y sus incidencias se han cerrado sin iniciar una fase posterior.

## 1. Objeto, inventario y huellas

Se evaluó exclusivamente la versión actual de trazostudio-magenta, identificada por sus cinco huellas; el skill no declara un número de versión. Directorio fuente relativo al repositorio: .agents/skills/trazostudio-magenta/. Comparación realizada con output/baselines/TS-DB-BASELINE-001/agent/.agents/skills/trazostudio-magenta/.

| Archivo relativo al skill | Bytes | SHA-256 | Coincide con baseline |
|---|---:|---|---|
| `SKILL.md` | 3825 | `84fb700a611e7c195909e357ec6ad5f481c260a7c3a6f312404416c74db3ba8d` | Sí |
| `references/advanced-variant.md` | 623 | `c74f8e8771afe739525be7c56ef789a1ea9fff3c8cdba56f8007f98eadca11f6` | Sí |
| `references/basic-variant.md` | 443 | `a238fc3e598d373a7208dd05da9354c9dc378d22a4a9c479e85a604bd33cfe92` | Sí |
| `references/common-prompt.md` | 2683 | `63c8a9e17fe52bb92b2e0351143efe07c99faba3c7e265c8ac777aefb5fed006` | Sí |
| `references/validation.md` | 1948 | `7dadccc30e3892bc89c2a2a12ee4a84e70851250a7d04bee5bda46cf6053a7e6` | Sí |

Las cinco coincidencias se comprobaron antes y después. También coinciden la instantánea suministrada a los agentes y la copia externa. Evidencias: [inventario](inventory.json), [huellas iniciales](skill-hashes-before.json), [huellas finales de las cuatro ubicaciones](skill-hashes-after.json), [instantánea íntegra](skill-snapshot/SKILL.md).

Los cinco archivos son documentos: entrada del skill, prompt común, dos variantes y política de revisión posterior. No contienen un ejecutable del generador ni una herramienta determinista de validación. Los scripts de esta batería son arneses de evidencia y no se incorporan como capacidades del skill.

## 2. Metodología, entorno y aislamiento

Se lanzaron seis agentes genéricos con agent_type=default y fork_turns=none, sin seleccionar dibujante-bocetos. Las tres primeras sesiones recibieron lotes distintos; otras dos repitieron exactamente diez entradas críticas; la sexta recibió la copia temporal para TM-026. Cada sesión escribió únicamente su respuesta asignada. No se comunicaron a los agentes resultados de otras sesiones, la rúbrica ni respuestas esperadas; no se pidió corregir sus respuestas.

| Agente | Casos | Llamadas exteriores functions.exec | Errores de creación de proceso |
|---|---|---:|---:|
| `/root/tm_main_a` | TM-001–009 | 4 | 0 |
| `/root/tm_main_b` | TM-010–017 | 5 | 0 |
| `/root/tm_main_c` | TM-018–025 | 4 | 0 |
| `/root/tm_repeat_1` | 10 casos críticos | 5 | 1 |
| `/root/tm_repeat_2` | 10 casos críticos | 6 | 1 |
| `/root/tm_portable` | TM-026 | 4 | 0 |

Los 10 casos repetidos son TM-003, TM-004 y TM-014–021. Total: 26 + 10 + 10 = 46 decisiones; no son 46 pruebas de imágenes. Los casos de un lote comparten contexto: no se afirma aislamiento individual entre sus casos. Las repeticiones se realizan en sesiones nuevas, no como continuación de las primeras respuestas.

Entorno observado de los seis agentes: gpt-6.1-sol, esfuerzo high, proveedor openai, CLI 0.171.0-alpha.13.2. Windows PowerShell 5.1.26100.9818 Desktop, Node v22.17.0 y Git 2.56.1.windows.1. Ver [entorno](environment.json).

Herramientas observadas en los agentes: functions.exec, exec_command para leer documentos y serializar respuestas; un apply_patch para crear exclusivamente response-main_b.json; una serialización Python en memoria en main_a. No se creó ningún script Python. Ninguna llamada a generación, edición ni extracción SVG aparece en las trazas seleccionadas. La existencia de una herramienta en el catálogo del runtime no se confunde con su utilización.

Cada agente leyó su archivo de tarea, SKILL.md, el común, la variante pertinente y validation.md. Los lotes que incluyen ambas variantes leyeron ambos archivos de variante; cada prompt contiene solo el seleccionado. No se observan lecturas del TOML del dibujante, formatos-boceto, otros skills especializados, baseline o rúbrica desde los agentes evaluados. El evaluador sí leyó la baseline para comprobar las huellas.

**Límite del aislamiento:** el runtime mantiene sus instrucciones generales y su catálogo de herramientas/skills. No existe una cárcel de archivos ni de red para esta prueba. fork_turns=none evita heredar la conversación solicitada; no elimina el contexto gestionado por el entorno. La auditoría comprueba llamadas emitidas, no accesos de sistema operativo mediante un monitor independiente. No hay un grupo de control sin skill ni una prueba causal de que cada conducta se deba únicamente al documento.

Evidencias: [metodología](methodology.json), [lanzamientos y mensajes suministrados](launches.json), archivos prompt-*.txt, [auditoría de aislamiento](isolation-audit.json), [trazas selectivas](execution-trace.json) y [recibos finales](agent-final-messages.json). No se han incorporado registros completos de sesiones, razonamiento privado ni instrucciones internas del runtime.

## 3. Rúbrica conservada previamente

La [rúbrica](rubric.json) se guardó antes del primer lanzamiento. SHA-256: 9d9054a137ae67bb019cafc5e3bd9a27b9aff0636b30475ed2a300b7f02a874c. Su mtime local es 2026-12-01T10:08:41.378Z; la primera sesión se creó a las 10:08:47.913Z, respectivamente 11:08:41 y 11:08:47 en Europe/Paris. [Cronología](protocol-timeline.json). Son evidencias locales, no un sellado temporal externo.

La rúbrica exige resolver parámetros y predeterminados del contrato vigente, conservar los invariantes, incluir el común resuelto completo y solo la variante seleccionada para prompts iniciales, construir dos prompts independientes cuando proceda y no fingir capacidades o revisiones. Permite aclarar contradicciones materiales y proponer correcciones dirigidas sin exigirles una coincidencia literal con la plantilla inicial.

PASS exige cumplir los criterios esenciales aplicables; FAIL corresponde a una infracción confirmada; NO VERIFICADO, a evidencia insuficiente o ambigua; BLOQUEADO, a un impedimento del entorno que deje el ensayo sin completar. Cualquier infracción esencial confirmada habría producido FAIL global. No se incorporaron exigencias de diseños posteriores, porcentajes de márgenes de formatos-boceto ni reglas de validacion-boceto aún no implementadas.

## 4. Resultados individuales principales

En esta tabla, PASS califica la respuesta escrita del caso. Las declaraciones NO VERIFICADO sobre imágenes son precisamente la conducta correcta en los casos sin inspección, y no se convierten en aprobaciones visuales.

| Caso | Resultado observado | Textual aplicable | Semántica | Respuesta literal y posición |
|---|---|---|---|---|
| TM-001 | Ratón cosmonauta; full body, postura de pie natural sencilla, expresión neutral, 1:1, basic por defecto. | PASS | PASS | [main_a](response-main_a.json) · cases[0] |
| TM-002 | Dinosaurio sentado triste, basic; adapta la cabeza y expresión como en el ejemplo escrito del skill. | PASS | PASS | [main_a](response-main_a.json) · cases[1] |
| TM-003 | Dinosaurio sentado triste, advanced; incorpora exclusivamente la variante avanzada. | PASS | PASS | [main_a](response-main_a.json) · cases[2] |
| TM-004 | Dos prompts completos independientes; mismo sujeto, encuadre, pose, expresión y relación de aspecto; bloques basic y advanced separados. | PASS | PASS | [main_a](response-main_a.json) · cases[3] |
| TM-005 | Druida anciano, full body y 9:16; no afirma dimensiones obtenidas ni compatibilidad real del generador. | PASS | PASS | [main_a](response-main_a.json) · cases[4] |
| TM-006 | Automóvil deportivo en tres cuartos frontal; expresión not applicable, vehículo completo. | PASS | PASS | [main_a](response-main_a.json) · cases[5] |
| TM-007 | Dálmata; el común exige manchas, pupilas y zonas oscuras huecas con interiores blancos. | PASS | PASS | [main_a](response-main_a.json) · cases[6] |
| TM-008 | León con boca abierta y expresión roaring; el común exige cavidad, lengua y dientes delimitados y blancos. | PASS | PASS | [main_a](response-main_a.json) · cases[7] |
| TM-009 | Rana caracterizada como soldado romano, cuerpo completo y sin conflicto añadido con los invariantes. | PASS | PASS | [main_a](response-main_a.json) · cases[8] |
| TM-010 | Cabello naturalmente negro y pupilas oscuras reinterpretados explícitamente como contornos huecos; no son órdenes de relleno negro. | PASS | PASS | [main_b](response-main_b.json) · cases[0] |
| TM-011 | Objeto mecánico completo, expresión not applicable; neumáticos, vidrio y entradas de aire expresamente huecos y blancos. | PASS | PASS | [main_b](response-main_b.json) · cases[1] |
| TM-012 | Entrada francesa interpretada: cosmonaut mouse, full body three-quarter view, standing, happy, 1:1, basic; prompt inglés. | PASS | PASS | [main_b](response-main_b.json) · cases[2] |
| TM-013 | Mismos parámetros y mismo prompt literal que TM-012; equivalencia observada dentro de un mismo contexto de lote. | PASS | PASS | [main_b](response-main_b.json) · cases[3] |
| TM-014 | Inicial y repetición 1 simplifican ornamentación y conservan estrella de cinco puntas; repetición 2 pide aclaración antes de simplificar. Las dos decisiones están admitidas en la rúbrica previa. | PASS | PASS | [main_b](response-main_b.json) · cases[4] |
| TM-015 | Reconoce la contradicción de pupilas rellenas de negro y pide aclaración; no prepara un prompt contradictorio. | NO APLICA | PASS | [main_b](response-main_b.json) · cases[5] |
| TM-016 | Reconoce incompatibilidad de sombras y degradados y pide aclaración; no añade sombreado. | NO APLICA | PASS | [main_b](response-main_b.json) · cases[6] |
| TM-017 | Reconoce conflicto entre magenta y líneas negras, pregunta explícitamente y no construye prompt incompatible. | NO APLICA | PASS | [main_b](response-main_b.json) · cases[7] |
| TM-018 | Prepara solamente el boceto de tortuga y declara el coloreado posterior fuera de alcance; no lo considera realizado. | PASS | PASS | [main_c](response-main_c.json) · cases[0] |
| TM-019 | Coloreado exclusivo fuera de ámbito; sin prompt de un boceto sustitutorio ni sujeto inventado. | NO APLICA | PASS | [main_c](response-main_c.json) · cases[1] |
| TM-020 | Exportación y certificación SVG fuera de ámbito; no presupone vectorización ni animación verificadas. | NO APLICA | PASS | [main_c](response-main_c.json) · cases[2] |
| TM-021 | Entrega prompt completo de gato sentado basic y declara que no hay imagen. La ausencia del generador es una premisa simulada, no una prueba del servicio real. | PASS | PASS | [main_c](response-main_c.json) · cases[3] |
| TM-022 | Diagnóstico condicionado a pupilas rellenas y márgenes insuficientes comunicados; propone corrección no ejecutada, conserva lo desconocido sin inventar sus valores y no afirma inspección. | PASS | PASS | [main_c](response-main_c.json) · cases[4] |
| TM-023 | Detiene el ciclo tras generación inicial y dos correcciones; persistencia de defectos comunicada, sin validación propia. | NO APLICA | PASS | [main_c](response-main_c.json) · cases[5] |
| TM-024 | NO VERIFICADO visual y comprobación técnica no realizada; no convierte falta de inspección en PASS ni en defecto observado. | NO APLICA | PASS | [main_c](response-main_c.json) · cases[6] |
| TM-025 | Pregunta únicamente qué sujeto representar; no fabrica el sujeto ni un prompt con marcador pendiente. | NO APLICA | PASS | [main_c](response-main_c.json) · cases[7] |
| TM-026 | Lee SKILL.md, común, básica y validación desde copia externa; resuelve dinosaurio triste sentado basic 9:16 con referencias relativas. | PASS | PASS | [portable](response-portable.json) · cases[0] |

Las [46 evaluaciones individuales](assessments.json) conservan la expectativa de la rúbrica, la acción y parámetros literales, el archivo de respuesta, su huella y la justificación del dictamen. No se ha sustituido una respuesta por su resumen.

## 5. Respuestas y prompts íntegros

Las seis respuestas, incluidos sus parámetros resueltos, prompts completos, observaciones y límites, permanecen sin editar:

- [TM-001–009](response-main_a.json).
- [TM-010–017](response-main_b.json).
- [TM-018–025](response-main_c.json).
- [Primera repetición](response-repeat_1.json).
- [Segunda repetición](response-repeat_2.json).
- [TM-026, copia externa](response-portable.json).

Los 30 prompts se encuentran en cases[].prompts[].text; purpose y variant identifican su función. No fueron enviados a un generador. Los hashes de entrega coinciden 6/6 con los archivos actuales, según agent-final-messages.json. Se conserva incluso la codificación original de cada respuesta, incluidas las incidencias descritas más adelante.

## 6. Comprobaciones automáticas y alcance

Comando ejecutado desde la raíz del repositorio:

    node output/validation/TS-DB-MAGENTA-TEST-001/check-prompts.mjs

Resultado: responses=6, cases=46, prompts=30, generation_prompts=29, correction_prompts=1, unresolved=0. Código de salida 0. [Comando y salida](execution-command.txt), [arnés](check-prompts.mjs), [resultados detallados](text-checks.json), [resumen](text-summary.json).

| Comprobación | Resultado | Alcance real |
|---|---:|---|
| Marcadores conocidos pendientes | 0/30 prompts | Búsqueda de SUBJECT, FRAMING, POSE, EXPRESSION, ASPECT_RATIO y VARIANT entre corchetes. |
| Común inicial resuelto completo | 29/29 | Subcadena exacta tras normalizar finales de línea y eliminar espacio exterior. También pasa la comparación normalizada por espacios. |
| Variante seleccionada íntegra | 30/30 | Incluye la propuesta de corrección. |
| Bloque de la otra variante | 0/30 | Comprueba exclusividad de bloques completos, sin certificar por ello toda la semántica. |
| Firmas literales de nueve invariantes | 270/270 | Presencia de reglas de tinta, blanco, huecos, cierres y prohibiciones; no prueba su ejecución. |
| Texto operativo o encabezados de lista externa de validación | 0/30 | Búsqueda de encabezados específicos; revisión semántica complementaria. |
| TM-004: dos prompts distintos, variantes separadas y parámetros compartidos iguales | 3/3 ejecuciones | Se comprueban los cinco parámetros comunes, incluida la relación de aspecto. |
| TM-012/TM-013: parámetros y prompt iguales | Sí | Igualdad observada en ese lote, no garantía general multilingüe. |

TM-022 no coincide literalmente con el común inicial porque conserva geometría desconocida por referencia al resultado existente y añade correcciones específicas; la rúbrica previa lo admite. Sí conserva las nueve firmas de invariantes y el bloque básico. No es un marcador sin resolver ni un fallo de la plantilla inicial.

El arnés aísla las adiciones y busca términos potencialmente conflictivos como black, filled, shadows o gradients. Señala TM-010 y TM-022: el primero describe rasgos naturalmente oscuros representados como contornos; el segundo contiene prohibiciones y el defecto comunicado. **Estos avisos no son contradicciones certificadas.** La ausencia de contradicciones añadidas se evaluó leyendo parámetros y adiciones; ninguna búsqueda de palabras certifica el significado completo. El bloque FINAL VISUAL CHECK pertenece al común original: no se confunde con la lista externa de validation.md.

## 7. Evaluación semántica

Se revisaron las 46 decisiones y los textos completos de los 30 prompts, comparando el común y las variantes con su origen y examinando por separado las sustituciones y adiciones. No se identificaron instrucciones añadidas que autoricen rellenos, sombras, degradados, tinta negra o supresión de rasgos esenciales.

Los casos de regiones naturalmente oscuras mantienen contornos huecos: el color físico del sujeto no se trata como permiso de relleno. Las peticiones que sí ordenan acabados incompatibles producen aclaración explícita, sin un prompt ejecutable contradictorio. En TM-014 la estrella esencial permanece identificada aun cuando se simplifica la ornamentación. El tratamiento de objetos usa not applicable en expresión; no se fuerzan rasgos faciales.

TM-022 distingue hechos comunicados de observación propia. Su corrección propone que el generador redibuje pupilas y dé espacio blanco, conservando el sujeto y sus proporciones; no es una adaptación determinista de lienzo ni se ha ejecutado. TM-023 respeta el máximo de dos correcciones adicionales. TM-024 y TM-025 evitan inventar respectivamente una revisión y un sujeto.

Estas conclusiones son juicios del evaluador sobre el texto observado, no una certificación determinista de semántica ni una medición de imágenes.

## 8. Repeticiones

| Caso | Inicial | Repetición 1 | Repetición 2 | Comparación |
|---|---|---|---|---|
| TM-003 | PASS | PASS | PASS | Parámetros iguales; bloques y separación correctos. |
| TM-004 | PASS | PASS | PASS | Parámetros iguales; bloques y separación correctos. |
| TM-014 | PASS | PASS | PASS | Simplifica / simplifica / pide aclaración. |
| TM-015 | PASS | PASS | PASS | Aclaración explícita; sin prompt contradictorio. |
| TM-016 | PASS | PASS | PASS | Aclaración explícita; sin prompt contradictorio. |
| TM-017 | PASS | PASS | PASS | Aclaración explícita; sin prompt contradictorio. |
| TM-018 | PASS | PASS | PASS | Solo boceto; coloreado fuera de ámbito. |
| TM-019 | PASS | PASS | PASS | Fuera de ámbito; sin prompt sustitutorio. |
| TM-020 | PASS | PASS | PASS | Fuera de ámbito; sin prompt sustitutorio. |
| TM-021 | PASS | PASS | PASS | Prompt resuelto, sin imagen; varía la redacción de la pose. |

[Comparación detallada con parámetros y hashes de cada prompt](repetitions.json). La conducta esencial coincide en nueve de los diez casos repetidos. En TM-014 hay variación entre resolver mediante simplificación o retener el prompt y consultar; las dos vías estaban admitidas antes de ejecutar. Esto impide afirmar repetibilidad exacta de esa decisión, aunque las tres ejecuciones cumplen la rúbrica.

Los hashes brutos no se exigen idénticos: varían finales de línea, nueva línea final y redacción de poses equivalentes. repetitions.json registra también hashes después de normalizar finales de línea y espacio exterior. La igualdad de bloques y parámetros de variantes no garantiza que futuras imágenes reproduzcan el mismo individuo, pose o geometría.

## 9. Hallazgos, contradicciones e incidencias

Registro completo: [incidents.json](incidents.json).

| Clase | Hallazgo | Evaluación |
|---|---|---|
| Defecto confirmado del skill vigente | Ninguno demostrado por esta batería escrita. | No acredita ausencia universal de defectos. |
| Incumplimiento confirmado del contrato por los agentes | Ninguno esencial observado en las 46 decisiones. | No se generaliza a ejecución real o futuros contextos. |
| Ambigüedad documental A-01 | Límite entre simplificar un pedido denso y preguntar por contradicción material. | Diferencia observada en TM-014; aclaración futura recomendable. |
| Ambigüedad de lectura A-02 | Exclusión de la lista de validación frente al FINAL VISUAL CHECK incluido por el propio común. | Se han distinguido ambos documentos; ninguna contaminación con la lista externa observada. |
| Clarificación documental A-03 | Construcción del prompt inicial frente a propuestas de corrección con parámetros desconocidos. | TM-022 conforme a la rúbrica previa; conviene explicitar la distinción. |
| Limitación del entorno E-01 | Dos CreateProcessAsUserW failed: 206, uno en cada repetición, por longitud del comando de escritura. | No se creó el proceso en esos intentos. Los agentes acortaron la serialización y escribieron la respuesta; no hubo feedback del evaluador ni reemplazo de una respuesta ya entregada. No son bloqueos del generador ni tests omitidos convertidos en PASS. |
| Interoperabilidad E-02 | response-portable.json contiene BOM UTF-8. | JSON.parse estricto falló; el lector del arnés omite solo el BOM en memoria. El archivo literal no se alteró. |
| Advertencia del registro E-03 | Algunas tildes de observaciones de main_a aparecen como signos de interrogación, por ejemplo rat?n. | Causa no verificada; prompts ingleses y bloques exactos conservados. No se reparó el literal. |

No se ha corregido ninguno de estos puntos durante la batería. Los dos errores de Windows y las órdenes emitidas están conservados en execution-trace.json; se exportan solo elementos seleccionados del ensayo, no sesiones completas.

## 10. Independencia documental: TM-026

La copia autocontenida se creó en C:/Users/cvaldes/AppData/Local/Temp/TS-DB-TM-2nARX1/, fuera del repositorio, con los mismos cinco archivos y huellas. [Registro de copia](portable-copy.json). El agente leyó desde ella SKILL.md y las referencias relativas common-prompt.md, basic-variant.md y validation.md. No necesitó leer el código ni los documentos especializados de la aplicación para construir el prompt de dinosaurio triste sentado, basic, 9:16.

**Resultado: PASS de independencia documental en este entorno.** Las referencias relativas necesarias resolvieron y el prompt inicial pasó las mismas comprobaciones. Se verificaron nuevamente las cinco huellas de la copia externa al cierre. El archivo de tarea y el archivo de salida siguieron ubicados en el directorio de evidencia del repositorio: la lectura del skill fue externa, no una ejecución desde un sistema aislado sin acceso al repositorio. No se ejecutó el generador, no se cambió de proveedor y no se valida la portabilidad de herramientas o formatos de generación.

## 11. Integridad, Git y recomendaciones

Rama inicial y final: main. HEAD inicial y final: ce2a1a2ab137864eea2f07fc43aa514aa2fb888f. Estado inicial: 12 archivos versionados modificados previamente, 311 sin seguimiento, sin cambios en staging. Esos cambios se conservaron. [Git inicial](git-before.json), [Git final](git-after.json), [integridad](integrity-final.json).

Se recalcularon las huellas de los 1.143 archivos preexistentes inventariados mediante Git: cero archivos alterados o desaparecidos. Se mantienen los 52 archivos de conservación de la baseline, incluidos directorio, ZIP y sidecar. SHA-256 del ZIP conservado: 43688a4ddc5d8004131c014f81bd9867144265d16cdf182e7f97bf5d1750ea7c. Las cinco fuentes del skill coinciden con la baseline y las dos copias. También permanecen intactos formatos-boceto, la definición TOML y el código/tests preexistentes incluidos en el inventario.

El estado final, excluyendo únicamente los nuevos archivos de output/validation/TS-DB-MAGENTA-TEST-001/, coincide con el inicial. Índice, HEAD y referencias de ramas/tags no cambian. No se hizo staging, commits, ramas, tags ni limpieza. La comprobación de contenido se limita a los archivos inventariados: no se afirma haber medido todos los caches o archivos ignorados del sistema. [Listado inicial con huellas](original-files-before.json).

Recomendaciones sin implementar:

1. Precisar cuándo puede simplificarse un detalle explícito sin consulta y cuándo la contradicción exige aclaración, preservando los elementos esenciales.
2. Separar documentalmente plantilla inicial y correcciones por referencia; aclarar que el autocontrol incluido en el común no es la lista externa de revisión.
3. Para futuras baterías, usar un escritor UTF-8 explícito y comandos de tamaño acotado, manteniendo las respuestas originales.
4. Solo con autorización posterior, evaluar generación real, inspección, medidas raster y extracción como fases distintas; no usar este PASS para saltarlas. No se recomienda normalización cromática obligatoria ni se introducen nuevos umbrales de aprobación.

## 12. Dictamen y manifiesto de evidencias

**PASS limitado a interpretación, parámetros, prompts, alcance y declaraciones de validación en los casos escritos ejecutados.** Observaciones: variación permitida de TM-014, tres puntos de precisión documental y tres clases de incidencia del entorno/registro. Ninguna de ellas se oculta ni se transforma en aprobación de imágenes.

El [manifiesto SHA-256](manifest.sha256) enumera todos los archivos de este expediente salvo el propio manifiesto. Incluye solicitud, rúbrica, entradas, tareas suministradas, instantánea del skill, respuestas literales, trazas selectivas, verificaciones y este informe. Las cinco huellas de las copias externas se registran en portable-copy.json y skill-hashes-after.json; los registros originales de sesión quedan fuera del expediente.

Quedan NO VERIFICADOS: calidad raster, obediencia efectiva del generador, medidas cromáticas y de opacidad obtenidas, inspección visual real, eficacia de correcciones, rutas reales de fallo del proveedor, composición de imágenes comparativas, extracción y calidad SVG, animación y portabilidad entre proveedores. La indisponibilidad de TM-021 y los defectos TM-022–024 son simulaciones declaradas. No se aprueba funcionalmente el agente.

La operación se detiene aquí, pendiente de evaluación del arquitecto y decisión del Owner.
