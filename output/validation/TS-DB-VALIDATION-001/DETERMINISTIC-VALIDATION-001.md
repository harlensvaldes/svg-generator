# DETERMINISTIC-VALIDATION-001

Fecha: 2026-12-01. Operación: TS-DB-VALIDATION-001.

Dictamen: **PASS para el comportamiento cubierto por las pruebas ejecutadas**.
No certifica la calidad de bocetos, la aceptación del agente, la preservación de
trazos por una edición generativa ni la integración futura con agentes.

## Identidad e integridad

- Rama inicial y final: `main`.
- HEAD inicial y final: `ce2a1a2ab137864eea2f07fc43aa514aa2fb888f`.
- Los 14 archivos de referencia técnica coinciden con los hashes de la baseline.
- Los 913 archivos originales versionados o sin seguimiento conservan sus bytes.
- Los 52 archivos de la baseline, incluidos ZIP y SHA-256 externo, siguen intactos.
- Índice Git, referencias de ramas/tags y estado previo: sin cambios.
- Solo se añadieron evidencias bajo `output/validation/TS-DB-VALIDATION-001/`.
- No se modificaron código, tests, configuración del agente ni skills.

Los detalles iniciales y finales están en `git-before.json`, `git-after.json`,
`original-files-before.json`, `baseline-hashes-before.json`,
`reference-hashes-before.json` e `integrity-after.json`.

## Runner, entorno y dependencias

Runner habitual documentado en README.md:167: `unittest discover`.
Se utilizó el Python existente de `.venv`, sin instalar ni actualizar paquetes.

| Componente | Versión |
| --- | --- |
| Python | 3.12.0 |
| Git | 2.56.1.windows.1 |
| Pillow | 13.0.0 |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| scikit-image | 0.26.0 |
| FastAPI | 0.165.0 |
| Uvicorn | 0.54.0 |
| python-multipart | 0.0.34 |

Pillow, NumPy, SciPy y scikit-image proporcionan el procesamiento de imágenes.
FastAPI y dependencias de la aplicación están disponibles para las importaciones
de Studio. `unittest` pertenece a la biblioteca estándar; no se necesitó pytest.
Versiones, plataforma e intérprete exactos: `environment.json`.
Importaciones estáticas de los ocho archivos: `test-imports.json`.

## Comandos ejecutados

