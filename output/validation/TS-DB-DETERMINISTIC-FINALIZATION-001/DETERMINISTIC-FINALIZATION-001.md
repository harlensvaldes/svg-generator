# DETERMINISTIC-FINALIZATION-001

## Dictamen para arquitectura y Owner

**La adaptación de lienzo de P06 es viable en el caso comprobado. La normalización cromática con conservación integral de geometría, detalles y fidelidad de SVG no ha quedado acreditada.** El prototipo cromático aquí presentado es una prueba negativa y no debe integrarse ni usarse para entregar bocetos. Se identificó una vía de render concurrente reproducible en este equipo, con limitaciones indicadas abajo. La conformidad global de producción sigue pendiente. Los dictámenes históricos de la campaña no se modifican.

[Galería de los once pares](gallery.html) · [Mediciones y hashes](results.json) · [Verificación independiente](verification.json) · [Código experimental](experiment.py) · [Original de campaña](../TS-DB-INTEGRATED-PRODUCTION-TEST-001/INTEGRATED-PRODUCTION-TEST-001.md).

## Capacidades existentes

Se inspeccionaron `svg_generator.image.magenta_ink_mask`, `prepare_image`, `engine.convert_image`, `tracing.extract_strokes` y la evidencia anterior. La máscara del motor selecciona magenta según diferencias entre canales y no considera tinta todo píxel no blanco. `convert_image` ofrece un callback diagnóstico de máscara y las opciones de la campaña (`layer=strokes`, `ink_mode=magenta`, demás valores predeterminados). El cálculo de grosor también usa gris y luminancia, por lo que conservar la máscara no garantiza que el SVG resultante conserve geometría. Pillow, NumPy y SciPy existentes permiten crear lienzos, hacer cálculos y comparar componentes sin tocar el motor. No se encontró una capacidad ya acreditada de normalización que satisfaga todos los requisitos aquí pedidos; la máscara existente no constituye por sí misma esa capacidad.

## Método cromático experimental y resultados

Se procesaron los once PNG identificados por la campaña. Se leyó cada original, se calculó la máscara real del motor y se creó un PNG separado. La prueba estima cobertura con el mínimo de las diferencias R−G y B−G; mantiene solo antialias débil a un píxel de la máscara y recorta la fuerza en núcleos intensos a magenta exacto. Los umbrales 20 y 180 son experimentales, no parte del contrato. No se clasificó todo lo no blanco como tinta, no se hizo esqueletización ni conversión de rellenos a contornos y no se alteraron los originales. **El criterio no protege suficientemente toda tinta visible fuera de la máscara ni el aspecto de toda tinta dentro de ella.**

Todos los originales tenían cero píxeles exactamente `#FF00FF`; los derivados contienen píxeles `#FF00FF` y `#FFFFFF` y únicamente tonos `(255, G, 255)` en bordes. Esto prueba que se puede construir esa paleta en un derivado, **no que todos los núcleos e interiores estén correctamente clasificados**, ni que la normalización satisfaga el contrato. La distribución y colores dominantes de cada par figuran en `results.json`.

En los once pares la máscara diagnóstica anterior y posterior coincide píxel a píxel (XOR 0). Por ello también coinciden matemáticamente sus componentes de tinta 8-conexos y todos sus huecos de fondo 4-conexos, incluidos los relevantes en esa máscara; las cifras están en el JSON. Esta propiedad solo cubre la máscara binaria seleccionada, no todas las tonalidades visibles del original ni la forma de los SVG. Se registraron píxeles oscuros fuera de máscara que cambiaron: por ejemplo, 39 en P06 y 74 en P03-02. El conteo no demuestra por sí solo si son detalles útiles, pero impide afirmar conservación raster completa.

Los once SVG tienen bytes diferentes y su secuencia de geometrías `d` no es idéntica. El número de paths cambia, por ejemplo, de 902 a 944 en P06 y de 1268 a 1321 en P03-01; el recuento no es una métrica de calidad. La igualdad de máscara no evita cambios en anchuras y trazados, coherente con la dependencia de luminancia del motor. El SVG original de P01-01 se reprodujo byte a byte en un proceso independiente, por lo que la diferencia observada en ese caso no se atribuye simplemente a una repetición no determinista.

Inspección localizada efectivamente realizada:

