---
name: estilos-coloreado
description: Select a TrazoStudio coloring treatment without redefining illustration style, line complexity or the structural ink.
metadata:
  version: "0.2.0-rc.2"
---

# Estilos de coloreado

Lee [el catálogo](catalogo.json). Si no se solicita color, selecciona `sin-color`. En modo boceto, un acabado a color es incompatible: no apliques el relleno, no cambies el modo en silencio ni construyas un prompt contradictorio. En modo `ilustracion-color`, elige un perfil a color explícito; no lo infieras a partir de Toon, Anime ni otra estética de dibujo.

La tinta estructural magenta se reserva a la geometría que debe convertirse en trazos. No la uses como relleno ni como borde de sombra. No agregues trazos estructurales para dibujar un efecto cromático. Si el encargo parte de un boceto existente, no lo regeneres ni invoques este catálogo como permiso para modificarlo; ese flujo requiere su propio contrato de preservación y verificación.

Consulta el [contrato de composición](../../../docs/hito-3-catalogos-estilos.md). Este catálogo no acredita separación de capas, extracción ni animación.

## Calidad y separación de color
En todos los acabados a color, incluido Cel Shading, reservar exclusivamente la banda cromática magenta para tinta estructural y las marcas expresamente autorizadas por el contrato activo. Mantener bases, sombras, luces, reflejos, texturas, fondos y efectos suficientemente separados de esa banda; evitar fucsias, rosas intensos, violetas y púrpuras potencialmente confundibles. Transmitir explícitamente todo este alcance al generador también al condensar el prompt; MARK no lo invalida ni amplía sus permisos al modo color. No asumir seguridad por nombre o apariencia; consultar el contrato y opciones reales del detector cuando existan. Oscuros y negro son admisibles solo si el modo activo los permite y son distinguibles. Para color plano mantener regiones limpias y sin gradientes ni texturas; para cel shading usar base, sombra y luz de bordes definidos e iluminación coherente, sin contornos magenta en transiciones tonales. Evitar sombras que oculten tinta o fusionen regiones independientes. El modo boceto conserva sus prohibiciones de relleno.
