# Tutorial de Trazos: organizar y dibujar el maniquí magenta

Esta práctica recorre el espacio **Trazos** de Studio: seleccionar recorridos, revisar zonas, crear grupos, ordenar el dibujo y comprobar cómo lo dibuja la mano. Utilizaremos la misma figura de principio a fin.

Puedes [descargar la figura magenta](assets/tutorial-trazos/figura-magenta.png) para empezar desde cero o [abrir el proyecto de ejemplo](assets/tutorial-trazos/maniqui-ejemplo.trazo) desde **Archivo → Abrir proyecto** para explorar el resultado. El proyecto incluye las zonas, los grupos, una secuencia manual y dos versiones recuperables.

Las **20 capturas** proceden de una sesión real de Studio con esta imagen. Pulsa una captura para ampliarla. Con los ajustes usados aquí se obtuvieron **138 trazos y 13 zonas automáticas**; al crear una zona manual quedan 14 zonas. Estos números sirven para seguir la práctica, y pueden variar con otros ajustes o versiones del motor.

**La acción clave:** cuando estés conforme con las zonas y su orden, pulsa **Aplicar por objeto** en el panel del visor, o **Por objeto** en la barra derecha. Si después cambias zonas o pasadas con una política automática activa, aparecerá **Orden pendiente de actualizar** con el botón **Actualizar orden**. Proponer zonas, seleccionarlas o cambiarles el nombre no aplica por sí solo una nueva secuencia.

## 1. Preparar la figura

1. En **Archivo → Abrir imagen**, carga `figura-magenta.png`.
2. Entra en **Máscara**.
3. En **Selección de tinta**, elige **Tinta magenta (tonos)**.
4. Comprueba que aparecen las líneas de la cabeza, brazos, articulaciones, piernas y pies. En la máscara se muestran en negro.
5. Pulsa **Generar capas** y espera a que termine.

La ilustración original conserva sus líneas magenta. La máscara indica qué tinta se convierte en recorridos, y el SVG de este modo utiliza trazos negros. El blanco del interior de la figura no debe confundirse con un trazo.

[![Máscara del maniquí con Tinta magenta seleccionada y el botón Generar capas](assets/tutorial-trazos/01-mascara-magenta.png)](assets/tutorial-trazos/01-mascara-magenta.png)

*Selección de tinta magenta, antes de generar. El umbral no se utiliza en este modo.*

