# Análisis técnico: optimización de microtrazos

**TS-OT-DETERMINISTIC-TOOLS-001 · apartado 10 · análisis y propuesta, sin implementación.**

Principio de producto del Owner: optimizar la complejidad del dibujo sin sacrificar su riqueza gráfica.

## Conclusión

En los dos proyectos examinados, los microtrazos son **muchas filas y muy poca tinta**: entre el 10 % y el 22 % de los elementos de la secuencia, y entre el 0,3 % y el 1,4 % de la longitud dibujada. Como la reproducción reparte el tiempo por longitud, eliminarlos casi no ahorra tiempo de animación y sí quita tinta. El coste real de los microtrazos es organizativo: filas que identificar, seleccionar y ordenar.

De las cuatro estrategias, la que ataca ese coste sin tocar la geometría es la **agrupación lógica (B)**, pero los grupos actuales no la permiten: son selecciones con nombre, y las políticas de orden los ignoran. Hace falta un concepto de **unidad ordenada**, que cabe en el formato actual como un campo opcional.

La **unión geométrica (C)** es viable solo en un caso estrecho y verificable sin tolerancias: extremos que coinciden exactamente, mismo grosor y color, y continuación única. Los datos muestran que el extremo más próximo no suele ser un buen candidato. La **representación con subrecorridos** no es viable hoy: el documento la rechaza y la animación actual la dibujaría mal.

La **eliminación (D)** ya existe y es explícita y reversible; lo que le falta es evidencia visual antes de confirmar y un registro de lo retirado.

## 1. Qué es hoy un microtrazo

| Aspecto | Estado actual | Fuente |
|---|---|---|
| Regla automática | `micro` si la longitud es menor que `max(2, 0,006 × D)` **y** el grosor es menor que `0,65 ×` el grosor mediano. D es la diagonal de la extensión del dibujo. Tiene prioridad sobre las demás clases. | `svg_generator/grouping.py:163` |
| Quién decide | El análisis de zonas propone la pasada; el usuario puede cambiarla y entonces queda fijada. | `EditorDocument.setPass`, `applyAnalysis` |
| Dónde se guarda | `pass: "micro"` en cada trazo. La colección «Microdetalles» es un filtro sobre ese campo, no una entidad. | `stroke-workspace.js:174` |
| Efecto en el orden | Por objeto: al final de cada zona. Por pasadas: al final del dibujo. | `EditorDocument.setOrderPolicy` |
| Limpieza en el editor | El icono de «Microdetalles» selecciona los candidatos; «Eliminar seleccionados» llama a `removeStrokes`. Es explícita y se puede deshacer. | `stroke-workspace.js:19–29` |
| Filtro al generar | «Eliminar trazos cortos» (0–50 px, experimental) descarta trazos antes de ordenar. No se puede deshacer; hay que regenerar. | `svg_generator/engine.py:214` |
| Unión en la máscara | La preparación experimental «Unir extremos alineados» puentea en la imagen extremos del esqueleto separados 2–3 px, con direcciones opuestas y emparejamiento mutuo único. Actúa antes de extraer los trazos y añade tinta. | `svg_generator/preprocessing.py:14` |

La regla automática es una conjunción: corto **y** fino. El umbral depende de cada dibujo; no hay un valor universal.

## 2. Datos de los dos proyectos

Obtenidos con el inspector sobre los archivos guardados ([datos-microtrazos.json](datos-microtrazos.json), generados por [escenarios.cjs](escenarios.cjs)). Son descriptivos: dos proyectos no son una muestra.

| Medida | Cabra paracaidista | Maniquí del tutorial |
|---|---|---|
| Trazos | 166 | 138 |
| Microtrazos | 36 | 14 |
| Parte de las filas de la secuencia | 21,7 % | 10,1 % |
| Parte de la longitud de tinta, y por tanto del tiempo de dibujo | **1,36 %** | **0,30 %** |
| Clasificados por el operador / por el análisis | 36 / 0 | 0 / 14 |
| Longitud: mínima, mediana, máxima | 0,05 · 4,88 · 8,25 px | 0,05 · 2,53 · 5,22 px |
| Grosor: mínimo, mediano, máximo | 1 · 3,01 · 12,81 px | 1 · 1 · 3,15 px |
| Grosor mediano de todos los trazos | 6,20 px | 5,25 px |
| Recorridos cerrados entre los microtrazos | 0 | 0 |
| Bloques contiguos en la secuencia | 5, uno al final de cada zona que los contiene | 10 |
| Grupos que contienen microtrazos | ninguno | ninguno |
| Parte de los saltos entre trazos que corresponde a llegar a un microtrazo | 2 215 de 10 350 px | — |

Tres observaciones:

