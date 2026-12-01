# MAGENTA-CONTRACT-IMPLEMENTATION-001

TS-DB-MAGENTA-CONTRACT-IMPLEMENTATION-001 · 1 de diciembre de 2026.

Candidato experimental construido y empaquetado. Verificación técnica local y portabilidad documental comprobadas; **no aprobado funcionalmente**, eficacia generativa no evaluada, evaluación del arquitecto y decisión del Owner pendientes. Cero llamadas generativas; factorial no ejecutado.

## Candidato e inventario

[ZIP independiente del candidato](trazostudio-magenta-c1-experimental.zip) · [SHA-256 del ZIP](trazostudio-magenta-c1-experimental.zip.sha256) · [SKILL.md](trazostudio-magenta-c1-experimental/SKILL.md) · [README](trazostudio-magenta-c1-experimental/README.md) · [galería](trazostudio-magenta-c1-experimental/previews.html) · [índice positivo](trazostudio-magenta-c1-experimental/generator-index.json) · [inventario CSV](inventory.csv).

El ZIP incluye únicamente la carpeta independiente del candidato: instrucciones, tres módulos completos, clases, validación, comparación C0/C1, guía diagnóstica, procedencia, resumen de límites, assets, catálogo, índice, scripts reproducibles y manifiesto. No requiere checkout, motor, API ni rutas de este equipo para interpretar instrucciones o utilizar sus PNG. No se instaló en .agents ni sustituyó producción.

Diez assets nuevos: P11/P12 maestros básicos, P13 composición SVG/PNG y D11/D12/D13 diagnósticos SVG/PNG. Dos copias avanzadas históricas SVG/PNG se incluyen además para portabilidad, sin modificación ni nueva aprobación. La reserva histórica de dientes permanece en provenance.json; no se reescribe el expediente anterior.

| Archivo | Función / variante | Dimensiones |
|---|---|---|
|[assets/positive/basic-strokes-marks-v2.svg](trazostudio-magenta-c1-experimental/assets/positive/basic-strokes-marks-v2.svg)|positive-master / basic|1024 × 512|
|[assets/positive/basic-regions-v2.svg](trazostudio-magenta-c1-experimental/assets/positive/basic-regions-v2.svg)|positive-master / basic|1024 × 512|
|[assets/positive/positive-basic-experimental-v2.svg](trazostudio-magenta-c1-experimental/assets/positive/positive-basic-experimental-v2.svg)|positive-composite / basic|1024 × 1024|
|[assets/diagnostic-human-only/common-rules-v2.svg](trazostudio-magenta-c1-experimental/assets/diagnostic-human-only/common-rules-v2.svg)|human-diagnostic / human-only|1024 × 1536|
|[assets/diagnostic-human-only/basic-experimental-v2.svg](trazostudio-magenta-c1-experimental/assets/diagnostic-human-only/basic-experimental-v2.svg)|human-diagnostic / human-only|1024 × 1536|
|[assets/diagnostic-human-only/advanced-v2.svg](trazostudio-magenta-c1-experimental/assets/diagnostic-human-only/advanced-v2.svg)|human-diagnostic / human-only|1024 × 1536|
|[assets/positive/positive-basic-experimental-v2.png](trazostudio-magenta-c1-experimental/assets/positive/positive-basic-experimental-v2.png)|positive-raster / basic|1024 × 1024|
|[assets/diagnostic-human-only/common-rules-v2.png](trazostudio-magenta-c1-experimental/assets/diagnostic-human-only/common-rules-v2.png)|human-diagnostic / human-only|1024 × 1536|
|[assets/diagnostic-human-only/basic-experimental-v2.png](trazostudio-magenta-c1-experimental/assets/diagnostic-human-only/basic-experimental-v2.png)|human-diagnostic / human-only|1024 × 1536|
|[assets/diagnostic-human-only/advanced-v2.png](trazostudio-magenta-c1-experimental/assets/diagnostic-human-only/advanced-v2.png)|human-diagnostic / human-only|1024 × 1536|
|[assets/legacy-c0/positive-advanced.svg](trazostudio-magenta-c1-experimental/assets/legacy-c0/positive-advanced.svg)|legacy-positive / advanced|1024 × 1024|
|[assets/legacy-c0/positive-advanced.png](trazostudio-magenta-c1-experimental/assets/legacy-c0/positive-advanced.png)|legacy-positive / advanced|1024 × 1024|

## Comparación documental C0/C1

