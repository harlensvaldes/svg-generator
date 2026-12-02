# dibujante-bocetos · 1.0.0

Primera versión estable promovida por el Owner y el arquitecto mediante TS-DB-RELEASE-1.0.0-001 tras examinar FINAL-EVIDENCE-REVIEW-001. La decisión acepta competencia profesional suficiente y utilidad artística/técnica; no reclasifica candidatos históricos ni certifica futuras generaciones, coloreado o animación. Cada encargo se valida individualmente.

## Qué hace y cómo pedirlo

Entrega bocetos raster de línea magenta sobre fondo blanco para TrazoStudio. Interpreta sujeto, pose, expresión, encuadre, técnica y destino; planifica detalles, prepara el prompt normativo, genera con una herramienta autorizada disponible, inspecciona el resultado y propone/ejecuta correcciones autorizadas. Ejemplos de solicitud: «Dibújame un simpático conejo cocinero en variante básica»; «Una reina araña de fantasía en su telaraña, avanzada»; «Una tortuga karateka en pose de combate, avanzada, para YouTube Shorts»; «Un dragón en ambas variantes». Los ejemplos son solicitudes, no promesas de conformidad ni nuevas generaciones realizadas en esta release.

La variante **básica** prioriza simplificación legible y trazo uniforme. La **avanzada** utiliza detalle significativo, jerarquía de trazo y separación. Ambas conservan cavidades huecas, prohibición de rellenos, continuidad requerida y el brief explícito. Se solicita #FF00FF/#FFFFFF; el resultado real se evalúa con evidencia, sin inventar tolerancias universales ni normalizar el original.

## Formatos

formatos-boceto resuelve geometría, encuadre, relación de aspecto y destinos de publicación mediante catálogo. Desde `.agents/skills/formatos-boceto/`, ejecutar `python scripts/resolve_format.py list` para la lista exacta; incluye plataformas sociales, vídeo, presentaciones y formatos genéricos. Distingue dimensiones generadas, lienzo adaptado y resolución objetivo de publicación. YouTube Shorts tiene orientación 9:16; no implica que se exporte un MP4. Los presets no son capacidades del exportador. El catálogo conserva revisión de datos 2026.12.01-rc.2, fechas, fuentes y reservas; esta promoción no actualiza especificaciones de plataforma. Las zonas seguras internas y objetivos de margen siguen siendo recomendaciones pendientes de evaluación empírica.

## Herramientas, validación y correcciones

Depende de tres skills documentales incluidos: formatos-boceto 0.3.0, trazostudio-magenta 1.0.0 y validacion-boceto 0.1.2. La generación real requiere herramienta de imágenes disponible y autorizada; el paquete no proporciona proveedor, API, credenciales ni un generador. Sin herramienta se declara ausencia de generación. La visión y el acceso a píxeles permiten inspección y recortes; el resolver usa Python, el adaptador Pillow. El motor de extracción TrazoStudio no está incluido: se usa una instalación existente o evidencia compatible identificada, cuando la comprobación lo requiera y esté autorizada. El SVG diagnóstico no se convierte por defecto en otro entregable de vectorización.

El validador separa conformidad gráfica, calidad funcional estática y recomendación de entrega; compara original, máscara real y SVG renderizado cuando existe evidencia. PyMuPDF/MuPDF 1.26.6 fue una vía válida en FINAL-EVIDENCE-REVIEW-001 y queda documentada como opción, sin dependencia obligatoria. Se admiten otros renderizadores aprobados. Sin vía válida, render/SVG NO VERIFICADO; XML o número de paths no lo sustituyen. No se desactiva sandbox para resolver bloqueos.

Las correcciones ordinarias pueden ejecutarse dentro de autorización y presupuesto previos, con máximo de dos intentos adicionales, sin multiplicarlo por variantes/candidatos. Se corrige el mínimo defecto relevante, conservando originales y revalidando lo afectado. Una preferencia no vinculante sin daño significativo no exige regenerar. Al agotar presupuesto, cambiar alcance o necesitar excepción, se consulta al Owner. No se altera motor ni contrato para hacer pasar un resultado.

## Limitaciones conocidas

- Variabilidad artística y posibles incumplimientos gráficos del generador.
- Dificultades locales en ojos, pestañas y detalles densos.
- Posibles irregularidades durante extracción; el render no acredita por sí solo fidelidad.
- Dependencia de herramientas visuales, lectura real de archivos y renderizadores disponibles.
- Validación individual obligatoria de cada encargo.
- Coloreado, animación y certificación de VideoScribe fuera de responsabilidad del dibujante.
- Zonas seguras internas pendientes de evaluación empírica; datos de plataformas sujetos a cambios.

## Instalación y portabilidad

Ver INSTALLATION.md. Cada skill también tiene ZIP, README, instrucciones e inventarios propios. El paquete completo contiene el perfil Codex y las tres dependencias. La portabilidad documental permite transportar instrucciones y recursos; la compatibilidad técnica probada corresponde a las pruebas registradas en esta release. La integración nativa requiere que el runtime reconozca el perfil; consultar el informe de release para la comprobación de la sesión nueva. No se afirma compatibilidad universal entre proveedores ni equivalencia artística entre modelos.

MANIFEST.json, INVENTORY.txt y SHA256SUMS.txt permiten comprobar el contenido. La release no contiene credenciales, sesiones, campañas, motor, exportador ni instalador global. La aprobación del Owner no reemplaza pruebas de funciones ausentes.
