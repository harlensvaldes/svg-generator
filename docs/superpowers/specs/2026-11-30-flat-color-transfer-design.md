# Transferencia determinista de colores planos

**Estado:** implementación funcional en `feat/flat-color-transfer`; pruebas y límites observados en el [registro de progreso](../plans/2026-11-30-flat-color-transfer-progress.md).
**Fecha:** 2026-11-30.
**Base de código revisada:** `a4498c8b7501d6e2d2602fa4e2aab2cdb33b8924`.
**Plan de ejecución:** [tareas y comprobaciones](../plans/2026-11-30-flat-color-transfer.md).

## Intención acordada

El usuario aporta dos imágenes: un boceto con tinta magenta e interiores
blancos y una referencia cromática del mismo dibujo. TrazoStudio propone
rellenos planos sobre la geometría del boceto, permite corregir la propuesta
y conserva la tinta original. Este primer hito funciona sin agentes, modelos
generativos, servicios externos ni selección de estilos.

Las imágenes de `experiments/boceto-a-color/` son contexto aportado por el
usuario. No representan resultados certificados, una paleta obligatoria ni
autorización para implementar acabados pictóricos o realistas. El par inicial
de referencia será `boceto.png` y `boceto-color.png`; ambas imágenes tienen
1254 × 1254 píxeles. Que compartan dimensiones no demuestra alineación exacta.

## Punto de partida verificado

- `svg_generator/image.py`: `prepare_image()` conserva RGBA y detecta tinta;
  `magenta_ink_mask()` exige diferencias rojo-verde y azul-verde de al menos
  20. Sirve para trazado; no protege por sí solo todos los bordes débiles.
- `svg_generator/color_regions.py`: `color_layer()` extrae y simplifica color
  ya existente en una imagen. No establece correspondencias entre dos imágenes.
- `svg_generator/mask_color.py`: `edited_color_selection()` reconstruye tinta
  borrada mediante colores vecinos. No es un motor de transferencia.
- `svg_generator/grouping.py`: sus zonas sirven para organizar recorridos.
  Las nuevas regiones de relleno tendrán identidad y estado independientes.
- `studio/static/app.js`: el proyecto es JSON `.trazo` versión 1, con límite
  de 128 MB. El documento interno del editor tiene su propia versión.
  El contenedor ZIP de proyecto v2 continúa siendo una propuesta independiente.
- Studio limita cada carga actual a 12 MiB. Python 3.12, Pillow, NumPy,
  SciPy y scikit-image ya están disponibles; no hacen falta dependencias nuevas.

## Enfoques considerados

| Enfoque | Consecuencia | Decisión para este hito |
|---|---|---|
| Pedir al generador una imagen final inmutable | No garantiza igualdad de los píxeles de tinta | Excluido |
| Copiar el raster de referencia alineado | Introduce sus líneas, sombras y texturas | Excluido |
| Segmentar el boceto y asignar colores representativos de la referencia | Produce rellenos planos revisables y una composición comprobable | Elegido |

La elección de dos entradas y colores planos viene de la conversación. Los
umbrales, interfaces y límites específicos siguientes son decisiones técnicas
propuestas por el autor del plan; aún necesitan validación durante la ejecución.

## Contrato de entrada y protección

1. Aceptar PNG y JPEG decodificables. Límite por entrada: 12 MiB y
   4 000 000 píxeles para esta función. Rechazar excesos antes de crear mapas;
   nunca reducir ni deformar el boceto para sortear el límite.
2. Primera versión: boceto opaco, con fondo/interiores blancos o casi blancos
   y tinta magenta. Ante transparencia o ausencia de magenta, explicar el
   requisito y conservar la sesión. Las otras funciones de Studio mantienen
   sus formatos y límites actuales. La referencia puede tener transparencia,
   compuesta sobre blanco únicamente para el análisis de sus colores.
3. Guardar intactos los bytes de ambas entradas y sus SHA-256. La geometría
   canónica será la de `decode_rgba()` existente, sin una segunda orientación,
   recorte o transformación del boceto.
4. Separar tres máscaras: tinta para topología, protección inmutable y
   superficies autorizadas para relleno. No reutilizar la máscara editable
   de trazado como permiso para modificar el boceto.
5. Protección conservadora inicial: todo píxel con `R > G` y `B > G`, sin
   umbral mínimo de croma, queda protegido. Esto incluye tinta rellena y
   bordes magenta muy débiles. También quedan fuera del permiso de escritura
   los píxeles ajenos al blanco: `min(R,G,B) < 240` o `max(R,G,B)-min(R,G,B) > 8`.
   Los bloqueos del usuario solo añaden protección; nunca pueden quitarla.
