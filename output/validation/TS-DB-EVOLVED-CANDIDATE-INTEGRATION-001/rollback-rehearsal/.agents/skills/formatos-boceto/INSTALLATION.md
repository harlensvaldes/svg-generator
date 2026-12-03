# Instalación · formatos-boceto 0.3.0

1. Verificar el hash externo del ZIP y extraerlo en un directorio nuevo. La carpeta raíz es `formatos-boceto/`.
2. Leer MANIFEST.json e INVENTORY.txt. Verificar los hashes SHA256SUMS.txt con una herramienta SHA-256 (por ejemplo `sha256sum -c SHA256SUMS.txt` desde la carpeta si está disponible).
3. Conservar una copia de cualquier versión previa. Copiar la carpeta completa a `.agents/skills/formatos-boceto/` de un proyecto, o al directorio de skills que documente el entorno elegido. No mezclar versiones ni sobrescribir trabajo local sin revisarlo.
4. Comprobar `metadata.version` en SKILL.md y que cada archivo coincida con el paquete. Reiniciar o abrir sesión nueva si el runtime mantiene caché de skills.
5. Leer README.md y SKILL.md; suministrar las entradas indicadas. La mera copia no demuestra registro o selección nativa por el runtime. Si el entorno no descubre skills, puede suministrar la carpeta como documentación, declarando esa modalidad.

Dependencias: Obligatorio: lector de instrucciones/JSON; para ejecutar resolver, Python 3 (probado en 3.12). El adaptador y pruebas de imagen requieren Pillow (probado 13.0.0). Opcional: herramientas de medición de imagen. No requiere TrazoStudio ni otro skill.

La desinstalación o sustitución debe conservar los resultados y evidencias del usuario. Este paquete no modifica otros componentes ni instala dependencias automáticamente.
