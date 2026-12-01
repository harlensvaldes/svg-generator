# FINAL-TECHNICAL-DECISIONS-001

## Decisión técnica propuesta

La pureza RGB exacta **no es una necesidad técnica universal demostrada** para la extracción estática existente: la selección magenta compara canales y acepta una familia de tonos, y los once originales de la campaña carecían de píxeles `#FF00FF` exactos y aun así produjeron máscaras y SVG. Esa evidencia es acotada y no demuestra que cualquier tono cercano sea apto ni que el coloreado futuro funcione. La pureza exacta sigue siendo una **obligación gráfica vigente** hasta que se apruebe expresamente un cambio. No se altera ni se reclasifica la campaña.

Conviene distinguir cuatro hechos: **solicitud** al generador (magenta y blanco exactos como objetivo); **resultado real** (medir RGB y antialias, sin atribuir desviaciones a una causa no probada); **identificación técnica** (inspeccionar la máscara y las zonas ambiguas que omite o incluye); y **aptitud funcional** (comparar original, máscara y SVG, y comprobar aparte cualquier destino posterior). Que se detecte tinta no demuestra por sí solo ni fidelidad ni conformidad gráfica.

La función `magenta_ink_mask` usa diferencias entre R/G y B/G, no igualdad RGB. `tracing.extract_strokes` también usa luminancia para grosor; en el experimento anterior la máscara idéntica no impidió diferencias en los once SVG y en P06 apareció pérdida de intensidad visible. Por eso se descarta ese normalizador y no se propone otro. La campaña archivada revisó extracción estática, no todas las superficies editables ni el coloreado final. [Campaña](../TS-DB-INTEGRATED-PRODUCTION-TEST-001/INTEGRATED-PRODUCTION-TEST-001.md) · [finalización anterior](../TS-DB-DETERMINISTIC-FINALIZATION-001/DETERMINISTIC-FINALIZATION-001.md).

Para el futuro coloreado sobre el original, `flat_color_regions.pixel_permissions` distingue tinta detectada, protección de magenta y franja, y píxeles editables casi blancos mediante condiciones existentes específicas de esa implementación. `paint_reveal.prepare_paint_image` usa otros criterios para fondo y tinta. Esas reglas no son una tolerancia cromática universal: franjas pálidas pueden quedar fuera de la máscara, y ruido casi blanco puede afectar protección o editabilidad. Preservar el original, revisar los bordes, huecos, regiones de interés y protección contra sobrepintado con evidencia concreta; el coloreado E2E no se ha ejecutado y su aptitud queda **NO VERIFICADA**. Los umbrales presentes en el código son detalles actuales de implementación, no criterios de aceptación general.

## Texto contractual para decisión, sin aplicar

Texto exacto vigente en `trazostudio-magenta/SKILL.md`, reglas invariantes:

> - Tinta de todos los trazos: #FF00FF (255, 0, 255).
> - Fondo e interiores: #FFFFFF (255, 255, 255).

Texto exacto vigente en `references/validation.md`:

> Con acceso a píxeles, medir dimensiones, aspecto, RGB y opacidad; distinguir exactitud, antialiasing y relleno real. Sin acceso, no certificar RGB exacto. No inventar tolerancias para convertir un incumplimiento en conforme.

**Alternativa propuesta**, sujeta a aprobación conjunta y a actualizar coherentemente las referencias afectadas:

> - Solicitar al generador tinta magenta #FF00FF (255, 0, 255) para todos los trazos y fondo e interiores blancos #FFFFFF (255, 255, 255). Mantener las demás prohibiciones de relleno y obligaciones geométricas.
> - Registrar los colores realmente obtenidos y distinguir núcleos, superficies y antialiasing. La falta de coincidencia RGB exacta no implica por sí sola rechazo por color si, para el caso y destino declarados, la evidencia confirma identificación de tinta y fondo, continuidad, huecos, fidelidad de extracción y ausencia de pérdida significativa atribuible al color. No fijar una tolerancia numérica universal ni interpretar la detección de magenta como aceptación automática.
> - La extracción estática, la protección de tinta y la editabilidad para coloreado son verificaciones distintas. Declarar NO VERIFICADA cualquier etapa sin evidencia; para una entrega que requiera coloreado, verificar específicamente protección de tinta y regiones editables antes de afirmar aptitud para ese destino.
> - Conservar originales y registrar las discrepancias, la evidencia y el dictamen según el contrato vigente en el momento de la evaluación. Una desviación cromática que impida demostrar el destino exigido queda pendiente de corrección o decisión humana.

