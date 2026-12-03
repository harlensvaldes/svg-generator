# Adaptador documental image_gen — observado 2026-12-03

Proveedor del entorno sin cambios; modelo subyacente no expuesto. Fuente de autoridad: esquema de herramienta de esta sesión, no catálogo público.

Parámetros expuestos: prompt (string), transparent_background (boolean), referenced_image_paths (array de rutas), num_last_images_to_include (entero hasta 5). Los dos mecanismos de referencia son excluyentes. Para imagen nueva omitir ambos. Para edición con todas las imágenes locales usar rutas e inspeccionar antes; en otro caso usar el mínimo número de imágenes recientes que cubra los objetivos. Si faltan imágenes, resolver antes del payload. Esta operación solo documenta imágenes nuevas, no edita fotografías.

Ejemplos: {"prompt":"<texto efectivo>","transparent_background":false}. Fondo blanco exige false. Preservar transparencia en ediciones salvo petición distinta. No se exponen model, quality, size, resolution, seed, format, n ni aspect_ratio: rechazarlos, nunca simularlos como parámetros. Proporción y apariencia vectorial pueden solicitarse en texto, sin prometer píxeles exactos ni SVG. RGB exacto y reproducibilidad tampoco están garantizados.

El payload no es autorización para ejecutar. Todos los ejemplos de este paquete tienen execution_authorized=false. Las marcas son reconstrucción experimental, nunca permiso global.
