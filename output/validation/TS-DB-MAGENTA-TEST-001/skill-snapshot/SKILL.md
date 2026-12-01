---
name: trazostudio-magenta
description: Generate clean magenta-only technical line art for TrazoStudio stroke extraction. Use when the user requests TrazoStudio sketches, magenta outlines, basic or advanced variants, or comparable line-art illustrations. Do not use for coloring existing illustrations or exporting SVGs.
---

# TrazoStudio — Boceto en tinta magenta

## Objetivo
Generar imágenes raster de líneas magenta sobre blanco, preparadas para extracción posterior de trazos. No confundir la generación con la vectorización.

## Contrato de entrada
- SUBJECT: obligatorio; inferir de la petición cuando sea inequívoco.
- FRAMING: sujeto completo por defecto.
- POSE: postura natural y sencilla por defecto.
- EXPRESSION: neutra por defecto; not applicable para objetos.
- ASPECT_RATIO: 1:1 por defecto.
- VARIANT: basic o advanced; basic por defecto si no se especifica.

Interpretar los parámetros en cualquier idioma y redactar las instrucciones de generación en inglés. Preguntar únicamente si falta el sujeto o existe una contradicción material no resoluble.

## Reglas invariantes
- Tinta de todos los trazos: #FF00FF (255, 0, 255).
- Fondo e interiores: #FFFFFF (255, 255, 255).
- Ningún relleno magenta, negro ni de otro color. Pupilas, fosas nasales y cavidades bucales huecas.
- Los contornos de regiones cerradas deben cerrarse; las líneas intencionalmente abiertas pueden permanecer abiertas.
- Ninguna variante puede anular estas reglas.

## Ejecución
1. Resolver los parámetros y la variante.
2. Leer `references/common-prompt.md` y únicamente el archivo de la variante seleccionada (`references/basic-variant.md` o `references/advanced-variant.md`).
3. Sustituir todos los marcadores del prompt común y concatenar la variante sin modificar sus invariantes. No incluir estas instrucciones operativas ni la lista de validación en el prompt enviado al generador.
4. Invocar la herramienta de generación de imágenes disponible, con la relación de aspecto solicitada si la admite. Si no está disponible, entregar el prompt resuelto e indicar que no se ha generado ninguna imagen. No fingir acceso a herramientas.
5. Inspeccionar el resultado según `references/validation.md`. Si hay defectos, realizar hasta dos intentos adicionales de corrección o regeneración, si la herramienta lo permite. Revalidar cada resultado.
6. Si pasa la revisión disponible, entregar únicamente la ilustración. Si persisten defectos o la revisión no es posible, indicar la limitación sin certificar cumplimiento. No presentar una imagen fallida como validada.

## Solicitudes de ambas variantes
Generar dos ilustraciones con los mismos parámetros de sujeto, encuadre, pose y expresión. Construir un prompt independiente por variante; nunca concatenar ambos bloques. Si se pide una sola imagen comparativa, componer ambas salidas lado a lado mediante una herramienta de composición disponible, sin alterar sus trazos ni añadir etiquetas. Si no es posible, entregar las salidas separadas y declarar la limitación. Para una comparación, el formato del lienzo final puede ser horizontal sin cambiar el encuadre individual.

## Ejemplo
Entrada: dinosaurio triste, sentado, variante avanzada.
- SUBJECT: a dinosaur with a long tail and small arms
- FRAMING: full body
- POSE: sitting with its head slightly lowered
- EXPRESSION: sad, with lowered eyebrows and a downturned mouth
- ASPECT_RATIO: 1:1
- VARIANT: advanced

## Integración con TrazoStudio
En Máscara → Selección de tinta, utilizar Tinta magenta (tonos) y revisar la máscara antes de generar capas. Este modo admite variaciones de magenta; el SVG de trazos resultante es negro por defecto. El objetivo del archivo de entrada sigue siendo #FF00FF. Este skill no genera ni certifica un SVG, ni presupone acceso a la aplicación.
