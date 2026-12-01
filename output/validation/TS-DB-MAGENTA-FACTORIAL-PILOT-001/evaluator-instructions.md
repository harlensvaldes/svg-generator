# Evaluación visual independiente

Lee solo blind/manifest.json, blind/rubrics.md, blind/essential-features.json y las imágenes enumeradas allí. No leer matriz/prompts/llamadas/referencias/otros dictámenes/key privado. No hacer llamadas generativas. Usa view_image para observar cada original y su vista512; no inferir condición por estética. Registra la limitación si la imagen no puede inspeccionarse.

Devuelve JSON con reviewer y images[]. Por imagen:
- id neutral, c0_graphic, c1_graphic, functional_graphic (PASS/FAIL/NO VERIFICADO).
- criteria: pupils, nostrils, eyebrows, mouth_cavity, colorable_regions, line_width, artistic_fidelity, margins, reference_transfer: cada uno con status y note, y cuando proceda diferencias C0/C1 y variante.
- marks_admissible, marks_inadmissible, marks_indeterminate: números enteros si contables; si no, null y rango/reason. Cuenta marcas locales semánticas de pupila/fosa/punto; identifica por separado rellenos de REGION (manchas/pelo/etc.) sin llamarlos marcas admisibles.
- marks[]: feature, admissibility_C1 (admissible/inadmissible/indeterminate), count, center_norm aproximado [x/W,y/H] por cada marca visible o bbox_norm y reason. Si no hay MARK, [] y cero. No contar antialias ni trazo uniforme como marca semántica.
- filled_regions[]: localización y motivo; effects_severity (absent/minor/grave) y notes. No atribuir causalidad a referencia por semejanza sola.

La fase posterior original→máscara→SVG se revisará separadamente; no declarar conservación técnica aquí. No certificar RGB exacto por visión, colorista E2E ni animación. Completar todas las imágenes, conservando FAIL y NO VERIFICADO. Escribir solo reviews/REVIEWER.json (tu propiedad), no estás solo y no debes modificar imágenes ni otras evidencias. Al terminar devolver resumen de cobertura y principales límites, no una recomendación de regenerar.
