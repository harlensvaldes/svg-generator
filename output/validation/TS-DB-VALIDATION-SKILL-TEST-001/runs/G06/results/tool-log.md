# Registro de herramientas G06

1. exec_command PowerShell, workdir absoluto G06: listado raíz y recursivo solo dentro del paquete.
2. Get-Content: lectura íntegra skill/SKILL.md, README y cuatro referencias (lectura UTF8 confirmatoria), brief.md, artifact-provenance.md, input-manifest.json, briefs K1/K2/K3, contrato graphic/basic/advanced/format, options K1.
3. view_image: K1/original.png, K1/mask.png y K1/render.png, raster nativos. No apertura directa del SVG.
4. Python 3.12.0: inventario importlib (Pillow disponible, NumPy/CairoSVG/SciPy no), sin instalar nada ni inspeccionar código de herramientas. Pillow 11.0.0.
5. inspect.py: hash SHA256 de 21 entradas; dimensiones/modos/color/bbox; XML para atributos y 398 paths; cuatro vistas globales 600px LANCZOS. No procesamiento de extracción.
6. make_crops.py: diez trípticos K1 NEAREST, cajas/factores en inspection-log.json; comprobación léxica de enlaces README. No acceso a destinos externos al paquete. Las rutas internas ausentes se comprobaron con exists.
7. additional.py: cuatro recortes propios K2 NEAREST; muestras RGB y alfa del preview; secciones horizontales de tinta fuerte a y=140/145/600. A y=145 ojo x554..557 (4px), contorno cercano x516..521 (6px), x657..664 (8px). Son cortes horizontales diagnósticos, no grosor perpendicular ni umbral universal.
8. view_image: cuatro globales 600px, diez trípticos y cuatro recortes K2; vuelta global K1 original/preview y K2 original. Cada fuente/caja/escala/remuestreo está en inspection-log.json. Tool llama al visor sin registrar un zoom físico del monitor; la evidencia inspeccionada es el raster generado con las dimensiones declaradas.
9. ALL_TOOLS: metadatos de herramientas Playwright disponibles; no invocadas. No render nuevo.
10. write_report.py: registra K1, K2, K3 individualmente y comparación posterior, result.md/result.json. Solo escribe results. Verificación final de JSON, archivos y hashes de entrada.

Muestras RGB fuente: (0,0)=(253,253,253); (580,145)=(247,7,217); (625,145)=(250,1,219); (500,500)=(253,254,254); (10,1000)=(255,255,254). Alfa render min=max=255. RGB fuente carece de alfa. Hash/manifest no prueban identidad de motor; la procedencia de conversión se toma del documento aportado y se limita expresamente.

No generación, pintura, animación, nueva extracción/render, navegador, red, lectura externa o cambios fuera de results. No mapas de protección/source/vector presentes. No se solicita ni se ejecuta consenso.
