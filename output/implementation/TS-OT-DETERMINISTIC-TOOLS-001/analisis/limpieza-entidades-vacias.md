# Análisis técnico: limpieza de zonas y grupos vacíos

**TS-OT-DETERMINISTIC-TOOLS-001 · apartado 9 · análisis y propuesta, sin implementación.**

## Conclusión

Hoy **sí pueden persistir zonas y grupos sin trazos**, y de hecho el proyecto de ejemplo del tutorial se distribuye con una zona vacía («Zona 7», 0 trazos). No es un caso raro: basta reasignar todos los trazos de una zona, y la interfaz no ofrece forma de quitar una zona automática vacía.

Se propone una **limpieza explícita**: una acción visible que elimina de una vez las zonas sin trazos y los grupos sin miembros, como una sola entrada del historial. No se ejecuta al guardar, al abrir, al cambiar de política ni al reanalizar. Con ese diseño **no hace falta un concepto de reserva**.

Los invariantes de la propuesta se comprobaron sobre copias en memoria de los dos proyectos reales y de un fixture, con el validador de este mandato: identidad, geometría, apariencia, secuencia y estado del orden se conservan, y el orden relativo de las zonas restantes no cambia.

## 1. Comportamiento actual

Se inspeccionó `EditorDocument` (versión fijada), `stroke-workspace.js` y `studio-editor.js`, y se ejecutaron 14 escenarios en memoria ([escenarios.cjs](escenarios.cjs), resultados en [escenarios-entidades-vacias.json](escenarios-entidades-vacias.json)). Cinco de ellos se repitieron con los controles visibles del Studio en una pestaña de pruebas ([registro](../pruebas/studio-activo/07-entidades-vacias-interfaz.json)).

| Situación | Qué ocurre hoy | ¿Queda algo vacío? |
|---|---|---|
| Crear una zona sin trazos | `createZone` lo rechaza; «Zona nueva» está deshabilitado sin selección. | No. Hoy no existe una zona recién creada y vacía. |
| Reasignar todos los trazos de una zona a otra | La zona de origen queda con 0 trazos y permanece. Comprobado también en la interfaz: «Zona 9 · 0». | **Sí** |
| Dejar sin zona todos los trazos de una zona | `assignZone(…, null)` vacía la zona y no la elimina. | **Sí** |
| Crear una zona con los trazos de otra | La zona de origen queda vacía. Es lo que ocurrió en el tutorial con «Mano y muñeca». | **Sí** |
| Desagrupar | `ungroup` quita la pertenencia a **todos** los grupos y elimina los que quedan sin miembros. | No |
| Grupos solapados | Al desagrupar un grupo, otro grupo que comparta miembros los pierde también y puede desaparecer. En la interfaz, desagrupar «Articulaciones» eliminó además «Rodillas», que era un subconjunto. | No, pero puede eliminar un grupo que no se pretendía tocar |
| Eliminar trazos con la limpieza de microdetalles | `removeStrokes` filtra los miembros pero conserva el grupo con `members: []`; la zona también puede quedar vacía. | **Sí**, zona y grupo |
| Reanálisis automático, zona automática vaciada | Las asignaciones fijadas se respetan y el análisis vuelve a proponer la región: la zona automática **reaparece vacía en cada reanálisis**. | **Sí** |
| Reanálisis automático, zona manual vaciada | `applyAnalysis` conserva todas las zonas manuales, también las vacías. | **Sí** |
| Reanálisis automático, región que deja de proponerse | La zona desaparece y sus trazos pasan a la propuesta nueva, incluso los fijados. | No |
| Cambio de política | Las políticas ordenan los trazos que existen: no crean, eliminan ni usan zonas vacías. | Se mantiene lo que hubiera |
| Guardado y reapertura | `validate` acepta zonas sin trazos y grupos sin miembros; el `.trazo` los guarda y los restaura. | Se mantiene |
| Deshacer y rehacer | El historial guarda documentos completos: la zona vacía se recupera o vuelve a quedar vacía como cualquier otro cambio. | Se mantiene |
| Quitar una zona manual con «×» | Existe solo para zonas manuales y grupos. Deja sus trazos sin zona y marca el orden como pendiente. | No |

