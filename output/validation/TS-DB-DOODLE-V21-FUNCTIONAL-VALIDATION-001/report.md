# TS-DB-DOODLE-V21-FUNCTIONAL-VALIDATION-001

**Evaluación terminada para revisión del arquitecto y del Owner. Fecha: 3 de diciembre de 2026. Recomendación: conservar la aceptación artística y mantener experimental la enmienda técnica; no integrarla globalmente todavía.**

Los seis originales existentes se procesan y reproducen con el motor actual. Las 16 marcas compactas aisladas examinadas sobreviven, así como los compartimentos oculares y nasales comprobados. Esto no equivale a conservación exacta: hay reducción de área, cambios de forma, una pupila partida en dos recorridos con cobertura mayormente redundante y residuos magenta tenues convertidos en microtrazos opacos. El reproductor trata las marcas como paths cortos, sin semántica ni tiempo específico de punteo.

La aceptación artística declarada por el arquitecto se conserva. Este informe no la sustituye por métricas de extracción y tampoco convierte supervivencia de tinta en aprobación artística, técnica global o coloreado E2E.

## Entrega y alcance

- [Galería comparativa de los seis casos](gallery.html): originales, máscaras reales, renderizados, rostros ampliados y muestras de animación.
- [Antecedentes y dictámenes históricos](history.md), con [fuentes/hashes](history-evidence.json).
- [Resultados por región](regions-analysis.md), [inventario de primitivas y recorridos](stroke-inventory.md) y [observaciones de animación](animation-observations.md).
- [Análisis de los prompts efectivos V2.1](prompt-analysis.md), [propuesta de arquitectura profesional](prompt-architecture-proposal.md) y [prompts condensados con revisión de obligaciones](prompt-examples-proposal.md), incluido el addendum del Owner.
- [Configuración](configuration.json), [resumen de extracción](extraction-summary.json), [mediciones locales](primitive-measurements.json), [integridad final](preservation-check.json) y [manifiesto de entrega](artifact-manifest.json).

Fuentes únicas: `output/experiments/doodle-direction-20261203/v2.1/evaluation-01/V21-01.png` a `V21-06.png`. El caballito de mar posterior queda fuera de las pruebas funcionales. Su prompt aportado por el Owner es una **reconstrucción artística**, no un prompt efectivo recuperado ni una séptima imagen del ensayo.

No se generaron ilustraciones nuevas ni se corrigieron los originales. Las máscaras, renderizados, recortes y capturas solicitados son derivados diagnósticos. No se modificaron motor, dibujante estable o skills; no se activó V2.1, no se eliminaron recorridos, ni se crearon commits o push.

## Método y antecedentes reutilizados

Se recuperaron INK-PRIMITIVES-TEST-001, MAGENTA-CONTRACT-REVISION-DESIGN-001, MAGENTA-CONTRACT-IMPLEMENTATION-001 y el posterior factorial. Los 21 archivos del motor inventariados en el ensayo histórico coinciden por SHA-256 con los actuales. Se reutilizan sus 160 casos sintéticos y límites sin repetirlos ni modificar dictámenes. El factorial sigue **INCONCLUSO** y la implementación C1 histórica no pasa a estar aprobada funcionalmente por este análisis.

C1 permitía marcas en básica y no acreditaba ojos completos puntuales o avanzada. V2.1 amplía expresamente ese alcance. El caso04 aporta una observación favorable de avanzada, no validación general de esa ampliación.

Una extracción por original con `convert_image`, `TraceOptions(ink_mode='magenta')` y restantes valores predeterminados actuales: `pupils=trace`, simplificación0.65, preprocesamiento ninguno, longitud mínima0, orden proximidad, sin sombras ni ancho impuesto. La máscara guardada es la booleana **real que recibe el extractor**, capturada mediante su diagnóstico existente, no una aproximación construida para la comparación. Los SVG son la salida intacta; que sean negros es comportamiento esperado del motor, no una infracción magenta del raster.

Se rasterizó el SVG con PyMuPDF1.26.6 a1254×1254. Las mediciones de componentes usan máscara real frente a render con luminancia<128. Son descripciones de esta resolución/renderer, sin umbrales universales de aprobación. Las diferencias de borde incluyen antialiasing; los cambios destacados se comprobaron también visualmente. Recortes y procedencia constan en JSON.

Para regiones se usó `build_regions`/`RegionOptions()` existente. El SVG negro se copió a un derivado magenta únicamente para que el segmentador reconozca su tinta. La sustitución inversa de color reconstruye exactamente los bytes del SVG entregable; geometría, ancho, orden y originales permanecen intactos. Sus mapas son diagnósticos, no reemplazos de los permisos originales.

