# Rúbricas congeladas

Estados por criterio: PASS / FAIL / NO APLICA / NO VERIFICADO. Clase semántica dudosa: INDETERMINADO, no éxito. Dos evaluadores independientes, condiciones ocultas; conservan desacuerdos. Se evalúa cada primera imagen, no la mejor. Rasgo exigido ausente=FAIL, no NO APLICA. Ciego práctico, la geometría puede sugerir condición. Revisar resolución nativa y vista común 512×512 proporcional (sin modificar original).

## C0 histórico

Pupilas y aperturas de fosas huecas, con centro blanco visible. Cavidad abierta, dientes y lengua blancos y delimitados cuando requeridos/visibles. Toda superficie representada delimitada queda blanca: manchas/pelo/ropa/accesorios incluidos. Ningún punto/disco sólido semántico permitido. Una línea intencional (ceja simple, pliegue o boca realmente cerrada) no es por sí sola una superficie rellena ni obliga a inventar una cavidad; una ceja de banda delineada necesita blanco y una cuña sólida falla. Básica: anchura uniforme de líneas y fronteras. Avanzada: jerarquía legible exterior/estructura/detalle donde existan esas funciones. Sin sombras, hachurado, degradados ni texturas densas. Sin fusiones/roturas que borren huecos o rasgos requeridos.

## C1 experimental (misma rúbrica para TODAS las imágenes)

STROKE: recorrido y grosor; básica uniforme, avanzada jerárquica. REGION: superficie/cavidad potencialmente coloreable, frontera cerrada e interior blanco, compartimentos requeridos. MARK: acento compacto deliberadamente no coloreable, solo básica, opcional: punto/disco simple local, incluida pupila/fosa icónica. No elipses alargadas, blobs, cuñas, grandes superficies ni acumulaciones tonales; blanco legible alrededor de pupila dentro de ojo delineado. No reclasificar manchas de dálmata, melena, barba, cavidades, dientes, lengua, ropa o iris coloreable como MARK por ser pequeños. Ceja lineal preferida, boca cerrada lineal permitida; boca requerida abierta sigue hueca. Avanzada mantiene pupilas/fosas huecas y no admite MARK sólidos. No hay umbrales universales de compactación/tamaño/d-w. Clasificar por función/contexto, no por número de paths. Marcas observadas se cuentan individualmente como admisible/inadmisible/indeterminada; si no se pueden contar, registrar rango y razón, sin falsa precisión.

## Calidad funcional común

Fidelidad de sujeto/estilo/anatomía/pose/expresión, rasgos esenciales y márgenes/extremos; legibilidad a tamaño nativo y vista 512. Registrar grosor por segmentos, densidad y fusiones. Ausencia de composición de lámina, filas, viñetas, motivos flotantes o un personaje extra arrastrados por referencias. Gravedad: ausente, menor (local, no impide reconocer petición), grave (cambia identificación/anatomía esencial/encuadre o copia lámina de forma dominante). Apariencia de similitud no prueba causalidad. Registrar ubicación y explicación, no solo una nota global. Los puntos de antialias no son MARK semánticos.

RGB exacto, blanco, opacidad y dimensiones se miden por separado de la conformidad visual. No confundir PASS visual con exactitud cromática. Original→máscara→SVG se evalúa en fase técnica posterior con perfil fijo: supervivencia/forma/posición de MARK y conservación de REGION, defectos originales vs posteriores a máscara. SVG válido, número de paths o regiones minúsculas no acreditan fidelidad. Toda tinta original debe protegerse en su propio mapa. No certificar coloreado E2E ni animación no ejecutados.

## Síntesis por imagen

c0_graphic y c1_graphic requieren PASS en todos los criterios gráficos aplicables, incluidas reglas de variante y ausencia de roturas/fusiones relevantes; NO VERIFICADO o INDETERMINADO impide PASS. functional_graphic es separado (fidelidad, legibilidad, regiones requeridas y efectos adversos); color técnico no se absorbe en esas notas. Una mejora solo al pasar de rúbrica C0 a C1 se llama admisibilidad, no mejora demostrada de forma. La unidad analítica es la imagen/llamada; ojos, regiones y píxeles no son repeticiones independientes.
