# Contrato de SVG para VideoScribe

## Perfil base del proyecto

Estas son decisiones conservadoras de exportación para obtener líneas centrales reproducibles. No constituyen una lista exhaustiva de lo que admite VideoScribe.

| Elemento | Contrato |
| --- | --- |
| Documento | XML UTF-8, raíz `svg`, namespace `http://www.w3.org/2000/svg`. |
| Lienzo | `width="Wpx"`, `height="Hpx"`, con W y H enteros positivos; `viewBox="0 0 W H"`. Ajustar las coordenadas al origen. |
| Geometría visible | Un `path` por movimiento continuo, con un único subtrayecto. Usar líneas y curvas básicas; cerrar únicamente bucles intencionales. |
| Apariencia | `fill="none"`, `stroke` de color explícito y `stroke-width` finito y positivo en cada camino. El grosor puede diferir entre caminos. |
| Extremos y uniones | `stroke-linecap="round"` y `stroke-linejoin="round"` por defecto; cambiar si la referencia lo requiere. |
| Secuencia | Caminos escritos en el orden deseado; dirección definida por el recorrido de sus comandos. Usar identificadores estables para inspeccionarlos. |
| Estructura | Preferir caminos directos bajo la raíz. Resolver transformaciones a coordenadas y grosor efectivos antes de simplificar la estructura. |
| Dependencias visuales | El perfil base es autónomo: sin imágenes raster, texto dependiente de fuentes, CSS externo, símbolos reutilizados, máscaras, filtros ni pinceles expandidos. |

El SVG exportado no necesita JavaScript, SMIL ni una animación CSS. Cualquier simulación de dibujo de la aplicación se mantiene separada del archivo de entrega.

`fill` y `stroke` son operaciones distintas; los caminos admiten subtrayectos abiertos y cerrados. La ausencia de cierre es válida. Véanse [pintado SVG](https://www.w3.org/TR/SVG11/painting.html) y [caminos SVG](https://www.w3.org/TR/SVG11/paths.html).

### Ejemplo estructural mínimo

Dos movimientos independientes, en el orden en que aparecen. Sirve para ilustrar el contrato; no acredita una prueba en VideoScribe.

```svg
<svg xmlns="http://www.w3.org/2000/svg" version="1.1"
     width="160px" height="100px" viewBox="0 0 160 100">
  <path id="stroke-001" d="M 20 65 C 45 15 80 15 105 65"
        fill="none" stroke="#000000" stroke-width="4"
        stroke-linecap="round" stroke-linejoin="round"/>
  <path id="stroke-002" d="M 35 70 L 125 70"
        fill="none" stroke="#000000" stroke-width="4"
        stroke-linecap="round" stroke-linejoin="round"/>
</svg>
```

## Conversión raster a líneas centrales

- Resolver el canal alfa y la polaridad antes de binarizar; los píxeles transparentes no deben convertirse en tinta por su color RGB oculto.
- Fijar escala de trabajo, umbral y limpieza según la imagen. Conservar originales y parámetros. La resolución se evalúa respecto al detalle; no imponer un DPI universal.
- Usar extracción de centro de trazo. La detección de bordes o la vectorización de siluetas pueden producir dos contornos para una misma línea.
- Comparar esqueletización y eje medial según las muestras. `skeletonize` y `medial_axis` son opciones; la segunda permite estimar grosores locales mediante distancias. Ninguna produce por sí sola recorridos finales ordenados. Véase [scikit-image](https://scikit-image.org/docs/stable/auto_examples/edges/plot_skeleton.html).
- Reconstruir un grafo de extremos y cruces. Elegir continuaciones justificadas por la geometría; conservar ambigüedades y separaciones en lugar de unir todos los componentes a la fuerza.
- Limitar la poda y la simplificación por tolerancias explícitas. No eliminar puntos de letras o detalles pequeños solo por su tamaño.
- El `stroke-width` básico es uniforme a lo largo de cada camino. Estimar un grosor representativo o usar uno configurado. La variación de grosor requiere una estrategia adicional evaluada; convertir el trazo en una silueta rellena cambia el recorrido de dibujo.

## Texto y color: variantes

**Escritura:** seguir el centro de los gestos, con separaciones donde se levanta el lápiz. Si el texto está en el raster, tratarlo como trazos. Si parte de una fuente, convertirla a contornos resuelve su apariencia independiente de la fuente, pero crea siluetas. La [guía oficial de texto](https://help.videoscribe.co/migration/knowledge/write-in-unsupported-languages) distingue el resultado por contornos del trazado manual que sigue la escritura.

**Color:** un camino central puede tener un `stroke` de color sin usar relleno. Cuando se solicite conservar una zona rellena o un bitmap, declarar la variante de revelado: arte visible más caminos guía de opacidad cero. La guía debe cubrir el área que se desea revelar, con anchura y recorrido suficientes; recorrer solo su perímetro no garantiza revelar todo el interior. Ajustar cobertura y secuencia mediante una prueba real. Conservar las guías intencionales y retirar únicamente contenido oculto sobrante. Si se incluye un bitmap, incrustarlo. Esta variante queda fuera del perfil base y debe informarse como tal.

## Edición y guardado manual

La [guía de creación de VideoScribe](https://help.videoscribe.co/knowledge/create-your-own-images) recomienda trazos básicos, unidades en píxeles y comprobar las opciones de guardado del editor. Las interfaces pueden cambiar entre versiones.

- **Illustrator:** usar Pluma o Lápiz con trazo básico. Guardar como SVG y desactivar Responsive. La guía admite Presentation Attributes o Style Attributes; el contrato del proyecto prefiere atributos explícitos. En Illustrator el orden descrito por VideoScribe va de las capas inferiores a las superiores.
- **Inkscape:** usar Bézier o Lápiz, sin convertir el trazo a contorno. Guardar como SVG plano es una elección de limpieza del proyecto; comprobar el SVG resultante y su secuencia.
- Revisar geometría y grosor después de aplicar transformaciones. Conservar el orden al reagrupar u optimizar. La [guía de optimización](https://help.videoscribe.co/knowledge/optimise-your-images) advierte que desagrupar puede exigir revisar la secuencia.
- Distinguir VideoScribe actual de Legacy. La opción [Only draw strokes](https://help.videoscribe.co/knowledge/draw) documentada corresponde a Legacy; no prescribirla para todas las versiones. Consultar la guía actual ante problemas concretos de exportación o importación.

## Validación del archivo final

1. **Estructura:** parsear XML y datos `d`; comprobar valores finitos, dimensiones positivas, subtrayectos y atributos del perfil. Parsear XML no demuestra que la geometría sea válida.
2. **Geometría:** revisar recorridos nulos, retrazados, duplicados, fragmentos y conexiones accidentales. Calcular límites de curvas y margen del grosor, extremos y uniones para evitar recortes.
3. **Apariencia:** renderizar el archivo final y compararlo con la intención de la imagen, incluida cualquier simplificación acordada.
4. **Secuencia:** inspeccionar orden y dirección, continuidad en cruces y saltos entre movimientos. Una reproducción propia sirve para evaluar esa secuencia.
5. **VideoScribe:** importar y reproducir el archivo exacto entregado. Registrar versión, ajustes relevantes, archivo probado y resultado observado: recorrido, grosor, orden, recortes y revelado si existe.

Reportar cada nivel por separado. Cuando no se haya ejecutado una comprobación, marcarla pendiente. Ante un fallo, investigar también dimensiones, geometría, transformaciones y versión; el aspecto final no identifica por sí solo su causa.
