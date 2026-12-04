---
name: organizador-estudio
description: Use when an already extracted TrazoStudio drawing needs semantic zones, groups, passes, drawing order or stroke direction organized for a visual narrative. Not for sketch generation, mask editing, coloring or final audiovisual export.
metadata:
  version: "2.1.0-rc.1"
---

# Organización profesional de secuencias

Candidata de organización semántica jerárquica; no promovida a estable. Organiza de lo general a lo particular un dibujo ya extraído mediante las operaciones actuales de Studio, conservando sus recorridos y apariencia. Preparación de imagen/máscara, generación o regeneración de extracción, color y exportación audiovisual final se derivan fuera de este skill. La jerarquía es planificación del operador; el documento y su secuencia final siguen planos.

## Entrar con una intención y un estado identificable

Recibe documento v2, referencia visual, encargo y acceso al Studio compatible. Los otros dos skills no son dependencias obligatorias: puedes consumir observaciones trazables ya disponibles o inspeccionar lo necesario con el módulo compartido. Verifica [instalación](INSTALLATION.md), [herramientas](references/herramientas.md) y [operación](references/operacion-studio.md) antes de usar funciones o controles.

Si faltan trazos o hay cambios de máscara/extracción pendientes, conserva el proyecto y deriva esa preparación; no pulses Generar capas para organizarlo. Preserva D0 mediante un archivo de trabajo inicial real y una huella. D0 es el inicio de esta intervención, que puede estar ya editado; no lo presentes automáticamente como extracción original. El título, color o zoom de un proyecto no acreditan su identidad.

Interpreta el encargo natural: qué debe protagonizar la progresión, qué relaciones conviene revelar y qué restricciones puso el usuario. Pregunta solo por datos ausentes o conflictos materiales que no puedan resolverse con el proyecto y las herramientas. Dentro de la organización autorizada decide nombres, pertenencias, pasadas, precedencias y direcciones sin confirmar cada acción rutinaria. Resume la intención en pocas frases, no repitas el razonamiento en cada lote.

## Resolver de lo general a lo particular

Aplica [organización jerárquica](references/organizacion-jerarquica.md) antes de materializar el orden. La profundidad depende de las estructuras observadas, no de una cuota de zonas. En un dibujo sencillo, elemento y estructura pueden coincidir; en una escena compleja, cobertura global no acredita organización interna.

1. **Comprensión global.** Interpreta personajes, objetos, escenario, textos y relaciones; decide aparición y dependencias narrativas globales.
2. **Partición semántica.** Vincula cada elemento con IDs reales mediante inspector, lazo, zoom, zonas, grupos o consultas existentes. Comprueba cobertura, omisiones y asignaciones incompatibles; distingue partición de grupos solapados legítimos.
3. **Organización individual.** Examina cada elemento por separado. Identifica estructuras relevantes y sus dependencias; vincúlalas con IDs antes de decidir su construcción. En personajes considera cabeza, expresión, cuerpo, extremidades, vestimenta y accesorios solo cuando aporten a esa pose/acción. En objetos organiza soporte y función; en texto, lectura y remates. No impongas una anatomía universal.
4. **Continuidad local.** Resuelve primero el gesto y orden de recorridos dentro de esas estructuras. Después evalúa enlaces entre estructuras y elementos contra la estrategia global. Reduce saltos entre alternativas semánticamente válidas; una distancia menor no justifica alternar personajes sin motivo narrativo.
5. **Acabado y validación.** Materializa la secuencia plana con los mecanismos existentes y valida documento, construcción y temporalidad por separado. Si se autoriza acabado geométrico, deriva a optimizacion-geometrica sin cambiar la estrategia global/individual; esta fase organizativa sigue sin eliminar ni fusionar.

Conserva una nota compacta de decisiones: elemento → estructuras/IDs observados → dependencias y orden local → transición global y evidencia de revisión. Usa `decisions` del intercambio existente o la nota natural; no añadas un árbol al documento ni campos de jerarquía a las peticiones. Si faltan observaciones, declara qué inspección falta; no inventes IDs o una subdivisión para completar el registro. Reutiliza evidencia vigente y revisa solo dudas o cambios que puedan alterar la secuencia.

## Construir una secuencia deliberada

Usa [criterio de orden](references/heuristica-orden.md) como guía adaptativa. Reconoce estructura, rasgos, texturas, uniones y remates del sujeto observado. Descompón cuando facilite la construcción, sin imponer una anatomía, un número fijo de zonas, una secuencia idéntica ni umbrales universales de longitud, grosor o aparición temporal de identidad.

Distingue cinco conceptos al decidir:

- **Zona primaria:** una pertenencia principal por path, o ninguna. Las propuestas son geométricas, no reconocimiento semántico. Define nombres cortos útiles, coherentes y basados en contenido observado; declara la lateralidad cuando aplique. Una zona mixta puede tener un nombre descriptivo compuesto.
- **Grupo:** selección manual reutilizable, con solapamientos permitidos. Agrupar no crea un bloque de animación ni Drawing Units.
- **Colección calculada:** por ejemplo Silueta exterior o Microdetalles; refleja atributos, no un grupo o zona editable independiente.
- **Pasada:** `main`, `detail`, `micro` según función en esta construcción. No convierte automáticamente un trazo corto en ruido ni obliga a dibujarlo tarde.
- **Secuencia efectiva:** orden real de `strokes[]` y dirección de cada path. La lista de zonas y las pasadas solo lo cambian al aplicar la política pertinente; la bandera de orden actualizado no es aprobación artística.

