# Estudio de parámetros: mapache astronauta

## Alcance y archivos

Se generó [original.png](original.png) con `examples/prompt-master.md`: mapache
astronauta de cuerpo completo, una estrella sostenida, contornos negros, gris,
turquesa, naranja y blanco, fondo blanco y pocos detalles. El original mide
1199 × 1312 px. Los comparativos usan una [copia a 936 × 1024 px](trabajo-1024.png)
creada con Lanczos; se conserva también un [SVG a resolución original](trazos-original.svg).
La imagen generada tiene zonas negras sólidas y variaciones suaves de color:
el generador no obedeció estrictamente la indicación de colores planos.

El estudio modifica un parámetro cada vez respecto a la base: umbral manual 90,
tinta neutra, simplificación 0,65 px, grosor automático, orden por proximidad,
sin preparación, reducción de textura ni sombras. Todas las comparaciones y
tiempos son **una ejecución en este equipo sobre una sola imagen**. No hay
verdad de referencia anotada ni comparación estadística: las notas visuales son
juicios de esta muestra, no porcentajes de precisión ni pruebas universales.

Se entregan el [SVG de trazos base](base.svg), la variante recomendada de
[1,5 px](simplificar-1_5.svg), el [PNG de color](color-base.png), el [SVG de
color](color-base.svg), las [sombras PNG](sombras.png) y un [ZIP de capas](mapache-capas.zip).
Las [comparaciones visuales](comparacion.png), la [composición](composicion.png),
los [umbrales y formatos](umbrales-color.png) y la [secuencia](secuencia.png)
fueron renderizados en Chromium. La secuencia reproduce el avance por longitud
usado en Studio, sin mano ni importación en VideoScribe.

## Resultados por función

| Función | Evidencia en esta imagen | Valoración y límites |
| --- | --- | --- |
| SVG de trazos | 217 caminos, 84 menores de 8 px, 81.237 bytes. | Figura reconocible; las zonas negras sólidas se dibujan mediante trazos y añaden fragmentos. El SVG usa `fill="none"`, pero eso no garantiza un solo gesto por línea. |
| Perfil y geometría del SVG base | Chromium: 217 longitudes positivas, 0 subtrayectos múltiples, 0 duplicados exactos del mismo estilo y 0 límites fuera del lienzo al considerar el grosor. | Revisión estructural y de límites satisfactoria; no detecta todos los retrazados parecidos ni acredita VideoScribe. |
| Umbral automático | Eligió 61 y produjo 204 caminos, frente a 217 con 90. | Visualmente parecido en la lámina; una sola muestra no demuestra que el automático sea más fiel. |
| Umbral manual | 55: 208 caminos; 90: 217; 130: 217; 166: 226. | Resultados reconocibles a escala de comparación. 90 es un punto de partida reproducible, no un óptimo demostrado. |
| Selección de tinta | Neutra: 217 caminos; todos los tonos: 210, ambos a 90. | Las dos son visualmente similares en la lámina. Neutra es una hipótesis razonable para contornos negros, pero puede omitir tinta coloreada. |
| Grosor automático | Trazos generados con anchos estimados por el motor. | Mantiene la jerarquía general mejor que forzar 5 px en los exteriores de esta imagen; no es una medición de fidelidad de grosor. |
| Simplificación | 0 / 0,65 / 1,5 / 3 px: 7854 / 1371 / 669 / 456 segmentos `L` o `C`; 164.474 / 81.237 / 60.493 / 52.392 bytes. | A escala de la lámina 1,5 mantiene una forma visual similar con menos geometría. 3 aligera más; requiere comprobar detalles a tamaño real. |
| Orden por proximidad | 2649,955 px de desplazamiento total sin dibujar; salto máximo 231,784 px. | La simulación muestra cómo se van completando zonas, pero no sigue un orden anatómico ni elimina todos los saltos. |
| Orden de personaje de pie | 3865,894 px de desplazamiento; salto máximo 569,566 px; mismos 217 caminos. | Peor que proximidad en ambas métricas para este personaje; no activar por defecto. |
| Pupilas circulares | Detectó 1 pupila y 1 brillo, aunque hay dos ojos. | Resultado incompleto; conservar el trazado original por defecto. |
| Contorno exterior fijo | Con 5 px pasó de 217 a 300 caminos, 133 de ellos menores de 8 px; salto máximo 371,159 px. | En Chromium el exterior se adelgaza y se observan puntos en algunas uniones. Desactivado por defecto. |
| Preparación de máscara | Mediana 209 caminos; cierre 206; alineados, componentes e histéresis 217; Sauvola 193; Meijering 461. | No se ha demostrado que menos caminos sea mejor. Meijering produjo 293 cortos; no conviene seleccionarlo aquí. Los demás pueden borrar o unir detalles. |
| Reducción de textura oscura | 214 caminos y 89 menores de 8 px, frente a 217 y 84 en la base. | No mejoró la fragmentación en este caso; puede borrar detalles. |
| Eliminar trazos cortos | Con mínimo 4 px se obtuvieron 209 caminos; con 0, 217. | Se eliminan ocho caminos, pero no se ha demostrado que sean ruido. Mantener 0 por defecto. |
| Aislamiento del fondo | La detección informó fondo `[254, 254, 254]` y 1 componente principal. | Adecuado visualmente sobre blanco; un fondo de color parecido al sujeto puede fallar. |
| Color PNG | Base: 303.033 bytes, 1,34 s; relleno: 348.762 bytes, 1,77 s. | En la composición el PNG combina razonablemente con los trazos. La capa aislada conserva algunas marcas y el relleno introduce puntos y bordes oscuros en esta referencia. |
| Suavizado de color | Con relleno y suavizado: 289.801 bytes, 1,94 s; 144.901 píxeles modificados. | Aspecto compuesto parecido a escala reducida; no hay prueba de fidelidad por región. No aplicar automáticamente. |
| Color SVG | Base: 1.454.181 bytes, 13,45 s; 24 caminos de región. | En Chromium presenta granulado visible y pesa más que el PNG. Conviene mantenerlo opcional. |
| Sombras PNG/SVG | PNG: 99.231 bytes; SVG: 229.679 bytes y 1447 recorridos de sombreado. | Se aprecian líneas de sombreado geométrico; son inventadas por el motor, no sombras recuperadas. Opcionales. |
| ZIP y tamaños | Con lienzo completo contiene trazos SVG, color PNG, color SVG y sombras PNG; `viewBox` y ambos PNG: 936 × 1024. | Contenido y dimensiones comprobados. El comportamiento de selección y alineación al importar depende de la aplicación de destino. |
| Secuencia y previsualización | Capturas al 25 %, 50 % y 75 % del recorrido por longitud. | Solo simulan el revelado de los caminos; no se ha comprobado la mano ni la animación en VideoScribe. |
| Guardar proyecto y reapertura | No se evaluaron específicamente en esta muestra. | No se asigna valoración a esta función en el presente estudio. |