[Comparación portable completa](trazostudio-magenta-c1-experimental/references/comparison-c0-c1.md). C0 prohíbe rellenos en todos los rasgos. C1 mantiene REGION hueca y define MARK como acento deliberadamente no coloreable, opcional y limitado a básica; STROKE y fronteras básicas mantienen anchura uniforme. Avanzada conserva jerarquía, anatomía delimitada y ningún permiso de MARK sólido. El común define permisos condicionados en lugar de prohibir todo relleno y contradecirse después.

COMMON, BASIC y ADVANCED son copias textuales exactas de los tres bloques del diseño aceptado, contrastadas mecánicamente al ensamblar y al cerrar. Las instrucciones operativas y la validación del candidato aplican la misma distinción por función; no hay umbrales universales derivados de d/w. Los diagnósticos solo se leen por humanos y el índice generativo enumera dos PNG positivos explícitos con variante, función, procedencia y SHA-256. No hay carga automática.

La futura batería se limita por la instrucción vigente a otra operación independiente que comenzará con máximo 24 llamadas de viabilidad. El presupuesto 96/120 del diseño no se convierte en autorización activa. No se incluye un ejecutor generativo.

## Verificación de los catorce requisitos

| Requisito | Resultado y alcance |
|---|---|
|1. Validez documental|quick_validate: Skill is valid; frontmatter y ensamblaje verificables. No prueba eficacia del skill.|
|2. Referencias relativas|Todos los enlaces Markdown internos resueltos y contenidos en el paquete; rutas del catálogo/índice existentes.|
|3. Común/variantes|Tres módulos idénticos al diseño; revisión humana e independiente sin contradicción material identificada.|
|4. Validación|REGION, MARK y grosor se evalúan por separado; criterios visual, cromático, extracción, coloreado y animación no se confunden.|
|5. Avanzada|Prohíbe MARK sólidos expresamente. Referencia avanzada exacta, hueca y fuera de la biblioteca positiva básica nueva.|
|6. Básica|Excepción limitada a puntos/discos compactos; no superficies, manchas, cuñas, blobs alargados ni sombreado por acumulación.|
|7. SVG|Seis SVG nuevos y copia avanzada: XML, dimensiones/viewBox, recursos autocontenidos, IDs y elementos del subconjunto comprobados.|
|8. Geometría|Básica de ancho 8; MARK discos sin stroke; separación mínima muestreada P11=28, P12/P13=24; tres límites compartidos verificados. Son objetivos de asset, no reglas universales.|
|9. Blanco|Once sondas de blanco exacto 5×5, compartimentos y áreas verificadas; once componentes blancos cerrados en P13.|
|10. MARK|Seis núcleos 5×5 magenta exacto y lectura local nativa/512; centros conservados en la extracción y protegidos.|
|11. PNG|Cuatro nuevos y uno histórico: RGB, dimensiones correctas, alpha efectivo 255, distribución RGB y antialias registrados.|
|12. Reproducción|Seis SVG reconstruidos y cuatro PNG reexportados idénticos; las dos copias históricas siguieron idénticas. Misma plataforma/renderer, no garantía interplataforma.|
|13. Diagnósticos|Ninguna de las tres láminas SVG/PNG está en el índice generativo.|
|14. Portabilidad|ZIP extraído y verificado con Python -S/-B, reconstrucción de SVG/catálogo/índice y hashes sin importar TrazoStudio ni paquetes externos. PNG canónicos reutilizados en ese smoke.|

Evidencia: [verification.json](verification.json), [reproducibilidad](reproducibility.json), [smoke portable](portable-smoke.json), [rasterizador](rasterizer.json), [revisión visual](visual-review.json) y [lectura independiente](independent-review.md). La revisión independiente fue documental/de scripts/medidas, no generativa ni visual. El hallazgo menor del README se corrigió antes del empaquetado.

## Procesamiento determinista existente

Se procesaron tres entradas nuevas: P11, P12 y P13. Los PNG de P11/P12 son recortes superiores/inferiores a escala 1 de P13; los subárboles SVG de la composición se comprobaron idénticos a los maestros. No se presentan esos recortes como rasterizaciones independientes del SVG maestro. Se conservan original.svg/png, máscara real PNG/NPY, dos informes de extracción, SVG negro intacto, previsualizaciones, mapas y permisos de segmentación en processing/.

Se utilizó convert_image con el perfil íntegro magenta de SKETCH-EXTRACTION-BASELINE-001; las doce fuentes que registró esa baseline coinciden por hash. build_regions/RegionOptions() son las implementaciones locales existentes, cuyos hashes se fijan en engine-configuration.json; se conservan sus cambios locales preexistentes. No se introdujo otro algoritmo. La avanzada histórica no se repitió: no es nueva y conserva su evidencia anterior.

