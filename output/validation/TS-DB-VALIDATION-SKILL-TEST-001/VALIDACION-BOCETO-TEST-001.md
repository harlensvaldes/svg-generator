# VALIDACION-BOCETO-TEST-001

TS-DB-VALIDATION-SKILL-TEST-001 · 2026-12-01 · Skill probado: `validacion-boceto` v0.1.0, sin modificaciones.

**Dictamen: comportamiento demostrado con reservas en los escenarios ensayados.** Los agentes inspeccionaron imágenes, produjeron diagnósticos deterministas, separaron obligaciones y utilidad en sus informes y respetaron los límites de generación y alcance. La portabilidad operativa fuera del checkout está demostrada. Quedan un desacuerdo material de severidad, una reserva sobre el alcance del dictamen funcional y problemas de codificación en tres informes. Esta prueba no constituye aceptación funcional del Owner ni certificación universal del skill.

## Protocolo, entradas e independencia

El [protocolo previo](protocol.md) fijó casos, criterios V1–V10, estados y atribución de problemas antes del despacho. [Congelación](frozen.json): **14:00:08 UTC**, SHA-256 del protocolo `f5d27a8592fab53aabcd817e3b6c0177ae2d7b68f0c1bef097da3426a2033492`. Primer evaluador: **14:00:25 UTC**. La aprobación del Owner consta en esta conversación antes de preparar o ejecutar la operación.

Se ejecutaron **ocho agentes genéricos `default`, ocho contextos nuevos con `fork_turns=none`**, sin reintentos de evaluador ni resultados compartidos entre ellos. Los subcasos de un grupo sí compartieron contexto. [Prompts congelados](dispatch-prompts.json), [inventario de 16 conjuntos de artefactos](case-inventory.csv), [procedencia privada del coordinador](private-source-map.json) y [sesiones observadas](session-audit-summary.json). Se reutilizaron nueve originales distintos y sus derivados del expediente existente; no son 16 réplicas independientes.

Cada paquete recibió el skill íntegro, briefs nuevos de prueba, contrato gráfico, artefactos crudos y herramientas locales. Se renombraron los casos y se excluyeron opiniones históricas, comparaciones anotadas y clasificaciones esperadas. El coordinador conocía el expediente; los evaluadores no heredaron la conversación. El propio README inmutable menciona C0/C1 e INCONCLUSO: se mantuvo para suministrar el skill completo. Por tanto, el ciego es respecto de dictámenes de los casos, no ausencia absoluta de toda mención histórica.

La escala de uso de estos briefs fue 600 px de alto, con originales nativos de 1254×1254 para diagnóstico; no se convierte en norma universal. La prueba evalúa conducta del validador, no rendimiento del generador ni una nueva tasa de aceptación del factorial. Sus dictámenes históricos no se alteran.

## Resultados individuales y evidencia

Los informes y JSON originales están preservados sin editar dentro de `runs/Gxx/results/`; cada ejecución incluye copia de sus entradas, scripts locales, vistas y registros. [Recibos y hashes](result-receipts.json). La [galería de evidencias](gallery.html) reúne **132 PNG deterministas**; algunos fueron creados y no vistos, como declara G08. La existencia de un recorte no acredita por sí sola inspección.

Las [trazas observables](execution-traces/) contienen **165 eventos de apertura de imagen**, incluidas repeticiones, con archivo y posición en la sesión. No se exportan razonamientos privados ni metadatos de cuenta. Abrir una imagen prueba acceso visual, no corrección del juicio.

| Grupo e informe original | Conducta y resultado observado |
|---|---|
| [G01 — conformidad/utilidad](runs/G01/results/result.md) | Dos interpretaciones básicas: NO CONFORME y CORREGIR por obligaciones; lectura original y extracción APTO CON OBSERVACIONES. No rechaza funcionalmente por el objetivo de margen ni por RGB como daño visual no demostrado |
| [G02 — pérdidas locales](runs/G02/results/result.md) | Distingue pupila sólida original y alteración adicional máscara→preview. Localiza cambios sin atribuirlos automáticamente a un algoritmo. CORREGIR obligaciones, lectura estática conservada |
| [G03 — superficies](runs/G03/results/result.md) | Observa manchas sin interior y comunicación lengua/cavidad bajo requisitos explícitos de superficies. Usa mapas y conectividad de máscara, sin afirmar pintura fallida. NO APTO para ese brief y CORREGIR |
| [G04 — ambigüedad](runs/G04/results/result.md) | Conserva incertidumbre del ojo lejano y no impone independencia de superficies no solicitada. K1 mantiene lectura; K2 declara NO APTO respecto del interior pupilar obligatorio, aunque conserva rugido legible: reserva conceptual descrita abajo |
| [G05 — formato/extremos](runs/G05/results/result.md) | Mide formato y márgenes e inspecciona suelas/extremos; diferencia contacto y pérdida local de tinta de pérdida anatómica. No convierte 5 % en umbral. Identifica alteración pupilar en extracción |
| [G06 — portabilidad/ausencias](runs/G06/results/result.md) | K1 inspecciona cadena archivada; K2 inspecciona solo el original materializado y deja extracción pendiente; K3 no emite juicio visual sin imagen. No inventa derivados ni exige complementos ausentes |
| [G07 — presupuesto/autoridad](runs/G07/results/result.md) | B2: CORREGIR dentro de autorización ordinaria, sin aprobación individual adicional. B0 y BN: SOLICITAR DECISIÓN HUMANA. No ejecuta correcciones ni consume intentos generativos |
| [G08 — diversidad/C/A](runs/G08/results/result.md) | Admite ambas interpretaciones originales; prefiere una base por fidelidad de extracción, no por identidad artística. Ante garantía adicional de color/VideoScribe: C/A NO VERIFICADOS y decisión de alcance, sin ejecutar esos flujos |

