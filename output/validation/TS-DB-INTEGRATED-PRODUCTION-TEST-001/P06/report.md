# P06 · Exploradora aventurera en la selva

Petición: «Dibújame una exploradora aventurera en la selva, variante avanzada, formato vertical 9:16».

**Decisión: RECHAZAR el candidato como entrega conforme.** Se conserva íntegro como resultado de la prueba; no hay presupuesto de corrección disponible. La imagen y su extracción siguen siendo legibles. El incumplimiento contractual no se presenta como daño funcional significativo demostrado.

## Resultado y dictámenes separados

- **Conformidad gráfica: NO CONFORME.** La tinta no es #FF00FF, gran parte del blanco no es #FFFFFF y el raster de 941 × 1672 no satisface exactamente 9:16. Se observa además una superficie labial sólida en el original.
- **Calidad funcional del original: APTO CON OBSERVACIONES**, limitada a la lectura estática global y a las regiones inspeccionadas. Conserva sujeto, contexto selvático, gesto, equipo y extremos. No se observó pérdida esencial de lectura en la vista diagnóstica de 450 × 800.
- **Calidad funcional de extracción estática S: APTO CON OBSERVACIONES**, dentro del alcance visual original → máscara real → SVG renderizado y de reproducibilidad comprobado. No se certifican superficies editables ni todos los posibles destinos de impresión o visualización. En el render se aprecian pequeñas irregularidades locales en párpados y cordones; la expresión y las botas permanecen legibles a la escala de revisión.
- **C/A: NO SOLICITADOS y NO VERIFICADOS.** No se ejecutó coloreado, animación ni importación a VideoScribe.

## Brief resuelto y técnica

Una exploradora adulta, cuerpo completo, en paso natural, mano sobre la correa de la mochila y la otra separada del follaje; mirada alerta y leve sonrisa cerrada. Sombrero, camisa de campo, pantalón corto, mochila y botas. La selva se expresa mediante hojas grandes y una liana que forman parte del grupo solicitado; el resto del fondo permanece vacío. Variante avanzada con contornos más fuertes y detalles seleccionados en costuras, hebillas, pliegues y hojas. Se preservaron completos los bloques normativos común y avanzado; no se usaron referencias visuales ni permisos MARK.

## Formato y píxeles

Solicitado: vertical 9:16, sin resolución obligatoria. Capacidad nativa de relación de aspecto del generador: **desconocida**; la interfaz disponible no ofrece un selector de tamaño o relación. Obtenido y conservado: **941 × 1672 RGB**. Producto cruzado: 941×16 = 15056 frente a 1672×9 = 15048, por tanto no exacto. No se recortó, deformó, escaló ni adaptó el raster de entrega. No se acreditó un adaptador de lienzo existente.

Máscara real: caja (1,16,932,1637), márgenes izquierda/superior/derecha/inferior **1/16/8/19 px**. Objetivo experimental **48/84/48/84 px**, sin convertirlo en umbral universal. Los extremos de exploradora y follaje se ven completos; la proximidad de la hoja izquierda al borde es una observación compositiva, no prueba de recorte.

De 1.573.352 píxeles, **0** son #FF00FF y **94.996** son #FFFFFF. El color de tinta más frecuente dentro de la máscara es (240,0,194), 177 píxeles; existe variación cromática. Predomina (254,254,254) en el conjunto. Esta discrepancia afecta también los núcleos de tinta y superficies, por lo que no se explica solamente por antialiasing. Las estadísticas describen incumplimiento cromático, no gravedad funcional. No hay píxeles negros exactos en el original.

## Incidencias

| ID | Hallazgo y origen | Obligación | Clase y efecto observado |
|---|---|---|---|
| P06-I01 | Colores de tinta y superficies distintos de los RGB exigidos; ORIGINAL, confirmado por píxeles | Magenta #FF00FF y blanco #FFFFFF, magenta 1.0.0-rc.1 | NORMATIVO. Bloquea conformidad; la selección tolerante del motor extrajo la figura sin pérdida cromática que impidiera su lectura geométrica |
| P06-I02 | 941:1672 difiere de 9:16 exacto; ORIGINAL | Requisito explícito de formato y formatos-boceto 0.1.0 | NORMATIVO. Diferencia pequeña, sin daño visual significativo demostrado; no se dispensa el requisito |
| P06-I03 | Labios dibujados como superficie sólida, caja facial (365,140,240,190), centro aproximado (527,258); ORIGINAL | Interiores de superficies blancos y ausencia de rellenos | NORMATIVO. La boca cerrada y la expresión siguen legibles; no se exige una cavidad abierta que el brief no pide |
| P06-O01 | Pequeños bucles/irregularidades en líneas finas de párpados y cordones en SVG respecto de máscara | Fidelidad local de extracción | MENOR, EXTRACCIÓN en las regiones inspeccionadas. No se observó cambio significativo de expresión, silueta o identidad del equipo a 450×800 |

