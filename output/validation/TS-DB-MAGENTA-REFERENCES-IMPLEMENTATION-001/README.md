# Referencias técnicas magenta — biblioteca experimental 1

Biblioteca de geometrías SVG deterministas y PNG preexportados. No está incorporada a trazostudio-magenta. No se ha ejecutado el experimento A/B ni demostrado eficacia generativa. Pendiente de inspección del arquitecto y decisión del Owner.

## Archivos de interés

| Ruta | Función |
|---|---|
| `positive/hollow-regions.svg` | Maestro común: pupila, fosa, ceja, cavidad/dientes/lengua, región oscura delineada y anidación |
| `positive/basic-strokes.svg` | Maestro básico: todos los trazos de 8 unidades |
| `positive/advanced-strokes.svg` | Maestro avanzado: exterior 12, estructura 8, detalle 4 |
| `positive/positive-basic.svg` y `.png` | Composición común + básica, 1024 × 1024 |
| `positive/positive-advanced.svg` y `.png` | Composición común + avanzada, 1024 × 1024 |
| `diagnostic/violations-human-only.svg` y `.png` | Comparación de reglas correctas/incorrectas, sólo para revisión humana |
| `generator-index.json` | Lista positiva cerrada: únicamente las dos composiciones positivas |
| `asset-catalog.json` | Los nueve assets con función, variante y procedencia |
| `previews.html` | Vista completa de los seis SVG y los tres PNG, sin scripts ni red |
| `MAGENTA-REFERENCES-IMPLEMENTATION-001.md` | Informe y reservas |
| `evidence/` | Comprobaciones automáticas, visuales, reproducción e integridad |
| `manifest.sha256` | Huellas de los archivos del paquete, excepto el propio manifiesto |

Los maestros tienen viewBox `0 0 1024 512`; las composiciones y la lámina diagnóstica, `0 0 1024 1024`. Las composiciones copian íntegramente los grupos de P01 y de su variante, sin escalar: P01 en y=0, variante en y=512. No contienen vínculos entre SVG: cada archivo es autocontenido.

## Utilización

1. Abrir `previews.html` en un navegador o los PNG directamente. La página es para humanos, contiene ejemplos incorrectos y **no debe cargarse en un contexto generativo**.
2. Para una futura evaluación autorizada, seleccionar exclusivamente `positive/positive-basic.png` o `positive/positive-advanced.png` mediante `generator-index.json`. No buscar todas las imágenes por extensión. No adjuntar simultáneamente SVG y PNG equivalentes.
3. Mantener el prompt y las condiciones fijados por el protocolo aprobado. Adjuntar la imagen como referencia técnica sólo si la herramienta admite ese uso; aceptar una ruta de imagen no acredita que el proveedor la interprete como referencia en vez de objetivo de edición.
4. No incluir `diagnostic/`, `previews.html`, este README o el informe como imágenes de referencia. Los maestros separados son fuentes reutilizables; el índice del generador selecciona sólo las composiciones.

No se debe trasladar automáticamente este paquete al skill de producción. No hay un cargador ni una integración instalada.

## Construcción y exportación reproducibles

No se necesita TrazoStudio. Los assets entregados se usan directamente, sin instalar dependencias. Los SVG no necesitan fuentes, scripts, red ni archivos externos.

Para reconstruir los seis SVG y los índices, con Python 3.10 o posterior (biblioteca estándar):

```console
python build.py
```

Para reconstruir también los tres PNG se necesita un Chrome/Chromium ya instalado:

```console
python build.py --export
python build.py --export --browser "<ejecutable de Chrome o Chromium>"
```

El script busca un navegador existente; no descarga ni instala nada. Cada exportación usa un perfil temporal aislado y sólo SVG locales. El ejecutable no se fija a una ubicación de este equipo. Ejecutar en una copia de trabajo si se desea preservar los bytes del paquete recibido: los comandos sobrescriben únicamente sus archivos generados dentro del propio directorio.

`evidence/rasterizer.json` registra versión, parámetros y salidas de la exportación canónica. La versión usada fue Chrome **158.0.8127.89**, viewport 1024 × 1024, escala de dispositivo 1, fondo blanco, modo headless. El diagnóstico usa letras vectoriales, sin fuentes de sistema.

Para repetir la comprobación de hashes de una reconstrucción con el mismo navegador:

```console
python reproduce.py
```

Para repetir las comprobaciones geométricas y de píxeles:

```console
python verify.py
```

La verificación usa Pillow, NumPy y SciPy, presentes en el entorno de ejecución original. No son dependencias del consumo de assets ni del constructor SVG. El script no las instala. Versiones originales en `evidence/automatic-checks.json`. `release.py` comprueba la integridad del expediente y crea manifiesto/ZIP; su comprobación de preservación del repositorio se omite automáticamente fuera del checkout original cuando los materiales protegidos no están disponibles. La verificación de los assets y del ZIP es independiente de esa comprobación contextual.

También se comprobó una extracción temporal del ZIP: reconstrucción SVG, verificación de assets y reempaquetado sin acceso lógico al checkout original. Los nueve hashes de assets se conservaron. La evidencia está en `evidence/portable-smoke.json`; `smoke.py` permite repetir esa comprobación sobre un ZIP ya cerrado, sin reexportar PNG ni invocar generación de imágenes.

Las geometrías SVG se construyen sin aleatoriedad. Los nueve archivos SVG/PNG dieron hashes idénticos al reconstruirse una vez con el mismo navegador. No se garantiza igualdad byte a byte de PNG entre rasterizadores o versiones distintas. Regenerar y cerrar el paquete requiere actualizar manifiesto y ZIP; no se deben mezclar archivos nuevos con huellas antiguas.

## Reservas

- El diseño pide dientes de 40 × 32 y trazo de 8, además de un mínimo general de hueco de 32. Esos requisitos no son simultáneamente posibles. Se conservaron las dimensiones de dientes aprobadas: quedan centros blancos visibles y comprobados de 5 × 5 píxeles; el radio inscrito máximo medido es 7 píxeles. **La regla general de 32 no se declara cumplida en esos dos compartimentos.**
- Las distancias entre curvas se comprueban con muestreo vectorial denso y descuento de semigrosores; no es una demostración matemática por intervalos de toda curva continua. La topología raster aporta una comprobación distinta.
- Los PNG contienen antialiasing: 256 colores en cada composición positiva y 255 en el diagnóstico de esta exportación. Hay núcleos exactos magenta/blanco, pero no una paleta binaria exclusiva.
- No se ha probado que un generador siga mejor estas reglas, conserve el estilo solicitado o evite copiar sus motivos. No hay certificación de extracción de TrazoStudio ni de VideoScribe para estas láminas.
