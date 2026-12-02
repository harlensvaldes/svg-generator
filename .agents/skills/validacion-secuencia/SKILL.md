---
name: validacion-secuencia
description: Use when a TrazoStudio sequence needs separate assessment of D0/Df integrity, progressive artistic construction and actual project save/reopen persistence. Not for sketch validation, silent repair or audiovisual export certification.
metadata:
  version: "0.1.0"
---

# Validación profesional de secuencia

Versión estable; validación obligatoria por encargo. Revisa tres dimensiones independientes: integridad técnica, calidad artística y persistencia. No edita ni repara silenciosamente un trabajo para aprobarlo. La identidad estable no certifica competencia universal.

## Alcance y referencias

Recibe D0 identificado y conservado, Df real, intención/requisitos del usuario, registro de inversiones si existen y acceso a los archivos y a la reproducción pertinente. Un D0 editado anteriormente es válido como inicio de esta intervención, pero no se presenta como extracción original sin prueba. Los otros skills no son dependencias obligatorias; se puede revisar un trabajo ajeno con los mismos servicios y evidencia.

Verifica [instalación](INSTALLATION.md), [herramientas reales](references/herramientas.md) y el [protocolo de evidencia](references/evidencia.md). El contrato estructurado está en [contrato](references/contrato.md). Si falta evidencia, emite INDETERMINADO en la dimensión o alcance afectado; un fallo demostrado sigue siendo FAIL aunque otra evidencia falte. No detengas una inspección independiente útil por una carencia ajena a ella, pero no declares conformidad completa.

## A. Integridad técnica

Usa **trazos-deterministas** para comparar D0/Df. No dupliques sus algoritmos ni calcules otra equivalencia geométrica por bbox, longitud o muestras. Verifica dependencia fijada y vigencia; conserva el informe completo y sus reglas, con `verdict` global y `documentVerdict` limitado al documento. Una captura viva o un documento aislado no acreditan contexto completo del proyecto guardado.

Lee recibos y peticiones reales según [evidencia](references/evidencia.md): identidad/contentHash, huellas, IDs afectados, inversiones, integridad y estado real del historial. Distingue rejected, no_change, applied, applied_visualization_failed e indeterminate; un fallo visual después del commit no autoriza repetir. Reconcilia peticiones repetidas/recargadas sin inferir que unknown significa no aplicado. Comprueba en el resultado identidad/cardinalidad, conjunto de IDs únicos, geometría literal por ID, apariencia, inversiones registradas, lienzo, permutación completa de secuencia y manualOrder cuando exista, referencias válidas, pasadas/fijaciones, campos protegidos y ausencia de orden pendiente. No basta que coincidan cantidades ni que el SVG final parezca igual. Los grupos solapados son válidos; no elimines pertenencias para hacerlos disjuntos.

Una inversión debe coincidir exactamente con `reversePath` de la dependencia fijada y con su registro reproducido sobre D0. Undo/redo recuperan el estado correspondiente, no equivalen a invertir de nuevo ni a contar paridad. Si falta registro, no lo inventes retrospectivamente: reporta lo que indique el módulo. No modifiques IDs, geometría o apariencia para resolver un FAIL, ni uses `restore` para instalar una copia reparada.

Los FAIL históricos de flatColor se conservan con sus originales y referencias. La corrección actual TS-PROJECT-FLATCOLOR-PERSISTENCE-001 evita crear revisiones cromáticas injustificadas durante restauración; no elimina registros legítimos ni convierte un FAIL previo en PASS. En esta intervención comparar proyectos completos antes/después y al reabrir, incluido flatColor y sus referencias históricas. No aceptar una nueva diferencia protegida como migración, ignorarla, borrar campos, normalizar o cambiar la baseline silenciosamente. Un PASS documental no acredita contexto global.

## B. Calidad artística

Inspecciona la secuencia real con Reproducir/Avance o vista previa existente, sin generar ni exportar una animación nueva. Evalúa la progresión contra el encargo y lo observado, no una taxonomía universal. Selecciona eventos relevantes: primer gesto, aparición del protagonista o relación principal, soporte de detalles, transiciones discutibles y remate. Espera actualización antes de capturar y registra la escala utilizada; tiempo, índice y fracción de longitud no son intercambiables.

Examina legibilidad progresiva, coherencia narrativa, dependencia entre estructura y detalles, continuidad, elementos huérfanos, saltos evitables, naturalidad de la construcción y efecto del cierre. Un detalle es prematuro si su falta de contexto perjudica la lectura buscada; una apertura intencional por un ojo o remache puede funcionar. Una etapa inesperada necesita una consecuencia visible, no solo discrepar de tu preferencia.

Relaciona cada hallazgo útil con IDs, etapa y efecto; distingue incumplimiento del usuario, problema de lectura y preferencia artística. La longitud recorrida y los saltos son medidas auxiliares subordinadas a intención narrativa. No apruebes arte porque el algoritmo minimice desplazamientos, todas las pasadas estén ordenadas o integridad devuelva PASS. Una imagen final, etiquetas semánticas o un informe anterior no sustituyen observar la progresión que se evalúa.

Si no puedes reproducir o ver las etapas necesarias, deja calidad artística INDETERMINADA. No infieras naturalidad de datos exclusivamente numéricos. Devuelve correcciones sugeridas compatibles con las operaciones existentes; aplicarlas corresponde a una tarea de organización autorizada, no a esta validación de solo lectura.

## C. Persistencia

Exige el **archivo original de trabajo** conservado y el **archivo organizado** descargado con nombre distinto. Comprobar existencia, parseo y contenido es necesario pero no prueba reapertura. `serialize`, una versión interna o el mensaje «guardado» no sustituyen recuperar el archivo real.

Abre el organizado mediante el flujo real de Abrir proyecto en otra pestaña/sesión, conservando el trabajo activo. Espera a que termine la carga/restauración, no solo a que cambie el contador o aparezca un título. Inspecciona el proyecto cargado y compara su documento con el Df guardado: todos los IDs, recorridos, apariencia, zonas y orden relativo, grupos/miembros, pasadas/fijaciones, manualOrder, política y orderStale. Comprueba contexto pertinente restaurado y una revisión breve de la secuencia. No uses restore como sustituto de abrir el archivo.

Si las decisiones no se conservan, FAIL con diferencias. Si no se puede abrir realmente o no se dispone de evidencia suficiente, INDETERMINADO; conservar copia y sesión y declarar persistencia pendiente. Leer el JSON de una reapertura ajena solo permite atribuir el testimonio recibido y sus límites, no afirmar que tú la verificaste.

## Dictamen útil

Entrega resultados **PASS / FAIL / INDETERMINADO separados por dimensión y alcance**, evidencia mínima localizable y límites. No promedies ni uses un único PASS que oculte una dimensión pendiente. Un FAIL técnico bloquea conformidad técnica, una falta de visión impide juicio artístico y falta de reapertura impide persistencia acreditada. No declares la misión terminada como entrega conforme mientras quede FAIL o INDETERMINADO requerido por el encargo.

Reduce la revisión repetida: si un resultado corresponde a las mismas huellas y dependencias y no cambió su alcance, reutilízalo como evidencia atribuida; vuelve a observar solo lo invalidado. No conviertas una aceptación histórica en prueba de una nueva secuencia. Conserva informes y resultados originales, incluido flatColor, según la política de artefactos del proyecto.
