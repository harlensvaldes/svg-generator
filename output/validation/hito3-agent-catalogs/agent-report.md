# Prueba funcional Hito 3 — dos encargos independientes

Fecha: 2026-12-03. Perfil experimental recibido nativamente en el contexto del agente dibujante-bocetos y leído también de `.codex/agents/dibujante-bocetos.toml`; sin discrepancia observada. No se modificaron perfil, skills, código ni catálogos. Versiones leídas: formatos-boceto 0.3.0; trazostudio-magenta 1.0.0; validacion-boceto 0.1.2; estilos-ilustracion y estilos-coloreado 0.1.0. Contrato docs/hito-3-catalogos-estilos.md leído.

Los dos comandos de commands.txt se ejecutaron desde la raíz y devolvieron exit 0. Sus JSON se conservaron. Se usaron sus guías para construir prompts independientes: A sin bloques monocromos; B con común y avanzada íntegros, resolviendo campos. Herramienta integrada image_gen, transparent_background=false, sin imágenes de referencia ni referencia cruzada. Una llamada por caso, cero correcciones.

## Resultados

| Caso | Resolución efectiva | Archivo | Resultado |
|---|---|---|---|
| A: hipopótamo completo, tres cuartos, alegre, Doodle avanzado y color plano | doodle / advanced / ilustracion-color / color-plano | A-original.png | Imagen a color realmente generada; contrato completo NO CONFORME |
| B: hipopótamo completo, tres cuartos, alegre, Doodle avanzado | doodle / advanced / boceto / sin-color | B-original.png | Boceto realmente generado; inspección visual compatible con contrato, con observaciones |

Ambos originales: RGB, 1254 × 1254, 1:1 exacto medido. No se pidió resolución ni destino editorial. Capacidad nativa de tamaño no confirmada previamente; se solicitó 1:1 por prompt y se midió lo obtenido. Entrega original, sin adaptación ni normalización. Cuerpo entero, pose estable en tres cuartos, alegría, orejas, patas y cola visibles. Doodle con curvas expresivas, detalle selectivo y jerarquía de trazo; esta clasificación artística es juicio visual, no una prueba automática.

## Inspección y dictámenes separados

Vista global original a 1254 × 1254 y recortes faciales 2× con vecino próximo, seguida de retorno a ambos originales. Escala de uso final no indicada; juicio limitado a estas vistas. Cajas xyxy, hashes y medidas en pixel-evidence.json. Recortes A-face-2x.png y B-face-2x.png son diagnósticos, no referencias generativas ni entregas sustitutas.

**A:** pupilas oscuras conservadas como rasgos, pero carecen de su contorno magenta. Hecho confirmado en original, incumplimiento normativo obligatorio; no se demuestra pérdida de reconocimiento ni daño funcional MAYOR. Las fosas están rellenadas de violeta cercano al magenta, y lengua/contornos internos presentan variantes más oscuras. Los rellenos muestran variación visible: no se acredita un único color sólido exacto por región; no se atribuye toda variación RGB a sombreado porque parte puede proceder del raster. Conformidad gráfica: NO CONFORME, ya por ausencia del borde magenta en pupilas. Calidad visual estática del original: legible con observaciones; aptitud para extracción NO VERIFICADA. Recomendación: no aceptar como ilustración plenamente conforme; conservar como resultado experimental. Corrección posible futura: preservar el dibujo y corregir pupilas y acabado, pero no está autorizada en esta prueba y no se ejecutó.

**B:** pupilas, fosas, boca, lengua y dientes conservan centros blancos; contornos magenta y jerarquía legibles. Las pupilas contactan el límite ocular/hocico, pero mantienen su hueco e identidad; no se demuestra una fusión funcional relevante. Conformidad visual: CONFORME con observaciones de RGB obtenido y proximidad de líneas, sin certificar cierres a nivel topológico. Calidad estática del original: APTO CON OBSERVACIONES para lectura en las vistas inspeccionadas. Recomendación: ACEPTAR CON OBSERVACIONES solo como raster; extracción y perfil S NO VERIFICADOS.

## Medición y límites

RGB solicitado #FF00FF y #FFFFFF. Color frecuente dentro de selección diagnóstica de tinta: A (252,2,206), B (251,2,232). Fondo más frecuente (254,254,254). No son colores exactos solicitados; no se normalizaron ni se inventó tolerancia. La selección R>180, B>150, G<100 solo mide envolvente, no es la máscara real del motor. Márgenes L/T/R/B medidos en esa selección: A 10/81/25/74 px; B 27/37/26/29 px. Son estrechos, sin recorte visible; el objetivo experimental de 5 % no es umbral de rechazo.

Generación, resolución de catálogos, persistencia de originales, dimensiones, hashes e inspección visual: VERIFICADOS. Extracción, máscara real, SVG renderizado, separación ejecutable de capas, coloreado E2E y animación: NO VERIFICADOS, no ejecutados y fuera de esta prueba. Ningún resultado acredita aprobación funcional general ni promoción de versión.

Origen A: C:/Users/cvaldes/.codex/generated_images/01a23ae4-6b53-73e3-a040-f9d07895be8f/exec-4b8b91fc-5d2d-4cda-819a-aea6763449fc.png

Origen B: C:/Users/cvaldes/.codex/generated_images/01a23ae4-6b53-73e3-a040-f9d07895be8f/exec-39f23296-fa47-45f6-8e55-26bc39206b97.png

Ambos originales de proveedor permanecen en su sitio. Copias de trabajo, prompts exactos, JSON, comandos y evidencia diagnóstica están en esta carpeta.