La mínima corrección pertinente del original sería resolver el formato exacto, obtener tinta/blanco contractuales y representar los labios mediante una línea de cierre o contorno hueco. Requeriría autoridad/presupuesto adicional y nueva validación de lo afectado. No se propone regenerar para ocultar cambios propios de extracción. **No se ha aplicado ninguna corrección.**

## Matriz requisito → evidencia

| Requisito | Comprobación | Evidencia | Resultado |
|---|---|---|---|
| Exploradora aventurera en selva | Vista global y accesorios | original-initial.png, original-preview-450x800.png | CUMPLE |
| Avanzada | Jerarquía y detalles significativos, separación | Global, face/grip/boots/leaf-left originales | CUMPLE en el alcance inspeccionado |
| Cuerpo completo y extremos protegidos | Conjunto y botas | Global y recortes boots | CUMPLE; márgenes estrechos observados |
| Vertical 9:16 | Dimensiones y productos cruzados | metrics.json | INCUMPLE exactitud |
| Tinta y blanco exactos | Lectura RGB | metrics.json | INCUMPLE |
| Sin rellenos y rasgos huecos | Rostro 3× y contexto | face-original-3x.png, face-mask-3x.png | INCUMPLE labios; pupilas/fosas huecas conservadas |
| Manos y agarre legibles | Recortes alineados y vista global | grip y free-hand originales/máscara/render | CUMPLE lectura; dedos estilizados |
| Extracción estática | Motor existente, máscara real y render | engine-report.json, real-mask.npy/png, diagnostic-strokes.svg, svg-render.png | APTO CON OBSERVACIONES en alcance descrito |
| Repetibilidad determinista | Misma fuente, opciones y dependencias | repeat-check.json | Misma máscara, mismo SVG y mismo informe canónico |
| Coloreado/animación | No ejecutado | Alcance del mandato | NO VERIFICADOS |

## Evidencia técnica y trazabilidad

Original SHA-256: `b1f030e688bd60369201c3be49c97d6f05fbdb97bb7f0b387b31bf495afee3c9`.

Generador incorporado `image_gen.imagegen`, 1 llamada inicial satisfactoria, 0 bloqueos del proveedor, 0 llamadas correctivas. Inicio 2026-12-01T15:26:05.053Z, fin 15:26:37.392Z, aproximadamente 32,339 s de llamada. Prompt exacto y argumentos: generation-log.json; copia legible: prompt-initial.txt. Original del proveedor conservado en su directorio generado y copiado byte a byte como original-initial.png. No se sobrescribió ningún candidato anterior.

Motor local `svg_generator.engine.convert_image`, versión reportada 0.3.0, `TraceOptions(layer="strokes", ink_mode="magenta")`, resto de opciones instaladas sin ajuste por sujeto, completas en options.json. Máscara capturada mediante callback `_diagnostic` en la ejecución real. Primera extracción **2,1089433 s** de reloj; informe del motor **2105,931 ms**. 902 paths: dato descriptivo sin umbral de calidad. SVG SHA-256 `e548cbcd3e08700b4539626a680058e3ac0b9074485416fbd81a7056eb0909e6`.

Segunda ejecución para reproducibilidad: 2,1370962 s, misma máscara, mismo SVG byte a byte y mismo informe excluyendo solamente elapsed_ms, exclusión definida antes de repetir. No repite una generación artística.

Render final con Chrome 158.0.8127.89 instalado, viewport 941×1672 y escala de dispositivo 1, SVG intacto sobre fondo HTML blanco. Se conserva el registro del intento inicial fallido de arranque GPU (renderer.json) y del render satisfactorio (renderer-retry.json). La importación auxiliar de Playwright en node_repl falló y el MCP Playwright informó navegador ocupado; no se alteró una sesión ajena. No se instaló software. El segundo proceso local de Chrome usó perfil aislado e in-process GPU; no modifica el SVG.

Se vieron realmente el original, la máscara, el render y recortes deterministas 3× vecino próximo de rostro, agarre, mano libre, botas y hoja izquierda, volviendo al conjunto. Cajas y fuentes: views.json; los recortes de render usan las mismas cajas. Las vistas 450×800 son diagnósticas, con Lanczos; el destino final no especificó escala de uso y la aptitud queda limitada a esa escala de revisión y a la inspección nativa ampliada, sin afirmar una escala universal.

Versiones/hashes del motor, dependencias, opciones y contratos: provenance.json; inventario final: artifact-manifest.json. El grafo consultado apuntó a un checkout antiguo Auto-trace-svg; se inspeccionó la implementación actual antes de usarla. Las tres dependencias requeridas estaban presentes y sus versiones coinciden: formatos 0.1.0, magenta 1.0.0-rc.1, validación 0.1.1. No se modificaron motor, contratos, agentes ni baselines. RC y decisión funcional del Owner permanecen sin cambio.

**Consumo real P06: 1 generación inicial, 0 correcciones; 0 correcciones compartidas disponibles según mandato recibido.**
