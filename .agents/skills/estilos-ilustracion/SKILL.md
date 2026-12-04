---
name: estilos-ilustracion
description: Select and apply a TrazoStudio drawing style independently of basic or advanced line complexity and coloring.
metadata:
  version: "0.2.0-rc.2"
---

# Estilos de ilustración

Lee [el catálogo](catalogo.json) y resuelve el estilo solicitado por su ID. Aplica la guía del estilo y únicamente las instrucciones de la variante seleccionada. No traduzcas Doodle como variante básica. Si no se pidió estilo y no se delegó esa decisión, conserva la dirección artística del brief sin asignar un perfil.

Este skill describe el lenguaje visual y la jerarquía perceptible del trazo. No decide el modo de salida, la paleta, grosores numéricos universales, las dimensiones ni la pose. No reasigna el estilo o la variante para acomodar el acabado. Si el usuario pide un estilo no catalogado, no lo sustituyas por otro sin indicarlo.

Aplica el [contrato de composición](../../../docs/hito-3-catalogos-estilos.md) antes de invocar el generador. El catálogo no certifica que el resultado sea apto para vectorizar.

## Calidad artística y estructura
Planificar composición, jerarquía, siluetas, actuación y rasgos distintivos según el encargo. Básica reduce complejidad, no personalidad; avanzada añade detalles significativos, no densidad arbitraria. Favorecer contornos definidos y continuos, uniones y terminaciones naturales, jerarquía de grosor compatible y detalles internos legibles. Evitar ruido, duplicados, fragmentaciones, contactos o intersecciones accidentales, incluidos pupila y párpado. Conservar detalles pequeños y terminaciones afinadas con función artística. Diferenciar personajes, objetos, accesorios y textos para facilitar lectura posterior, sin prohibir superposiciones narrativas justificadas ni imponer una cuadrícula. El contrato técnico activo decide las marcas permitidas.

## Jerarquía y robustez obligatorias

Aplicar la [política de visibilidad y extractabilidad](../validacion-boceto/references/stroke-visibility-policy.md). En avanzada, distinguir trazos principales gruesos, expresivos y estructuralmente dominantes; secundarios definidos y robustos; y detalles más finos, perfectamente visibles y suficientemente robustos para extracción. La jerarquía entre contornos principales y secundarios debe percibirse claramente. No conseguir riqueza con líneas capilares, débiles, translúcidas o contornos principales insuficientemente definidos. Conservar terminaciones afinadas de valor artístico cuando sean compatibles con una extracción satisfactoria. Básica mantiene el grosor uniforme de su contrato y la misma exigencia de visibilidad. El atractivo artístico no acredita aceptación técnica.