- **En la cabra, la clase es una decisión del operador**, no de la regla. Trece de sus 36 microtrazos no cumplen la regla automática, evaluada aquí de forma orientativa con la geometría guardada, y hay microtrazos de hasta 12,8 px de grosor. «Microdetalle» significó ahí «remate que va al final», no «trazo fino y corto».
- **En ambos proyectos el microtrazo más corto mide 0,05 px.** Con extremos redondos se ve como un punto del grosor del trazo. Puede ser ruido o un punto intencionado; la geometría no lo dice.
- **Con Por objeto, los microtrazos de cada zona ya son contiguos.** La cabra los tiene en cinco bloques de 4, 8, 9, 4 y 11 trazos.

### Extremos próximos

Para cada extremo de cada microtrazo se buscó el extremo más cercano de cualquier otro trazo.

| Extremos de microtrazos cuyo vecino más próximo está a… | Cabra (72 extremos) | Maniquí (28 extremos) |
|---|---|---|
| 1 px o menos | 28, de 21 trazos | 11, de 8 trazos |
| …y ese vecino es otro microtrazo | 14 | 6 |
| …y la dirección continúa con un giro de 30° o menos | **10** | **1** |
| …y el vecino está en otra zona | 3 | 1 |
| 4 px o menos | 45 | 19 |
| 16 px o menos | 62 | 28 |

Muchos microtrazos tocan a otro trazo, pero **pocos lo continúan**. En la cabra, de 28 extremos que coinciden con otro a 1 px o menos, solo 10 siguen aproximadamente la misma dirección; en el maniquí, 1 de 11. Entre los pares que coinciden exactamente hay giros de 45° y 90° y grosores que difieren hasta cuatro veces.

Esto es compatible con que una parte de los microtrazos sean ramas cortas que nacen en los cruces al extraer el eje de la tinta. Es una **hipótesis**: no se inspeccionó el motor de extracción para comprobarla.

## 3. Cómo trata la animación a los trazos

Inspección de `app.js` (reproducción), `animation-preview.js` (vista previa), `studio-editor.js` (control Avance) y `animation-export.js` (GIF y MP4):

- **El tiempo se reparte por longitud de tinta.** Cada trazo ocupa una parte proporcional a su longitud medida por el navegador, con un mínimo de 0,001 px.
- **El desplazamiento sin dibujo no se anima.** Entre el final de un trazo y el inicio del siguiente no pasa tiempo y no se dibuja nada: la mano aparece directamente en el inicio del trazo siguiente.
- **La mano sigue el trazo activo** con `getPointAtLength`.
- Los cuatro reproductores usan la misma técnica: un único guion de la longitud total del trazo y un desfase que lo descubre.

Por tanto, la animación actual **sí distingue desplazamiento y tinta entre trazos distintos**, de la forma más simple posible: solo anima la tinta.

Dos consecuencias para los microtrazos:

- Un microtrazo de 5 px en un dibujo de 11 500 px de tinta ocupa unas 4 diezmilésimas del tiempo de dibujo. En un GIF a 10 fotogramas por segundo, varios microtrazos consecutivos caben en un solo fotograma: aparecen de golpe.
- Cada microtrazo supone un salto de la mano. En la cabra, llegar a los 36 microtrazos suma 2 215 px de salto, el 21 % del total.

## 4. Las cuatro estrategias

### A. Conservar cada microtrazo como trazo independiente

Es el estado actual.

- **Conserva:** geometría exacta, identificadores, apariencia.
- **No resuelve:** el número de filas ni el trabajo de identificarlas.
- **Lo que sí se puede mejorar sin cambiar el modelo:** presentación. Plegar el bloque de microtrazos de cada zona en la lista, filtrar por pasada y verlos ampliados. El inspector y las vistas de este mandato ya dan esos datos; llevarlos a la interfaz es una entrada del backlog.
- **Riesgo:** ninguno para el dibujo.

### B. Agrupación lógica, sin modificar geometría

**Lo que permiten hoy los grupos.** Un grupo es `{id, name, members[]}`: una selección reutilizable. Un trazo puede estar en varios. Agrupar no reordena. `setOrderPolicy` forma sus bloques solo con zona y pasada, de modo que **aplicar una política separa a los miembros de un grupo** si pertenecen a zonas o pasadas distintas. `move` sí mueve una selección conservando su orden interno, pero cambia la política a Manual. Los grupos, hoy, **no expresan una unidad ordenada de animación**.

**Lo que haría falta.** Una unidad: un conjunto ordenado de trazos que se dibuja seguido y que las políticas y la lista tratan como un solo elemento.

