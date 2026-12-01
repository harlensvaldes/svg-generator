# Evidencia técnica local del candidato

Diez assets nuevos construidos determinísticamente: seis SVG y cuatro PNG. Dos assets avanzados históricos copiados por hash, sin reconstrucción. Seis SVG reconstruidos y cuatro PNG reexportados idénticos en el mismo entorno; no se promete identidad entre navegadores/plataformas.

Verificación local: referencias documentales resueltas; módulos COMMON/BASIC/ADVANCED idénticos al diseño aceptado; índice con dos PNG positivos por variante y cero diagnósticos. Anchura básica 8; separación mínima muestreada 28 en P11 y 24 en P12/P13 (objetivos de estos assets, no reglas universales). Paleta SVG magenta/blanco; cuatro PNG nuevos RGB opacos con antialias. Once sondas blancas 5×5 y seis núcleos MARK 5×5 comprobados.

Motor existente con perfil magenta de SKETCH-EXTRACTION-BASELINE-001, sin cambios: P11 12 paths y 1→1 región; P12 11 paths y 10→10; P13 23 paths y 11→11. Máscara y SVG repetibles en dos ejecuciones por entrada. Toda tinta de cada imagen queda protegida por su propio mapa. Coloreado E2E y animación no probados. La copia avanzada no se reevalúa; conserva la evidencia/reserva histórica.

Las formas de borde cambian después de extraer. En P13, 551 píxeles de la máscara original no están en la reconstrucción y 329 píxeles originalmente de tinta serían editables si esta se utilizara como nueva fuente. Se conserva el original como fuente de coloreado. Los centros MARK sobreviven como tinta protegida; ello no certifica anatomía, formas completas ni eficacia generativa.

Paquete comprobado tras extracción del ZIP en copia temporal con Python -S, sin librerías de TrazoStudio: reconstrucción SVG e índice y verificación documental/hash. El expediente externo conserva evidencia detallada, mientras este paquete permite interpretar instrucciones y utilizar PNG sin ese expediente.

Estado: experimental, no aprobado funcionalmente; arquitecto y Owner pendientes. Cero llamadas generativas. Futura viabilidad en operación independiente, máximo 24 llamadas iniciales; el paquete no activa esa batería.
