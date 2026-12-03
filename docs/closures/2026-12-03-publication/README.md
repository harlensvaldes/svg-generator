# Publicación del trabajo del 3 de diciembre de 2026

Destino autorizado: `harlensvaldes/trazoStudio`, rama `main`. El usuario solicitó
commit y push de todo el trabajo pendiente y un árbol limpio.

## Contenido

Se incluyen el reproductor modal y los catálogos de estilos ya integrados,
la regla pendiente de pupilas de `dibujante-bocetos`, los dibujos producidos,
sus comparaciones y las evidencias de las investigaciones de color y trazos.
El inventario adjunto identifica los 184 archivos pendientes revisados,
sus tamaños y sus SHA-256 antes y después de preparar la publicación.

| Directorio | Contenido y alcance |
|---|---|
| `outputs/` | Comparaciones de pingüinos y dragones, originales, variantes y prompts. |
| `output/imagegen/` | Patos karatekas, pistolero y diagnóstico ocular. |
| `output/validation/hito3-pupilas/` | Regla de pupilas, prompts, imágenes originales/corregidas, mediciones y observación en Studio. |
| `output/validation/dragon-layer-seams-20261203/` | Investigación de separaciones entre color y trazo, prototipos y mediciones. |
| `output/validation/dragon-user-settings-20261203/` | Pruebas de relleno bajo trazos, margen y exportaciones de capas. |
| `output/validation/animation-modal-20261203/` | Verificación del reproductor y capturas de escritorio, móvil y tema oscuro. |

Los prototipos de cobertura siguen siendo experimentos, no cambios del motor.
Se conservan los dictámenes desfavorables, reservas y comprobaciones pendientes.
No se acredita aquí una importación o animación real en VideoScribe.
La regla de pupilas pertenece al modo experimental `ilustracion-color`; no
constituye una nueva promoción de la versión estable del agente.

## Preparación de publicación

Se revisaron los archivos, los metadatos de imágenes, las capturas y el contenido
de los tres ZIP; sus CRC son válidos. No se detectaron credenciales en esta
revisión. El mayor archivo pendiente ocupa aproximadamente 5,4 MB.

Se sustituyeron rutas de equipo por referencias relativas en tres archivos:

- `dragon-layer-seams-20261203/generate_probe.py`: usa la imagen incluida en
  `outputs/dragon-avanzado/` y registra su ruta relativa. Ya no depende de la
  carpeta Descargas de una cuenta local.
- `dragon-layer-seams-20261203/generation.json`: solo cambia el campo `source`.
- `hito3-pupilas/imagegen-calls.json`: solo cambia la ruta de la imagen de
  referencia de la segunda llamada. Los prompts y demás argumentos permanecen
  iguales. Esta copia de publicación no conserva literalmente la ruta absoluta
  de la llamada original descrita en `inspection.md`.

Los originales íntegros están respaldados localmente en
`artifacts/backups/publication-20261203/`. Sus hashes constan en
`inventory.json`; los resultados y veredictos no se han modificado.
Las reglas de atributos conservan también los bytes de los nuevos artefactos
de `outputs/`, igual que los de `output/validation/`.

## Validación

La integración en `main` pasó 305 pruebas Python, 232 pruebas JavaScript y
115 pruebas del componente de trazos. Una prueba del componente se omitió por
faltar el archivo de ejemplo de la cabra paracaidista. El código de producto
verificado permanece idéntico durante esta publicación.

Se volvieron a ejecutar las 12 pruebas de los catálogos y perfil del agente:
todas pasan. Los scripts de investigación se revisaron y compilaron sin
ejecutarlos sobre sus resultados históricos. Los JSON y el TOML son válidos.
Los scripts de navegador usan una instancia local en `127.0.0.1:8765` y requieren
Playwright y Chromium; los análisis numéricos usan las dependencias del proyecto.
No se repitieron generaciones de imágenes ni campañas visuales ya acreditadas.

Los respaldos, registros de esta publicación y archivos temporales se conservan
en los directorios locales ignorados `artifacts/backups/`, `artifacts/evidence/`
y `artifacts/tmp/`. No se borraron archivos para limpiar el estado de Git.