## Resultado por caso

Izquierda/derecha se refieren a la imagen. Área relativa significa área binaria del componente renderizado / máscara real; desplazamiento corresponde al centroide. No se mide la pupila aislada cuando está unida al contorno.

| Caso | Paths | Resultado estático y atribución | Reproducción / decisión técnica |
|---|---:|---|---|
| 01, chico básico |239|Pupilas ya adheridas al contorno en el raster. Sobreviven ambas escleróticas. Los grupos de8/7 paths incluyen contornos y pestañas; no son8/7 fragmentos de pupila.|Núcleos pupilares de17.95/18.93ms, un frame activo cada uno. Transiciones con cobertura total o casi totalmente redundante. No atribuir el contacto al motor. Advertencia real del motor: ajuste de geometría en borde del lienzo.|
| 02, hipopótamo básico |120|Cuatro marcas aisladas sobreviven y siguen separadas; área85.2–89.4%, centroide≤0.50px. Ojos deliberadamente puntuales, sin exigir iris/esclera.|Una trayectoria por marca, de0.14–3.93ms. Aparición puntual visual, sin gesto de punteo garantizado. Evidencia favorable con reducción de área.|
| 03, tortuga básica |123|Dos compartimentos por ojo y dos fosas huecas conservados. El tercer compartimento iris/pupila ya falta en el raster. Residuos RGB cercanos al blanco se convierten en microtrazos opacos dentro de las fosas.|Contornos reproducibles, cavidades finales preservadas. Microtrazos no son MARK intencionales ni invención del vectorizador: ya figuran en la máscara real.|
| 04, hipopótamo avanzado |260|Cuatro marcas aisladas sobreviven y permanecen separadas; área77.5–90.2%, centroide≤0.22px.|Una trayectoria por marca,0.11–3.09ms. No hay un tratamiento temporal diferente por ser avanzada. No generalizar a otros sujetos o escalas.|
| 05, chico básico serio |119|Cuatro marcas sobreviven. Pupila izquierda pierde42.9% de área binaria y su centroide se desplaza2.81px; bbox23×24→15×19px. Pupila derecha89.3% de área. Fosas65.2/67.3%. Escleróticas conservadas.|Pupila izquierda dividida en dos tramos conectados de13.87/18.84ms, con un frame de mano cada uno. Segundo tramo93.67% cubierto por el primero, añade un apéndice mínimo. Limitación técnica relevante.|
| 06, hipopótamo básico pensativo |76|Cuatro marcas aisladas sobreviven; área80.9–91.8%, centroide≤1.75px. Ojos siguen separados y expresivos.|Una trayectoria por marca,0.10–9.10ms. Tres de las cuatro no tuvieron frame activo de mano en esta pasada; permanecen visibles terminadas.|

La extracción produjo937 paths en total. Los contadores del motor indican cero paths duplicados eliminados y cero paths cortos eliminados en los seis casos. No se suprimió ninguno durante la evaluación. No se hallaron atributos `d` literalmente duplicados; sí solapamiento de tinta entre recorridos geométricamente diferentes.

## Resultados por tipo de primitiva

| Contrato funcional | Evidencia actual | Límite |
|---|---|---|
| **STROKE**: recorrido estructural con ancho |Contornos y gestos se extraen como paths. Algunos se particionan por ancho con fuerte solapamiento de extremos.|Múltiples paths no son por sí solos error, ni equivalen a fragmentación perceptiva. Se documenta cobertura redundante concreta.|
| **MARK**: rasgo compacto intencional sin interior coloreable |16/16 aislados sobreviven;15 usan un path,1 usa dos. Sus núcleos permanecen protegidos. Los puntos se representan con `fill=none`, centro corto y extremos redondos.|No hay tipo MARK semántico en el SVG/reproductor. Supervivencia no garantiza forma, tamaño, pausa ni gesto de mano.|
| **MARK en contacto** |Dos núcleos01 sobreviven dentro de componentes mixtos ya unidos al ojo.|No usar área/centroide del componente completo como medida de la pupila individual.|
| **REGION**: interior independientemente coloreable |Se conservan compartimentos oculares presentes y fosas huecas03. Los110 interiores que sobreviven tienen correspondencia uno-a-uno.|De139 regiones originales desaparecen29 microcompartimentos de1–2px. Los bordes y áreas cambian. No se certifica coloreado E2E.|
| **Residuo cromático, sin intención demostrada** |En03 el tinte original (254,233,253)/(254,229,252) produce componentes de máscara y microtrazos interiores.|No confundir con permiso artístico de marcas compactas ni atribuirlo a geometría inventada por vectorización.|

