# Revisión y comprobación del motor SVG

Fecha: 2026-11-27. Implementación local en `feat/svg-engine`, sin commits previos ni publicación remota.

## Alcance y evidencia

El usuario aprobó el diseño y la implementación. La revisión independiente se realizó en lectura sobre los archivos nuevos del motor y las pruebas. Su valoración original fue **requiere correcciones**; no se convierte retrospectivamente en una aprobación de la versión final.

El autor reprodujo los hallazgos, añadió pruebas antes de corregirlos y ejecutó la suite completa. No se pidió una segunda revisión independiente del código corregido. La evidencia de las correcciones es el ciclo de regresión y las comprobaciones finales descritas a continuación.

## Hallazgos materiales y correcciones verificadas

| Hallazgo original | Corrección | Prueba de regresión |
| --- | --- | --- |
| Un fallo al escribir el informe podía sobrescribir el SVG anterior. | Validación previa de destinos y recuperación de los archivos anteriores cuando falla un reemplazo posterior. | `test_report_failure_preserves_existing_svg`, `test_failed_second_replace_restores_both_previous_files` |
| Las intersecciones diagonales se fragmentaban en seis movimientos. | Agrupación de los píxeles de la misma unión, conservando huecos intencionales, y emparejamiento de continuaciones. | `test_diagonal_crossing_is_two_continuous_movements`, con grosores 2, 3, 4, 5, 7 y 9 |
| Una recta diagonal uniforme generaba movimientos cortos adicionales. | Poda conservadora de espolones de extremos y distinción entre cuantización y variación sostenida de anchura. | `test_rotated_uniform_line_does_not_fragment_at_caps` |
| Una línea semitransparente perdía grosor y color visible. | Referencia coherente de contraste y color compuesto sobre blanco. | `test_semitransparent_line_retains_width_and_visible_color` |
| El PNG gris de 16 bits saturaba la tinta al convertirlo. | Normalización explícita del rango de 16 bits antes de convertir a RGBA. | `test_16_bit_grayscale_png_retains_dark_ink` |
| Un grosor positivo pequeño se serializaba como cero. | Precisión suficiente para números de magnitud pequeña. | `test_tiny_positive_width_is_serialized_as_positive` |
| Una tolerancia elevada podía eliminar un bucle completo. | Conservación de al menos tres vértices distintos para bucles. | `test_high_tolerance_does_not_collapse_a_small_loop` |

Durante el renderizado final también se detectaron un adelgazamiento excesivo y una advertencia multicolor falsa debida al antialiasing. Se añadieron una comprobación de área de tinta en la regresión de referencia y `test_antialiasing_of_one_color_is_not_reported_as_multicolor`, y se corrigieron las estimaciones correspondientes.

La suite final ejecutada con `.venv/Scripts/python.exe -m unittest discover -s tests -v` pasa **34/34 pruebas**. Los archivos finales se generaron mediante la CLI completa, sin curvas manuales ni regiones específicas en el motor.

## SVG y renderizado finales

| Muestra | Caminos | Cobertura de origen con tolerancia 2 px | Trazos respaldados por origen | Área de tinta relativa |
| --- | --- | --- | --- | --- |
| Unicornio | 133 | 99,973 % | 100 % | 91,7 % |
| Segundo dibujo geométrico | 9 | 99,174 % | 100 % | 96,34 % |

Ambos SVG se comprobaron con el motor real de SVG de Chromium: XML válido, datos finitos, identificadores únicos, un movimiento por camino, grosores positivos, ausencia de rellenos e imágenes incrustadas y límites dentro del lienzo. Los informes incluyen los hashes de los SVG exactos y coinciden con los archivos generados por la CLI.

El unicornio conserva los blancos interiores de los ojos en el SVG renderizado. Las diferencias de grosor y geometría son aproximaciones observables; no se declara identidad píxel a píxel.

## Mejoras menores pendientes

1. La ordenación examina repetidamente los movimientos restantes. En imágenes con miles de movimientos su coste puede crecer de forma apreciable; falta una estrategia de aceleración o retorno temprano documentado.
2. El informe no emite todavía una advertencia específica por la división de un recorrido en varios grosores, aunque devuelve los caminos y su cantidad, y el README explica la aproximación.

## Aspectos separados de la revisión

La reproducción del nuevo SVG en VideoScribe queda pendiente. La revisión visual fue ejecutada por el autor en Chromium; la revisión independiente fue del código, las pruebas y los comportamientos reproducidos, no una certificación de VideoScribe.

La confirmación previa del usuario corresponde a `examples/unicorn/unicorn.svg`, que permanece intacto con SHA-256 `080eff774f2d27f36da635db1838f7a8eaa1db2083ed13625e592bed417aeb5e`.

## Decisiones de ejecución

- Se trabajó en la carpeta actual sobre una rama local nueva porque el repositorio no tenía HEAD y todo el trabajo previo estaba sin commit. Se preservaron esos archivos; no hubo aislamiento adicional del sistema de archivos y solo el autor modificó el código del motor.
- El seguimiento utilizó archivos y el estado de trabajo, sin rangos de commits inexistentes. El coste es que la revisión y trazabilidad corresponden al contenido de esos archivos, no a un commit publicable ya creado.
- La prueba real en VideoScribe se mantiene como comprobación posterior separada, según el diseño aprobado. El coste es que todavía no se acredita el comportamiento de la mano para el nuevo SVG.
