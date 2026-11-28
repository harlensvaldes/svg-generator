# Pruebas de color: grises y tonos oscuros

Estas referencias se generaron con la herramienta de imágenes integrada, a partir
de la plantilla de [`examples/prompt-master.md`](../../prompt-master.md). Sirven
para revisar la separación entre tinta y color, no son una verdad de referencia
con máscaras de color verificadas.

- `filosofo-original.png`: cabello y barba grises con tinta y rayado negro.
- `escritor-original.png`: cabello y bigote oscuros, con traje azul marino.
- `*-color.png` y `*-color.json`: resultados PNG e informes del motor.
- `filosofo-color.svg`: la misma capa de color exportada como SVG de rellenos.
- `filosofo-anterior-blanco.jpg` y `filosofo-actual-blanco.jpg`: comparación
  visual de los resultados sobre blanco; la salida PNG tiene fondo transparente.

Prompts usados, aplicando las variables de la plantilla:

> A professional whiteboard animation style character, bust portrait of an older classical philosopher with long silver gray hair and beard, clean vector-like black marker outline strokes, minimal shading with flat pastel tones and marker texture, clean lines, professional educational illustration style, isolated on a clean solid white background, high quality, vector feel. Use clearly distinguishable light, medium and dark gray strands, fine black hatching, skin tones and a dark blue garment, so this image can test separation of black ink from gray color. One character only, no text, no logos.

> A professional whiteboard animation style character, half-length portrait of a 19th century writer with dark charcoal hair and moustache, black ink outlines, a dark navy jacket and a light shirt, clean vector-like black marker outline strokes, minimal shading with flat pastel tones and marker texture, clean lines, professional educational illustration style, isolated on a clean solid white background, high quality, vector feel. Keep small mid-gray highlights within dark hair and distinguishable thin black line work, for testing separation of black ink from dark colored areas. One character only, no text, no logos.

La comparación del filósofo muestra que la reconstrucción local reduce algunas
manchas casi negras en las zonas grises. También quedan manchas, huecos y trazos
oscuros; la separación automática todavía requiere revisión visual. El retrato del
escritor conserva el cabello y el traje oscuros, pero también presenta restos de
contornos y fragmentos irregulares. No se ha verificado la importación en VideoScribe.
En esta máquina, generar el PNG del filósofo tardó aproximadamente 2,5 s y el SVG
37 s; la textura de la imagen produce un SVG de 4,4 MB. Estos tiempos dependen del
equipo y del contenido y no son garantías para otras imágenes.