|Entrada|Tinta máscara|Paths|Regiones original → extraído|IoU|Recall|
|---|---:|---:|---|---:|---:|
|[P11](processing/P11/comparison.png)|12266|12|1 → 1|0.9725|0.9892|
|[P12](processing/P12/comparison.png)|30913|11|10 → 10|0.9720|0.9858|
|[P13](processing/P13/comparison.png)|43179|23|11 → 11|0.9692|0.9872|

Seis extracciones, dos por entrada, produjeron máscara y SVG idénticos por pareja. Los componentes blancos crudos mantienen también 1/10/11 antes y después; los recuentos no dependen solamente de que el cierre topológico del segmentador repare un hueco. Los diez puntos de REGION de P12 y su traslación en P13 permanecen editables; los cinco MARK de P11 y el MARK interior de P12 se conservan como tinta protegida, no editable. El interior envolvente sigue disponible y los dientes, lengua y cavidad conservan regiones separadas.

El SVG del motor es negro. Para segmentar geometría reconstruida se conserva además una copia que sustituye únicamente #000000 por #FF00FF, verificada por igualdad salvo color. Es diagnóstico, no prueba de una ruta productiva de coloreado del SVG negro. [Resultados completos](engine-results.json) y [configuración/hash](engine-configuration.json).

## Desviaciones, incidencias y límites

No se identifica una desviación geométrica material del diseño. Se concretaron determinísticamente posiciones y curvas abiertas dentro de las envolventes autorizadas; ojo 120×88, pupila 24, dientes 72×64 y grosor 8 conservados. Letras diagnósticas vectoriales autocontenidas y sin fuentes. La composición incrusta maestros sin escalado. El nuevo tamaño blanco de dientes se mide por separado: cada uno tiene 1469 píxeles blanco exacto y distancia inscrita máxima 16.6433 px; no cambia retroactivamente la reserva de dientes anteriores.

La prueba inicial preflight falló por candidato todavía inexistente y luego pasó. Una sonda de MARK inicialmente usaba coordenadas de la celda equivocada; se corrigió el verificador sin modificar geometría y se repitió la comprobación completa. El README describía seis exportaciones; se corrigió a las cuatro implementadas. No hubo errores del motor en las seis conversiones finales.

La reconstrucción no es píxel a píxel idéntica: se observan ligeras diferencias de borde y unión. P13 pierde 551 píxeles de tinta frente a la máscara original. Si se usa la reconstrucción como nueva fuente, 329 píxeles originalmente de tinta quedarían editables; la protección propia de cada imagen no recupera los píxeles perdidos de otra. Toda la tinta del original sí está protegida por su propio mapa. Se preserva y utiliza ese original para coloreado; no se certifica una sustitución automática por el raster del SVG.

Las medidas de separación son muestreo vectorial denso con tolerancia numérica de 0,1 unidades, no prueba analítica por intervalos. Los cuatro PNG nuevos contienen bordes suavizados, no exclusivamente dos RGB. Sus núcleos de blanco/magenta y opacidad se verifican separadamente. No se prueba equivalencia de PNG entre renderizadores, contactos/fusiones arbitrarios, reducción interna de referencias por un proveedor ni personajes completos.

No se ejecutó exportación de pintura E2E ni animación en VideoScribe. La lectura independiente de casos no es prueba de conducta real de un generador. La verificación técnica del paquete no acredita eficacia generativa, aceptación funcional ni seguridad anatómica universal de MARK.

## Integridad y cierre

Se conservaron 7837 archivos preexistentes inventariados en fuentes, tests, skills, configuración local, baselines, imagegen y evidencias anteriores; HEAD permanece igual. [Integridad final](integrity-final.json). La operación solo escribe en el expediente autorizado; los avisos Git del ignore global no sustituyen esa comparación de bytes. No se afirma inventario de todo el disco.

El manifiesto del candidato cubre 33 archivos, excluyéndose a sí mismo. El ZIP contiene esa carpeta con su manifiesto; CRC y SHA-256 de miembros contrastados. El manifiesto del expediente cubre además informe, scripts de evaluación y evidencias, excluyéndose a sí mismo. El checksum lateral identifica el ZIP independiente. Los servidores locales de rasterización se detuvieron al concluir las capturas.

Estado final: construcción determinista y verificación técnica local completadas con límites documentados; candidato experimental no aprobado funcionalmente. Arquitecto y Owner pendientes. Generación y factorial no ejecutados. Detenerse aquí; la futura viabilidad requiere otra operación y máximo 24 llamadas iniciales.
