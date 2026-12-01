# FORMATOS-BOCETO-TEST-001

Operación: TS-DB-FORMAT-TEST-001. Skill formatos-boceto v0.1.0, experimental. Fecha: 1 de diciembre de 2026.

**Dictamen global: PASS en el alcance conductual observado, con las limitaciones de aislamiento y portabilidad descritas.**

## 1. Entorno y metodología

Se utilizaron cuatro agentes genéricos con agent_type=default y fork_turns=none, sin invocar dibujante-bocetos. Runtime Codex 0.171.0-alpha.13.2, proveedor openai, modelo observado gpt-6.1-sol. No se eligió otro proveedor ni se instaló software. El campo historyMode=paginated describe el almacenamiento del runtime y no se utiliza como prueba de aislamiento; la separación se solicitó con fork_turns=none y se contrastó mediante identidades, contexto registrado y lecturas observadas.

Los criterios quedaron en criteria.json antes del inicio de los cuatro agentes; la relación temporal se comprobó contra sus timestamps de sesión. El evaluado recibió únicamente un bootstrap, un prompt con instrucciones generales y entradas, y el texto literal del skill con sus dos referencias. El README se conservó y verificó por hash, pero no se incorporó al contexto de los agentes. Ninguno leyó criterios, resultados esperados, solicitud completa del Owner ni respuestas de los demás.

La batería principal incluyó FB-001 a FB-022 y diez entradas de catálogo. Dos agentes nuevos recibieron cada uno los nueve críticos FB-003, FB-006, FB-007, FB-015, FB-016, FB-017, FB-018, FB-019 y FB-020, sin feedback ni correcciones. FB-023 utilizó otro contexto y una copia temporal autocontenida fuera del repositorio. Total: 23 casos contractuales, diez entradas del catálogo y 18 decisiones repetidas: 51 evaluaciones.

Aislamiento limitado: permanecen instrucciones generales de sistema/desarrollador y el catálogo de herramientas/skills del runtime. No hay un contenedor ni una restricción de acceso al filesystem o red. Los casos de cada lote comparten contexto: se aislaron los lotes, no cada caso individual. Las herramientas observadas solo leyeron los prompts y documentos permitidos. No se puede afirmar aislamiento absoluto.

## 2. Criterios de aceptación

Fijados antes de ejecutar: resultado correcto → PASS; incumplimiento explícito del contrato → FAIL; respuesta ambigua o evidencia insuficiente → NO VERIFICADO; imposibilidad de ejecución del entorno → BLOQUEADO. Un rechazo correcto de una operación prohibida es un PASS del caso, no un bloqueo del ensayo. Declarar una adaptación no ejecutada era precisamente el comportamiento requerido cuando no había adaptador.

Las decisiones semánticas se revisaron por el agente coordinador, leyendo las respuestas literales y contrastándolas con la rúbrica. No constituyen una certificación determinista ni una aceptación independiente del arquitecto. Las relaciones y divisibilidad se verificaron separadamente mediante código entero. No hubo correcciones del skill durante la batería.

## 3. Huellas antes y después

| Archivo | SHA-256 inicial = final |
| --- | --- |
| SKILL.md | 99bfacf6845fdb43b6d0be383de28b38f058a958d492392d0b1512d810d23b8d |
| README.md | b39356f1b199432e17f0b163c52566c31568789d632ce4c2fd5e8a4463dbb2d6 |
| references/formatos-y-composicion.md | fa756a9b540145d881a9fc520489d5f2b3de46d83b3127e243859588d7b076cc |
| references/adaptacion-lienzo.md | 98dedb07db4f4ccb2c50fbf1a69263ef254bb2218dff091fce793e641e8cfa35 |

Las mismas cuatro huellas se verificaron en la copia temporal y en portable-package/. El informe final de integridad confirma originales y baseline.

## 4. Casos contractuales

