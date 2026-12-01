# P03 — Castillo de fantasía avanzado

Dibújame un espectacular castillo de fantasía, variante avanzada.

**Decisión: SOLICITAR DECISIÓN HUMANA. Ningún candidato es entrega conforme.**

Se generaron dos candidatos: 1 inicial y 1 corrección autorizada. Ambos son 1254 × 1254, 1:1, sujeto completo. C01 se conserva como vista ilustrativa preferida; C02 conserva el diseño, pero no resuelve la paleta.

| Candidato | Conformidad gráfica | Original estático | Extracción estática | Tiempo extracción |
|---|---|---|---|---|
| P03-C01 | NO CONFORME | APTO CON OBSERVACIONES | APTO CON OBSERVACIONES | 2829.632 ms |
| P03-C02 | NO CONFORME | APTO CON OBSERVACIONES | APTO CON OBSERVACIONES | 3175.088 ms |

El fallo cromático es normativo y obligatorio: no se detecta ningún píxel exacto #FF00FF en ninguno; los núcleos erosionados son magenta rosado y el fondo presenta valores próximos al blanco. No se demuestra por ese hecho daño funcional significativo; no se clasifica MAYOR. La regla bloquea entregar como conforme.

La comparación visual original → máscara real → SVG renderizado conserva torres, silueta, huecos, puerta y tiradores. Hay deformaciones menores de arcos finos en la vectorización, especialmente en la galería superior. Se inspeccionaron conjunto y recortes 2× con contexto; el juicio está limitado al original 1254px y la vista de conjunto 627px, sin escala final de uso indicada.

Márgenes medidos L/T/R/B: C01 22/5/22/4 px; C02 22/4/22/4 px. Son estrechos, pero no se observa recorte. El objetivo experimental del 5% no se convierte en umbral universal.

Ambas ejecuciones se repitieron con la misma configuración: máscara idéntica, SHA del SVG exacto coincide con el primer informe del motor y reporte idéntico salvo elapsed_ms declarado previamente. Se conserva el export inicial CRLF, además del SVG exacto; ambos renders son idénticos píxel a píxel.

C/A y VideoScribe: NO SOLICITADOS / NO VERIFICADOS. No se alteró motor, agente, skills ni baselines; no se coloreó ni se animó.

Evidencias reutilizables: `result.json`, `generation-01.json`, `generation-02.json`, prompts exactos, originales y carpetas `candidate-01-diagnostic`/`candidate-02-diagnostic`. Estas contienen mediciones, configuración completa, hashes/dependencias, máscara real, SVG exacto, render, vistas y reproducción.

La primera vía local de render falló por GPU; Playwright MCP estaba ocupado. El render local se resolvió de forma autónoma con Chrome headless en perfiles propios y flags CPU documentados.

**Consumo real: 2 llamadas imagegen = 1 inicial + 1 corrección; 0 bloqueos de generación. Reserva P03 restante: 0.** Una nueva corrección o una excepción contractual requiere decisión del Owner/controlador. Aceptar riesgo no cambia los dictámenes.
