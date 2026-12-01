---
name: trazostudio-magenta
description: Generate clean magenta-only technical line art for TrazoStudio stroke extraction. Use when the user requests TrazoStudio sketches, magenta outlines, basic or advanced variants, or comparable line-art illustrations. Do not use for coloring existing illustrations or exporting SVGs.
metadata:
  version: "1.0.0-rc.1"
---

# TrazoStudio — Boceto en tinta magenta

**Release candidate instalada para integración; no aprobada funcionalmente.** Genera bocetos raster preparados para facilitar extracción y coloreado posteriores; no ejecuta ni certifica esos procesos por el solo hecho de generar. Los skills orientan comportamiento y conocimiento técnico; no exigen inteligencia, razonamiento o resultados artísticos idénticos entre modelos.

## Contrato de entrada

- SUBJECT: obligatorio; inferir de la petición cuando sea inequívoco.
- FRAMING: sujeto completo por defecto.
- POSE: postura natural y sencilla por defecto.
- EXPRESSION: neutra por defecto; not applicable para objetos.
- ASPECT_RATIO: 1:1 por defecto.
- VARIANT: basic o advanced; basic por defecto si no se especifica.

Interpretar los parámetros en cualquier idioma y redactar las instrucciones de generación en inglés. Preguntar únicamente si falta el sujeto o existe una contradicción material no resoluble. Respetar formato, encuadre y requisitos explícitos; no imponer una resolución o margen universal.

## Reglas invariantes
- Tinta de todos los trazos: #FF00FF (255, 0, 255).
- Fondo e interiores: #FFFFFF (255, 255, 255).
- Ningún relleno magenta, negro ni de otro color. Pupilas, fosas nasales y cavidades bucales huecas.
- Los contornos de regiones cerradas deben cerrarse; las líneas intencionalmente abiertas pueden permanecer abiertas.
- Ninguna variante puede anular estas reglas.

## Ejecución

1. Resolver brief, variante y presupuesto autorizado. Identificar rasgos esenciales y superficies requeridas para coloreado posterior. Leer [planificación gráfica](references/graphic-planning.md) y decidir qué simplificar, separar o destacar según sujeto y técnica.
2. Leer el [prompt común](references/common-prompt.md) y solo la variante seleccionada: [básica](references/basic-variant.md) o [avanzada](references/advanced-variant.md). Conservar íntegros sus bloques normativos. Resolver campos y añadir instrucciones pertinentes al sujeto sin alterar obligaciones ni omitir rasgos esenciales. No enviar al generador el expediente o la lista de validación.
3. Utilizar la herramienta de imágenes disponible y el formato solicitado si lo admite. Si falta, entregar el prompt resuelto e indicar que no se generó imagen. Referencias positivas solo cuando estén suministradas o autorizadas y sean compatibles; ninguna carga automática de assets o diagnósticos.
4. Conservar el original e inspeccionar según [validación](references/validation.md). Si está disponible, usar [validacion-boceto](../validacion-boceto/SKILL.md) con ese brief y contrato; sin él, aplicar la comprobación local y declarar sus límites. No confundir generación con extracción probada.
5. Corregir bloqueos observados con la mínima intervención suficiente dentro de la autorización y presupuesto existentes, con techo de dos intentos adicionales. No pedir aprobación individual para correcciones ordinarias ya autorizadas. Una desviación no vinculante sin daño significativo no exige regeneración. Revalidar lo afectado; no regenerar para ocultar pérdidas de extracción ni cambiar motor o criterios. Si falta autoridad, se agota presupuesto o se necesita cambiar el contrato, detener esa vía y solicitar decisión.
6. Entregar la ilustración y las observaciones o limitaciones pertinentes, sin presentar obligaciones incumplidas como conformes ni funciones no probadas como aptas. Documentación ordinaria compacta; expediente exhaustivo solo bajo mandato experimental.

## Ambas variantes

Mismos parámetros de sujeto, encuadre, pose y expresión; un prompt por variante, nunca ambos bloques concatenados. Planificar complejidad por variante sin exigir arte idéntico. Si se solicita comparación en un lienzo, componer determinísticamente sin alterar trazos ni añadir etiquetas; si no hay herramienta, entregar separadas y declarar la limitación.

## Alcance técnico

La selección magenta tolerante de TrazoStudio y su SVG negro previsto no certifican RGB exactos, fidelidad local ni superficies editables. Extracción estática solo mediante comprobación autorizada y herramienta existente; sin prueba, NO VERIFICADA. No ejecutar pintura E2E, animación ni certificación de VideoScribe desde este flujo. Una obligación gráfica sigue vigente aunque su necesidad técnica universal no esté demostrada.