El prompt común en inglés seguiría solicitando exactamente `#FF00FF` y `#FFFFFF`; la propuesta cambiaría el criterio de aceptación del resultado, no pediría una paleta distinta ni dispensaría rasgos artísticos o topológicos. La aceptación del nuevo texto no resolvería automáticamente los defectos ya detectados. Cualquier excepción para un encargo tendría que respetar su petición específica. El texto y el posible cambio de `validacion-boceto` y referencias de ambas variantes quedan pendientes de decisión, sin ediciones activas.

## Adaptador candidato

[Código](canvas_adapter.py) · [pruebas](test_canvas_adapter.py) · [P06 derivado](P06-adapted.png) · [registro](P06-adaptation.json).

Ejemplo desde este directorio:

```text
python canvas_adapter.py origen.png derivado-nuevo.png 9 16
```

Reduce la razón `p:q`, escoge el menor entero `k` que contiene el raster (`W=p*k`, `H=q*k`) y centra con desplazamientos enteros; el píxel impar sobrante queda a derecha o abajo. Copia píxeles sin interpolación y añade blanco opaco exclusivamente. Comprueba razón por multiplicación entera, bytes de píxeles, franjas blancas y lectura de vuelta del PNG; calcula hashes y registra rectángulo, dimensiones, desplazamiento y márgenes. La creación exclusiva impide sobrescribir un destino existente o el original.

Alcance deliberado: PNG de una sola imagen RGB o RGBA totalmente opaco, sin orientación no trivial ni metadatos de transparencia o gestión cromática; modos, transparencia y metadatos citados se rechazan. Otros metadatos no se garantizan en el derivado. No soporta dimensiones de salida fijas, alineación óptica ni recorte; una ampliación puede generar un margen compositivo excesivo y requiere revisión. El tamaño de salida no tiene un límite propio configurable: evaluar recursos antes de usar razones extremas. El candidato vive en este expediente, no está instalado en `formatos-boceto` y necesita revisión antes de integración.

Resultado: `python -m unittest -v test_canvas_adapter`, **4 pruebas, OK**, incluyendo horizontales, verticales, cuadrados, padding impar, RGBA opaco, repetición, parámetros inválidos, transparencia y archivo existente. P06 produce 945×1680, offset `(2,4)`, márgenes `(2,4,2,4)` y mantiene el SHA-256 del original; el PNG coincide por hash con el padding ya comprobado en la finalización anterior. Se ejecutó otra vez en proceso separado y el hash de salida coincide. La correspondencia de máscara trasladada se acreditó en la prueba anterior para ese mismo PNG; no se generaliza la aptitud del SVG ni el encuadre.

## Renderizado concurrente

Se revisaron las alternativas disponibles en este entorno: en el entorno Python del proyecto no están presentes CairoSVG, Playwright, PyMuPDF, Skia ni bindings Qt; no se encontraron los ejecutables `inkscape`, `resvg` o `rsvg-convert` en PATH. Esto no demuestra que no existan otras instalaciones fuera del entorno examinado.

Se probaron dos sesiones Edge Chromium headless concurrentes con perfiles temporales distintos, sin `--no-sandbox` ni `--disable-gpu-sandbox`; ambas agotaron 45 segundos. [Procedimiento](check_renderer.py) · [resultado](renderer-sandbox-probe.json). La prueba anterior con esas desactivaciones produjo renders repetibles, pero no se recomienda como configuración ordinaria de producción. No hay aquí una alternativa concurrente con sandbox suficientemente demostrada; mantener render **NO VERIFICADO** donde falte una vía aprobada. Propuesta: comprobar en el entorno de ejecución autorizado un renderer aislado disponible, con perfiles por sesión, sandbox activo y pruebas concurrentes repetidas antes de adoptarlo. No se añade infraestructura.

## Cierre

No se ejecutaron llamadas generativas, normalización cromática nueva, coloreado ni animación. No se modificaron agente, skills activos, motor, contratos, originales ni baselines; no se creó commit ni se promovió la RC. El expediente se detiene a la espera de evaluación del arquitecto y decisión del Owner.