### Cómo se ven hoy en la interfaz

- En el panel **Zonas y grupos**, una zona vacía aparece como «Nombre · 0», con el botón de selección deshabilitado. Se puede renombrar y arrastrar.
- Una zona **automática** vacía no tiene botón para quitarla. Una zona **manual** o un grupo sí lo tienen.
- Con la política **Por objeto**, la lista de secuencia muestra un bloque plegable por cada zona, también «Nombre (0)».
- El desplegable **Zona principal** sigue ofreciendo la zona vacía como destino: se puede volver a llenar.
- Nada indica que una zona vacía sea distinta de las demás ni cuántas hay.

## 2. Tipos de entidad

| Tipo | Cómo se reconoce en el modelo | Observaciones |
|---|---|---|
| Zona automática | `manual: false`, identificador `zone-NNN`, con `path` y `bounds` del análisis | No es estable entre análisis: puede reaparecer o desaparecer. |
| Zona manual | `manual: true`, identificador `zone-user-N` | Sobrevive al reanálisis. |
| Grupo | Entrada de `groups[]` con `members[]` | Siempre es manual. |
| Vacía de forma transitoria | **No se distingue.** Es un estado intermedio de un documento válido: por ejemplo, vaciar una zona para volver a llenarla. | Cualquier limpieza automática la eliminaría antes de tiempo. |
| Vacía tras una reorganización terminada | **No se distingue.** El modelo no registra cuándo se da por terminado el trabajo. | Solo quien organiza lo sabe. |
| Reservada intencionalmente | **No se puede identificar.** No hay ningún campo que lo exprese. | Véase el apartado 4. |

La consecuencia es directa: el documento no contiene la información necesaria para que el programa decida por sí solo cuándo una entidad vacía sobra. Esa decisión tiene que ser de la persona o del agente que organiza.

## 3. Política propuesta

1. **Una acción explícita.** «Quitar zonas y grupos vacíos (N)», visible o habilitada solo cuando N > 0. Elimina todas las zonas sin trazos y todos los grupos sin miembros.
2. **Una entrada de historial.** Etiqueta «Quitar zonas y grupos vacíos». Deshacer restaura el documento anterior exacto; rehacer la vuelve a aplicar.
3. **Sin efectos fuera de lo eliminado.** No cambia trazos, secuencia, `manualOrder`, política ni estado del orden. El orden relativo de las zonas restantes se conserva.
4. **Nunca silenciosa.** No se ejecuta al guardar, al abrir un proyecto, al aplicar o actualizar una política, al reanalizar ni al exportar.
5. **Aviso, no bloqueo.** El recuento de entidades vacías puede mostrarse junto al panel y, si se desea, en el resumen previo a guardar o exportar, con la acción al lado. Guardar un proyecto con entidades vacías sigue siendo válido.
6. **Idempotente.** Con N = 0 no hace nada y no añade una entrada al historial.

### Qué conserva

Comprobado sobre copias con el validador D0/Df ([resultados](escenarios-entidades-vacias.json), sección `proposedCleanupInvariants`):

