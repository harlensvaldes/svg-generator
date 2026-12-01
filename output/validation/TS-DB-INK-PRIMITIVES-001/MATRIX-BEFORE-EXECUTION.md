# INK-PRIMITIVES-TEST-001 — matriz previa

160 casos = 10 primitivas × 2 grosores (w=2,4 px) × 4 tamaños × 2 contextos.
SVG 256×256, blanco #FFFFFF, tinta #FF00FF. Coordenadas centradas en (128,128).
Exterior opcional: círculo radio 108 y grosor w, sin contacto con el rasgo.
d/w=2,4,8,16 excepto punto d/w=0.25,0.5,1,2 (d=0.5 a 8 px).
MP-001/002: diámetro d de línea central/círculo sólido. MP-003: diámetro d.
MP-004: elipse 2d×d. MP-005: curva cuadrática de ancho 2d y flecha d/4, grosor w.
MP-006: superficie curva de ancho 2d y altura d/2; extremos afinados.
MP-007/008: fosa elíptica d×0.6d hueca/sólida. MP-009: cavidad elíptica 2d×d sin relleno.
MP-010: curva cuadrática de ancho 2d y flecha d/4, grosor w (convexidad inversa a ceja).
Las cavidades huecas usan fill=none, grosor w y extremos/uniones redondos.

Diseño fijado antes de rasterizar/procesar. Cada SVG se rasteriza mediante canvas del navegador
a 256×256, escala 1, fondo blanco y antialias nativo (los bordes pueden no ser magenta exacto).
Extracción: configuración completa idéntica a SKETCH-EXTRACTION-BASELINE-001.
Dos extracciones por caso para comprobar máscara y SVG; errores se conservan, no se corrigen.
Segmentación existente sobre original y copia cromática magenta del SVG extraído.
Se conserva el SVG negro original; la copia solo permite medir la geometría con el segmentador magenta.
No se confunde esto con una ruta de coloreado del SVG negro soportada en producción.

Métricas descriptivas, sin umbrales de aceptación nuevos: IoU y recall de tinta en recorte central
[56,56,200,200), componentes 8 y huecos del complemento con vecindad 4, paths finales del rasgo,
nodos/grados del grafo bruto existente, regiones/áreas/píxeles protegidos/editables.
Comparación de máscara extraída mediante prepare_image de la copia magenta; mismo detector cromático.
Regiones: IDs/áreas y mapas completos, antes/después, sin barreras manuales.
Clasificación geométrica observacional: ausente, punto, línea, ramificado, contorno o múltiple;
no se atribuye semántica facial al motor. Inspección visual mediante tableros por primitiva y recortes.
Limitaciones: raster a una resolución, sin contacto/solapamiento entre primitivas y exterior,
sin inferencia generativa, sin VideoScribe; animación solo inferida de paths y orden.