- **Cabe en el formato actual.** Un campo opcional en el grupo, por ejemplo `unit: true`. `validate`, `group` y `moveZone` conservan los campos que no conocen ([escenario E14](escenarios-entidades-vacias.json)). Los proyectos antiguos siguen siendo válidos.
- **Reglas que tendría que garantizar `EditorDocument`:** los miembros de una unidad son contiguos en `strokes[]` y están en el orden de `members[]`; un trazo pertenece como mucho a una unidad; las políticas colocan la unidad entera según la zona y la pasada de su primer miembro; mover un miembro mueve la unidad.
- **Lo que no cambia:** cada miembro sigue siendo un trazo normal, con su identificador y su `d`. La animación, el SVG, el GIF, el MP4 y la compatibilidad externa no se ven afectados.
- **Qué gana quien organiza:** una fila en lugar de ocho, y la posibilidad de dibujar una textura justo después del contorno al que pertenece en vez de al final de la zona.
- **Validación:** las reglas actuales del validador no cambian, porque los grupos son organizativos. Se añadiría una regla para las invariantes de la unidad.
- **Riesgo:** una versión anterior del Studio conservaría el campo pero podría separar a los miembros al aplicar una política. Por eso las reglas deben estar en `EditorDocument`, no solo en la interfaz.

Es la estrategia que reduce la complejidad organizativa sin tocar la tinta. Requiere autorización para modificar `EditorDocument` y la interfaz.

### C. Unión geométrica de fragmentos compatibles

Unir dos trazos en uno cambia el documento de una forma que hoy el validador rechaza por diseño: desaparecen identificadores. Para aceptarla haría falta un **registro de fusiones**, como el de inversiones, y una verificación exacta.

| Criterio | Análisis |
|---|---|
| Distancia entre extremos | Solo la distancia **cero** permite una unión que no añade tinta: el resultado es la concatenación de los dos textos `d`. Con cualquier separación hay que dibujar un tramo nuevo. |
| Continuidad tangencial | Necesaria para que la unión sea un gesto y no una esquina. En los datos, la mayoría de los extremos coincidentes no la tienen. |
| Grosor | Un `path` tiene un solo grosor. Unir trazos de grosor distinto cambia la apariencia. Entre los pares coincidentes hay diferencias de hasta cuatro veces. |
| Color | Debe ser idéntico; en estos proyectos lo es siempre. |
| Cruces e intersecciones | En un cruce llegan tres o más extremos al mismo punto. Hay que exigir que la continuación sea **única y mutua**, como hace la unión en máscara existente; si no, la elección es arbitraria. |
| Topología | La concatenación exacta no crea ni cierra regiones. Un puente entre extremos separados sí puede cerrar un contorno que estaba abierto. |
| Recorridos cerrados | Fuera del alcance: no tienen extremos libres. |
| Conexiones artificiales | Dos extremos próximos pueden pertenecer a partes distintas del dibujo; en los datos, hasta 3 de 28 están en zonas distintas. La proximidad sola no basta. |
| Correspondencia entrada-salida | Hay que registrar qué identificadores forman cada trazo resultante, en qué orden y si alguno se invirtió, y decidir qué identificador conserva el resultado. |
| Regiones coloreables | El color se calcula sobre la máscara de tinta, no sobre los trazos. La concatenación exacta no la altera. Un puente dibujaría tinta donde la capa de color no la espera. |

**No conviene tomar el trazo más próximo como candidato.** Los datos lo confirman: en la cabra, la mitad de los vecinos más próximos son otros microtrazos y solo un tercio continúa la dirección.

**El único caso verificable sin tolerancias** es este: dos recorridos abiertos, extremos idénticos, mismo grosor y color, continuación única y mutua. El resultado es `d₁` seguido de los segmentos de `d₂`, con `d₂` invertido mediante `reversePath` si hace falta. El validador podría comprobarlo reproduciendo la operación, igual que hace con las inversiones.

Incluso en ese caso, la apariencia solo se conserva hasta el suavizado de bordes del renderizador: dos trazos con extremos redondos que se tocan y un trazo con unión redonda cubren los mismos píxeles, pero no necesariamente con la misma opacidad en el solape. Habría que comprobarlo con una comparación de imágenes antes de afirmarlo.

Todo lo demás, puentes entre extremos separados o uniones con grosores distintos, es una **modificación gráfica**: necesita confirmación visual y no puede presentarse como conservación.

### D. Eliminación explícita de ruido confirmado

Ya existe y cumple lo esencial: es explícita, por selección y reversible mientras dure el historial.

- **Lo que le falta para ser «confirmado»:** ver cada candidato ampliado y en su contexto antes de borrar, y saber cuánta tinta se retira. Las vistas del inspector sirven para eso.
- **Lo que le falta para ser trazable:** un registro de lo eliminado, con identificador y geometría, que permita restaurarlo después de cerrar la sesión y que el validador pueda reconocer como retirada declarada. Hoy una eliminación da `FAIL` en identidad, que es lo correcto para una reorganización.
- **Lo que no debe hacer:** ejecutarse sola ni apoyarse en un umbral fijo. Un trazo de 0,05 px puede ser un punto que el dibujo necesita.
- **El filtro de generación** («Eliminar trazos cortos») es la versión sin revisión de esta estrategia: útil para experimentar, no para producción.