No hay nuevas fusiones entre las16 marcas aisladas y sus contornos próximos en los componentes examinados. El contacto01 y la incompleta anatomía03 son previos. Las variaciones de tamaño/forma05 y la partición de la marca se producen al reconstruir la geometría. La amplificación del residuo03 pertenece a selección de tinta más vectorización; la señal de entrada ya existía.

## Regiones y protección

Regiones original→render:41→27,7→7,35→31,16→12,26→20,14→13. El descenso no representa pérdida de29 superficies anatómicas: son microcompartimentos de1–2px. Las muestras XY y etiquetas del informe de regiones verifican los ojos, pupilas y fosas relevantes; no se infiere anatomía del simple recuento.

Los18 centros compactos comprobados, incluidos los dos en contacto01, están protegidos en ambos mapas. Sin embargo, sustituir el mapa original por el reconstruido volvería editables2.110–3.538 píxeles por caso que pertenecen a la máscara real original. Se midió este riesgo; **no se realizó esa sustitución ni se pintaron regiones**. Conservar los permisos ligados al raster original.

## Animación observada

Se ejecutaron los seis dibujos completos con los componentes originales,20s,velocidad1,mano100. La primera pasada limitada a~1Hz se conserva como incidencia; se repitió en primer plano con1.202–1.204 actualizaciones por caso, mediana16.7ms. Se conservaron logs, capturas naturales y final, y muestras por seek separadas. Todos los paths terminan visibles.

Los puntos visuales se animan como recorridos de0.05–1.42px; a menudo duran menos de un fotograma. Por tanto pueden aparecer terminados sin que la mano sea observada sobre ellos, o recibir un único frame según su posición temporal. Esto no es desaparición. Los recorridos más largos de fosas y pupila05 sí reciben actividad breve. El segundo tramo05 y ciertas transiciones01 añaden movimientos que aportan poca o ninguna tinta nueva medida; no se corrigieron.

Las capturas por seek revelan que el punto ya resulta casi completo a mitad de su brevísimo recorrido debido a su grosor y extremos redondos. Son muestras del renderer real, no prueba de percepción a velocidad normal. No se ensayaron exportación GIF/MP4, VideoScribe, otras velocidades o dispositivos. El banco usa componentes productivos sin afirmar una sesión completa de importación/guardado de Studio.

## Construcción de prompts y addendum

El análisis y la propuesta enlazados separan conocimiento profesional del skill, decisiones del dibujante, instrucciones visuales para el generador e invariantes técnicas. La condensación propuesta se basa en resolver obligaciones y emitir solo las aplicables, con trazabilidad; no en concatenar skills completos ni imponer una longitud universal. Los ejemplos no se han enviado al generador ni acreditan equivalencia generativa.

La personalidad previa a la geometría del caballito es una guía útil: intención, conducta y contraste cómico deben informar la silueta y actuación. Su arrogancia, líneaS, pose concreta y ojos entrecerrados son elecciones de ese personaje, no reglas globales de Doodle. El addendum propone texto artístico y arquitectura `composicion-prompt-imagen`, contrasta recomendaciones oficiales/externas y distingue parámetros comerciales de los realmente expuestos por `image_gen`. Todo queda como propuesta documental; las marcas compactas siguen experimentales.

## Recomendación y siguiente decisión

1. **Mantener la aceptación artística V2.1** ya declarada, sin activar el perfil globalmente en esta operación.
2. **No integrar todavía la enmienda técnica de marcas compactas.** La evidencia favorece supervivencia y separación en los casos estudiados, pero no fidelidad estable de forma/tamaño ni actuación temporal deliberada.
3. Preparar, si el Owner lo autoriza posteriormente, una corrección de diseño que trate por separado selección de tinta tenue, reconstrucción de marcas y reparto temporal/gesto de mano. No confundir simplificar cobertura con autorización para borrar paths.
4. Considerar el skill independiente de composición propuesto, con contrato de capacidades verificadas y auditoría de obligaciones perdidas. Mantener reglas de proveedor separadas del conocimiento común y preservar la autonomía del dibujante. Su implementación y pruebas generativas requieren una autorización posterior.

Esta entrega no modifica dictámenes históricos, no declara aprobado el coloreado o la animación general, ni amplía la campaña. Se detiene para evaluación del arquitecto y del Owner.
