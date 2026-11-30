# Máscara: reconstrucción del color y respuesta del pincel

El usuario autoriza planificar y después implementar en el worktree existente
`feat/studio-editor`. No se modifica main ni se publica o integra la rama.

## Resultado esperado

Al borrar la línea de una boca sobre una cara de color plano, desaparece del
trazado y su espacio se rellena con el color vecino. El PNG, SVG de color,
paleta editable y ZIP deben coincidir. El original se conserva. Deshacer,
rehacer, versiones y reapertura deben conservar la relación máscara/color.

La respuesta del pincel debe dejar de depender de enviar la imagen completa
y todas las pinceladas a Python después de cada gesto. Los cambios de detección
de tinta siguen usando el motor como fuente de la máscara base.

## Enfoque

- Reconstrucción localizada: partir de la selección de color original y calcular
  qué píxeles de tinta han sido retirados por el conjunto ordenado de operaciones.
  Usar muestras interiores vecinas, sin extender la silueta ni tocar los colores
  de zonas que no se han borrado. La limpieza incluye hasta dos píxeles de
  borde suavizado alrededor de la tinta retirada, incluso fuera del pincel
  binario, protegiendo los contornos conservados o restaurados. Conservar
  huecos blancos intencionados.
- La opción existente de rellenar bajo todos los trazos sigue siendo independiente.
  La nueva corrección no depende de activarla. Las adiciones por sí solas no
  modifican los colores originales.
- Guardar las correcciones aplicadas en las opciones del resultado. El análisis de
  paleta usa esa instantánea, no los retoques todavía pendientes de generar.
- Mantener una máscara binaria base en el navegador y aplicar pinceladas a una
  copia local. Actualizar únicamente el rectángulo afectado durante el gesto;
  reconstruir localmente al deshacer. Invalidar la base cuando cambia la imagen
  o la detección. El motor y el navegador comparten la misma geometría de pincel:
  cápsulas circulares, centros de píxel (x+0.5,y+0.5), radio tamaño/2, coordenadas
  de la imagen original, bordes recortados al lienzo. Un toque tan pequeño que
  no cubra ningún centro de píxel afecta al píxel que contiene su extremo.
- Medir antes/después en el navegador con una imagen real y registrar tamaño y
  equipo de prueba. Evaluar WebGPU después de quitar recálculos y transferencias
  innecesarios. No incorporar una ruta GPU si la actualización local ya cabe en
  el presupuesto de un fotograma de 16.7 ms en la medición representativa.

## Alternativas consideradas

Rellenar bajo toda la tinta puede tapar huecos, pero altera zonas que el usuario
no ha borrado. Modificar la imagen original pierde la separación de capas y la
reversibilidad. Migrar todo el motor a GPU amplía el trabajo sin haber medido el
cuello de botella. Se elige reparación localizada y edición local con mediciones.

## Límites y aceptación

Sin dependencias nuevas. Se reutilizan NumPy/SciPy/Pillow y Canvas 2D. La
reconstrucción de color es aproximada en límites entre colores; no inventa detalles
ni elimina una región blanca porque el pincel la haya atravesado. Si no hay
muestras válidas, conserva el hueco. Las pruebas cubren tinta negra y magenta,
antialias, orden de operaciones, transparencia y ausencia de cambios sin borrado.

No se declara aceleración GPU ni compatibilidad nativa con VideoScribe sin prueba.