| Debe conservar | Fixture con zona y grupo vacíos | Maniquí (138 trazos, «Zona 7» vacía) | Cabra (166 trazos, sin vacías) |
|---|---|---|---|
| Todos los identificadores de trazos | Sí | Sí | Sí |
| Geometría y apariencia | Sí | Sí | Sí |
| Pertenencias restantes | Sí | Sí | Sí |
| Secuencia y `manualOrder` | Sin cambios | Sin cambios | Sin cambios |
| Orden relativo de las zonas no eliminadas | Sí | Sí | Sí |
| Validez de referencias | Sí | Sí | Sí |
| Política y estado del orden | Sin cambios | Sin cambios | Sin cambios |
| Resultado de aplicar Por objeto y Por pasadas, antes y después | Idéntico | Idéntico | Idéntico |
| Veredicto de documento | PASS | PASS | PASS |
| Aplicarla dos veces | Mismo resultado | Mismo resultado | Sin efecto |
| Deshacer | Restaura el documento | Restaura el documento | — |

En el maniquí pasa de 14 zonas a 13; en la cabra no cambia nada.

Que el resultado de las políticas sea idéntico explica por qué la limpieza **no debe marcar el orden como pendiente**: las zonas vacías no intervienen en el orden.

## 4. ¿Hace falta una reserva explícita?

**No, con la política propuesta.** Tres razones:

- No existen zonas recién creadas y vacías: crear una zona exige al menos un trazo. La condición «no eliminar una zona recién creada antes de que pueda recibir trazos» se cumple sin añadir nada.
- Una zona vaciada sigue disponible como destino hasta que alguien decide limpiar. Mientras tanto actúa como reserva de hecho.
- La limpieza es una decisión explícita y reversible. Quien quiera conservar una zona vacía no la ejecuta, o la deshace.

Una reserva solo sería necesaria si más adelante se quisiera una **limpieza automática**, por ejemplo al finalizar un encargo. En ese caso:

- Un campo opcional como `keep: true` es técnicamente viable en **zonas manuales y grupos**: `validate`, `moveZone` y `group` conservan los campos que no conocen (escenario E14).
- En **zonas automáticas no**: `applyAnalysis` las reconstruye a partir del resultado del análisis y el campo se pierde. Haría falta modificar `applyAnalysis`.

La recomendación es no introducir la reserva ahora y revisarla solo si se decide automatizar.

## 5. Implementación propuesta

Pendiente de autorización. Afecta a `EditorDocument` y a la interfaz, que este mandato no permite modificar.

**a) Función pura en `EditorDocument`.**

```
pruneEmpty(doc) → documento validado
  zonas  = las que tienen al menos un trazo con zone === id
  grupos = los que tienen al menos un miembro
  todo lo demás, igual
```

Unas seis líneas, con la misma forma que `ungroup` o `moveZone`. Devuelve un documento nuevo y validado, sin tocar `orderStale`.

**b) Acción en el panel Zonas y grupos.** Un botón junto a «Agrupar / Desagrupar», con el recuento. Llama a `change('Quitar zonas y grupos vacíos', E.pruneEmpty(doc))`, el mismo camino que usan las demás operaciones, de modo que el historial, el indicador de cambios y el redibujado funcionan sin código nuevo.

**c) Recuento.** `zonas vacías + grupos vacíos`, el mismo cálculo que ya hace el inspector de este mandato (`counts.emptyZones`, `counts.emptyGroups`) y que el validador informa como observación `entidades.vacias`.

**d) Dos decisiones separadas, que no forman parte de la acción:**

- **Reanálisis.** Mientras `applyAnalysis` siga recreando las zonas automáticas cuyos trazos están fijados en otra zona, una zona eliminada reaparecerá vacía al pulsar «Recalcular zonas». Se puede aceptar y volver a limpiar, o cambiar `applyAnalysis` para que no incorpore zonas automáticas que queden sin trazos. Lo segundo es más cómodo, pero cambia un comportamiento existente y oculta regiones del mapa de zonas.
- **Coherencia entre `ungroup` y `removeStrokes`.** El primero elimina los grupos que vacía; el segundo no. Igualarlos reduciría las entidades vacías de origen, pero también modifica un comportamiento existente. Con la acción explícita no es imprescindible.

### Para agentes