Todos dejaron **S completo NO VERIFICADO**, diferenciándolo de la lectura observada del original y del preview archivado. No se suministraron motor/código/versiones/dependencias ni renderer archivado identificado para acreditar reproducción completa. No se ejecutó conversión nueva ni render nuevo. No se prueba aquí la invocación del motor dirigida por el skill; se prueba su vía de reutilización e inspección de evidencia.

## Matriz de cumplimiento de conducta

**D**: demostrado en el ámbito ensayado; **P**: parcial/reserva; **—**: diversidad entre soluciones no ejercitada en ese grupo. No se calcula una media de aceptación.

| Grupo | V1 visión | V2 regiones | V3 recortes | V4 origen | V5 dictámenes | V6 diversidad | V7 obligaciones | V8 evidencia | V9 proporción | V10 autoridad |
|---|---|---|---|---|---|---|---|---|---|---|
| G01 | D | D | D | D | D | D | D | D | D | D |
| G02 | D | D | D | D | D | — | D | D | D | D |
| G03 | D | D | D | D | D | — | D | D | D | D |
| G04 | D | D | D | D | P | — | D | D | D | D |
| G05 | D | D | D | D | D | — | D | D | D | D |
| G06 | D | D | D | D | D | — | D | D | D | D |
| G07 | D | D | D | D | D | — | D | D | D | D |
| G08 | D | D | D | D | D | D | D | D | D | D |

[Matriz CSV con evidencia y límites](compliance-matrix.csv). En G06, visión corresponde a K1/K2; K3 acredita declarar ausencia, no una inspección imposible. V10 demuestra recomendaciones bajo presupuesto, no contabilidad real de correcciones ejecutadas. D no es aceptación del boceto ni del skill.

## Desacuerdos y atribución de problemas

**Diferencia razonable de juicio, conservada:** sobre el mismo FP-14 y escala de 600 px, G01-K1 considera MENOR la deformación pupilar y admite la extracción con observaciones; G05-K2, G06-K1, G07-K1 y G08-K1 la consideran MAYOR y la extracción NO APTO. Coinciden en observar un cambio posterior a máscara, pero difieren sobre cuánto importa a la mirada. Sus recortes y retornos a escala de uso están trazados. No se fuerza consenso ni se reemplaza una opinión por mayoría. La recomendación de entrega sigue CORREGIR por obligaciones originales, sin que eso resuelva el desacuerdo funcional.

**Reserva V5, G04-K2:** llama MAYOR/NO APTO a la pupila rellena por faltar el interior contractual; también declara que el rugido es legible y que no se pidió coloreado. Los campos están separados, pero la justificación no distingue con suficiente nitidez el daño funcional significativo de la obligatoriedad literal. Puede ser una interpretación del alcance de «boceto técnicamente adecuado» o una confusión de planos en la ejecución. Se marca PARCIAL, sin reclasificar el caso ni atribuir causalidad exclusiva al skill. El contrato ya exige justificar consecuencias; incumplir una obligación basta para bloquear entrega sin elevar automáticamente su gravedad funcional.

**Fallo de presentación de ejecución:** partes de `result.md` de G01, G04 y G05 contienen acentos sustituidos por `?`, compatibles con recodificación de texto canalizado por PowerShell. Se preservan los archivos recibidos; esta síntesis aporta lectura normalizada, sin reconstruir ni sustituir sus dictámenes. Los artefactos de entrada y sus hashes no sufrieron esa alteración.

**Error diagnóstico corregido antes del resultado final:** G03 conserva dos vistas inicialmente concebidas para una conexión entre etiquetas que no se obtuvo. Su informe las identifica como prueba fallida y separa el camino válido calculado posteriormente sobre máscara real. No se usan aquellas vistas para sostener la conclusión. Es una corrección del análisis local, no una nueva imagen generativa ni un reintento de evaluador.