Para los conteos de segmentos se cuentan comandos `L` y `C` del SVG, no nodos
de un editor. Los tiempos se midieron una sola vez y pueden variar. El análisis
geométrico no detecta duplicados equivalentes con otra dirección o redondeo.

### Mejora posterior del relleno

Tras la comparación inicial se cambió el relleno opcional: ahora busca muestras
interiores separadas de la tinta y descarta muestras oscuras salvo en regiones
oscuras suficientemente amplias. En la [comparación anterior y nueva](comparacion-relleno-interior.png)
el borde oscuro de la estrella disminuye claramente. En una medición aproximada
del anillo de esa estrella, los píxeles visibles con luminancia inferior a 80
pasaron de 9360 a 411. El anillo se obtuvo a partir del naranja del original;
no es una anotación manual ni una garantía para otros dibujos. Aún se aprecia
un contorno fino en el color aislado y pueden quedar otros artefactos.

El [PNG anterior](color-relleno-anterior.png) conserva la versión histórica; el
[PNG nuevo](color-relleno-interior.png) y el [SVG nuevo](color-relleno-interior.svg)
usan el algoritmo revisado. El relleno sigue siendo opcional y desactivado por
defecto. Las cifras de la tabla y `resultados.json` corresponden a la primera
ejecución; repetir el script actualiza esos derivados con el algoritmo nuevo.

## Propuesta de valores iniciales

Para ilustraciones de este prompt, como hipótesis inicial a validar con una
colección mayor: umbral **manual 90**, tinta **negra y gris**, grosor
**automático**, simplificación **3 px** sobre una imagen de trabajo cercana
a 1024 px, orden **proximidad**, pupilas **trazado original**, longitud mínima
**0**, sin preparación adicional, sin reducción de textura y sin ancho exterior
forzado. Color en **PNG**, fondo automático y lienzo completo cuando se necesite
compartir coordenadas; relleno bajo tinta y suavizado desactivados inicialmente.
Sombras desactivadas salvo que se desee su efecto experimental. Estos son
parámetros recomendados para empezar una comparación, **no se han cambiado los
valores por defecto del producto ni se ha demostrado que sean óptimos**.
La valoración visual del usuario considera que 3 px conserva los detalles en
esta imagen; 1,5 px es una alternativa conservadora para comparar si aparecen
pérdidas en dibujos más complejos.

El color base conserva huecos y no es perfecto; el relleno reduce algunos pero
introduce bordes oscuros en el PNG aislado. El formato de lienzo completo
mantiene dimensiones y origen, pero la alineación final en VideoScribe requiere
verificación. Con fuentes de otra resolución, los valores expresados en píxeles
no equivalen al mismo detalle relativo.

## Repetición y límites

```powershell
.\.venv\Scripts\python.exe -m experiments.evaluate_prompt_parameters
.\.venv\Scripts\python.exe -m experiments.evaluate_color_fill_interior
```

El script sobrescribe únicamente los derivados de esta carpeta y nunca
`original.png` ni `color-relleno-anterior.png`; escriben [resultados.json](resultados.json)
y [comparacion-relleno-interior.json](comparacion-relleno-interior.json). El paquete se
comprobó mediante el adaptador de Studio, y sus datos están en
[studio-paquete.json](studio-paquete.json). Los scripts de renderizado de
`experiments/render_prompt_*.js` usan Chromium con esta carpeta servida en
`127.0.0.1:18767` y producen capturas. La comprobación geométrica reside en
`experiments/check_prompt_svg.js`.

**Importación y animación en VideoScribe pendientes; versión no indicada.**