No se necesita una API nueva. Un agente detecta las entidades vacías con el inventario o con la observación del validador, y decide si las retira con la acción de la interfaz. Como la limpieza cambia la huella del documento, cualquier plan calculado sobre la huella anterior debe revisarse.

## 6. Riesgos

| Riesgo | Valoración | Mitigación |
|---|---|---|
| Eliminar una zona que se iba a volver a llenar | Posible si se limpia a mitad de una reorganización | Acción explícita y reversible; nunca automática |
| Perder el nombre dado a una zona vacía | Ocurre siempre que se elimina | Deshacer; mostrar en la confirmación o en el aviso qué nombres se eliminan |
| La zona automática reaparece al reanalizar | Seguro con el comportamiento actual | Decisión (d); mientras tanto, el recuento lo hace visible |
| Planes de un agente calculados antes de la limpieza | Los identificadores de zona eliminados dejan de existir | La huella cambia; el contrato del organizador ya exige trabajar sobre la huella vigente |
| Versiones guardadas dentro del proyecto | No se ven afectadas: cada versión conserva su propio documento | Ninguna necesaria |
| Proyectos antiguos | Se abren igual; la limpieza no es obligatoria | Ninguna necesaria |
| Desagrupar sigue afectando a grupos solapados | Comportamiento existente, ajeno a esta propuesta | Se registra en el backlog como observación |

## 7. Pruebas de aceptación propuestas

1. Elimina exactamente las zonas con 0 trazos y los grupos con 0 miembros, y nada más.
2. Con D0 = documento anterior y Df = documento limpio, todas las reglas de documento del validador dan `PASS`.
3. El orden relativo de las zonas restantes es el mismo.
4. `setOrderPolicy` con «objects» y con «passes» da la misma secuencia antes y después de limpiar.
5. `orderPolicy` y `orderStale` no cambian; no aparece el aviso de orden pendiente.
6. Es una única entrada de historial; deshacer restaura un documento igual campo por campo; rehacer la reaplica.
7. Sin entidades vacías no hace nada: no hay entrada de historial y la acción está deshabilitada u oculta.
8. Aplicada dos veces da el mismo resultado que una.
9. Tras limpiar, guardar y reabrir, el documento es válido y no contiene entidades vacías.
10. Guardar, abrir, aplicar o actualizar una política, reanalizar y exportar **no** eliminan entidades vacías: un documento con ellas pasa por esas operaciones sin perderlas.
11. Una zona vaciada y vuelta a llenar antes de limpiar conserva identificador, nombre y posición.
12. En la interfaz, el recuento coincide con el del inspector; la acción se alcanza con el teclado y anuncia su resultado; con Por objeto, la lista de secuencia deja de mostrar los bloques «(0)».
13. Caso real: en el proyecto del tutorial se elimina «Zona 7», quedan 13 zonas y los 138 trazos no cambian.
14. Si se adopta el cambio de reanálisis: «Recalcular zonas» no vuelve a crear zonas automáticas sin trazos, y las zonas no vacías conservan su nombre y su posición.

## 8. Límites de este análisis

- Los escenarios se ejecutaron con la versión fijada de `EditorDocument`. Si cambia, hay que repetirlos.
- La comprobación en la interfaz usó un proyecto y un navegador.
- No se pulsó «Recalcular zonas» en la interfaz, porque invoca el análisis del servidor; su efecto se describe a partir de `applyAnalysis` y de un resultado de análisis simulado.
- La función de limpieza que usa `escenarios.cjs` existe solo para comprobar los invariantes sobre copias. No forma parte del módulo ni del Studio.

## 9. Decisiones pendientes

1. Autorizar la acción explícita y la función `pruneEmpty` en `EditorDocument`.
2. Decidir si el reanálisis deja de recrear zonas automáticas vacías.
3. Decidir si `removeStrokes` debe eliminar los grupos que vacía, como ya hace `ungroup`.
4. Decidir si el recuento aparece también en el resumen previo a guardar o exportar.
