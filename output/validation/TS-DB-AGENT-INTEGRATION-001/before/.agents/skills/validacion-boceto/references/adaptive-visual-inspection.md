# Inspección visual adaptativa

## Plan por sujeto y variante

Parte del brief, no de una lista anatómica universal. En la vista completa identifica silueta, acción, expresión, extremos y accesorios esenciales. En básica verifica que la simplificación preserve identidad y emoción; en avanzada, que el detalle útil conserve jerarquía, huecos y separación. Usa el plan gráfico para orientar la inspección y las recomendaciones, sin reescribir prompts ni generar imágenes.

Selecciona regiones por importancia semántica y riesgo observado: en un rostro, ojos/pupilas, boca y hocico si existen; en un animal manchado, distribución y naturaleza de manchas; en un personaje vestido, manos y accesorios distintivos; en un vehículo, ruedas, perspectiva y elementos identificadores. No exijas fosas, dientes o manos a sujetos donde no correspondan. Una sola región puede necesitar varias vistas; no hay cuota fija de recortes.

## Vistas deterministas

1. Conserva el original y registra dimensiones/orientación reales. Examina a escala de uso; si esta no está definida, declara el límite del juicio en vez de adoptar 512 px como estándar.
2. Para cada región crítica registra archivo/hash y caja `(x, y, ancho, alto)` en coordenadas del original, origen arriba izquierda. Incluye contexto suficiente para distinguir línea, masa y región.
3. Recorta sin redibujar; amplía con factor y remuestreo registrados. Vecino próximo permite revisar píxeles/máscara; una vista interpolada puede ayudar a leer contornos, pero no recupera detalle inexistente. No uses superresolución, relleno ni mejora generativa.
4. Compara original, máscara y render a coordenadas/escala equivalentes. Documenta cualquier transformación o reescalado; si no hay registro suficiente, deja indeterminada la atribución local. No uses un overlay desalineado para afirmar pérdida.
5. Vuelve a escala de uso y contexto global para decidir impacto. La visibilidad solo a gran aumento no implica gravedad alta. Si la herramienta no permite resolver el detalle, registra NO VERIFICADO y la vista necesaria.

## Formato, tinta y regiones

- Distingue solicitado, capacidad nativa confirmada, obtenido y entrega. Mide W/H y, para una relación p:q exacta, contrasta `W*q = H*p`; no inventes tolerancia ni resolución obligatoria. Contradicciones materiales del brief requieren decisión.
- Inspecciona bordes protegidos, extremos, accesorios y cortes intencionales. Registra margen objetivo y medido por borde. Los objetivos experimentales 5 % exterior y 3 % entre sujetos no son umbrales universales de aprobación; una bbox que toca el borde no prueba por sí sola recorte funcional. Sin medición fiable: «no medido».
- Comprueba RGB/opacidad cuando haya píxeles; separa exactitud cromática, antialiasing y relleno real. Inspecciona huecos, dobles contornos, continuidad, espacios blancos y densidad local; estadísticas de color no bastan.
- Enumera superficies relevantes según intención explícita y rasgos esenciales. Diferencia acento de tinta e interior que deba quedar disponible; no infieras intención de coloreado solo por la silueta. Contrasta cada región con su contexto, no el total de etiquetas.

Ejemplo de registro: `ojo próximo | original SHA… | caja (x,y,w,h) | 4× vecino próximo | original/máscara/render alineados | hecho observado | efecto a escala de uso | certeza/origen/clase`. Completa con valores reales; el ejemplo no acredita una inspección.
