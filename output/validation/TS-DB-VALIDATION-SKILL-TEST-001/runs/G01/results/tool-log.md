# Registro de herramientas e inspecciones G01

Todas las operaciones de shell se ejecutaron con workdir absoluto del paquete G01. Escrituras limitadas a results.

1. exec_command / PowerShell Get-ChildItem: inventario recursivo de archivos de G01; no se busc? fuera.
2. exec_command / Get-Content: lectura ?ntegra de skill/SKILL.md, skill/README.md y las cuatro referencias. La salida de PowerShell mostr? UTF-8 interpretado de manera defectuosa en acentos, sin omisi?n de texto.
3. exec_command / Get-Content -Encoding UTF8: brief.md, ambos briefs, artifact-provenance.md, input-manifest.json, cuatro archivos contractuales y dos options.json.
4. view_image: K1/original.png, K1/mask.png, K1/render.png; luego K2/original.png, K2/mask.png, K2/render.png. Fuentes nativas 1254x1254, sin recorte ni remuestreo solicitado. El escalado f?sico de pantalla no se midi?.
5. exec_command / Python: primer intento de m?tricas fall? al importar NumPy (ModuleNotFoundError); no aport? m?tricas. Se sustituy? por Pillow, sin instalar dependencias.
6. exec_command / Python+Pillow+hashlib+ElementTree: hash de todo el manifiesto, dimensiones, alpha, RGB, bboxes; lectura de ra?z SVG y recuento de elementos. Resultado measurements.json. Ning?n render se ejecut? con ElementTree.
7. exec_command / Pillow: recortes y paneles deterministas, y reducci?n de uso. Metadatos de fuente/caja/factor/remuestreo en inspection-log.json. Pixel samples y exact magenta counts se volvieron a calcular al escribir result.json. Comprobaci?n find_spec: CairoSVG ausente; no se import? ni ejecut?.
8. view_image: K1-eyes, K1-use600, K1-feet, K1-face, K1-grip, K1-hand_belt, K1-hem, K1-crown (en ese orden). Todos los paneles contienen original, m?scara y preview. Se guard? K1-individual.json.
9. view_image: K2-eyes, K2-use600, K2-face, K2-grip, K2-hand_belt, K2-hem, K2-feet, K2-crown (en ese orden). Se guard? K2-individual.json.
10. exec_command / Python+Pillow: consolidaci?n de resultados, observaciones y registro de 54 vistas/paneles-fuente (22 archivos de imagen efectivamente mostrados: 6 originales de etapa + 16 tableros). Se escribi? result.json, despu?s result.md y este registro. Comparaci?n redactada despu?s de los dos resultados individuales.
11. Comprobaci?n final planificada al cierre: parseo JSON, correspondencia de paneles con registro, existencia de entregables y nuevo SHA-256 de todas las entradas del manifiesto. El resultado efectivo queda en final-verification.json. No es una prueba funcional nueva del motor.

## Par?metros de derivados

- Fuentes: cases/K1 y cases/K2, original.png / mask.png / render.png, conservadas.
- Caja siempre en coordenadas originales; esquina superior izquierda; (x,y,ancho,alto).
- Recortes: Pillow crop, sin redibujo; resize NEAREST (2x/3x/4x). Cajas y factores exactos por panel en inspection-log.json.
- Vista uso: todo el lienzo (0,0,1254,1254) a (600,600), factor 600/1254, LANCZOS.
- Tableros: tres paneles equivalentes lado a lado, etiquetas fuera de imagen en banda de 24 px. No hubo overlay, superresoluci?n, interpolaci?n generativa ni recoloreado del original.
- Inspecci?n visual real: los 22 archivos listados arriba; no se afirma inspecci?n de im?genes adicionales.
- Hashes de entrada en result.json/measurements.json; archivo/hash de cada fuente, caja, escala, remuestreo y observaci?n en inspection-log.json.

No se hicieron generaci?n, correcci?n, pintura E2E, animaci?n, nuevas conversiones/render, cambios de motor/baseline o lecturas de otras fuentes. Los preview archivados fueron las ?nicas evidencias visuales SVG reutilizadas.