Para repetir las capturas, conserva los demás ajustes predeterminados. Si necesitas corregir tinta, consulta primero [la guía de Máscara](guia-studio.md#corregir-la-tinta-y-ordenar-el-dibujo). Completa esos retoques antes de organizar los trazos.

## 2. Entender la pantalla

Al terminar la generación, Studio abre **Trazos**. Encontrarás tres áreas:

| Área | Para qué sirve |
|---|---|
| **Visor central** | Consultar el dibujo, seleccionar recorridos y utilizar el lazo. |
| **Zonas y grupos**, dentro del visor | Proponer zonas, corregir pertenencias y crear o seleccionar conjuntos. Tiene desplazamiento propio. |
| **Secuencia de dibujo**, a la derecha | Elegir la política de orden y mover recorridos. Debajo aparecen el grosor y la dirección de la selección. |

[![Espacio Trazos con el maniquí en el centro, Zonas y grupos en el visor y la secuencia a la derecha](assets/tutorial-trazos/02-espacio-trazos.png)](assets/tutorial-trazos/02-espacio-trazos.png)

*Las zonas y la secuencia tienen listas separadas y pueden verse a la vez.*

El botón **×** cierra el panel del visor. **Zonas y grupos**, sobre el lienzo, lo vuelve a abrir. Cerrarlo no borra su contenido. La rueda sobre sus listas desplaza la lista; sobre el lienzo modifica el zoom. **Desplazar**, o **H**, permite mover el dibujo; **Ajustar** recupera el encuadre.

### Trazo, zona, grupo, colección y secuencia

| Concepto | Significado en esta figura | Regla |
|---|---|---|
| **Trazo** | Un recorrido que la mano seguirá: una curva de la cabeza o un detalle de una articulación. | Una línea visible puede estar formada por varios recorridos. Un recorrido también puede atravesar distintas partes de la figura. |
| **Zona** | Un conjunto principal, como la propuesta que contiene la cabeza. | Cada trazo tiene una zona principal o queda **Sin zona**. Asignarlo a otra cambia esa pertenencia. |
| **Grupo** | Una selección con nombre, como «Articulaciones». | Un trazo puede pertenecer a varios grupos, además de tener su zona principal. |
| **Colección** | **Silueta exterior** o **Microdetalles**. | Es un acceso a trazos con esa clasificación, no una zona adicional ni una instrucción de orden. |
| **Secuencia** | La lista de recorridos que dibujará la mano, de arriba abajo. | Cada trazo aparece una vez, aunque pertenezca a varios grupos. |

Un grupo puede contener trazos dispersos en la secuencia. Crear «Articulaciones» no reúne sus miembros en un bloque de dibujo: eso sucede cuando tú mueves la selección.

## 3. Proponer y revisar zonas

### Obtener la propuesta

1. Abre **Zonas y grupos**.
2. Pulsa **Proponer zonas**.
3. Activa **Ver zonas** para consultar el mapa de colores.
4. Recorre la lista. El número junto al nombre indica cuántos trazos contiene esa zona.

[![Propuesta inicial de trece zonas geométricas sobre el maniquí](assets/tutorial-trazos/03-zonas-propuestas.png)](assets/tutorial-trazos/03-zonas-propuestas.png)

*La propuesta distingue regiones de la figura. Los colores de consulta no recolorean la ilustración ni se exportan.*

Si los colores originales dificultan leer el mapa, desmarca **Mostrar capa de color**, junto a **Ver zonas**: el mapa permanece visible y solo se oculta el color de la ilustración en Trazos; al abrir Color o reproducir la animación se conserva el color normal, sin modificar el proyecto ni las exportaciones.

El programa analiza formas, contención y colores; no reconoce nombres anatómicos. Por eso aparecen «Zona 1», «Zona 2»… y algunas zonas pueden incluir partes que tú preferirías separar. Un trazo que atraviesa varias regiones se asigna completo a la región predominante, sin dividir su geometría.

### Seleccionar y comprobar una zona

Pulsa **Zona 1**. En esta referencia contiene 14 recorridos de la cabeza. Los miembros se resaltan en lila y sus filas quedan seleccionadas en la secuencia. Mira el dibujo completo para comprobar qué se ha incluido.

[![Zona 1 seleccionada: sus catorce trazos se resaltan en la cabeza y en la secuencia](assets/tutorial-trazos/04-seleccionar-zona.png)](assets/tutorial-trazos/04-seleccionar-zona.png)

*Seleccionar sirve para inspeccionar y editar un conjunto; no cambia su posición en la secuencia.*

En las filas de zonas y grupos:

- **Clic:** sustituye la selección por los miembros de esa fila.
- **Mayús + clic:** añade sus miembros a la selección.
- **Alt + clic:** resta sus miembros.
- **Quitar selección:** deja de resaltar los recorridos, sin borrarlos.

### Cambiar el nombre

Pulsa el **lápiz** de Zona 1, escribe **Cabeza** y confirma el cuadro. En la interfaz actual el botón de confirmación del cuadro de nombres se muestra como **Crear grupo**, también al renombrar una zona.

[![La primera zona se llama Cabeza y mantiene los mismos catorce recorridos](assets/tutorial-trazos/05-zona-renombrada.png)](assets/tutorial-trazos/05-zona-renombrada.png)

*Cambiar el nombre ayuda a reconocer una zona; no cambia sus trazos ni su orden.*

### Qué significan las colecciones

**Silueta exterior** selecciona recorridos clasificados cerca del borde exterior. Puede omitir un recorrido que combine borde e interior: no garantiza una silueta cerrada perfecta.

**Microdetalles** reúne recorridos considerados cortos y finos. Es una selección para revisar o dibujar con otra prioridad. No se eliminan automáticamente. En esta figura, algunos centros pequeños de articulaciones pueden simplificarse al generar; compara el resultado con el original si su forma es importante.

La colección no crea esas líneas: identifica recorridos que ya existen. Algunos son fragmentos prescindibles y otros son detalles intencionados. La interfaz actual permite seleccionarlos y cambiar su pasada, grosor o dirección; no ofrece un botón para borrar selectivamente los miembros de esta colección. **Eliminar trazos cortos**, en Ajustes de generación, es un filtro diferente: actúa por longitud al regenerar y puede suprimir detalles útiles. Si lo pruebas, guarda antes una versión; no lo confundas con eliminar solo los microdetalles seleccionados.

## 4. Corregir zonas con el lazo

Vamos a crear una zona para la **mano y muñeca del lado derecho de la pantalla**. Las referencias a izquierda y derecha de este tutorial siempre describen la pantalla.

1. Cierra el panel con **×** para despejar el dibujo.
2. Activa **Lazo**, en la barra del visor, o pulsa **L** con el foco en el lienzo.
3. Mantén **Reemplazar** y **Mayor parte dentro**.
4. Rodea la mano y la muñeca y suelta el puntero. El lazo se cierra automáticamente.

[![Lazo en curso alrededor de la mano y muñeca derechas del maniquí](assets/tutorial-trazos/06-lazo-mano.png)](assets/tutorial-trazos/06-lazo-mano.png)

*Mientras dibujas el lazo se muestra una selección provisional. Esc cancela el gesto.*

Los dos criterios hacen cosas distintas:

| Criterio | Cuándo selecciona un recorrido |
|---|---|
| **Mayor parte dentro** | Más de la mitad de su longitud queda dentro del lazo. Es el punto de partida recomendado. |
| **Cualquier parte dentro** | Alguna parte toca o entra en el lazo. Es útil para recorridos largos, pero puede incluir más de lo esperado. |

Siempre se selecciona el recorrido entero. El lazo no corta una línea por donde pasa. Usa **Añadir** para ampliar la selección y **Restar** para corregirla; también puedes mantener **Mayús** o **Alt** durante el gesto. Para retoques individuales, activa **Seleccionar**, o **V**, y usa Mayús + clic sobre un recorrido para añadirlo o quitarlo.

### Crear una zona o reasignar a una existente

En la práctica se seleccionaron **7 trazos**. Revisa tu selección antes de continuar: una forma de lazo ligeramente distinta puede producir otro resultado.

1. Vuelve a abrir **Zonas y grupos**.
2. Pulsa **Zona nueva**.
3. Escribe **Mano y muñeca** y confirma el cuadro.
4. Comprueba el selector **Zona principal**, en la parte inferior del panel.

[![Nueva zona manual Mano y muñeca con siete trazos y su pertenencia visible en el panel](assets/tutorial-trazos/07-zona-manual.png)](assets/tutorial-trazos/07-zona-manual.png)

*Los recorridos seleccionados pasan a esta zona principal. Siguen existiendo los mismos 138 trazos.*

Si la zona de destino ya existe, elígela directamente en **Zona principal**. **Varias zonas** significa que la selección contiene recorridos con pertenencias diferentes.

La corrección cambia qué trazos pertenecen a cada zona; el mapa de colores sigue representando las regiones de la propuesta automática. Comprueba las pertenencias mediante el resaltado de la selección. Una zona creada a mano no dibuja una nueva región coloreada.

Una zona automática puede quedar con **0 trazos** después de reasignar sus miembros. En este ejemplo ocurre con Zona 7. No se ha perdido tinta: sus recorridos están en otra zona. La **×** de una zona manual elimina ese conjunto, no sus trazos; sus miembros quedan Sin zona. Las zonas automáticas no tienen ese botón.

**Recalcular zonas** conserva las correcciones manuales y el orden de las zonas existentes mientras trabajes con el mismo resultado. Elegir **Sin zona** libera la pertenencia manual y permite que un análisis posterior vuelva a asignarla.

## 5. Crear grupos y entender el solapamiento

### Grupo «Articulaciones»

Crearemos un grupo con los pequeños recorridos centrales de **los dos codos y las dos rodillas**.

1. Cierra el panel y activa el lazo.
2. Rodea el centro de un codo con **Reemplazar**.
3. Mantén **Mayús** y rodea el centro del otro codo.
4. Sigue añadiendo los centros de las dos rodillas.
5. Abre el panel y pulsa **Agrupar**.
6. Escribe **Articulaciones** y confirma.

[![Grupo Articulaciones con cuatro recorridos seleccionados en codos y rodillas](assets/tutorial-trazos/08-grupo-articulaciones.png)](assets/tutorial-trazos/08-grupo-articulaciones.png)

*El grupo contiene cuatro trazos de zonas diferentes. «Varias zonas» es correcto en este caso.*

### Grupo «Rodillas»

Haz una nueva selección con los dos centros de las rodillas. Pulsa **Agrupar** y llámala **Rodillas**.

[![Grupos Articulaciones de cuatro miembros y Rodillas de dos miembros, con las rodillas seleccionadas](assets/tutorial-trazos/09-grupos-solapados.png)](assets/tutorial-trazos/09-grupos-solapados.png)

*Los dos trazos de Rodillas también pertenecen a Articulaciones. No se han duplicado.*

Un grupo es útil para seleccionar, mover, invertir o cambiar el grosor de una selección habitual. **Por objeto** utiliza las **zonas principales**, no los grupos manuales. Si quieres que un conjunto tenga un bloque propio bajo esa política, asígnale una zona principal.

Para modificar los conjuntos:

| Acción | Resultado |
|---|---|
| Lápiz de un grupo | Cambia su nombre. |
| **×** de un grupo | Elimina el grupo completo y conserva sus recorridos. |
| Seleccionar trazos y pulsar **Desagrupar** | Quita esos trazos de todos los grupos manuales a los que pertenezcan. Los demás miembros permanecen. |

Por ejemplo, desagrupar las dos rodillas las retira tanto de Articulaciones como de Rodillas. No cambia sus zonas principales ni borra líneas. Puedes deshacer esa operación.

## 6. Ordenar zonas y aplicar la propuesta

### Mover las zonas en su lista

Las zonas tienen un asa de puntos **⠿** a la izquierda. Arrastra una fila desde el asa hasta otra zona. La marca lila indica si se insertará antes o después de la fila de destino. Para usar el teclado, enfoca el nombre de una zona y pulsa **Alt + ↑** o **Alt + ↓**.

Prueba a mover **Zona 2** por encima de **Cabeza**:

[![Zona 2 colocada antes de Cabeza en la lista del visor, mientras la secuencia manual permanece igual](assets/tutorial-trazos/18-reordenar-zonas.png)](assets/tutorial-trazos/18-reordenar-zonas.png)

*Cambió el orden de las zonas. Los nombres se conservan y la secuencia todavía no ha cambiado.*

Puedes ordenar tanto las zonas automáticas como las creadas a mano. El arrastre no cambia sus miembros ni sus colores. El orden se guarda en el proyecto y puede deshacerse.

Para continuar con el ejemplo, devuelve **Cabeza** al primer lugar, o deshaz la prueba. Ahora elige cómo convertir esa organización en una secuencia.

### Por objeto: terminar una zona antes de la siguiente

Cuando estás en Manual, el panel del visor muestra **Estás usando orden manual** y el botón **Aplicar por objeto**. Púlsalo, o elige **Por objeto** encima de la secuencia de la derecha. No hace falta seleccionar todas las zonas.

[![Política Por objeto aplicada: la secuencia comienza con los recorridos de Cabeza](assets/tutorial-trazos/10-orden-por-objeto.png)](assets/tutorial-trazos/10-orden-por-objeto.png)

*Cabeza está primero en la lista de zonas y sus recorridos aparecen al principio de la secuencia.*

Studio sigue el orden de las zonas de arriba abajo. Dentro de cada una coloca principales, interiores/detalles y microdetalles, y utiliza la proximidad para ordenar recorridos dentro de esos bloques. Los trazos Sin zona se colocan después de las zonas definidas.

Si prefieres empezar por la mano, mueve **Mano y muñeca** al principio y pulsa **Actualizar orden** en el aviso que aparece. Cambiar el nombre de una zona no establece su prioridad ni genera un aviso de orden pendiente.

### Corregir una pasada y volver a aplicar

Con **Por objeto** activo, selecciona el grupo **Rodillas** y elige **Principal** en **Pasada**, al pie del panel del visor:

[![Las rodillas se clasifican como Principal y aparece el aviso para volver a aplicar el orden](assets/tutorial-trazos/11a-cambiar-pasada.png)](assets/tutorial-trazos/11a-cambiar-pasada.png)

*«Orden pendiente de actualizar» explica que la secuencia conserva el orden anterior y ofrece una acción directa.*

Cambiar Pasada modifica la prioridad, no el grosor. Cuando reasignas zonas, cambias pasadas o reordenas zonas con una política automática aplicada, aparece el aviso **Orden pendiente de actualizar**. Pulsa **Actualizar orden**: utiliza la política activa, **Por objeto** o **Por pasadas**, y el aviso desaparece al aplicarla. También puedes elegir otra política en la barra derecha.

El aviso permanece mientras haya cambios pendientes. Si cierras el panel, el botón sobre el lienzo indica **Zonas y grupos · Pendiente** y la política activa queda marcada. Vuelve a abrir el panel para actualizar. Al deshacer una actualización, el aviso reaparece si recuperas cambios todavía sin aplicar. Guardar y abrir el proyecto también conserva ese estado.

### Por pasadas: trabajar por nivel de detalle

Pulsa **Por pasadas** para comparar:

[![Política Por pasadas aplicada al mismo maniquí, con otro orden de recorridos](assets/tutorial-trazos/11-orden-por-pasadas.png)](assets/tutorial-trazos/11-orden-por-pasadas.png)

*La figura conserva sus líneas. Lo que cambia es cuándo se dibuja cada una.*

Esta política dibuja primero los **principales de todas las zonas**, después los **interiores y detalles**, y finalmente los **microdetalles**. Dentro de cada pasada también respeta el orden de zonas.

### Manual: recuperar tu secuencia

**Manual** recupera el último orden manual. Cambiar entre las políticas automáticas no lo sustituye. Si después mueves recorridos con Subir/Bajar o arrastrándolos, esa nueva secuencia pasa a ser tu orden manual.

## 7. Ajustar la secuencia a mano

La lista derecha se lee de arriba abajo. Una fila como **001 Trazo 0021** significa que el recorrido identificado como 0021 se dibujará en la posición 001. El identificador del trazo no es su posición actual.

Para empezar dibujando las cuatro articulaciones del ejemplo:

1. Pulsa **Manual**.
2. En el visor, selecciona el grupo **Articulaciones**.
3. Usa **Subir** hasta situar sus cuatro filas al principio.

[![Los cuatro miembros de Articulaciones ocupan las primeras posiciones de la secuencia manual](assets/tutorial-trazos/12-orden-manual-grupo.png)](assets/tutorial-trazos/12-orden-manual-grupo.png)

*El grupo mantiene sus miembros y Rodillas sigue conteniendo los mismos dos trazos.*

También puedes arrastrar una fila de la secuencia y soltarla sobre otra: la selección se coloca antes de la fila de destino. Si arrastras una fila seleccionada con otros recorridos seleccionados, se mueve la selección completa, conservando su orden relativo. Si arrastras una fila que no está seleccionada, se mueve ese recorrido.

Mover varios recorridos dispersos los reúne en el destino. Puedes mover un miembro individual de un grupo sin desagruparlo; su pertenencia se conserva. Para seleccionar varios recorridos individuales, usa **Mayús + clic** sobre sus filas o sobre el dibujo.

Los botones **Subir / Bajar** son útiles para ajustes pequeños y selecciones múltiples. Las flechas ↑/↓ también reordenan cuando el foco está en el contexto de la secuencia; dentro del panel de zonas no cambian el orden de los trazos. Si la lista es muy larga, tiene desplazamiento propio y puede ofrecer **Mostrar más trazos**.

## 8. Cambiar grosor y dirección

1. Activa **Seleccionar**, o **V** con el foco en el lienzo.
2. Selecciona un recorrido del contorno de la cabeza, o su fila en la secuencia.
3. En las propiedades de la derecha, cambia **Grosor del trazo**, por ejemplo a **4 px**.
4. Pulsa **Invertir dirección** para probar el sentido contrario.

[![Un recorrido de la cabeza seleccionado, con grosor de 4 px y la opción Invertir dirección](assets/tutorial-trazos/13-propiedades-trazo.png)](assets/tutorial-trazos/13-propiedades-trazo.png)

*El punto marca el inicio y la flecha indica el sentido del recorrido.*

Cambiar el grosor conserva el camino central; invertirlo conserva su forma y cambia el extremo por el que comienza la mano. Con varios trazos seleccionados, ambas operaciones se aplican a toda la selección. **Varios** en el campo de grosor indica que sus anchuras son distintas.

En la práctica deshacemos estas dos pruebas antes de guardar el ejemplo. No necesitas **Actualizar trazado** para aplicar cambios manuales de orden, grosor o dirección. Studio no ofrece aquí división/unión de caminos ni edición libre de nodos; para retoque fino puedes exportar el SVG para Inkscape.

## 9. Revisar cómo se dibuja

Pulsa **Reproducir**, al pie del visor. Observa el inicio y las transiciones entre zonas o conjuntos. Mueve **Avance** para detenerte en una posición del dibujo; puede quedar un trazo parcialmente dibujado.

[![Reproducción detenida con Avance: aparecen primero las articulaciones y después parte del resto de la figura](assets/tutorial-trazos/14-revisar-animacion.png)](assets/tutorial-trazos/14-revisar-animacion.png)

*La vista parcial permite comprobar el orden manual. Puedes mostrar u ocultar la mano con su casilla.*

El avance se distribuye por la longitud de los recorridos: no representa directamente el porcentaje de filas terminadas. **Al terminar la reproducción, Studio vuelve automáticamente al lienzo de edición**, conservando zonas, selección, orden, herramienta y encuadre. Si quieres regresar antes, pulsa **Trazos**. Si has utilizado Avance, la reproducción queda pausada en esa posición hasta que vuelvas a editar o la reinicies.

[![Regreso automático a la edición tras reproducir, con Articulaciones todavía seleccionado](assets/tutorial-trazos/19-regreso-automatico.png)](assets/tutorial-trazos/19-regreso-automatico.png)

*Al finalizar puedes continuar organizando la misma selección. No hace falta pasar por Color para recuperar el lienzo.*

El botón **Exportar animación** permite preparar una vista previa; no es necesario exportar un vídeo para comprobar la secuencia.

Este panel no asigna una duración individual a cada trazo. La reproducción de Studio es una comprobación local; para el resultado final en VideoScribe, revisa también la importación en tu versión.

## 10. Deshacer, guardar versiones y continuar otro día

**Deshacer / Rehacer** permite recuperar hasta 60 acciones manuales durante la sesión, incluidos grupos, pertenencias y movimientos de zonas o trazos. Seleccionar y cerrar paneles no añade acciones. Abrir un proyecto o recuperar una versión inicia un historial nuevo.

Antes de experimentar con otro orden, abre **Versiones** y pulsa **Guardar versión actual**:

[![Diálogo Versiones con dos resultados guardados durante la práctica](assets/tutorial-trazos/15-versiones.png)](assets/tutorial-trazos/15-versiones.png)

*El ejemplo conserva una versión anterior a las políticas y otra con la secuencia manual final.*

Puedes conservar hasta cinco versiones con resultado, correcciones, organización y ajustes. Al pulsar una versión de la lista se recupera ese estado. Usa una versión para volver a una etapa completa y Deshacer para retroceder acciones recientes.

Para guardar todo en disco, usa **Archivo → Guardar proyecto**:

El archivo utiliza el **nombre del proyecto de la cabecera**, seguido de `.trazo`. Si lo llamas «Estudio de articulaciones», se descarga como `Estudio de articulaciones.trazo`, tanto antes como después de generar capas. Los caracteres que no admite el nombre del archivo se sustituyen por guiones. El nombre de la imagen original se conserva dentro del proyecto.

[![Menú Archivo con Abrir imagen, Abrir proyecto y Guardar proyecto](assets/tutorial-trazos/17-guardar-proyecto.png)](assets/tutorial-trazos/17-guardar-proyecto.png)

El `.trazo` incluye la imagen, las capas generadas, zonas y su orden, grupos, pasadas, secuencia manual y versiones. Vuelve a abrirlo con **Archivo → Abrir proyecto**. [El proyecto preparado de esta práctica](assets/tutorial-trazos/maniqui-ejemplo.trazo) conserva los cuatro recorridos de Articulaciones al principio.

Si cambias Máscara o ajustes de generación, termina esas correcciones y actualiza el trazado antes de volver a proponer zonas. **Actualizar trazado** reconstruye los recorridos y su organización parte de un resultado nuevo; la versión anterior permite recuperar el trabajo previo. No lo pulses para confirmar una ordenación manual que ya te gusta.

## 11. Exportar el resultado correcto

[![Menú Exportar con SVG editado, ZIP editado, SVG para Inkscape y vista previa](assets/tutorial-trazos/16-exportar.png)](assets/tutorial-trazos/16-exportar.png)

| Opción | Qué obtienes |
|---|---|
| **Trazos editados · SVG** | Los recorridos con el orden, grosor y dirección actuales. |
| **Resultado editado · ZIP** | Los trazos editados junto con las capas disponibles; incluye las ediciones de color cuando existen. |
| **SVG para Inkscape** | Un SVG de trazos para retoque externo. Descarga el archivo; no abre Inkscape ni reimporta sus cambios. |
| **Vista previa · GIF / MP4** | Una animación para revisar o compartir. Consulta sus opciones en [la guía de exportación](guia-studio.md#exportar-una-vista-previa). |
| **Exportar capas originales** | El resultado del motor, anterior a las ediciones manuales. |

Para utilizar la secuencia que has preparado, elige una de las **exportaciones editadas**. Los conjuntos editables de Studio se conservan en el `.trazo`; el SVG utiliza la secuencia de caminos y no sustituye al proyecto para continuar organizando zonas y grupos.

Consulta [Importar capas en VideoScribe](videoscribe.md) para comprobar escala, alineación y animación en el destino.

## 12. Atajos y dudas frecuentes

| Atajo | Acción |
|---|---|
| **V** | Herramienta Seleccionar. |
| **L** | Lazo, dentro de Trazos. |
| **H** | Desplazar el dibujo. |
| **Espacio** | Desplazamiento temporal desde el lienzo; cancela un lazo en curso. |
| **Esc** | Cancelar un lazo en curso. |
| **Mayús / Alt durante el lazo** | Añadir / restar recorridos. |
| **Alt + ↑/↓ sobre el nombre de una zona** | Mover esa zona en su lista. |
| **↑/↓ en el contexto de la secuencia** | Mover los trazos seleccionados. |
| **Ctrl+Z** | Deshacer. |
| **Ctrl+Mayús+Z / Ctrl+Y** | Rehacer. |

Los atajos de herramienta no actúan mientras escribes en un campo o tienes abierto un diálogo. Puedes utilizar siempre sus botones.

**Las zonas están bien, pero la mano sigue dibujando como antes.** Usa **Aplicar por objeto** si estás en Manual. Si aparece **Orden pendiente de actualizar**, pulsa **Actualizar orden**. La vista previa utiliza la secuencia aplicada hasta que confirmas esos cambios.

**He movido un grupo y ahora está activo Manual.** Es lo esperado: el movimiento de recorridos establece una secuencia manual. Volver a aplicar una política calcula otra secuencia a partir de zonas y pasadas.

**Tengo Articulaciones y Rodillas; Por objeto no dibuja esos grupos en bloques.** Esa política sigue zonas principales. Selecciona un grupo y muévelo manualmente, o utiliza una zona principal para ese bloque de dibujo.

**El lazo selecciona una línea que sale de la parte rodeada.** El recorrido se selecciona entero. Revisa el criterio Mayor parte dentro/Cualquier parte dentro y quita los recorridos que no quieras incluir.

**No encuentro mi grupo o una propiedad.** Desplaza la lista del panel Zonas y grupos. Zona principal y Pasada aparecen cuando hay una selección; grosor y dirección están en la barra derecha. En pantallas pequeñas también puedes desplazar el contenido del panel.

**Proponer/Recalcular zonas está deshabilitado.** Comprueba que existen capas generadas, que no hay un proceso activo y que no quedan cambios pendientes de máscara o generación. Si abres un proyecto antiguo sin la máscara necesaria para el análisis, guarda una versión y regenera primero.

**El color suave de una región no cambió al reasignar sus trazos.** Ese mapa corresponde a la propuesta geométrica. La pertenencia actual se comprueba seleccionando la zona y mirando sus recorridos resaltados.

**Quiero terminar con el mismo resultado que el ejemplo.** Debes conservar 138 recorridos, una zona Cabeza, una zona manual Mano y muñeca, Articulaciones con cuatro miembros y Rodillas con dos, y los cuatro miembros de Articulaciones en las primeras filas. Los conteos concretos pueden cambiar con los ajustes; lo esencial es conservar los recorridos y comprender qué modifica cada operación.