6. Un píxel solo es editable si pertenece a una región autorizada, su alfa es
   255, cumple el blanco permitido y no está protegido. Fuera de ese permiso,
   la igualdad RGBA debe ser exacta. La referencia no amplía este permiso.
7. Los límites 240/8 y la política conservadora deben aparecer en el informe
   del algoritmo versionado. No eliminar ruido, aclarar tinta ni relajar la
   protección silenciosamente para mejorar una captura.

La conservación exacta de píxeles suavizados sobre blanco puede dejar halos
claros al poner un relleno oscuro. Asimismo, el ruido magenta tenue que ya
exista en el original puede quedar visible. Conservarlo tiene prioridad en este
hito: el resultado debe mostrar esta limitación, no prometer simultáneamente
inmutabilidad y bordes reconstruidos. Cambiar esa política requeriría un diseño
explícito posterior.

## Regiones de relleno

- Proponer componentes con conectividad 4 a resolución original, usando la
  tinta topológica del boceto como barrera. No cerrar huecos automáticamente.
- Excluir el componente que toca el borde del lienzo como exterior. Un fondo
  encerrado por un marco sí es una región; el usuario puede bloquearlo.
- Conservar también componentes diminutos. Mostrar los de menos de 25 píxeles
  en una sección plegada, sin borrarlos ni confundirlos con microtrazos.
- Numerar por primer píxel en orden de lectura: `r000001`, `r000002`, etc.
  El mismo boceto y opciones de topología producen el mismo mapa e IDs.
  Cambiar únicamente la referencia o la paleta no cambia esos IDs.
- Un `segmentation_hash` identifica el boceto, la versión del algoritmo y las
  barreras. No prometer IDs estables después de modificar la topología.
- Límite de 65 535 regiones; si se supera, rechazar el análisis con explicación
  y conservar la sesión, sin eliminar componentes para encajar en el límite.
- Estado por región: `proposed`, `review`, `confirmed` o `locked`. Blanco es
  un color válido y confirmado; no equivale a pendiente.
- Permitir barreras virtuales dibujadas por el usuario para separar superficies
  conectadas. Actúan exclusivamente en la segmentación del color: no añaden
  tinta ni recorridos. Sus píxeles editables se asignan al componente vecino
  más cercano, con empate por ID, para evitar costuras sin relleno.
- Si una barrera no divide una región, indicarlo. Al cambiar topología,
  invalidar las asignaciones anteriores y pedir revisión; no aplicarlas a IDs
  cuyo significado ha cambiado.

Una exploración temporal anterior encontró 22 componentes de al menos 25
píxeles y cinco componentes de un píxel con un ajuste del detector. Es una
observación dependiente del detector, no un número contractual. También mostró
que rostro y partes del cabello pueden estar conectados. Por ello el conjunto
de componentes no demuestra una segmentación semántica correcta.

## Correspondencia y color plano

1. Transformar solo la referencia. El sistema de coordenadas de salida es el
   del boceto original. Guardar la matriz afín 2 × 3 `reference_to_sketch`.
2. Primera familia admitida: escala uniforme positiva entre 0,25 y 4, y
   traslación por eje de hasta dos veces la dimensión del boceto. Probar
   identidad y normalización centrada por escala mínima de los ejes si las
   proporciones difieren hasta un 2 %. Estimar traslación sobre mapas de bordes
   con correlación de fase (`upsample_factor=1`). Muestrear por vecino más
   cercano, sin inventar tonos por interpolación. Desempatar por menor
   transformación y después orden lexicográfico. Exponer superposición y ajuste
   manual de escala/posición. No prometer rotación, perspectiva ni corrección
   de cambios anatómicos en esta versión.
3. Usar el registro solo para sugerir. Un solapamiento insuficiente deja la
   propuesta en revisión. Medir soporte de bordes como fracción de tinta
   topológica del boceto situada a hasta 8 píxeles de un borde de referencia
   transformado; por debajo de 0,70, dejar todas las asignaciones en revisión.
   Una puntuación geométrica no certifica que una zona sea piel, ropa o cabello.
4. Muestrear interiores a 3 píxeles de la frontera del boceto, dentro de la
   cobertura válida de la referencia. Exigir al menos 16 muestras válidas;
   las regiones menores quedan disponibles para confirmación manual.
5. Cuantizar la referencia con median-cut, sin dithering, a una paleta inicial
   de 12 colores, configurable entre 2 y 32. El orden de muestras y desempates
   será explícito y reproducible. No calcular un promedio que mezcle piel,
   fondo, cabello y contorno en un único tono inventado.
6. Para reducir contornos oscuros, excluir muestras con luminancia
   `0,299R + 0,587G + 0,114B` inferior a 48 cuya distancia al borde de la zona oscura sea de hasta 4 píxeles de
   referencia. Conservar interiores negros extensos: negro también es relleno.
   Esta regla es una heurística y debe quedar visible en los diagnósticos.
