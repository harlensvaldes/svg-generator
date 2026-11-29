# Prueba opcional del Studio en navegador

La prueba carga la imagen de ejemplo de Studio, genera capas, navega con teclado,
analiza y edita colores, comprueba el contenido real de ambos ZIP y guarda y
reabre un proyecto. Usa un servidor local ya iniciado y no modifica sus datos.
No forma parte de `unittest discover`.

Requiere las dependencias normales del proyecto y Playwright para Python, con
Chromium instalado (`python -m playwright install chromium`) o un navegador
compatible instalado en el sistema. Instala Playwright en un entorno de pruebas;
no es una dependencia necesaria para usar Studio.

```powershell
python tests/browser/studio_flow.py --url http://127.0.0.1:8765
# Se puede especificar otra imagen de prueba
python tests/browser/studio_flow.py --image tests/fixtures/unicorn.png
# Opcional: usar Edge o Chromium existente y guardar capturas
python tests/browser/studio_flow.py --url http://127.0.0.1:8765 --browser-executable 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe' --screenshots capturas
# Comprobar paneles y lienzo entre 601 y 800 px
python tests/browser/responsive_layout.py --browser-executable 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
# Comprobar el color editado y la ausencia del resaltado en el GIF exportado
python tests/browser/edited_gif.py --browser-executable 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
```

El servidor debe ejecutar la versión del código que se desea comprobar. Las
capturas son evidencia de los tamaños probados, no comparaciones automáticas.
