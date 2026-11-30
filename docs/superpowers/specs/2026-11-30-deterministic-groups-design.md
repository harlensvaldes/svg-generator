# Zonas, grupos independientes, políticas de orden y lazo

## Autorización y alcance

El usuario autoriza planificar e implementar sin consultas rutinarias. Se trabaja
en `.worktrees/deterministic-groups`, rama `feat/deterministic-groups`, desde
`d10299a`. Main, el worktree anterior y los originales de las 15 referencias se
preservan. No se realiza merge ni publicación. Las decisiones siguientes son
decisiones de implementación, revisables con resultados concretos.

## Modelo acordado

- Un trazo conserva su identidad y geometría completa; no se parte ni se fusiona.
- Tiene como máximo una zona principal, asignada por longitud predominante.
- Las zonas tienen nombres genéricos editables. Las colecciones Silueta exterior
  y Microdetalles pueden solaparse con ellas y con grupos manuales.
- Agrupar, desagrupar, renombrar o asignar zona no modifica la secuencia.
- La secuencia contiene cada trazo exactamente una vez. Se conserva el último
  orden manual al alternar entre Por objeto, Por pasadas y Manual.
- Deshacer/rehacer, versiones, proyectos y exportaciones usan el mismo documento.

## Documento y compatibilidad

Documento versión 2: `strokes` sigue siendo la secuencia ordenada de registros,
pero las pertenencias son referencias independientes. `groups` contiene conjuntos
`{id,name,members}`; `zones` contiene `{id,name,manual}`; cada trazo añade `zone`,
`zonePinned`, `pass` (main/detail/micro) y `exterior`. `outer` conserva su significado
de estilo original. `manualOrder` guarda identificadores, `orderPolicy` la política
y `orderStale` indica que cambió una clasificación después de aplicar una política.
No se duplica la geometría para representar pertenencias.

La migración desde versión 1 conserva geometría, orden, grupos, máscara y versiones;
convierte `stroke.group` en conjuntos. El contenedor de proyecto y editor sigue
aceptando su versión 1. Los documentos se validan antes de sustituir la sesión.

## Detección determinista

Se analiza el resultado vigente y su máscara generada. El navegador muestrea las
curvas reales en coordenadas del original (paso aproximado 2 px, máximo 2048 muestras
por trazo, 500000 muestras totales). Python recibe puntos, grosor e identidad,
valida tamaños/datos y devuelve asignaciones, zonas y contornos de visualización.

El análisis se limita a una cuadrícula de lado máximo 320. La silueta se obtiene
cerrando discontinuidades pequeñas y rellenando contornos; las concavidades y
estrechamientos guían semillas separadas espacialmente. Watershed combina distancia
al exterior con barreras de tinta y gradientes de color. Las semillas se ordenan
explícitamente, se limitan a 32 y se unen zonas diminutas a vecinos próximos.
El color apoya límites, no crea una zona por cada tono ni recinto cerrado.

La zona de un trazo se decide por longitud muestreada; empates por identificador de
zona. La silueta exterior requiere predominio cerca del límite de la figura.
Microdetalle combina longitud corta Y grosor fino respecto al dibujo; los fragmentos
de unión no se filtran automáticamente. Los umbrales se calibran con las 15
referencias y quedan versionados en el módulo, sin parámetros aleatorios.

No se promete reconocer cabeza, corona o mesa. Las zonas son una propuesta
geométrica corregible. Reanalizar conserva grupos manuales, nombres existentes y
asignaciones fijadas a zonas todavía válidas. Las zonas manuales permanecen.

## Orden

Por objeto: zona → pasada → proximidad dentro del bloque. Por pasadas: pasada → zona
→ proximidad. La proximidad usa los extremos existentes, con desempate por ID; no
invierte direcciones ni cambia curvas. Un movimiento manual actualiza Manual.
Una reclasificación conserva la secuencia y marca la política automática pendiente
de reaplicar, conservando el orden manual anterior.

## Lazo e interfaz

Se conserva el lienzo central y la lista vertical derecha. El inspector de Trazos
tiene vistas Grupos y Secuencia, y botones Manual / Por objeto / Por pasadas.
Grupos muestra zonas, colecciones y conjuntos manuales con selección, nombres y
asignación de la selección. Una superposición opcional permite inspeccionar zonas.

Lazo (L) solo en Trazos: gesto libre, cierre automático, resaltado provisional,
Reemplazar / Añadir / Restar (también Mayús / Alt). Criterio predeterminado: más del
50 % de longitud dentro. Tocado incluye intersecciones y contacto con el límite.
Se usa longitud de segmentos, no cantidad de vértices. Funciona con curvas, zoom,
desplazamiento y entradas táctiles. Escape/cancelación restaura la selección previa;
un segundo puntero no sustituye el gesto. Seleccionar no añade historial ni cambia
el orden; agrupar y asignar zona son acciones reversibles.

## Pruebas y límites

Actualización de interfaz solicitada tras la implementación: **Zonas y grupos**
pasa a un panel plegable dentro del visor, con listado y operaciones de pertenencia,
creación y nombres. La **Secuencia de dibujo**, sus políticas y las propiedades
del trazo permanecen a la derecha. Ambas listas se muestran simultáneamente.
El panel del visor tiene desplazamiento propio, se puede cerrar/reabrir y no
participa en el zoom, desplazamiento, exportación ni orden de los trazos.

Pruebas sintéticas fijan migración, solapamientos, integridad del orden, restauración
manual, clasificación y lazo con curvas/segmentos desiguales/concavidades/contactos.
Las 15 referencias se copian verificando hashes a la evidencia local del nuevo
worktree y se prueban sin modificar originales. Se registran zonas, microdetalles,
repetibilidad, cobertura completa de IDs y límites geométricos. La calidad de las
zonas se inspecciona visualmente; un conteo no acredita interpretación semántica.

Se reutilizan NumPy/SciPy/Pillow/scikit-image, sin dependencias nuevas. Base técnica:
https://scikit-image.org/docs/stable/auto_examples/segmentation/plot_watershed.html
