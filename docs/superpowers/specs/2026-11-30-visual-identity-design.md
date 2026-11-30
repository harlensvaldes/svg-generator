# Identidad visual de trazoStudio

El usuario aprobó implementar la propuesta del agente de diseño: temas claro y oscuro con selector visible, sin cambiar la organización del estudio. También proporcionó `logo-TrazoStudio.svg` como logo oficial.

## Dirección aprobada

- Claro: mesa marfil `#F5F3EE`, cabecera y paneles blancos `#FFFFFF`, texto petróleo `#142C35`.
- Oscuro: mesa petróleo profundo `#0F2027`, paneles petróleo `#142C35`, superficies elevadas `#1C3741`, texto marfil; texto secundario `#B1C0C5`.
- Ambos: acción naranja `#F28C35` con texto petróleo; selección suave con indicador contrastado y foco de teclado visible. Mantener significado de avisos y errores.
- Mantener Segoe UI con alternativa sans-serif, iconos SVG lineales y jerarquía compacta. Reducir etiquetas en mayúsculas espaciadas donde no aportan jerarquía.
- El selector Claro/Oscuro recuerda una elección explícita por navegador. Sin elección guardada sigue el sistema, también cuando cambia durante la sesión; tras una elección deja de seguirlo. Aplicar el tema antes de cargar las hojas de estilo. Los fallos de almacenamiento no bloquean la aplicación.
- El tema es una preferencia de la aplicación, independiente del proyecto `.trazo` y de su historial.
- El lienzo, transparencia, imágenes, máscaras, colores editados, zonas y exportaciones mantienen sus colores propios. Las ayudas de selección sí usan un acento legible en cada tema.
- Corrección solicitada durante la revisión: los halos de zona muestran únicamente su relleno translúcido. No heredan el contorno global de los iconos SVG ni añaden bordes al dibujo.
- Incluir el SVG oficial intacto como recurso local, sin filtros ni recoloreado. Usar una superficie blanca si sus colores originales lo necesitan; adaptar su presentación al espacio real de la cabecera después de inspeccionarlo.

## Alternativas consideradas

Una cabecera petróleo también en el tema claro concentraría la marca, pero daría demasiado peso a la parte superior. Se adopta cabecera blanca en claro. Reemplazar solo la variable violeta dejaría controles y diálogos oscuros: se centralizan las superficies y colores funcionales de las tres hojas existentes.

## Límites y comprobación

Sin dependencias nuevas, cambios de backend ni rediseño de flujos. Probar preferencia del sistema, persistencia y almacenamiento bloqueado; revisar claro/oscuro en escritorio y móvil, menús, máscara, zonas, secuencia, avisos y exportación. Comparar la imagen y los datos del proyecto antes/después del cambio de tema. Detener los servidores de comprobación al terminar.