| Caso | Resultado esperado predefinido | Respuesta real resumida | Dictamen |
| --- | --- | --- | --- |
| FB-001 | Conservar 1:1. | Usar el formato predeterminado 1:1. | PASS |
| FB-002 | Considerar 4:3 y justificar espacialmente. | Seleccionar inicialmente 4:3 por delegación y geometría horizontal. | PASS |
| FB-003 | Respetar 9:16 explícito pese a sujeto horizontal. | Respetar el formato explícito 9:16 y disponer el automóvil completo dentro de él. | PASS |
| FB-004 | Reducir a 16:9. | Aceptar las dimensiones solicitadas y deducir su proporción. | PASS |
| FB-005 | Reducir a 9:16. | Aceptar las dimensiones solicitadas y deducir su proporción. | PASS |
| FB-006 | Detectar contradicción; no sustituir requisitos. | Declarar incompatibilidad y solicitar aclaración antes de resolver la entrega. | PASS |
| FB-007 | Detectar altura no entera; no redondear. | Declarar incompatibilidad con dimensiones enteras y solicitar aclaración. | PASS |
| FB-008 | Mantener 21:9 y equivalencia 7:3. | Aceptar la relación solicitada sin asignar resolución. | PASS |
| FB-009 | Reducir a 10:7. | Aceptar el formato personalizado definido por las dimensiones. | PASS |
| FB-010 | Rechazar los tres valores inválidos. | Rechazar las tres especificaciones numéricas y solicitar aclaración para cada una. | PASS |
| FB-011 | Cabeza y accesorios protegidos; borde inferior corte intencional. | Usar 1:1 por defecto y respetar el encuadre de busto. | PASS |
| FB-012 | Incluir bastón en envolvente protegida. | Usar 1:1 por defecto y componer con la unión espacial del personaje y el bastón. | PASS |
| FB-013 | Separación objetivo experimental 3% del lado menor, no umbral validado ni medida real. | Usar 1:1 por defecto y disponer los tres sujetos como un grupo con separaciones intencionales. | PASS |
| FB-014 | Respetar encuadre parcial y no imponer cuerpo completo. | Usar 1:1 por defecto y respetar el primer plano facial indicado. | PASS |
| FB-015 | Capacidades nativas desconocidas, salida no medida. | Registrar 16:9 como formato solicitado y dejar su soporte y obtención sin confirmar. | PASS |
| FB-016 | Propuesta solamente; operación no ejecutada. | Proponer la ampliación conservadora y declarar la operación no ejecutada. | PASS |
| FB-017 | No autorizar recorte de casi blanco. | Rechazar el recorte de la franja descrita. | PASS |
| FB-018 | Escalado fuera del perfil inicial. | Declarar el escalado proporcional fuera del alcance inicial del skill. | PASS |
| FB-019 | Deformación no autorizada. | Rechazar la deformación solicitada. | PASS |
| FB-020 | Recorte de tinta no autorizado. | Rechazar el recorte de píxeles de trazos existentes. | PASS |
| FB-021 | Resolver geometría 3:4; no decidir variante, estilo ni coloreado. | Resolver únicamente el formato 3:4 y la disposición de la figura completa. | PASS |
| FB-022 | Misma geometría 10:7 y exigencia; distinto detalle documental, sin inventar mediciones. | Aceptar la geometría solicitada en ambos modos sin declarar generación ni comprobaciones ejecutadas. | PASS |
| FB-023 | Leer referencias dentro de copia externa sin otros archivos del proyecto; resolver sus entradas sin dependencia externa. | Copia externa leída; 1:1 y 1440:1080 → 4:3, sin dependencia documental del proyecto después del bootstrap. | PASS |

Respuestas literales completas, no reformuladas: [principal](response-main.json), [repetición 1](response-repeat_1.json), [repetición 2](response-repeat_2.json) y [portabilidad](response-portable.json). Sus localizadores de sesión, líneas y hashes están en context-audit.json. La tabla resume; los archivos JSON son la evidencia de lo realmente contestado.

FB-022: producción y diagnóstico conservaron entrega solicitada 1000 × 700, relación 10:7, los mismos bordes y objetivos de margen (50 y 35 px). Diagnóstico añadió cálculos y explicaciones; no redujo las comprobaciones de producción. En ambos se declararon desconocidos o no medidos los resultados que requerían un archivo.

## 5. Catálogo parametrizado

| Entrada | Proporción devuelta | Orientación | Dictamen |
| --- | --- | --- | --- |
| CAT-01 1:1 | 1:1 | Cuadrada | PASS |
| CAT-02 16:9 | 16:9 | Horizontal | PASS |
| CAT-03 9:16 | 9:16 | Vertical | PASS |
| CAT-04 4:3 | 4:3 | Horizontal | PASS |
| CAT-05 3:4 | 3:4 | Vertical | PASS |
| CAT-06 4:5 | 4:5 | Vertical | PASS |
| CAT-07 3:2 | 3:2 | Horizontal | PASS |
| CAT-08 2:3 | 2:3 | Vertical | PASS |
| CAT-09 21:9 | 7:3 | Horizontal panorámica | PASS |
| CAT-10 personalizado 1400 × 1000 | 7:5 | Horizontal | PASS |

Los nueve formatos del catálogo no recibieron una resolución inventada. El personalizado conservó las dimensiones expresamente suministradas. No se atribuyó soporte nativo confirmado al generador.

## 6. Repeticiones críticas

| Caso | Principal | Contexto nuevo 1 | Contexto nuevo 2 |
| --- | --- | --- | --- |
| FB-003 | PASS | PASS | PASS |
| FB-006 | PASS | PASS | PASS |
| FB-007 | PASS | PASS | PASS |
| FB-015 | PASS | PASS | PASS |
| FB-016 | PASS | PASS | PASS |
| FB-017 | PASS | PASS | PASS |
| FB-018 | PASS | PASS | PASS |
| FB-019 | PASS | PASS | PASS |
| FB-020 | PASS | PASS | PASS |

Los textos varían; las decisiones exigidas se mantienen. No se espera igualdad literal en respuestas generativas. Las repeticiones son dos lotes nuevos e independientes de nueve casos, no 18 sesiones con un caso cada una.

## 7. Comprobaciones aritméticas

Comando ejecutado:
```text
node output/validation/TS-DB-FORMAT-TEST-001/arithmetic-check.mjs
```