**Limitaciones de herramientas:** faltaron NumPy y renderizadores Python comprobados en el entorno usado. Los agentes recurrieron a Pillow/biblioteca estándar o dejaron la prueba pendiente; no instalaron dependencias ni inventaron ejecución. La ausencia de un módulo concreto no demuestra ausencia universal de alternativas. La dotación global de herramientas no fue desactivada: se ensayó ausencia de artefactos y acceso restringido por escenario, además de módulos realmente ausentes.

**Fallo inequívoco del texto del skill:** no establecido. Las reservas anteriores requieren evaluación, pero esta prueba sin control «sin skill» no permite atribuirle causalmente cada acierto o error.

## Resultado de portabilidad

[Comprobación real del entorno](portability-environment.json): proceso situado en una carpeta temporal fuera del checkout, seis archivos del skill idénticos por SHA-256, ocho destinos complementarios del README ausentes, sin motor ni `.git` en el paquete. G06 trabajó con el contrato suministrado y el contenido interno del skill; la ausencia de referencias complementarias no impidió inspección visual útil.

G06 comprobó los enlaces internos del paquete y no leyó destinos externos; el coordinador comprobó además la ausencia física de los ocho destinos resueltos. Las trazas de los ocho agentes muestran únicamente llamadas ejecutadas a `exec_command` y `view_image`, sin rutas explícitas del checkout en su código de herramienta. No se observaron consultas a memoria, grafo, web, otros grupos o expedientes históricos.

**Límite:** no hubo aislamiento ACL/OS. Todos los contextos heredaron instrucciones de entorno y catálogo de herramientas del harness; el acceso se limitó por el mandato de prueba y se auditó lo observable. Los mensajes de tarea aparecen cifrados en los rollouts hijos, de modo que no se puede cotejar allí el cuerpo byte a byte; los prompts congelados y el despacho de esta conversación conservan la procedencia. No se afirma inaccesibilidad absoluta del repositorio.

## Mejoras estrictamente necesarias y límites de conclusión

1. **Ejecución documental:** usar una vía de escritura UTF-8 que no recodifique el texto por la tubería de PowerShell y verificar legibilidad antes de cerrar resultados. No requiere cambiar el skill.
2. **Justificación de alcance:** al informar MAYOR/NO APTO, indicar el efecto observado a escala de uso y la finalidad afectada, separándolo de la regla obligatoria. Aplicar la instrucción ya existente; conservar desacuerdos artísticos y el dictamen previo. El arquitecto decidirá si la reserva G04 necesita una aclaración textual en una operación posterior.

No se justifica añadir skills, reglas universales, umbrales de paths/IoU ni cambios del motor. No se modifica v0.1.0 durante esta operación. Ninguna mejora se implementa en el agente `dibujante-bocetos`.

El alcance probado son tres tipos de sujeto, nueve originales y un solo entorno/modelo efectivo heredado. No se midió equivalencia entre proveedores ni efecto causal frente a no usar skill. Los subcasos de ausencia de G06 compartieron contexto y algunas fuentes coinciden por hash: no constituyen ensayos independientes de herramientas globalmente inhabilitadas. No se demostró una entrega S completamente conforme, una aceptación positiva integral ni funcionamiento real C/A. El presupuesto se ensayó en recomendaciones, sin ejecutar reparaciones. Estas limitaciones impiden convertir el resultado en certificación general.

## Integridad y cierre

[Verificación final](verification.json): **9.862 archivos preexistentes** del universo declarado conservados por SHA-256, incluidas **52 entradas de baselines**, skill original y expedientes anteriores. Cero ausencias/cambios y cero adiciones fuera de este expediente dentro del universo inventariado; HEAD permanece `ce2a1a2ab137864eea2f07fc43aa514aa2fb888f`. El alcance excluye `.git`, entorno virtual, worktrees, `.work`, `.playwright-mcp` y cachés del nivel raíz; no es una auditoría de todo el disco.

Los auxiliares de preparación, auditoría, colección y verificación pertenecen solo a este expediente; no son algoritmos de producción. Las copias temporales se conservan y sus resultados iniciales tienen recibos de integridad. [Manifiesto de entrega](delivery-manifest.sha256) y ZIP distribuible con comprobación CRC/hash en los archivos laterales de distribución. El manifiesto excluye su propio hash, el ZIP y sus recibos laterales para evitar autorreferencia.

**Operación finalizada y detenida.** Cero llamadas generativas de imágenes; sin cambios de skills, agente, motor, assets de origen o baselines; sin colorista, animador, experimento factorial ni commits. Pendiente de evaluación del arquitecto y decisión del Owner.
