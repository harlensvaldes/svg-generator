---
name: inspeccion-trazos
description: Use when an existing TrazoStudio tracing needs visual interpretation, identification of real stroke IDs, inspection of regions or an evidence-based inventory before organization or review. Not for editing the drawing or certifying a sequence.
metadata:
  version: "0.1.0"
---

# Inspección profesional de trazos

Versión estable; validación obligatoria por encargo. Produce observaciones visuales y geométricas útiles sobre un documento existente, sin editarlo. La identidad estable no certifica competencia universal.

## Punto de partida y elección de herramientas

Recibe un `.trazo` con documento v2 o una sesión Studio accesible, la referencia visual correspondiente y la pregunta del usuario. Identifica qué documento observas con su huella, fuente y límites de contexto. Si faltan trazos, solicita o deriva su preparación; no generes capas, cambies máscara ni uses otra extracción para inventariarlos.

Descubre primero `StudioEditor.organization`: espera `ready`, comprueba `getCapabilities()` y sus schemas, y usa `getDocument()`, `inspect()` y `query()` para el estado y los IDs vigentes. Consulta criterios combinados de zona, grupo, pasada, longitud, grosor, dimensiones, cierre y fijaciones según la pregunta; nombres e interpretación los decide el profesional. Localiza y verifica las dependencias según [instalación](INSTALLATION.md) y [herramientas reales](references/herramientas.md). Usa el inventario existente, el visor auxiliar o el inspector integrado según la tarea. No escribas scripts de inspección, geometría o filtros para reemplazar capacidades implementadas. Los datos pueden proceder de otro operador si conservan fuente, huella y evidencia suficiente; no necesitas los otros skills.

Una captura del documento activo y un archivo guardado son fuentes distintas. Usa `capture-script` para la primera; si no es coherente tras sus intentos acotados, informa y vuelve a obtenerla. No presentes el inventario anterior como vigente. Un resultado offline acredita el archivo, no la sesión actual.

## Inspección adaptativa

Observa primero la composición: qué sujetos u objetos están realmente presentes, qué hacen, cómo se relacionan y qué parece atraer la atención. Distingue lo visto de la interpretación incierta. No impongas una anatomía ni un número fijo de partes a animales, plantas, minerales, objetos o escenas.

Relaciona las partes relevantes con IDs reales mediante resaltado, mapa de IDs y el recorrido completo. La posición de una fila no es la identidad del trazo. Un dibujo sencillo puede resolverse con vista general y unas selecciones; uno denso requiere filtros de zona/grupo/pasada, etiquetas paginadas y ampliaciones por regiones. Elige la mínima inspección que responda al encargo; no necesitas catalogar cada parte cuando se pide revisar una región.

Para cada duda significativa, consulta los campos pertinentes del inventario: longitud, grosor, inicio/final, caja geométrica o de tinta, zona primaria, grupos, pasada, `zonePinned`, `passPinned` y `exterior`. Las medidas orientan la lectura; un path corto o fino puede ser estructura, rasgo expresivo o textura necesaria. La geometría no asigna significado por sí sola.

Una posible fragmentación se describe con IDs y continuidad visible; no se afirma solo por cantidad de paths. Un recorrido mixto se observa entero y se vincula a todas las regiones que atraviesa: su zona primaria sigue siendo única. No prometas que se podrá separar temporalmente sin cambiar geometría. Consulta [criterios y ejemplos](references/criterio-visual.md) para casos ambiguos.

Los recortes y ampliaciones son vistas: conserva la referencia al lienzo completo, el encuadre y la huella. Usa `--frame focus`, `--frame x,y,w,h` o Encuadrar selección; no recortes el documento fuente. Si el entorno no puede visualizar SVG, utiliza un renderizador ya disponible y registra cuál; si no hay vía compatible, declara la inspección visual INDETERMINADA. No construyas un nuevo renderizador.

## Solo lectura

El documento, geometría, clasificación, pertenencias y secuencia permanecen iguales. Filtros, IDs, aislamiento y encuadre son visuales. Una selección explícita mediante lista/lienzo o `StudioEditor.organization.select({expected, ids})` con tokens vigentes es una acción de vista existente, no una edición ni una aprobación; conserva o recupera el contexto de vista previo cuando corresponda. Para una captura estricta sin cambiar ni selección, usa el visor separado y el capturador de solo lectura.

No invoques Proponer zonas, asignaciones, inversión, políticas, limpieza ni historial desde esta tarea de inspección. Si detectas un problema, descríbelo con sus IDs y consecuencia para que una operación autorizada lo corrija. No alteres el estado para hacer que la observación parezca correcta.

## Resultado

Entrega una nota breve de composición, regiones/IDs pertinentes, paths mixtos, posibles fragmentos y dudas, con fuente y huella. Añade solo medidas y vistas que sustentan las observaciones. Usa el formato [contrato](references/contrato.md) cuando el consumidor requiera intercambio estructurado. La evidencia distingue datos exactos, calculados, aproximados y dependientes del navegador. La falta de referencia o visibilidad se declara, no se completa con anatomía supuesta.

Registra de forma compacta consultas y selecciones realmente realizadas, vistas/herramientas auxiliares y dudas; si no mediste una cantidad, dilo. No emitas aprobación artística, integridad D0/Df ni persistencia a partir de este inventario. Conserva los artefactos conforme a la política del proyecto y declara el estado Git si el encargo incluye cierre de repositorio.