- [P01-01, rostro](P01-01/face-four-way.png): original y derivado arriba; render antes y después abajo. Ojos y nariz permanecen huecos y la lectura del rostro se conserva en esta vista; hay diferencias de render. El recorte abarca `(390,290,460,270)` a escala 1:1.
- [P06-01, rostro](P06-01/face-before-after-2x.png): caja `(365,140,240,190)`, ampliación 2× por vecino más cercano. El derivado aclara visiblemente pestañas y contornos de ojos; los labios siguen rellenos. Esto es un fallo del prototipo y no una corrección artística. La comparación localizada de los SVG para los otros diez casos, y las regiones críticas adicionales, quedan **no verificadas**; no se infiere fidelidad universal.

La comparación de renders P01-01, con idéntico viewport, contabiliza 35.394 píxeles RGB diferentes sobre 1254×1254, incluidos cambios de antialias y grosor. No se impone un umbral de aceptación. [Renders y diferencia](P01-01/render-difference.png). El conteo de paths ni la diferencia de píxeles certifican por sí solos impacto funcional. La galería muestra original, derivado y XOR de máscara para todos los casos; blanco en esta última significa cero diferencias binarias, no imagen idéntica.

## P06: adaptación de lienzo

El [derivado de padding](P06-padding.png) coloca los 941×1672 píxeles RGB decodificados originales en `(2,4)` dentro de un lienzo blanco 945×1680: 2 píxeles a izquierda y derecha y 4 arriba y abajo. Se comprobó igualdad exacta del rectángulo original, blanco en todo el espacio añadido, ausencia de escalado o recorte y `945×16 = 1680×9 = 15120`. La máscara del motor en el lienzo nuevo coincide exactamente con la máscara original trasladada `(2,4)` y rellenada con falso: XOR 0. El original en archivo conserva su hash y bytes. El padding no normaliza sus colores ni corrige labios sólidos. Esto acredita la operación para esta entrada y configuración; no afirma equivalencia del SVG bajo traslación, que no se ha comparado.

## Reproducibilidad y render

Los once PNG experimentales se reprodujeron byte a byte en otro proceso con las versiones registradas en `results.json`; se verificó nuevamente el SHA-256 de cada original. El PNG de padding se codificó dos veces en la misma ejecución con hash igual; la prueba en proceso independiente de ese padding queda pendiente. La repetición de la extracción original se hizo independientemente para P01-01, no para los once SVG ni para todo entorno.

Se reutilizó Edge Chromium instalado (158.0.4370.45), headless, con un directorio temporal de perfil distinto para cada proceso, ejecutando simultáneamente los dos SVG de P01-01. Ambos renders terminaron con código 0; al repetir la ejecución concurrente, ambos PNG conservaron sus hashes. [Primera ejecución](renderer-check-first.json), [segunda](renderer-check.json), [script](render_compare.py). El primer intento sin los flags adicionales falló por GPU; la vía que funcionó usa los flags de la evidencia previa, incluidos `--in-process-gpu`, `--disable-gpu-sandbox` y `--no-sandbox`. Esto reduce aislamiento del navegador: limitar la vía al tratamiento local confiable y valorar el entorno antes de un uso más amplio. No se acredita portabilidad a otras máquinas ni ausencia total de errores de entorno. No se añadieron dependencias ni servicios.

## Pendientes y propuesta sin aplicar

1. Rechazar este remapeo; estudiar otra normalización que preserve también tonos de tinta visibles y detalle no seleccionado, con controles de ambigüedad y rechazo cuando no pueda demostrarse la conservación. Repetir imágenes, regiones críticas, máscara, SVG y renders con evidencia suficiente antes de cualquier integración. La igualdad de máscara no debe convertirse en criterio único.
2. Si arquitectura y Owner aceptan posteriormente la operación de padding, proponer en `formatos-boceto` una fase explícita y trazable de adaptación únicamente por espacio blanco, con comprobación de ratio, traslación y preservación de píxeles; nunca cambiar el contrato ni el original. La prueba presente no modifica el skill.
3. Proponer a `validacion-boceto` verificar por separado original y derivado, máscara, regiones relevantes, aspecto raster y SVG, documentar cambios y detener la entrega si las garantías fallan. En `trazostudio-magenta`, documentar solo tras una solución validada que el derivado es una etapa técnica explícita; no cambiar el rol artístico ni asumir que la paleta reparada acredita el resto.
4. Persisten los incumplimientos artísticos y topológicos de la campaña: grosor variable P01, respiraderos sólidos P02 inicial, acumulación en manilla P04, fosas sólidas P05 y labios sólidos P06, además de irregularidades de extracción ya registradas. Ninguno se resuelve por cambiar RGB o añadir márgenes. C y A, conformidad global y promoción de RC no se han evaluado ni autorizado.

Se termina aquí y se espera evaluación del arquitecto y decisión del Owner. No hubo llamadas generativas, cambios de skills activos, agente, motor, contratos o baselines, ni commits.