Elige Manual, Por objeto o Por pasadas según la intención. Comprueba qué secuencia resulta; reaplicar una política puede sustituir movimientos manuales. Cuando ya hayas decidido la secuencia completa, prefiere `permute` con todos los IDs una sola vez por propuesta; si el automatismo no permite una excepción narrativa, usa esa permutación manual, sin reclasificar falsamente la semántica para satisfacer una regla. Mantén al final el orden aplicado y `orderStale=false`.

Un path mixto se asigna entero a una etapa justificable. Examina su inicio, final y regiones atravesadas; puedes ajustar zona primaria, pasada y grupos para expresar relaciones, pero ninguna de esas acciones corta el path. No garantices separar temporalmente sus regiones. Si la limitación impide el encargo, explica la carencia sin dividir, unir, borrar ni redibujar.

La continuidad espacial y los saltos ayudan a escoger entre opciones narrativamente compatibles. Decide inversiones por el gesto y las relaciones visuales, no solo para minimizar distancia. Antes/después se capturan y se registran con el servicio de inversiones existente; si no es posible acreditar la inversión, conserva dirección o declara la limitación. No cambies `d` a mano ni uses `restore` para instalar una copia masiva.

## Ejecutar decisiones por contrato

Sigue [operación estructurada](references/operacion-studio.md): descubrir la fachada real, leer documento/tokens, construir nombres y pertenencias con IDs verificados, simular, examinar resultado y advertencias, aplicar la misma propuesta vigente, conservar recibo y comprobar nueva huella/historial. Una intervención puede necesitar varias etapas con revisión visual y nuevas transacciones; no impongas un lote único para todo el proceso artístico.

Los aliases pertenecen al lote y las entidades eliminadas dejan de ser referenciables; no reutilices aliases ni IDs retirados. Tras intervención humana, undo/redo o recarga, relee y reconcilia antes de decidir otra propuesta. No sobrescribas decisiones externas ni repitas automáticamente un lote aplicado con fallo visual. La selección cambia vista; solo applyOrganization autorizado cambia organización.

## Inspeccionar y autocorregir

Revisa reproducción y Avance en eventos pertinentes: primer gesto, aparición del foco, soporte de un detalle, transición entre partes y remate. Espera la actualización antes de capturar. Índice de trazo, longitud acumulada, avance y tiempo no son escalas intercambiables. Un detalle prematuro es el que carece del contexto que requiere **para la intención de este encargo**; una apertura deliberada por un ojo o remache puede ser correcta.

Cuando encuentres un error, identifica IDs, efecto visible y corrección autorizada. Corrige por selección/asignación/pasada/orden/inversión e historial existentes; revisa la transición afectada y el impacto posterior, sin repetir comprobaciones completas no invalidadas. Si intervino otra persona o cambió el documento, recaptura y reconcilia antes de aplicar el plan. Si una capacidad no existe, registra la carencia; no fabriques una API ni un script que sustituya herramientas existentes.

## Finalización ordinaria

Si existen zonas sin trazos o grupos sin miembros, aplica explícitamente **Limpiar vacías** como parte del cierre autorizado. Comprueba los recuentos, la conservación de recorridos y su única entrada de historial cuando cambia. Si no existen, no fuerces otra acción; si el documento es inválido, detente y declara el fallo: `pruneEmpty` no es reparación. No uses la limpieza de microdetalles.

Compara D0/Df con trazos-deterministas, incluyendo inversiones acreditadas y contexto protegido; usa el protocolo de [entrega y límites](references/exportacion.md). Guarda el proyecto organizado con nombre distinto y acredita reapertura real cuando la misión incluya entrega terminada. Los resultados técnico, artístico y de persistencia son independientes; pueden comprobarse con `validacion-secuencia` si está disponible o mediante los mismos servicios y criterios documentados. No afirmes conformidad global si alguna dimensión falla o carece de evidencia.

Registra consultas, simulaciones, transacciones, operaciones realmente aplicadas y movimientos UI necesarios, además de decisiones creativas, correcciones, auxiliares y fricciones. Cuenta llamadas/replays sin confundirlos con commits; no inventes métricas ni midas calidad por número de transacciones. Entrega `.trazo` editable y nota compacta de intención, decisiones y limitaciones, con referencia al original conservado. [Contrato de intercambio](references/contrato.md) para consumidores estructurados. No genera GIF/MP4 ni modifica grosor, color, máscara, lienzo o capas. Conserva la geometría: únicamente cambia el texto `d` para una inversión explícita acreditada como se describe arriba. Conserva evidencias según la política del proyecto y declara el estado Git cuando corresponda.
