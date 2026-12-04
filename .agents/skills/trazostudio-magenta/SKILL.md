---
name: trazostudio-magenta
description: Generate clean magenta-only technical line art for TrazoStudio stroke extraction. Use when the user requests TrazoStudio sketches, magenta outlines, basic or advanced variants, or comparable line-art illustrations. Do not use for coloring existing illustrations or exporting SVGs.
metadata:
  version: "1.1.0-rc.2"
---

# TrazoStudio — Boceto en tinta magenta

**Versión candidata 1.1.0-rc.2, no promovida; derivada de la estable 1.0.0. Cada encargo requiere validación individual.** Genera bocetos raster preparados para facilitar extracción y coloreado posteriores; no ejecuta ni certifica esos procesos por el solo hecho de generar. Los skills orientan comportamiento y conocimiento técnico; no exigen inteligencia, razonamiento o resultados artísticos idénticos entre modelos.

## Contrato de entrada

- SUBJECT: obligatorio; inferir de la petición cuando sea inequívoco.
- FRAMING: sujeto completo por defecto.
- POSE: postura natural y sencilla por defecto.
- EXPRESSION: neutra por defecto; not applicable para objetos.
- ASPECT_RATIO: 1:1 por defecto.
- VARIANT: basic o advanced; basic por defecto si no se especifica.

Interpretar los parámetros en cualquier idioma y redactar las instrucciones de generación en inglés. Preguntar únicamente si falta el sujeto o existe una contradicción material no resoluble. Respetar formato, encuadre y requisitos explícitos; no imponer una resolución o margen universal.

## Reglas invariantes
- Solicitar tinta #FF00FF (255, 0, 255) y fondo e interiores #FFFFFF (255, 255, 255). Medir el resultado: la diferencia RGB exacta por sí sola no bloquea la aceptación si hay evidencia suficiente para la finalidad evaluada; no establecer tolerancias universales.
- Comprobar identificación de tinta y fondo, detalles, separación de superficies y continuidad. Sin evidencia suficiente, la finalidad afectada queda NO VERIFICADA; conservar los originales y no normalizar la paleta.
- Toda tinta estructural debe ser visible, opaca, continua y contrastada: principales fuertes y claramente definidos, secundarios visibles y detalles legibles y robustos. Sin líneas capilares, desvaídas o translúcidas ni pérdidas estructurales por grosor insuficiente. Aplicar la [política de visibilidad y extractabilidad](../validacion-boceto/references/stroke-visibility-policy.md), respetando grosor uniforme en básica y jerarquía perceptible en avanzada.
- Ningún relleno magenta, negro ni de otro color. Pupilas, fosas nasales y cavidades bucales huecas.
- Los contornos de regiones cerradas deben cerrarse; las líneas intencionalmente abiertas pueden permanecer abiertas.
- Ninguna variante puede anular estas reglas.

## Ejecución

1. Resolver brief, variante y presupuesto autorizado. Identificar rasgos esenciales y superficies requeridas para coloreado posterior. Leer [planificación gráfica](references/graphic-planning.md) y decidir qué simplificar, separar o destacar según sujeto y técnica.
2. Leer el [prompt común](references/common-prompt.md) y solo la variante seleccionada: [básica](references/basic-variant.md) o [avanzada](references/advanced-variant.md). Conservar íntegros sus bloques normativos. Resolver campos y añadir instrucciones pertinentes al sujeto sin alterar obligaciones ni omitir rasgos esenciales. No enviar al generador el expediente o la lista de validación.
3. Utilizar la herramienta de imágenes disponible y el formato solicitado si lo admite. Si falta, entregar el prompt resuelto e indicar que no se generó imagen. Referencias positivas solo cuando estén suministradas o autorizadas y sean compatibles; ninguna carga automática de assets o diagnósticos.
4. Conservar el original e inspeccionar según [validación](references/validation.md). Si está disponible, usar [validacion-boceto](../validacion-boceto/SKILL.md) con ese brief y contrato; sin él, aplicar la comprobación local y declarar sus límites. Antes de aceptación definitiva para producción, comparar original con máscara creada e inspeccionada con herramientas oficiales de TrazoStudio. Si no se dispone directamente de ellas, delegar la comprobación al operador responsable de máscara, con original, contrato y regiones críticas; mantener aceptación PROVISIONAL y extracción NO VERIFICADA hasta recibir evidencia compatible.
5. Ante pérdidas relevantes en máscara, intentar primero recuperación con los controles oficiales existentes del detector activo, conservando separación tinta/rellenos. Si ajustes razonables no bastan, regenerar correctivamente dentro de la autorización y presupuesto existentes, con techo de dos intentos adicionales o el límite autorizado si es menor; reforzar grosor, robustez, legibilidad, continuidad y contraste sin cambiar composición, personalidad, estilo ni aumentar arbitrariamente complejidad. No pedir aprobación individual para correcciones ordinarias ya autorizadas. Revalidar imagen y máscara; conservar intentos y atribución por etapa, sin cambiar motor ni criterios. Una desviación no vinculante sin daño significativo no exige regeneración. Agotado el presupuesto con pérdidas relevantes, declarar imagen NO CONFORME o producción PARCIAL. Si falta autoridad o se necesita ampliar presupuesto o cambiar contrato, detener esa vía y solicitar decisión.
6. Entregar la ilustración y las observaciones o limitaciones pertinentes, sin presentar obligaciones incumplidas como conformes ni funciones no probadas como aptas. Documentación ordinaria compacta; expediente exhaustivo solo bajo mandato experimental.

## Ambas variantes

Mismos parámetros de sujeto, encuadre, pose y expresión; un prompt por variante, nunca ambos bloques concatenados. Planificar complejidad por variante sin exigir arte idéntico. Si se solicita comparación en un lienzo, componer determinísticamente sin alterar trazos ni añadir etiquetas; si no hay herramienta, entregar separadas y declarar la limitación.

## Alcance técnico

La selección magenta tolerante y el SVG negro previsto no certifican fidelidad local ni superficies editables. Separar identificación, extracción estática y protección para coloreado; sin prueba requerida, NO VERIFICADA. Usar renderizadores aprobados y disponibles, también secuenciales; sin render no declarar verificado el SVG. No desactivar el sandbox como solución ordinaria. No ejecutar ni certificar coloreado, animación o VideoScribe desde este flujo. Un requisito explícito de RGB exacto del usuario sigue siendo vinculante.

## Renderizado opcional disponible

Para usar PyMuPDF/MuPDF cuando esté disponible, consultar [procedimiento y límites](references/renderizado-opcional.md). Pueden usarse otros renderizadores aprobados. Sin vía válida, declarar la comprobación NO VERIFICADA.

## Separación de tinta estructural
En todos los modos compatibles, solicitar tinta magenta para cada trazo estructural exterior e interior; no solo siluetas. En el contrato monocromo de este skill se mantienen blanco e interiores huecos y las prohibiciones existentes. Para ilustración-color integrada, la reserva de magenta y su banda de seguridad alcanza rellenos, sombras, luces, reflejos, texturas, fondos y efectos; evitar fucsias, rosas intensos, violetas y púrpuras potencialmente confundibles. El nombre del color o su aspecto no prueba seguridad. El contrato de modo activo decide fondos, rellenos y MARK; este skill no amplía permisos ni activa MARK. Usar como referencia la configuración determinista real del detector si está disponible; no inventar banda ni umbrales. Registrar conflictos de colores requeridos y comprobación pendiente si no hay evidencia.
