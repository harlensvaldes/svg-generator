# Heurística de orden de dibujo humano

Principios para que la secuencia de trazos se perciba como la de un dibujante, aplicables a cualquier tipo de sujeto: personajes, animales, vegetales, minerales, objetos, vehículos o escenas. Fueron verificados en sesiones reales del Studio (2026-12-01) y son criterios de decisión, no umbrales universales: cada imagen aporta su propia evidencia.

## Invariante: los detalles nunca abren el dibujo

La secuencia completa, y cada zona dentro de ella, debe comenzar por trazos estructurales (`Principal`). Texturas, tramas, motivos de superficie y detalles menores **no se dibujan nunca al inicio**: si la inspección de *Avance* en el arranque (≈3 %) muestra detalles o elementos sueltos antes de una línea estructural, es un defecto bloqueante que obliga a reclasificar Pasadas y reaplicar el orden antes de exportar. Ninguna heurística posterior puede relajar esta regla.

## Principios

1. **Identidad primero.** La zona que define la identidad del sujeto abre la secuencia: la cara en un personaje o animal, la corola en una flor, el cristal dominante en un mineral, la fachada en un edificio, el elemento protagonista en un objeto. El espectador debe reconocer el sujeto en el primer tercio de la animación.
2. **Forma grande antes que rasgos.** Dentro de cada zona, el contorno estructural se dibuja antes que los elementos interiores, y estos antes que las texturas. Mecanismo: Pasada `Principal` → `Interior y detalles` → `Microdetalle`, que *Por objeto* respeta dentro de la zona.
3. **Detalles junto a su contorno.** Los motivos de una parte (ventosas, pétalos, vetas, facetas, remaches, ventanas, pliegues) se dibujan inmediatamente después del contorno de esa parte, no agrupados al final del dibujo completo.
4. **Barrido espacial continuo.** Ordenar la lista de zonas para que la mano recorra el lienzo con saltos mínimos (p. ej. foco de identidad → lado izquierdo → centro → lado derecho). Mover zonas con arrastre o `Alt + ↑/↓` y reaplicar *Por objeto*.
5. **Florituras al final.** Apéndices, ornamentos y tramas de remate cierran la secuencia como toques finales: una cola, un tallo suelto, el brillo de una gema, el vapor de una taza, el sombreado de textura.

## Identificación y renombrado coherente de zonas

El renombrado es obligatorio: ninguna zona queda con el nombre genérico `Zona N` al terminar la organización.

1. Extraer las pertenencias de cada zona (selección de la zona → filas marcadas en la secuencia) y calcular caja y centroide de sus trazos; el SVG del motor (`python -m svg_generator entrada.png -o salida.svg --ink-mode magenta`) produce la misma geometría e índices cuando la configuración coincide, y sirve como evidencia externa. Contrastar con una inspección visual de la zona resaltada cuando la evidencia numérica sea ambigua.
2. Nombrar cada zona por la parte reconocible del sujeto realmente observada, no por suposición ni por plantilla de otro sujeto. Convención: nombre de la parte + lateralidad o posición desde el punto de vista del espectador cuando aplique (p. ej. `Cabeza y cara`, `Copa del árbol`, `Cristal mayor`, `Rueda delantera`, `Base inferior izquierda`). Nombres cortos, en español y únicos.
3. Una zona mixta se nombra por su contenido dominante y la mezcla se documenta en la entrega; no se inventa una parte que la zona no tiene.
4. El conjunto de nombres debe ser coherente entre sí: mismo criterio de lateralidad, mismo nivel de detalle y sin sinónimos cruzados para la misma parte.
5. El trazo más largo suele ser el contorno estructural; comprobar su Pasada y corregirla a `Principal` si quedó clasificada como detalle.

## Lecciones verificadas

- **El motor no divide paths.** Un path que cruza regiones (p. ej. un contorno estructural que continúa de una parte del sujeto a otra) pertenece íntegro a una zona. Reasignarlo a otra zona desplaza geometría estructural al lugar equivocado; la corrección correcta es fijar su Pasada y su zona de inicio narrativo.
- **Las texturas pueden quedar clasificadas como principales.** Marcas cortas y motivos de superficie detectados al inicio de la secuencia se reclasifican a `Microdetalle` seleccionándolos en la secuencia y cambiando la Pasada.
- **Verificación obligatoria.** Revisar *Avance* al menos en inicio (≈3 %), zona de identidad completa, mitad y remate. Criterio: en cada punto, lo dibujado debe explicarse como decisión de un dibujante; un arranque por detalles viola la invariante y bloquea la exportación, y un elemento huérfano exige corrección antes de exportar.
