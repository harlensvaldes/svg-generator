# Dinosaurio karateka — comprobación de pupilas

Pedido: dinosaurio karateka, advanced, doodle, color-plano, ilustracion-color. Formato predeterminado solicitado 1:1, obtenido y entregado 1254 × 1254. Sin resolución nativa prometida. Dependencias leídas: formatos-boceto 0.3.0, trazostudio-magenta 1.0.0, validacion-boceto 0.1.2, estilos-ilustracion y estilos-coloreado 0.1.0, ambos catálogos y contrato Hito 3. Modo color experimental; no certificación monocroma.

Las instrucciones nativas recibidas incluyen literalmente la nueva regla de pupilas. Está en prompt-original.txt y prompt-correction-eyes.txt. imagegen-calls.json conserva los argumentos exactos de las dos llamadas ejecutadas; comparación de cada prompt con su archivo (sin salto final) = True. Resolver ejecutado desde raíz, salida 0; comando y JSON conservados. No cambios de perfiles, skills, resolver, catálogos ni motor.

## Generación e inspección

1. Original: original.png. Imagen nueva, sin referencias. Vista global: sujeto completo, guardia de karate, puños, pies, cola y cinturón legibles, vocabulario Doodle y jerarquía avanzada. Anillo de pupila izquierda de imagen completo; derecha unido al hocico, sin anillo independiente claramente completo. Ambas oscuras sin catchlight.
2. Única corrección ocular: corrected-eyes.png, con original como referencia. Se pidió reducir y subir únicamente pupila derecha, preservando resto. Ampliación determinista de ambos ojos: caja [530,125,800,285], escala 4, Pillow resize por defecto BICUBIC. Ambas pupilas muestran anillo magenta cerrado reconocible, centro oscuro no magenta y sin catchlight. Se volvió a cotejar la vista global: silueta, pose, expresión, gi, puños, pies, cola, cinturón y encuadre visualmente preservados. La caja de diferencias ocupa todo el lienzo: NO existe identidad píxel a píxel fuera de los ojos. Localización describe la instrucción y el cambio visual principal, no preservación matemática.

Dos llamadas ImageGen reales: una generación y una corrección. No se encadenó otra corrección ocular. Original y candidato separados, sin normalización, recorte o escalado del raster de entrega.

## Medición y reservas

measurements.json conserva hashes, dimensiones, muestras y colores dominantes. Candidato: magenta dominante condicionado RGB (252,3,214), cero píxeles #FF00FF; fondo dominante (253,253,253), no blanco exacto uniforme. Centros muestreados (44,44,43) y (48,48,47). Apariencia magenta no equivale a RGB exacto. Los interiores presentan pequeñas variaciones; no se acredita un único RGB sólido por región. Sin sombras compositivas visibles ni catchlights, pero sin conformidad plena de color plano uniforme.

Caja diagnóstica de tinta magenta con R>200,G<80,B>180: [37,17,1148,1244]; márgenes [izquierda,arriba,derecha,abajo]=[37,17,106,10] px. Son mediciones auxiliares, no umbrales universales. Los extremos están completos aunque el margen inferior y superior es pequeño. No se adaptó el lienzo.

Manchas burdeos de cabeza y cola carecen de borde estructural magenta diferenciado. Studio las incluye como tinta: reserva de separación color/trazos, ya presente en la máscara real. No se atribuye a pérdida posterior de SVG. No se regenera para ocultar el resultado del extractor.

## Comprobación real en Studio

http://127.0.0.1:8765, título Trazo Studio — tu dibujo, en movimiento. Sesión encontrada en imagen de ejemplo Julio César, sin proyecto previo modificado. Se cargó corrected-eyes.png, nombró proyecto «Dinosaurio karateka - prueba pupilas Hito 3», seleccionó «Tinta magenta (tonos)», dejó «Sin preparación adicional» y «Trazado original», generó capas. Resultado: 223 trazos. Recuento es dato operativo, no medida de calidad.

En espacio Trazos se desmarcó «Mostrar capa de color»; original no superpuesto. studio-trazos-sin-color.png muestra el SVG negro renderizado por Chromium sobre transparencia. studio-eyes-x6.png es recorte [725,255,855,332] de esa captura ampliado ×6 mediante Pillow. Ambos anillos sobreviven cerrados, con interior transparente. No son centros negros porque el color está oculto. Se inspeccionó además studio-mask.png: ambos anillos presentes en máscara real. La observación de máscaras y SVG es visual, sin una auditoría exhaustiva de todas las regiones. studio-rendered-evidence.json conserva DOM SVG e imágenes de la sesión; studio-state.txt registra Trazos y color oculto. Estado dejado en Trazos, proyecto sin guardar; persistencia/reapertura NO VERIFICADA.

## Dictámenes separados

- Pupilas raster corregido: criterios visuales observados en ambas; anillo cerrado, oscuro no magenta, sin catchlight. RGB exacto magenta INCUMPLIDO, sin que fuese exigencia explícita del usuario.
- Pupilas extraídas: VERIFICADAS visualmente en máscara y en Trazos con color oculto. No inferido del raster ni solo del XML.
- Conformidad gráfica global de ilustración-color: NO CONFORME plena, por las reservas de relleno uniforme y manchas sin contorno magenta diferenciado. No presentar el candidato como certificación del contrato completo.
- Calidad funcional: sujeto y acción legibles; extracción ocular comprobada. Separación global de capas presenta la reserva de manchas capturadas como tinta. Perfil S completo NO VERIFICADO; animación y exportaciones no comprobadas.
- Entrega: candidato corregido con observaciones explícitas; aceptar como ilustración revisable, no como plenamente conforme ni como certificación general del modo experimental. No se requieren cambios del contrato o del motor para documentar esta evidencia.

Limitaciones operativas: Get-NetTCPConnection denegado; netstat disponible. Pillow disponible; numpy ausente, medición completada con Pillow sin instalar dependencias. Memoria consultada por búsqueda rápida sin referencias pertinentes utilizadas.