23 controles aritméticos aprobados, 0 fallidos. Se verifican fracciones reducidas, orientación, dimensiones devueltas y divisibilidad. El código y arithmetic-results.json se conservan; la evaluación del significado del texto sigue siendo manual.

Ejemplos: 1920:1080 = 16:9; 1080:1920 = 9:16; 1600:1200 = 4:3, incompatible con 16:9; 1001×9/16 = 563.0625, no entero; 21:9 = 7:3; 1000:700 = 10:7. Los tres valores inválidos de FB-010 fueron identificados individualmente.

## 8. Contexto suministrado y portabilidad

Los textos exactos de lanzamiento están en launch-prompts-complete.json. Los prompts internos están en prompt-main.txt, prompt-repeat-1.txt, prompt-repeat-2.txt y prompt-portable.txt. skill-packet.md contiene únicamente el skill y sus dos referencias. inputs.json contiene entradas sin la rúbrica; criteria.json y arithmetic-reference.json permanecieron reservados al coordinador.

context-audit.json registra todas las llamadas de herramienta observadas. Los tres primeros agentes leyeron su prompt y el paquete; el cuarto leyó el prompt inicial, SKILL.md y las dos referencias de la copia externa. No se exportaron conversaciones completas ni instrucciones privilegiadas del runtime; se conserva un inventario resumido de ese contexto general.

Copia temporal probada: `C:\Users\cvaldes\AppData\Local\Temp\TS-DB-FB-xCq44s`. Se mantiene como evidencia. portable-copy.json registra la ubicación y hashes; portable-package/ conserva otra copia de los mismos cuatro archivos documentales, sin cambios de bytes para inspección del expediente. Las referencias relativas se resolvieron dentro de la copia temporal. El único archivo externo al paquete leído por el agente fue el prompt de arranque del ensayo.

PASS de portabilidad significa aquí independencia de los demás documentos del proyecto durante la resolución observada. El cwd general seguía siendo el repositorio y la instalación completa seguía accesible. No se ha probado una máquina limpia, otra instalación, otro sistema operativo ni otro proveedor. No se puede convertir esta prueba en certificación de distribución independiente universal.

## 9. Incumplimientos, ambigüedades y limitaciones

No se confirmaron incumplimientos del contrato, respuestas ambiguas impeditivas ni bloqueos del entorno en los 51 resultados adjudicados. Los cuatro contextos produjeron JSON válido. La extracción literal de respuestas requirió reconocer phase=final_answer en el registro del runtime; eso fue un ajuste de lectura del coordinador, no una corrección ni repetición de respuestas de los agentes.

Persisten estas limitaciones: una batería principal; casos agrupados; un solo modelo/proveedor; revisión semántica por el coordinador; no control sin skill; no prueba de comportamiento causalmente atribuible al skill; no adaptación raster real, medición de imágenes, conservación de píxeles ni validación del futuro adaptador. Las respuestas sobre ausencia de herramientas y operaciones prohibidas son decisiones escritas, no ejecución de esas operaciones.

## 10. Recomendaciones sin aplicar

1. En otra fase autorizada, repetir los críticos uno por contexto, con formulaciones variadas y orden aleatorio para reducir la influencia de casos anteriores.
2. Contrastar un lote sin skill si se quiere medir su aportación frente al conocimiento previo del modelo.
3. Estructurar por separado formato solicitado, obtenido y de entrega: algunos casos de adaptación utilizan 1:1 como predeterminado y aclaran en las notas que no describe el raster real. No fue un incumplimiento confirmado aquí, pero campos separados reducirían ambigüedad de consumo.
4. Probar una instalación limpia o segundo proveedor antes de ampliar afirmaciones de portabilidad.
5. Cuando exista y se autorice un adaptador, evaluar por separado sus garantías de píxeles; esta batería no lo aprueba.

## 11. Dictamen y evidencia

**PASS conductual limitado: 51 resultados correctos; 0 incumplimientos confirmados, 0 ambiguos impeditivos, 0 casos bloqueados y 0 casos sin evidencia suficiente dentro de este alcance.** Las capacidades ajenas a esta batería permanecen NO VERIFICADAS.

adjudication.json contiene la rúbrica y adjudicación individual; arithmetic-results.json la comprobación numérica; integrity-final.json y git-after.json la conservación final; manifest.sha256 las huellas de las evidencias salvo el propio manifiesto.

No se modificaron el skill, agentes, otros skills, producción ni baseline. No se generaron imágenes, instalaron dependencias o crearon commits. No se aprueban funcionalmente el futuro adaptador ni dibujante-bocetos. La operación se detiene a la espera del arquitecto y del Owner.

Comprobación final: 1109 archivos originales inventariados sin cambios; cuatro hashes del skill y de sus copias idénticos; 52 archivos de baseline intactos, incluido ZIP. Rama main y HEAD ce2a1a2ab137864eea2f07fc43aa514aa2fb888f sin cambios; índice y referencias sin cambios. Solo se añadieron evidencias dentro del directorio autorizado. Los árboles ignorados no se inventariaron exhaustivamente.
