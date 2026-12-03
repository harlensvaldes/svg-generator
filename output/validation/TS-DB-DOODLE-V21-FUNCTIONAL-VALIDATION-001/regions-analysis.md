# Efectos estáticos sobre regiones — Doodle V2.1

Los compartimentos oculares y las dos fosas huecas examinados sobreviven al SVG renderizado. Las marcas compactas conservan centros protegidos; no se convierten por ello en regiones interiores coloreables. Esta evidencia estática no certifica el coloreado E2E, la animación ni la integración estable.

## Método y trazabilidad

Se utilizó `svg_generator.flat_color_regions.build_regions` (`flat-regions-v4`, `RegionOptions()` sin barreras), tanto en los mapas originales existentes como en el derivado diagnóstico. El segmentador exige tinta magenta; por eso cada `strokes.svg` negro se copió a `region-diagnostic.svg` sustituyendo exclusivamente `stroke="#000000"` por `stroke="#FF00FF"`. La sustitución inversa reproduce exactamente los bytes originales. No se modificaron geometría, recorrido, anchura, orden ni fichero SVG entregable. El derivado se renderizó con PyMuPDF 1.26.6, matriz 1:1, fondo opaco, 1254×1254.

Los hashes del SVG original, derivado y PNG, el número de sustituciones y el renderer están en cada `region-diagnostic-provenance.json`. Los mapas reconstruidos son diagnósticos; nunca sustituyen la protección del original. Los identificadores rNNNNNN son locales a cada mapa. La correspondencia se obtuvo mediante intersección espacial de `topology_labels`; los puntos de muestra se eligieron dentro de zonas editables comunes. Etiqueta 0 significa ausencia de interior etiquetado y puede ser tinta, exterior o franja no editable.

## Correspondencia global

| Caso | Regiones original → render | Microregiones que desaparecen | Correspondencia de los interiores restantes |
|---|---:|---|---|
| V21-01 | 41 → 27 | 14; áreas 1, 2 px | Un destino distinto por interior; sin división entre destinos no nulos |
| V21-02 | 7 → 7 | ninguna | Un destino distinto por interior; sin división entre destinos no nulos |
| V21-03 | 35 → 31 | 4; áreas 1 px | Un destino distinto por interior; sin división entre destinos no nulos |
| V21-04 | 16 → 12 | 4; áreas 1, 2 px | Un destino distinto por interior; sin división entre destinos no nulos |
| V21-05 | 26 → 20 | 6; áreas 1 px | Un destino distinto por interior; sin división entre destinos no nulos |
| V21-06 | 14 → 13 | 1; áreas 1 px | Un destino distinto por interior; sin división entre destinos no nulos |

Las 29 regiones que desaparecen son exclusivamente microcompartimentos topológicos de 1–2 px. No son las cavidades anatómicas examinadas. No se eliminaron a mano ni se filtraron recorridos. En este emparejamiento no hay fusiones entre interiores originales sobrevivientes ni divisiones en varios interiores de salida. Esto no implica fidelidad de todos sus bordes: se desplazan áreas y anchuras; por ejemplo V21-01 r000035 conserva solo 255/340 píxeles de su interior en el destino r000024. Los recuentos globales por sí solos ocultarían esta deformación.

## Muestras oculares y nasales

| Caso y compartimento | Muestra (x,y) | Etiqueta original → render | Área topológica original → render | Área editable original → render |
|---|---|---|---:|---:|
| V21-01 esclera imagen derecha | (502, 312) | r000009 → r000003 | 3971 → 4159 | 3504 → 4124 |
| V21-01 esclera imagen izquierda | (377, 354) | r000011 → r000005 | 3045 → 3189 | 2604 → 3153 |
| V21-03 ojo imagen derecha: compartimento exterior | (369, 376) | r000003 → r000003 | 4773 → 4827 | 4184 → 4772 |
| V21-03 ojo imagen derecha: compartimento interior | (405, 419) | r000006 → r000006 | 1271 → 1278 | 1013 → 1258 |
| V21-03 ojo imagen izquierda: compartimento exterior | (195, 455) | r000007 → r000007 | 8229 → 8283 | 7495 → 8234 |
| V21-03 ojo imagen izquierda: compartimento interior | (268, 462) | r000009 → r000009 | 1485 → 1505 | 1231 → 1480 |
| V21-03 fosa nasal imagen derecha hueca | (369, 485) | r000012 → r000011 | 24 → 28 | 6 → 22 |
| V21-03 fosa nasal imagen izquierda hueca | (337, 490) | r000013 → r000012 | 26 → 32 | 9 → 25 |
| V21-05 esclera imagen izquierda | (543, 247) | r000008 → r000003 | 1402 → 1623 | 1008 → 1584 |
| V21-05 esclera imagen derecha | (692, 246) | r000009 → r000004 | 1412 → 1476 | 988 → 1440 |

