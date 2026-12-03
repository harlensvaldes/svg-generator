# Resultado de la primera tanda Doodle

Se generaron las ocho imágenes previstas mediante la herramienta incorporada image_gen. El perfil activo no se ha integrado ni modificado. Tu texto se conserva en `candidate.md` y se añade íntegro al perfil actual únicamente en los cuatro prompts candidatos. Las parejas difieren solo en ese añadido; comprobación ejecutada en `prepare.py`.

## Lectura artística

Juicio visual del asistente, pendiente de valoración del usuario. No constituye una aceptación artística independiente.

| Pareja | Perfil actual | Candidato | Lectura provisional |
|---|---|---|---|
| Chico básico | Sonrisa abierta, brazo elevado, actitud alegre | Cabeza más dominante, inclinación, pulgar arriba, sonrisa más grande | Más énfasis expresivo; el control ya tiene personalidad. No demuestra una mejora general del humor |
| Chico avanzado | Postura frontal, manos en cintura | Brazos asimétricos, puño alzado, gesto más enfático | Es la diferencia corporal más clara de esta muestra |
| Hipopótamo básico | Cuadrúpedo sonriente, hocico ancho | Hocico y sonrisa exagerados, silueta algo más inclinada | Cambio expresivo moderado; no aparece una situación cómica distinta |
| Hipopótamo avanzado | Cuadrúpedo sonriente con pliegues | Rasgos exagerados, mechón y detalles faciales adicionales | Mayor caricaturización; la pose sigue siendo parecida |

La básica conserva menos detalle que la avanzada. En la avanzada se observan pliegues y líneas internas más finas. La básica presenta algunos remates afilados y variación local de grosor: no se acredita uniformidad exacta. La candidata no ha demostrado por sí sola variedad de situaciones humorísticas ni consistencia entre generaciones.

## Incidencias gráficas

Se inspeccionaron los ocho originales a escala de visualización de la herramienta, sus caras y una vista comparativa global. Los recortes nativos, sus cajas y hashes figuran en `measurements.json`. Las dos láminas de comparación usan miniaturas Lanczos para revisión, sin modificar originales; las etiquetas son externas a cada imagen. La escala final de uso no se ha especificado.

| Casos | Hecho observado | Dictamen delimitado |
|---|---|---|
| Chico básico candidato, chico avanzado candidato, hipopótamo básico candidato | Tres marcas decorativas externas al personaje | NO CONFORME con fondo vacío, sin elementos decorativos. Incidencia normativa; personaje legible. Corregir antes de presentar como boceto conforme |
| Chico básico candidato, chico avanzado actual | Fosas nasales representadas como pequeñas marcas sólidas | NO CONFORME con cavidades huecas. Incidencia normativa localizada; extracción y perjuicio funcional posterior no medidos |
| Todos | Márgenes estrechos en varias imágenes, sin cortes evidentes del personaje en las vistas examinadas | Observación compositiva; no se usa un porcentaje universal de rechazo |
| Todos | La continuidad completa y la separación de todas las superficies no están acreditadas por las vistas | INDETERMINADA para esos aspectos; no hay certificación global de conformidad |

El candidato avanzado del chico tiene fosas con centros visibles; no se le atribuye el defecto nasal del candidato básico. En los hipopótamos, pupilas, fosas, dientes y cavidad presentan interiores visualmente claros. Algunos contactos entre contornos de ojos requieren extracción antes de valorar su efecto funcional; no se afirma pérdida por esa mera proximidad.

## Mediciones y conservación

- Ocho originales PNG de 1254 × 1254: formato 1:1 obtenido y conservado. El parámetro de la herramienta no ofrece control separado de tamaño; se pidió la proporción mediante prompt.
- Copias byte a byte verificadas con SHA-256 frente a los archivos generados. No hubo recoloreado, normalización, retoque ni regeneraciones.
- Ningún original contiene píxeles exactamente #FF00FF. Todos contienen blanco exacto pero no de forma uniforme. Esto no equivale por sí solo a fracaso de extracción. Los recuentos y colores dominantes se conservan sin imponer tolerancias de aceptación.
- La caja de tinta usa un selector RGB diagnóstico documentado. NO es la máscara real del motor ni una prueba de extracción.
- Originales legibles como ilustraciones en las vistas examinadas; entrega como material experimental con observaciones. Conformidad integral: no acreditada. Los incumplimientos concretos de la tabla permanecen NO CONFORMES.
- Extracción estática, SVG renderizado, coloreado y animación: NO VERIFICADOS. No se modificó ni ejecutó el motor.
- Los hashes del catálogo y los tres bloques fuente coinciden con la instantánea inicial.

## Decisión y siguiente prueba propuesta

Primera tanda ejecutada; integración PENDIENTE. La dirección aporta señales favorables de expresividad, especialmente en el chico avanzado, pero no conviene incorporarla sin ajustar la convivencia con el contrato.

Para una segunda candidata, propongo conservar el texto y añadir una precisión: expresar el humor mediante el personaje, su gesto y proporciones, manteniendo el fondo vacío y los rasgos huecos. No se ha aplicado ese ajuste ni generado una segunda tanda.

Antes de integración también hay que resolver los valores por defecto del protocolo: expresión neutra y postura sencilla. Este experimento dejó ambas decisiones abiertas en los dos perfiles; por tanto, no prueba el flujo completo de un encargo escueto. Debe conservarse la prioridad de poses o emociones explícitamente pedidas por el usuario.

Una imagen por celda, sin semilla controlada disponible ni referencias visuales suministradas: la comparación es exploratoria. No acredita causalidad concluyente, consistencia general ni aprobación del usuario. Los ocho resultados se conservan, incluidos los defectuosos.
