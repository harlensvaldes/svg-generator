# Registro de herramientas e inspecciones G05

Todas las llamadas de shell usaron como workdir absoluto el paquete G05. Escrituras limitadas a `results`. No se deleg? ni se consultaron fuentes fuera del paquete.

1. `exec_command / PowerShell Get-ChildItem`: inventario recursivo del paquete; 25 entradas suministradas, sin mapas ni motor.
2. `exec_command / Get-Content`: lectura de SKILL, README, cuatro referencias, brief grupal, dos briefs de casos, cuatro documentos contractuales, procedencia, manifiesto y dos options. Primera salida ten?a codificaci?n visual mojibake y truncamiento al llegar a referencias finales; segunda lectura UTF-8 ?ntegra de quality-contract y technical-validation complet? lo omitido.
3. `view_image`: original K1 completo.
4. `exec_command / Python`: intento Pillow+NumPy; fall? al importar NumPy. Sin m?tricas producidas en ese intento.
5. `exec_command / Python 3.12.0 + Pillow 11.0.0 + Counter/hashlib/ElementTree`: hash de las 24 entradas, dimensiones/mode/alfa/colores/bbox, lectura de root SVG y conteo de paths. Cre? technical-metrics.json y seis globales 600?600 LANCZOS. Comprob? ausencia de CairoSVG por importlib.util.find_spec, no ejecut? renderer.
6. `exec_command / Pillow`: recortes K1 y bbox diagn?stica magenta de ambos originales. NEAREST, cajas/factores en inspection-records.json.
7. `view_image`: tres globales K1 y tr?ptico cara; luego tr?pticos broche/mano/pu?o, bajo y pies/bast?n.
8. `exec_command`: escribi? K1-assessment.md antes de visualizar K2.
9. `view_image`: original K2 completo y tres globales K2.
10. `exec_command / Pillow`: recortes K2, muestras de tinta y fondo de ambas fuentes.
11. `view_image`: tr?pticos cara, manos/cintur?n, bajo y pies/bast?n K2.
12. `exec_command / Pillow`: inspecci?n adaptativa adicional pupila derecha K2 a 8? y bordes inferiores K1/K2 a 5?, NEAREST.
13. `view_image`: esos tres tr?pticos adicionales.
14. `exec_command / Pillow`: intersecciones horizontales de tinta en y=700/750/800; son diagn?sticos auxiliares y no grosores perpendiculares.
15. `exec_command`: escribi? K2-assessment.md antes de comparaci?n.
16. `exec_command / Python`: compil? result.json, registro de 41 relaciones de vistas y result.md, sin tocar fuentes.
17. `exec_command / Python`: verificaci?n final SHA256 de todas las entradas, JSON v?lido y existencia de todas las vistas registradas; salida en final-verification.json.

## Im?genes realmente vistas

- `cases/K1/original.png`
- `cases/K2/original.png`
- `results/K1-original-600.png`
- `results/K1-mask-600.png`
- `results/K1-render-600.png`
- `results/K2-original-600.png`
- `results/K2-mask-600.png`
- `results/K2-render-600.png`
- `results/K1-bottom-edge-triptych.png`
- `results/K1-brooch_hand_cuff-triptych.png`
- `results/K1-face-triptych.png`
- `results/K1-feet_staff-triptych.png`
- `results/K1-hem-triptych.png`
- `results/K2-bottom-edge-triptych.png`
- `results/K2-face-triptych.png`
- `results/K2-feet_staff-triptych.png`
- `results/K2-hands_belt-triptych.png`
- `results/K2-hem-triptych.png`
- `results/K2-right-pupil-triptych.png`

Cajas, escala, remuestreo y hashes de cada fuente figuran en inspection-records.json. Ninguna ampliaci?n a?ade detalle ni usa mejora generativa. No se volvieron a renderizar SVG ni a convertir fuentes.
