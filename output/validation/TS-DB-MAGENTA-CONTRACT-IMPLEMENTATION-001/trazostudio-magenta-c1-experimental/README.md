# TrazoStudio magenta C1 experimental

Candidato portable de STROKE / MARK / REGION, construido a partir de MAGENTA-CONTRACT-REVISION-DESIGN-001. Independiente del skill de producción, sin instalación automática ni aprobación funcional. [Entrada del skill](SKILL.md), [comparación C0/C1](references/comparison-c0-c1.md), [índice positivo](generator-index.json), [catálogo](asset-catalog.json) y [previsualizaciones](previews.html).

## Utilización

Descomprimir la carpeta completa. Leer COMMON y la variante seleccionada según SKILL.md; usar directamente los PNG ya incluidos si una petición autorizada necesita referencias. Ninguna instrucción depende de rutas de este equipo, de importar TrazoStudio, de reconstruir los SVG ni de instalar Python. Las imágenes positivas son originales deterministas, sin IA. Los diagnósticos contienen errores deliberados y son exclusivamente humanos.

La referencia básica C1 es nueva. La avanzada se distribuye como copia exacta de experimental-1, identificada por hash y con su reserva histórica de tamaño blanco de dientes conservada. No se mezclan sólidos básicos con avanzada. Las referencias muestran reglas, no prescriben un rostro, composición o estilo del sujeto. No garantizan que un generador las interprete como condicionamiento técnico en vez de edición.

## Reconstrucción opcional

`python -B scripts/build.py` reconstruye los seis SVG nuevos, catálogo e índice con biblioteca estándar. No cambia prompts, no modifica la copia avanzada ni usa red. Los PNG canónicos están incluidos. `python -B scripts/render_server.py` inicia un servidor local en 127.0.0.1:8771; con una página Playwright existente, ejecutar la función de `scripts/render_browser.js`. El navegador rasteriza la composición positiva y los tres diagnósticos a sus dimensiones propias. La exportación canónica RGB usa Pillow para retirar únicamente alpha totalmente opaco, sin modificar RGB ni redimensionar. Requiere un navegador y Pillow disponibles; no descarga ninguno. El servidor escribe solo los cuatro destinos PNG enumerados en render-jobs.json dentro del candidato y debe detenerse al terminar. Este mecanismo de exportación requiere acceso del navegador a ese puerto local; sin él se conservan los PNG distribuidos y se declara la nueva rasterización no ejecutada.

`python -B scripts/verify.py` comprueba documentos, XML, índice y hashes con biblioteca estándar. `python -B scripts/verify.py --pixels` añade medidas con Pillow, NumPy y SciPy instalados; no requiere TrazoStudio. Entorno de las comprobaciones: Python 3.12.0, Pillow 13.0.0, NumPy 2.5.5, SciPy 1.18.1 y Chrome 158.0.8127.89. Estas versiones describen la evidencia local, no son dependencias obligatorias de lectura/uso ni prometen hashes PNG idénticos en otro entorno. Las muestras geométricas densas y distancias raster son medidas, no una prueba analítica de todo SVG posible.

Reconstruir en una copia, conservando originales. Reejecutar build después de exportar PNG actualiza hashes de catálogo/índice; una reconstrucción con otro rasterizador puede cambiar PNG y debe conservar su propia procedencia. `manifest.sha256` fija los bytes entregados; la biblioteca estándar puede verificar sus hashes con `python -B scripts/verify.py`. Tras una reconstrucción deliberada que cambie bytes, el manifiesto deja de describirla; no se sobrescribe automáticamente para ocultar diferencias.

## Estado y dependencias

Diez assets nuevos: dos maestros positivos SVG, una composición SVG/PNG, tres diagnósticos SVG/PNG. Dos assets avanzados históricos copiados por portabilidad, no reconstruidos ni presentados como nuevos. Los scripts de evaluación con el motor y sus evidencias quedan fuera de esta carpeta y del ZIP independiente del skill. TrazoStudio, su entorno Python y el perfil magenta de baseline solo fueron dependencias opcionales de esa evaluación local; no son requisitos para consumir el candidato.

No se certifican personajes completos, eficacia generativa, exactitud de un generador, coloreado E2E ni animación. Cero llamadas generativas en la construcción. El diseño histórico de 96/120 llamadas no está autorizado; una futura operación independiente comenzará con máximo 24 llamadas de viabilidad. El paquete no contiene un ejecutor generativo ni instala skills, agentes o motores.

[Resumen de verificación](references/verification-summary.md).

[Resumen de verificación](references/verification-summary.md).