Desde la raíz del repositorio:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_image.py -v
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_magenta_ink.py -v
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_magenta_color_layers.py -v
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_color_canvas_alignment.py -v
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_flat_color_regions.py -v
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_flat_color_reference.py -v
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_flat_color_render.py -v
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_flat_color_quality.py -v
```

Los ocho comandos se lanzaron una vez, secuencialmente, mediante el registro:

```powershell
.\.venv\Scripts\python.exe -B output/validation/TS-DB-VALIDATION-001/run_validation.py
```

El registro invoca el CLI estándar; no modifica ni sustituye el runner unittest.
Se desactivó la escritura de bytecode con `-B` y `PYTHONDONTWRITEBYTECODE=1`.
TEMP, TMP y TMPDIR se dirigieron al subdirectorio `tmp` de esta evidencia.
Las variables efectivas, argv, directorio y código de salida están en
`execution-results.json`. No quedan archivos temporales de los tests.

## Resultados de ejecución

Los recuentos proceden de las ejecuciones, contrastados con los IDs verbose y
el resumen de unittest; no son los recuentos estáticos de la preparación.

| Archivo | Recopilados/ejecutados | Aprobados | Fallos | Errores | Omitidos | unittest (s) | Proceso (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| tests/test_image.py | 15 | 15 | 0 | 0 | 0 | 1.041 | 1.320 |
| tests/test_magenta_ink.py | 7 | 7 | 0 | 0 | 0 | 1.279 | 2.431 |
| tests/test_magenta_color_layers.py | 2 | 2 | 0 | 0 | 0 | 0.029 | 1.299 |
| tests/test_color_canvas_alignment.py | 2 | 2 | 0 | 0 | 0 | 0.060 | 1.609 |
| tests/test_flat_color_regions.py | 20 | 20 | 0 | 0 | 0 | 0.333 | 1.535 |
| tests/test_flat_color_reference.py | 16 | 16 | 0 | 0 | 0 | 0.233 | 1.521 |
| tests/test_flat_color_render.py | 11 | 11 | 0 | 0 | 0 | 0.176 | 1.435 |
| tests/test_flat_color_quality.py | 4 | 4 | 0 | 0 | 0 | 0.422 | 1.630 |
| Total | 77 | 77 | 0 | 0 | 0 | 3.573 | 12.795 de pared para el lote |

Todos los procesos devolvieron código 0. No hubo fallos esperados ni éxitos
inesperados. No se observaron advertencias Python en los logs de tests.
Git sí emitió la advertencia operativa de acceso denegado al archivo global de
ignore, antes y después; se conserva en los registros de estado y no se cuenta
como advertencia de las pruebas.

La duración del lote incluye arranque de ocho intérpretes, importaciones y
registro. La suma de tiempos internos de unittest es una medida distinta.
Estas duraciones no constituyen un benchmark de rendimiento.

## Matriz de capacidades verificadas

| Capacidad | Evidencia ejecutada | Alcance del PASS |
| --- | --- | --- |
| Decodificación y preparación | test_image: JPEG, PNG, 16 bits, EXIF, transparencia, imágenes corruptas, límite de píxeles, umbrales | Casos contenidos en esos 15 tests; no todos los formatos posibles |
| Detección de tinta magenta | test_magenta_ink: variantes y antialiasing, rechazo de rellenos oscuros, ausencia de magenta, CLI | Detección de tonos; no certificación exclusiva de RGB #FF00FF |
| Protección de píxeles | test_flat_color_regions y test_flat_color_render: tinta tenue, arrays de solo lectura, igualdad de píxeles protegidos y corrupción rechazada | Contrato del segmentador y compositor deterministas probados |
| Segmentación de regiones | test_flat_color_regions: IDs repetibles, huecos pequeños, regiones diminutas, barreras, exterior, límite 65.535 | Topología sintética probada; no certificación semántica de regiones de un personaje |
| Propuesta y transferencia de colores | test_flat_color_reference y test_flat_color_quality: colores conocidos, motivos de revisión, traslación, escala, ruido y deformación suave | Casos sintéticos probados; colores con ruido/deformación usan tolerancia LAB menor que 8 |
| Aplicación determinista de rellenos | test_flat_color_render: relleno plano, región bloqueada, un píxel y equivalencia SVG/raster | Composición controlada; no edición generativa |
| Conservación de dimensiones y coordenadas | test_color_canvas_alignment y test_magenta_color_layers: coordenadas asimétricas, lienzo completo, exportación CLI y ZIP | Exportaciones y fixtures ejecutados |
| Validación de resultados | test_flat_color_render/reference/regions: propuesta obsoleta, decisiones inválidas, tipos/límites de opciones, alteración protegida y cambios fuera de zona | Rechazo de los casos inválidos expresamente probados |
| Repetibilidad | test_flat_color_regions/reference/render/quality: IDs, propuestas, hashes, buffers, orden de decisiones y mayúsculas HEX | Repetición dentro del entorno actual; no entre sistemas o versiones diferentes |

La prueba `test_dark_texture_filter_is_explicitly_skipped` comprueba una opción
omitida por el algoritmo; el propio test sí se ejecutó y aprobó. No es un skip
del runner.

## Capacidades sin cobertura demostrada por esta ejecución

- No se procesaron los 15 PNG experimentales DB-001 a DB-006 como nueva batería.
- No se validó la calidad visual de los bocetos ni su adecuación al sujeto,
  anatomía, estilo, pose, expresión, ojos o cavidades huecas.
- No se certificó que todos los píxeles de los bocetos sean blanco o magenta
  exactos ni se definió un criterio global de aceptación del antialiasing.
- No se midieron márgenes compositivos mínimos ni ocupación del sujeto.
- No se comparó la conservación geométrica entre boceto e imagen coloreada por IA.
- No se ejecutó la integración del agente, la herramienta generativa, sus
  bloqueos, la UI en navegador ni una sesión real de VideoScribe.
- No se acredita corrección universal del alineamiento con grandes cambios de
  pose, rotación, oclusiones o referencias arbitrarias.
- No se midió cobertura de código ni se ejecutó la suite completa del proyecto.
- No se demostraron límites de memoria/tiempo en producción ni repetibilidad
  entre plataformas, versiones distintas o procesos concurrentes.
- El cierre topológico de pequeños huecos no certifica que el original carezca
  de discontinuidades.

## Diagnóstico

No hubo fallos ni errores que diagnosticar. No se aplicaron correcciones.
Las limitaciones anteriores siguen abiertas y no se convierten en PASS.

## Recomendaciones para una futura integración

1. Reutilizar las funciones actuales mediante entradas explícitas y resultados
   estructurados; mantener la selección de tinta, la topología, las propuestas
   de color y la composición como capacidades diferenciadas.
2. Conservar el original y validar cada relleno con `validate_flat_color`,
   incluyendo contadores de píxeles protegidos y fuera de zona modificados.
3. Mantener versiones de algoritmo, hashes y motivos de revisión; no convertir
   una propuesta ambigua en un color aceptado automáticamente por un agente.
4. Tratar la detección de tonos magenta y el RGB exacto como controles distintos.
5. Antes de afirmar aplicabilidad a DB-001 a DB-006, autorizar una batería con
   esas imágenes y criterios explícitos de márgenes, huecos y conservación de trazos.

Estas son recomendaciones, no implementaciones iniciadas ni decisiones de
aceptación del agente.

## Evidencias

- `execution-results.json`: comandos, IDs, recuentos, tiempos y códigos de salida.
- Ocho pares `test_*.stdout.log` / `test_*.stderr.log`: salida íntegra por proceso.
- `reference-hashes-before.json`: comprobación de las 14 referencias.
- `environment.json` y `test-imports.json`: entorno e importaciones.
- `git-before.json`, `git-after.json` e `integrity-after.json`: límites de mutación.
- `manifest.sha256`: huellas de los artefactos de esta validación, excepto el
  propio manifiesto.

No se generaron imágenes mediante IA, se alteró la baseline ni se crearon
commits, ramas o tags. No se inició ninguna implementación posterior.
