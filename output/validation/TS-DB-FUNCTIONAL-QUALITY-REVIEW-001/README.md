# Revisión funcional de calidad

Abrir [FUNCTIONAL-QUALITY-REVIEW-001.md](FUNCTIONAL-QUALITY-REVIEW-001.md) para el informe y [gallery.html](gallery.html) para la evaluación visual del Owner.

Estado: revisión y clasificaciones propuestas. No es una aprobación de los resultados ni de la nueva rúbrica. Los dictámenes históricos C0/C1 y el INCONCLUSO permanecen intactos. Cero llamadas generativas; sin reextracción, recoloreado, nueva segmentación, prueba E2E de color o reproducción VideoScribe.

## Contenido

| Archivo/carpeta | Función |
|---|---|
| FUNCTIONAL-QUALITY-REVIEW-001.md | Informe, interpretación y límites |
| gallery.html, gallery/ | Galería interactiva, miniaturas, recortes diagnósticos y tres hojas de contacto |
| case-synopsis.md, owner-case-index.csv | Índice humano de los 22 casos |
| historical-allegations.json, history-index.json | Dictámenes y motivos copiados como evidencia, con fuentes y hashes |
| inventory.json / .csv | 43 registros; 42 eventos tras una referencia duplicada, clasificación propuesta y evidencia |
| functional-impact-matrix.csv | Siete dimensiones de consecuencia por motivo |
| reviews/ | Revisiones visuales separadas por sujeto y revisión documental de la propuesta |
| classification-summary.json | Recuento desduplicado y cautelas |
| restrictions-evidence.md | Necesidad local demostrada y necesidad pendiente de justificar |
| PRODUCT-ACCEPTANCE-RUBRIC-PROPOSAL-001.md | Propuesta futura que requiere aprobación del Owner |
| existing-technical-measurements.json | Mediciones de archivos existentes; sin volver a ejecutar el motor |
| protected-before.json, head-before.txt | Estado protegido previo para verificar ausencia de cambios |
| verification.json | Cobertura, integridad, referencias y comprobaciones de galería |
| manifest.sha256 | Huellas de los archivos de este expediente; excluye su propio manifiesto |

La galería y sus imágenes diagnósticas funcionan localmente sin instalar TrazoStudio. Los enlaces a originales nativos, SVG y pruebas técnicas completas remiten al expediente piloto adyacente y requieren conservarlo. El paquete compacto de revisión no duplica los originales ni pretende contener todo el piloto. Las miniaturas y los recortes no reemplazan esos originales para auditoría.

## Reproducibilidad

Se necesitan Python y, para las medidas/diagnósticos, NumPy y Pillow. En el repositorio existe el entorno `.venv`. Los scripts resuelven sus rutas respecto de este directorio y esperan el piloto en `../TS-DB-MAGENTA-FACTORIAL-PILOT-001/`.

1. `prepare_review.py` se ejecutó una sola vez para congelar historia y estado previo. Se niega a sobrescribir una revisión preparada. No volver a ejecutarlo en este expediente.
2. `measure_existing.py` lee mapas y métricas archivados y construye las hojas de contacto; no importa el motor.
3. Las revisiones en `reviews/` son juicio visual conservado, no resultados que puedan regenerarse determinísticamente. Los tres archivos `*-input.json` registran la evidencia entregada a cada revisor.
4. `build_review.py` reconstruye inventario, matrices, galería, miniaturas y recortes desde esas revisiones y los archivos originales. Las imágenes diagnósticas son derivados de lectura, sin alteración de assets.
5. `finalize_review.py` comprueba historia, archivos protegidos, fuentes, cobertura, enlaces y manifiesto; empaqueta este expediente compacto. Su ejecución requiere el repositorio y el piloto para verificar las fuentes.

Desde la raíz del repositorio, por ejemplo:

```powershell
.venv\Scripts\python.exe -B output/validation/TS-DB-FUNCTIONAL-QUALITY-REVIEW-001/build_review.py
.venv\Scripts\python.exe -B output/validation/TS-DB-FUNCTIONAL-QUALITY-REVIEW-001/finalize_review.py
```

Reconstruir los diagnósticos no reproduce el criterio humano ni autoriza aplicar la rúbrica. El ZIP y su comprobante SHA-256 se distribuyen junto a esta carpeta, fuera de su propio manifiesto para evitar referencias circulares.