Eliminar tinta es siempre una modificación gráfica. Dado que los microtrazos ocupan alrededor del 1 % del tiempo de dibujo, su eliminación se justifica por limpieza visual, no por ahorro.

## 5. Representación compuesta con subrecorridos

Se estudió si un único trazo con varios subrecorridos discontinuos (`M … M …`) permitiría agrupar microtrazos sin añadir tinta.

- **El documento no la admite.** `EditorDocument.pathSegments` rechaza un segundo comando `M`. Admitirla es cambiar la gramática del documento.
- **La animación actual la dibujaría mal.** Se comprobó en el navegador con un recorrido de dos subrecorridos de 100 px y la misma técnica que usan la reproducción y el exportador ([registro](../pruebas/studio-activo/08-guiones-subrecorridos.json)). El patrón de guiones **se reinicia en cada subrecorrido**, tanto en SVG como en Canvas: los dos subrecorridos se descubren a la vez y quedan completos a la mitad del tiempo. `getPointAtLength`, en cambio, avanza en secuencia, así que la mano recorrería el segundo subrecorrido cuando su tinta ya está dibujada.
- **La compatibilidad externa no está verificada.** No se probó cómo trata VideoScribe un `path` con varios subrecorridos.

Para que funcionara habría que cambiar la gramática, los cuatro reproductores y el exportador, y verificar el destino externo. La unidad de trazos de la estrategia B consigue la misma reducción organizativa y deja cada miembro como un trazo normal. **No se recomienda la representación compuesta.**

## 6. Tres niveles que no deben confundirse

| Nivel | Qué significa | Estrategias | Cómo se verifica |
|---|---|---|---|
| Conservación exacta de geometría | Mismos identificadores y mismo texto `d` | A, B | Validador actual |
| Conservación de apariencia visible | Otra geometría que cubre la misma tinta | C, solo en el caso de concatenación exacta | Reproducción exacta de la operación y comparación de imágenes; pendiente de diseñar |
| Modificación gráfica autorizada | Se añade o se quita tinta | C con puentes o grosores distintos; D | Registro de la operación y confirmación visual; nunca `PASS` de conservación |

## 7. Arquitectura propuesta

Sin formatos nuevos: el documento versión 2 con campos opcionales, y registros externos como el de inversiones.

| Fase | Qué | Dónde | Requiere |
|---|---|---|---|
| 0 | Datos e imágenes para decidir: microtrazos, bloques contiguos, extremos próximos, vistas ampliadas | Inspector y vistas de este mandato | Hecho |
| 1 | Presentación (A): plegar el bloque de microtrazos y filtrar por pasada | Interfaz | Autorización de interfaz |
| 2 | Unidad ordenada (B): campo opcional en el grupo, invariantes en `validate`, políticas y `move` que respetan la unidad, regla nueva en el validador | `EditorDocument`, interfaz, validador | Autorización de `EditorDocument` |
| 3 | Retirada declarada (D): registro de trazos eliminados y veredicto propio en el validador | Interfaz, validador | Decisión de producto sobre el registro |
| 4 | Concatenación exacta (C): operación con registro de fusiones, verificación por reproducción y comparación de imágenes | `EditorDocument`, validador | Fases 2 y 3; decisión sobre identificadores |
| — | Puentes entre extremos separados, grosores distintos, subrecorridos | — | No recomendado ahora |

El orden va de lo que no toca el dibujo a lo que lo modifica. Las fases 1 y 2 ya responden al principio del Owner: reducen la complejidad y conservan toda la tinta.

## 8. Lo que no se sabe

- Si los microtrazos son en su mayoría ramas de cruce generadas por la extracción. Si lo fueran, el lugar adecuado para evitarlos sería el motor, que este mandato no permite modificar.
- Cuántas fusiones exactas habría en dibujos distintos de estos dos.
- Si la apariencia se conserva al píxel en una concatenación exacta, con cada renderizador.
- Cómo trata VideoScribe los subrecorridos y los trazos de longitud casi nula.
- Si quienes organizan prefieren una fila plegada o seguir viendo cada microtrazo. No hay estudio con personas.

## 9. Decisiones pendientes

1. Autorizar el diseño detallado de la unidad ordenada (fase 2).
2. Decidir si las retiradas deben quedar registradas y cómo las trata el validador (fase 3).
3. Decidir si se investiga el origen de los microtrazos en el motor de extracción.
4. Confirmar que la representación con subrecorridos queda descartada por ahora.