- V21-01: las pupilas ya contactan el contorno ocular inferior en el raster. Las muestras (502,312) y (377,354) demuestran que ambas escleróticas mantienen compartimentos independientes. La conservación de la cavidad no equivale a conservación exacta de la forma de la pupila; su componente incluye el contorno y debe analizarse como contacto original.
- V21-03: cada ojo tiene dos compartimentos comprobados, exterior e interior. Los pares de muestras (369,376)/(405,419) y (195,455)/(268,462) siguen en etiquetas distintas. El tercer compartimento que permitiría distinguir esclerótica, iris y pupila ya falta en el raster: no se atribuye al motor. Las fosas huecas conservan sus pequeñas superficies: 24→28 y 26→32 px topológicos; los puntos editables de prueba son (369,485) y (337,490). El umbral `tiny<25` cambia para la primera fosa, pero no desaparece ni se crea anatómicamente de nuevo.
- V21-05: ambas escleróticas siguen separadas y conservan sus islas de pupila protegidas. La esclerótica izquierda pasa de 1402 a 1623 px topológicos; se conserva el compartimento, aunque cambia el borde.
- V21-02, V21-04 y V21-06: los ojos puntuales y las fosas sólidas son islas de tinta dentro de la región de cabeza/cuerpo r000002, sin cavidad propia. En los doce centros la protección es verdadera y la etiqueta editable es 0 en ambos mapas. Las muestras laterales documentadas de cada marca pertenecen a la misma región r000002. No se exige una esclerótica o iris a un ojo deliberadamente puntual.
- En total, los 18 centros de marcas muestreados (incluidas las pupilas en contacto de 01 y pupilas/fosas de 05) están protegidos en original y salida. Esto demuestra supervivencia de esos núcleos, no identidad de todos los píxeles de sus bordes. Una muestra superior próxima al ojo derecho de 04 pasa de no editable a editable; se conserva en JSON y no se descarta para mejorar el resultado.

## Protección del original y límites de coloreado

El mapa generado desde una reconstrucción no puede sustituir el mapa original. La reducción y cambio de antialiasing hace que píxeles originalmente protegidos resulten editables en el derivado, incluso cuando las cavidades se conservan. Se midió este riesgo sin pintar ningún píxel:

| Caso | Píxeles protegidos originales que serían editables en mapa reconstruido | De ellos, píxeles de máscara real del motor |
|---|---:|---:|
| V21-01 | 34475 | 2566 |
| V21-02 | 18781 | 2110 |
| V21-03 | 33943 | 3538 |
| V21-04 | 25094 | 2187 |
| V21-05 | 22988 | 2477 |
| V21-06 | 29636 | 3113 |

La primera columna incluye franjas magenta suaves protegidas por `pixel_permissions`; la segunda restringe la comparación a la máscara real. No mide una invasión ocurrida durante coloreado: mide qué ocurriría con los permisos si se sustituyera indebidamente el mapa. No se ejecutó esa sustitución. Diferencias de antialiasing, umbrales de tinta y la regla de cierre topológico 3×3 del segmentador forman parte de esta comparación; los aumentos de área editable no equivalen automáticamente a fusiones.

## Artefactos

[Datos completos, muestras y correspondencia por región](regions-analysis.json). Cada caso conserva el mapa original y dispone de los siguientes derivados:

- V21-01: [SVG diagnóstico](V21-01/region-diagnostic.svg), [render magenta diagnóstico](V21-01/region-diagnostic.png), [proveniencia](V21-01/region-diagnostic-provenance.json), [mapa NPZ](V21-01/render-regions.npz), [regiones JSON](V21-01/render-regions.json).
- V21-02: [SVG diagnóstico](V21-02/region-diagnostic.svg), [render magenta diagnóstico](V21-02/region-diagnostic.png), [proveniencia](V21-02/region-diagnostic-provenance.json), [mapa NPZ](V21-02/render-regions.npz), [regiones JSON](V21-02/render-regions.json).
- V21-03: [SVG diagnóstico](V21-03/region-diagnostic.svg), [render magenta diagnóstico](V21-03/region-diagnostic.png), [proveniencia](V21-03/region-diagnostic-provenance.json), [mapa NPZ](V21-03/render-regions.npz), [regiones JSON](V21-03/render-regions.json).
- V21-04: [SVG diagnóstico](V21-04/region-diagnostic.svg), [render magenta diagnóstico](V21-04/region-diagnostic.png), [proveniencia](V21-04/region-diagnostic-provenance.json), [mapa NPZ](V21-04/render-regions.npz), [regiones JSON](V21-04/render-regions.json).
- V21-05: [SVG diagnóstico](V21-05/region-diagnostic.svg), [render magenta diagnóstico](V21-05/region-diagnostic.png), [proveniencia](V21-05/region-diagnostic-provenance.json), [mapa NPZ](V21-05/render-regions.npz), [regiones JSON](V21-05/render-regions.json).
- V21-06: [SVG diagnóstico](V21-06/region-diagnostic.svg), [render magenta diagnóstico](V21-06/region-diagnostic.png), [proveniencia](V21-06/region-diagnostic-provenance.json), [mapa NPZ](V21-06/render-regions.npz), [regiones JSON](V21-06/render-regions.json).

## Alcance del resultado

La evidencia favorece la supervivencia de los compartimentos examinados y la función de las marcas como islas protegidas. Las deformaciones locales y diferencias de permisos impiden convertir esta constatación en certificación general. Debe mantenerse el mapa de protección ligado al raster original. El SVG negro entregable, los originales, el motor y los skills permanecen intactos. No se ejecutaron coloración, extracción adicional, generación ni reproducción en esta subprueba; la animación corresponde a la evaluación independiente del expediente.