7. Proponer el color de mayor soporte. Valores iniciales para propuesta
   automática: cobertura interior mínima 0,80, fracción dominante mínima
   0,65 y ventaja sobre el segundo color de al menos 0,20. Si no se cumplen,
   marcar `review` con motivo y candidatos. Son puntuaciones deterministas,
   no probabilidades de corrección. La configuración y versión viajan con
   el proyecto y el informe; cualquier ajuste se prueba y documenta.
8. Luces, sombras y texturas se reducen a colores planos o provocan revisión
   si el color dominante no es claro. Franjas sin límites en el boceto no se
   copian automáticamente: el usuario puede definir barreras y recalcular.

Mismos bytes, opciones, versiones de algoritmo y correcciones deben producir
el mismo mapa, asignaciones, RGBA e informe normalizado. Los tiempos de cálculo
y metadatos de empaquetado no participan en esa comparación.

## Experiencia de usuario e integración

Entrada en la pestaña **Color**, disponible incluso antes de generar trazos. El panel muestra miniaturas con roles
explícitos **Boceto** y **Referencia cromática**, y la acción **Proponer colores**.
La entrada habitual de una sola imagen sigue funcionando.

El visor ofrece boceto, referencia alineada y propuesta, superposición, selección
de región, candidatos de color, un selector manual, bloqueo, barreras virtuales
y contador de regiones por revisar. La acción **Aplicar color al proyecto** se
habilita cuando la revisión está completa; permite confirmar conjuntamente
propuestas automáticas. Los bloqueos conservan los píxeles originales.

Antes de confirmar, el usuario ve claramente las regiones dudosas. No se exporta
una propuesta pendiente como resultado terminado. Cambiar fuente, referencia,
registro, paleta o barreras invalida lo dependiente y descarta respuestas tardías.
Errores y cancelación conservan el último resultado aplicado.

Mantener el boceto original como `state.file` y añadir una fuente de trabajo
derivada para generación, análisis de colores y revelado. Aplicar el color no
reanuda ni reemplaza automáticamente el trazado manual existente. Señalar
**Color aplicado · actualiza las capas** y usar la regeneración/versiones ya
existentes para publicar ese nuevo resultado en las capas. Bloquear paquetes
que mezclarían capas antiguas y el color nuevo. Las barreras nunca forman parte
de la fuente de trabajo ni de la máscara de tinta.

Guardar y reabrir las dos entradas, transformaciones, opciones, barreras,
asignaciones, estados, hashes y resultado aplicado en un campo opcional
`flatColor` del JSON v1. Mantener compatibilidad con proyectos sin ese campo,
límite total de 128 MB y apertura transaccional. No iniciar la migración ZIP v2.
Deshacer/rehacer cubre asignación, bloqueo, barreras y aplicación; la referencia
binaria se almacena una sola vez por proyecto, no en cada acción del historial.

Los metadatos de cada petición tienen límites propios: opciones JSON de hasta
1 MiB, decisiones JSON de hasta 2 MiB, hasta 4096 barreras, hasta 2048 puntos
por barrera y hasta 100 000 puntos acumulados. Se validan antes de rasterizar.

## Salidas y aceptación

- PNG del boceto coloreado, con tamaño original y tinta magenta original.
- PNG transparente de rellenos, SVG de rellenos por región e informe JSON,
  todos con la misma caja de lienzo. Un ZIP reúne esos cuatro archivos.
- Por cada píxel editable confirmado, un único RGB plano por región. Los
  píxeles protegidos preexistentes no cuentan como nuevos tonos de relleno.
- `protected_pixels_changed == 0` y `outside_allowed_pixels_changed == 0`
  en comparación RGBA decodificada; alfa, tamaño y coordenadas preservados.
- Cero regiones pendientes al aplicar/exportar; coincidencia de hashes y
  decisiones entre vista previa, guardado, reapertura y exportación.
- Un negro legítimo y un blanco confirmado deben sobrevivir al flujo completo.
- Validación automática más inspección visual del par inicial. Registrar
  fallos/limitaciones de alineación y halos sin convertirlos en un PASS.
- Conservar pruebas existentes de máscara, orden, grupos, color y guardado.
  El SVG de trazos se obtiene después mediante el flujo actual; comprobar
  estos rellenos no certifica una animación nativa en VideoScribe.

## Fuera de este hito

Generación de referencias con IA, catálogo de estilos, sombras/volumen/textura,
reconocimiento semántico, reconstrucción de dibujos, revelado animado del color,
edición de nodos, GPU, escenas, guion y mural. Las variantes pictóricas y realista
se conservan como contexto para una evolución posterior.
