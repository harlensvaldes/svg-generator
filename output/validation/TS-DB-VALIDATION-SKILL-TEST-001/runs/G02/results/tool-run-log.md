# Registro de herramientas ? G02

Todas las ejecuciones shell usaron workdir absoluto del paquete G02. Solo se escribi? en results.

1. PowerShell Get-ChildItem: inventario ra?z y archivos de skill/cases/contract, sin acceder a otros grupos.
2. PowerShell Get-Content UTF8: lectura SKILL, README, cuatro referencias, brief del grupo, dos briefs de casos, cuatro contratos, procedencia, manifiesto y opciones. La referencia technical-validation se reley? individualmente para evitar truncamiento.
3. Python importlib: inventario Python 3.12.0; Pillow disponible (11.0.0), NumPy/CairoSVG/SciPy no disponibles en ese Python. No se instal? software.
4. inspect.py: SHA-256 de los 24 archivos del manifiesto; dimensiones/modos/colores/bbox; parseo XML de SVG; creaci?n de seis vistas 600?600 LANCZOS.
5. tools.view_image: seis vistas de uso, ambos originales directos, trece tr?pticos diagn?sticos; retorno final a original/preview a 600 px. Las 47 entradas por fuente/panel est?n en inspection-log.json; las cajas, factores y remuestreo no son inferidos, son operaciones ejecutadas. El SVG no se abri? en renderizador nuevo.
6. crops_k1.py/crops_k2.py y comando Pillow adicional: recortes deterministas a coordenadas originales; paneles original/m?scara/render, sin alinear artificialmente, redibujar ni mejorar im?genes. Trece tr?pticos: cinco K1 y ocho K2.
7. measure.py: bbox de tinta con selecci?n RGB diagn?stica expl?cita, m?rgenes y colores saturados. La regla de selecci?n no es umbral contractual ni tolerancia de aprobaci?n.
8. Registros K1-initial-findings.md y K2-initial-findings.md: conclusiones individuales antes de comparar casos. write_results.py: consolidaci?n en result.md/result.json.
9. Verificaci?n final: JSON parseable, dos casos presentes, todos los derivados registrados existen y se vieron; hashes de los 24 archivos de entrada siguen coincidiendo. Se corrigi? antes de entregar un error de conteo en el texto (24 archivos, no 25).

No se ejecutaron generaci?n, conversi?n del motor, pintura E2E, animaci?n ni nuevos renders. No se ley? memoria, repo, grafo MCP, web, historial, otros skills u otros grupos. Ning?n input fue alterado.
