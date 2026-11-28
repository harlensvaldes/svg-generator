# SVG Generator

Motor Python para convertir dibujos PNG/JPEG en **trazos preparados para animación de dibujo**. Su salida principal es un SVG de líneas centrales, con grosor y recorridos ordenados, orientado a VideoScribe y a otras herramientas que animen trazos SVG.

La característica central del proyecto es la reconstrucción de recorridos: el motor aproxima el centro de cada línea y exporta caminos con trazo explícito y `fill="none"`. Esto proporciona recorridos que una mano animada puede seguir y evita depender de siluetas rellenas para representar el dibujo. El resultado se genera automáticamente; la limpieza, el orden y la fidelidad dependen de la imagen y deben revisarse en la herramienta de destino.

La misma imagen también puede producir una **capa de color independiente**, preferentemente en PNG transparente, para colocarla sobre el dibujo o mostrarla después de la animación. El proyecto ofrece una biblioteca, una CLI y un Studio local con interfaz web y API.

## Flujo de animación

1. Prepara una ilustración PNG o JPEG con líneas definidas; los dibujos de colores planos y fondos uniformes facilitan la separación.
2. Genera el **SVG de trazos** con `--layer strokes`. Sus caminos no llevan relleno y están ordenados mediante una aproximación geométrica para reducir desplazamientos.
3. Genera opcionalmente el **PNG de color** con `--layer colors`. El motor intenta aislar las figuras principales y conserva el tamaño del lienzo para alinear ambas capas. También puede exportar esta capa como SVG relleno.
4. Genera opcionalmente una **capa de sombras** con `--shadows-only`. La extensión `.png` produce un mapa transparente; `.svg` conserva los recorridos animables del rayado.
5. Importa las capas en VideoScribe u otra herramienta, anima primero los trazos y ajusta después la aparición o transición del color y las sombras. El PNG de color exportado desde Studio se recorta al contenido y puede necesitar ajustes de escala y posición.

Para los trazos centrales, el motor prueba varios puntos iniciales en los bordes
del dibujo y, hasta 1.000 trazos, también algunos puntos interiores. Desde cada
uno elige sucesivamente el extremo disponible más cercano. Conserva el recorrido
con el menor salto máximo y usa la distancia total
para desempatar. Esto reduce algunos desplazamientos largos, sin garantizarlos
siempre mínimos ni reconstruir un orden artístico. Sombras y pupilas circulares
pueden añadirse en etapas posteriores y producir saltos adicionales. La tolerancia
de simplificación modifica los nodos de cada camino, no la cantidad de trazos.

La compatibilidad concreta, el recorrido de la mano y la transición entre capas deben comprobarse en la aplicación y versión utilizadas. Una vista correcta del SVG o PNG no demuestra por sí sola su animación.

## Desarrollo local

Python 3.12. Crear `.venv` cuando todavía no exista e instalar las dependencias dentro del entorno:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

El entorno queda excluido de Git. También puede instalarse el mismo archivo con `uv pip install --python .venv/Scripts/python.exe -r requirements.txt`.

## Trazo Studio local

Studio ofrece una interfaz local para generar y revisar las capas. Para iniciarlo
desde la raíz del repositorio:

```powershell
.\.venv\Scripts\python.exe -m uvicorn studio.app:app --host 127.0.0.1 --port 8765
```

Abre `http://127.0.0.1:8765` en el navegador y usa **Abrir imagen** o arrastra
un PNG/JPEG al lienzo. Se carga el ejemplo de Julio César al iniciar. El límite
de subida es de 12 MB y el motor mantiene su límite de píxeles. Los resultados
permanecen en la sesión del navegador hasta que cambies de imagen o recargues;
descárgalos para conservarlos. Detén el servidor con `Ctrl+C` en la terminal.

El panel de configuración se organiza en las pestañas **Trazos**, **Color** y
**Sombras**; cambiar de pestaña conserva los ajustes. La sección activa puede
desplazarse de forma independiente y las acciones de generación permanecen
accesibles. Con el foco en una pestaña, las flechas izquierda y derecha cambian
de sección; Inicio y Fin seleccionan la primera y la última.

El visor central aprovecha el espacio disponible; sus pestañas permiten alternar
entre el original, el resultado y la animación. El estado de la conversión y los
controles de zoom se muestran en la barra inferior del visor.
Los avisos informativos del motor no se muestran en el panel; los errores de
procesamiento siguen apareciendo en Studio y la API conserva los avisos.

**Guardar proyecto** descarga un archivo local `.trazo` con la imagen original,
los ajustes actuales, la vista y, si ya se han generado, las capas y el ZIP. Usa
**Abrir proyecto** para recuperarlo sin volver a generar las capas. También se
puede guardar antes de generar. El guardado es manual y no sustituye la
exportación de capas: el archivo `.trazo` es para Studio. Los ajustes cambiados
después de la última generación se conservan junto con las últimas capas
generadas; pulsa **Generar capas** para aplicarlos. El formato es JSON versión 1,
con un límite de 128 MB. La imagen original está incluida en el archivo.

**Resultado** combina las capas sobre un damero que representa la transparencia.
Los iconos de ojo muestran u ocultan cada capa y el botón **Fondo** alterna entre
blanco y damero en la vista actual, sin modificar los archivos exportados.

**Animación** reproduce los caminos del SVG en el orden generado durante unos
12 segundos sobre un fondo blanco completo; el botón permite repetirla. El selector
de fondo se desactiva durante esta vista. Una mano con rotulador acompaña la punta
del recorrido activo y puede ocultarse con **Mostrar mano**. El control **Tamaño**
permite escalarla entre el 60 % y el 140 % en tiempo real, manteniendo la punta
en el trazo. La mano desaparece al terminar y salta entre trazos separados. Con
tamaños pequeños puede quedar visible el extremo del antebrazo dentro del lienzo.
Es una simulación de Studio: no
reproduce necesariamente la mano, los desplazamientos ni los tiempos de
VideoScribe. Los caminos permanecen ocultos hasta su turno para evitar puntos
prematuros en sus extremos. La mano solo aparece en la vista previa y no se añade
al SVG ni a las capas descargadas.

El ajuste **Simplificación**, en píxeles, controla la reducción de nodos: valores
mayores suelen reducir el tamaño del SVG, aunque pueden perder detalle. El valor
predeterminado es 0,65. Tras cambiar cualquier ajuste pulsa **Generar capas**.

**Eliminar trazos cortos** es un primer filtro experimental de posprocesamiento:
descarta recorridos detectados cuya longitud sea inferior al valor indicado, en
píxeles de la imagen original. Actúa antes de clasificar bordes y ordenar los
trazos, y no cambia el color ni las sombras. Está desactivado en 0; al subirlo
puede borrar detalles deliberados, incluidas pupilas dibujadas con trazado
original. Las pupilas reconstruidas como círculos se añaden después y no pasan
por este filtro. Compara el resultado y vuelve a generar antes de exportar.
Como referencia, en `steampunk-dog` reducido a 468 × 512 px, con umbral 90 y
tinta neutra, se obtuvieron 1.029 trazos sin filtro, 681 con 4 px y 366 con
8 px. Son medidas de una imagen, no una recomendación universal: eliminar más
trazos no garantiza conservar los detalles deseados.

El ajuste opcional **Grosor exterior** aplica un grosor fijo, en píxeles, a los
tramos que el motor estima próximos a la silueta. El grosor del resto de trazos
sigue el ajuste general o su estimación automática. Es experimental y está
desactivado por defecto: líneas abiertas, objetos separados, intersecciones y
detalles cercanos al borde pueden clasificarse incorrectamente. La detección no
crea nuevos contornos, pero puede dividir un recorrido donde cambia su clase;
revisa por tanto la apariencia y el orden de animación antes de exportar.
Para reducir separaciones visuales, los cambios de clasificación muy breves
dentro de un mismo recorrido se unifican sin eliminar sus puntos. Esta limpieza
no une trazos ya separados ni elimina líneas paralelas de la imagen original;
algunos falsos positivos próximos a la silueta pueden permanecer.

Para inspeccionarlo, activa **Detección exterior** con un grosor inicial y genera
las capas. **Resaltar bordes exteriores** los muestra en rosa en la previsualización;
el color de exportación no cambia. **Grosor en vivo** ajusta la vista sin repetir
el trazado y actualiza el SVG individual y el ZIP; la descarga de trazos queda
brevemente deshabilitada mientras se preparan los archivos. El control se activa
solo si se han detectado bordes. Su máximo se limita al margen seguro del lienzo;
si necesitas un valor mayor, selecciona un grosor inicial mayor y vuelve a
generar. Otros ajustes, como el umbral, siguen requiriendo regenerar las capas.

**Selección de tinta** permite usar todos los tonos oscuros o priorizar negro y
gris. Esta segunda opción excluye píxeles coloreados aunque sean oscuros y puede
omitir trazos coloreados o sus bordes suavizados; revisa el resultado. Para los
cartoons de referencia, 55 es un punto de partida útil, no un valor universal.
El automático usa una separación global y, cuando encuentra tinta muy oscura y
una región intermedia extensa, intenta limitarla para reducir la inclusión de
rellenos oscuros. En dibujos sin negro suficiente o con pocos tonos intermedios
conserva la separación global para proteger detalles finos. Tras generar, Studio
muestra el **último valor automático usado**; desmarca la detección automática
para probar otro. Es una heurística: puede perder trazos grises o coloreados, o
incluir zonas oscuras que se parezcan a tinta. Compara el resultado antes de
exportar. El umbral y el filtro también afectan
al análisis geométrico de sombras, no a los colores del PNG.

**Reducir textura en zonas oscuras** es una opción experimental, desactivada por
defecto, para evitar que áreas amplias de gris oscuro produzcan muchos microtrazos.
Actúa solo sobre el dibujo: puede eliminar marcas interiores intencionadas y dejar
ruido cerca de los bordes, por lo que conviene comparar el resultado. Las capas de
color y sombras no se modifican por esta opción.

**Preparación de trazos** ofrece seis métodos experimentales, seleccionables uno
a la vez y desactivados por defecto: histéresis, partículas pequeñas, umbral
local Sauvola, mediana, cierre y detección de líneas Meijering. Cambian solo la
máscara utilizada para extraer trazos; la imagen original, el color y las sombras
no se modifican. Pueden borrar detalles, unir líneas o crear dobles contornos;
compara cada resultado antes de exportarlo. Meijering está limitado a imágenes
de hasta 4 millones de píxeles y puede ser lento. Si una preparación elimina toda
la tinta, el motor informa del error. Véase la [comparación reproducible](examples/referencias/preprocesamiento/README.md).

Durante la conversión Studio muestra la etapa activa y avisa si detecta 1.000 o
más trazos. **Cancelar generación** solicita detener el proceso: la cancelación
se comprueba entre etapas y durante la ordenación, pero una etapa de análisis ya
en marcha puede tardar en terminar. No se descartan fragmentos automáticamente.
El servidor local admite hasta dos conversiones simultáneas y mantiene los
resultados temporales de los trabajos en memoria; detenerlo los elimina.

En **Formato de color** puedes elegir PNG, SVG o ambos antes de pulsar
**Generar capas**. El PNG conserva los píxeles seleccionados y puede reconstruir
zonas oscuras; el SVG usa una
paleta cuantizada y regiones de relleno, por lo que puede diferir visualmente.
La exportación SVG omite antes de simplificar los contornos de un píxel que
igualmente se descartarían; esto reduce trabajo en imágenes texturizadas, aunque
el procesamiento de color SVG puede seguir siendo más lento que el PNG.
Si eliges ambos, la vista de color muestra el PNG y ofrece ambas descargas.
En Studio, el PNG descargado se recorta a los límites de sus píxeles visibles,
sin márgenes transparentes; la vista previa conserva el lienzo original para
superponerse con los trazos. Si el PNG es completamente transparente, conserva
su tamaño original. El SVG de color, las sombras y los trazos conservan el lienzo
original. La CLI conserva el lienzo original también en el PNG de color.
Si una pestaña abierta antes de una actualización muestra las capas desalineadas,
reinicia el servidor de Studio y recarga la página antes de generar de nuevo.

**Exportar capas** descarga un ZIP convencional con una carpeta y nombres
derivados de la imagen. Por ejemplo, para `Águila.png` contiene
`aguila/aguila-trazos.svg`, `aguila/aguila-color.png` y/o
`aguila/aguila-color.svg`, según el formato elegido, y, si están activadas,
`aguila/aguila-sombras.png`. Los nombres se normalizan para facilitar su uso en
distintos sistemas. También pueden descargarse por separado. El PNG de color
recortado ya no comparte dimensiones ni origen con las demás capas: al importarlo
puede ser necesario ajustar su escala y posición. Los límites visibles del color
no tienen por qué coincidir exactamente con los límites de los trazos. Descomprime
el ZIP e importa las imágenes en VideoScribe y comprueba la animación y alineación:
no se garantiza la importación directa del ZIP ni la superposición automática.

## Interfaz de línea de comandos

Ejecuta los comandos desde la raíz del proyecto. La CLI recibe una imagen PNG o
JPEG y requiere una ruta de salida. El trazado se exporta como SVG; la capa de
color y la capa independiente de sombras pueden exportarse como PNG o SVG:

```powershell
.\.venv\Scripts\python.exe -m svg_generator ENTRADA --output SALIDA.svg [opciones]
```

Si el entorno está activado con `.\.venv\Scripts\Activate.ps1`, puedes sustituir
`.\.venv\Scripts\python.exe` por `python`. Para consultar la ayuda integrada:

```powershell
.\.venv\Scripts\python.exe -m svg_generator --help
```

Conversión básica con informe opcional:

```powershell
.\.venv\Scripts\python.exe -m svg_generator imagen.png --output resultado.svg --report resultado.json
```

Ejemplo reproducible con la imagen de referencia:

```powershell
.\.venv\Scripts\python.exe -m svg_generator tests/fixtures/unicorn.png --output examples/unicorn/engine/unicorn-python.svg --report examples/unicorn/engine/conversion.json
```

Ejemplo experimental de grosor exterior con la referencia del águila:

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/aguila/aguila.png -o examples/referencias/aguila/aguila-bordes.svg --threshold 55 --stroke-color '#000000' --outer-stroke-width 8 --report examples/referencias/aguila/aguila-bordes.json
```

El informe incluye `outer_strokes`, con el estado de detección y el número de
tramos clasificados. Si no se estima una silueta fiable, se conservan los
grosores y se añade un aviso. La opción se aplica a la capa de dibujo y no es
compatible con `--layer colors` ni con `--shadows-only`.

### Referencia completa

| Argumento u opción | Valores y efecto | Valor predeterminado |
| --- | --- | --- |
| `ENTRADA` | Ruta posicional de la imagen PNG o JPEG. Obligatoria. | Ninguno. |
| `--output RUTA`, `-o RUTA` | Ruta del archivo de salida; usa `.png` para color o sombras independientes en PNG. Obligatoria. | Ninguno. |
| `--report RUTA` | Escribe un informe JSON con opciones, recuentos, métricas y advertencias de la conversión. | No se escribe informe. |
| `-h`, `--help` | Muestra la ayuda y termina sin convertir. | — |
| `--threshold ENTERO` | Umbral de separación de tinta, entre 0 y 255 inclusive. | Estimación automática. |
| `--ink-mode {all,neutral}` | `all` incluye todos los tonos oscuros; `neutral` filtra los colores saturados para priorizar negro y gris. Puede omitir trazos coloreados. | `all`. |
| `--suppress-dark-texture` | Suprime experimentalmente tinta en el interior de rellenos grises oscuros amplios; puede perder detalles. Solo para la capa de dibujo. | Desactivado. |
| `--preprocessing {none,hysteresis,components,sauvola,median,closing,ridge}` | Aplica un método experimental a la máscara de trazos. Solo capa de dibujo; puede combinarse con reducción de textura. `ridge` admite hasta 4 millones de píxeles. | `none`. |
| `--stroke-color COLOR` | Color de los trazos, en hexadecimal de seis dígitos, por ejemplo `'#183449'`. | Color representativo de la tinta. |
| `--stroke-width NÚMERO` | Grosor fijo de los trazos, finito y mayor que 0. | Estimación local. |
| `--outer-stroke-width NÚMERO` | Grosor fijo experimental para tramos cercanos a la silueta estimada, en píxeles. Puede combinarse con `--stroke-width` para el resto de trazos. | Desactivado. |
| `--simplify-tolerance NÚMERO` | Tolerancia de simplificación y ajuste de curvas, en píxeles; número finito mayor o igual que 0. | `0.65`. |
| `--min-path-length NÚMERO` | Elimina recorridos detectados más cortos que el valor en píxeles (0–50); experimental, puede eliminar detalles intencionados. Solo capa de dibujo. | `0`, desactivado. |
| `--max-pixels ENTERO` | Número máximo de píxeles de la imagen decodificada; entero positivo. | `16000000`. |
| `--pupils {trace,circles}` | `trace` usa el trazado normal; `circles` reconstruye las pupilas detectadas como discos circulares con brillo blanco. | `trace`. |
| `--layer {strokes,colors}` | `strokes` exporta los recorridos centrales; `colors` exporta la capa de color. | `strokes`. |
| `--color-format {svg,png}` | Formato de la capa de color; debe coincidir con la extensión de salida. | Se deduce de `.svg` o `.png`. |
| `--color-count ENTERO` | Máximo de colores de la paleta cuantizada en SVG; entero de 2 a 256. No se aplica al PNG. | `32`. |
| `--color-background {auto,keep}` | En `auto`, identifica un fondo uniforme conectado al borde y conserva las figuras principales. Con `keep`, conserva también el fondo y los objetos visibles. | `auto`. |
| `--shadows` | Añade sombreado geométrico experimental al dibujo. | Desactivado. |
| `--shadows-only` | Exporta solo el rayado; activa el sombreado e incluye únicamente sombras, sin contornos ni fondo. | Desactivado. |
| `--shadow-format {svg,png}` | Formato de la capa independiente de sombras; requiere `--shadows-only` y debe coincidir con la extensión de salida. | Se deduce de `.svg` o `.png`. |
| `--shadow-color COLOR` | Color del rayado, en hexadecimal de seis dígitos. | `'#333333'`. |
| `--shadow-spacing NÚMERO` | Separación entre líneas de sombreado, en píxeles de la imagen original; número finito mayor que 0. | `6.0`. |
| `--shadow-strength NÚMERO` | Intensidad del sombreado, entre 0 y 1 inclusive; con 0 no se generan sombras. | `0.65`. |
| `--shadow-light-angle NÚMERO` | Dirección de la luz en grados; número finito. `0` apunta a la derecha, `90` abajo, `180` a la izquierda y `270` arriba. | `225.0`. |
| `--shadow-light-elevation NÚMERO` | Elevación de la luz sobre el plano, en grados; número finito mayor que 0 y hasta 90 inclusive. | `45.0`. |

En PowerShell, escribe los colores entre comillas para que `#` no comience un
comentario. Pon también entre comillas las rutas que contengan espacios. Las
opciones de sombras solo afectan al resultado cuando se activa `--shadows` o
`--shadows-only`; esta última prevalece si se indican ambas. La opción
`--pupils circles` no se ejecuta en el modo `--shadows-only`.
El informe de trazos incluye `threshold_used` con el umbral aplicado,
`dark_texture` con los píxeles de tinta retirados y
`preprocessing` con el método y los píxeles añadidos o eliminados por él, y
`short_paths_removed` con el número de recorridos descartados por longitud y
`duplicate_paths_removed` con recorridos visualmente idénticos eliminados tras
simplificar. La distancia de referencia anterior a la ordenación se calcula antes
de eliminar esos duplicados.

Ejemplo de comparación con histéresis:

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/raton-filosofo/raton-original.png -o raton-histeresis.svg --threshold 90 --ink-mode neutral --preprocessing hysteresis --report raton-histeresis.json
```

Histéresis conserva candidatos conectados a tinta al menos 30 niveles más
oscura; `components` elimina componentes de menos de 4 píxeles; `sauvola` usa
una ventana de 31 píxeles, `k=0.2` y limita el umbral local al umbral de tinta;
`median` usa una ventana de 3 × 3; `closing` intenta cerrar huecos pequeños sin
eliminar tinta existente; `ridge` combina Meijering en escalas 1 y 2 con la
máscara original. Estos valores son experimentales y dependen de la resolución.

### Exportar la capa de color

Para una ilustración de colores planos, genera primero la capa de recorridos y
después la capa de color con el mismo archivo de entrada. Ambas conservan las
mismas dimensiones para que se puedan alinear:

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/fidel/fidel.png -o examples/referencias/fidel/fidel-trazos.svg --layer strokes --threshold 55 --stroke-color '#000000'
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/fidel/fidel.png -o examples/referencias/fidel/fidel-colores-personaje.png --layer colors --report examples/referencias/fidel/fidel-colores-personaje-png.json
```

El PNG conserva los colores originales seleccionados, salvo en las zonas oscuras
reconstruidas, y tiene fondo transparente.
Sus dimensiones coinciden con el lienzo del SVG: coloca ambos con la misma escala
y posición. La capa omite los contornos oscuros y deja transparencia donde estaban;
los detalles negros rellenos también pueden desaparecer. Su comportamiento en
VideoScribe, incluida la transición y la alineación, necesita una prueba real.

También se puede generar `--layer colors -o colores.svg`: esta variante usa
cuantización de paleta y caminos con `fill` y `stroke="none"`. Por defecto, en ambos
formatos se estima el fondo a partir del borde y
se conservan los componentes principales, junto con los blancos interiores. Se
omiten líneas oscuras de color neutro y sus bordes grises suavizados próximos,
interpretados como contorno, para reducir halos en la capa de color. Las zonas
amplias de gris oscuro y los detalles oscuros próximos a ellas se intentan conservar
mediante una clasificación geométrica; las zonas casi negras y los detalles
estrechos aislados aún pueden desaparecer. Algunos trazos grises cercanos a una
zona oscura pueden confundirse con color. Las zonas de tinta densa, como el cabello
rayado y los bigotes, se rellenan de forma aproximada si hay suficiente evidencia
de tonos oscuros cercanos; los contornos gruesos sin dicha evidencia no se
reconstruyen automáticamente. Las tramas de tinta repetida sobre gris también se
intentan reconstruir con tonos grises próximos, sin aplicar esa regla a contornos
aislados. En modo automático de fondo, se evita reconstruir tinta densa en una
franja próxima a la silueta para reducir manchas exteriores; esa franja puede
quedar transparente. No es una recuperación exacta: pueden permanecer
fragmentos de tinta, huecos o bordes irregulares, o colorearse trazos densos que
no son rellenos. El informe registra `reconstructed_dark_pixels` y se muestra un
aviso cuando se aplica esta reconstrucción. Esta limpieza
puede quitar una franja fina de colores grises contigua a un trazo. La selección
es geométrica: puede omitir personajes pequeños o partes separadas, o incluir objetos
grandes. No identifica personajes semánticamente. Si el borde no es uniforme, se
conserva la imagen visible y se emite una advertencia. Con `--color-background keep`
se conservan el fondo y los objetos. Esta separación está pensada para dibujos
cartoon con colores planos. Puede simplificar tonos, dejar huecos en bordes
antialiasados y omitir detalles oscuros rellenos junto con los contornos;
el informe registra el método y la detección del fondo. En SVG, registra también
los colores y permite ajustar `--color-count` antes de animar.

En la biblioteca, `convert_image(datos, TraceOptions(layer="colors", color_format="png"))`
devuelve los bytes PNG en `result.png`; para SVG se usa `result.svg`. El informe
del PNG incluye `png_sha256`, dimensiones y datos de selección del fondo.

Ejemplo con parámetros de trazado explícitos:

```powershell
.\.venv\Scripts\python.exe -m svg_generator "mi dibujo.png" -o "salida/dibujo.svg" --report "salida/dibujo.json" --threshold 150 --stroke-color '#183449' --stroke-width 4 --simplify-tolerance 0.65 --max-pixels 16000000
```

Se crean los directorios de salida necesarios. La entrada, el archivo de salida y el informe
deben ser archivos distintos. Si ya existe un archivo de salida, se reemplaza;
los archivos temporales y las copias de recuperación protegen frente a fallos
durante la escritura. Al finalizar se muestra la ruta, el número de caminos del
SVG o el tamaño del PNG, y el tiempo; las advertencias se escriben en la salida de error. El código de salida
es `0` si la conversión termina correctamente y `2` ante errores de argumentos o
conversión. El JSON permite revisar las opciones y advertencias; según el modo,
incluye también recuentos de caminos, pupilas, sombras o datos de la capa de color.

## Imágenes de referencia y resultados

Los archivos aportados y sus resultados se agrupan por imagen en
`examples/referencias/`: `arabe/`, `borracho/`, `designer/`, `dino/`,
`fidel/`, `indiana/`, `julio-cesar/` y `perrito/`. La referencia visual de rayado está en `sombreado/`.
En `designer/`, `resultado.svg` corresponde a `Designer.png`; en `indiana/`,
`resultado.json` describe `indiana.svg`. Los ejemplos de revisión y sus informes
siguen en `examples/diagnostics/` y `examples/shadows/`.

La prueba [steampunk-dog](examples/referencias/steampunk-dog/README.md) incluye
una referencia generada con `examples/prompt-master.md`, capas de color PNG y SVG,
y dos configuraciones de trazos. Documenta las dificultades que introduce la
textura en la extracción de color y en el número de recorridos.
La prueba [robot-explorador](examples/referencias/robot-explorador/README.md)
compara la nueva reducción experimental de textura y la detección de bordes.
La prueba [raton-filosofo](examples/referencias/raton-filosofo/README.md)
evalúa contornos negros gruesos, pelaje blanco y rellenos casi negros.
La [matriz de mejoras del motor](docs/matriz-mejoras-motor.md) registra problemas,
soluciones, pruebas, resultados y limitaciones para continuar las iteraciones.

## Pupilas circulares

Para regularizar las pupilas pequeñas y conservar sus brillos:

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/indiana/indiana.jpg -o examples/referencias/indiana/indiana-circulos.svg --pupils circles
```

También puede combinarse con `--shadows`. En Python se activa mediante
`TraceOptions(pupils="circles")`. El modo `trace` conserva la conversión anterior.

El detector busca manchas compactas en regiones blancas con contexto de ojo.
Un ojo cerrado puede apoyar a otro cercano con el contorno abierto. Se excluyen
encuadres rectangulares y huecos centrales parecidos a botones. Esta selección es
geométrica: puede omitir pupilas conectadas al contorno o con un brillo centrado.
No convierte indiscriminadamente todos los puntos y botones del dibujo.

Las pupilas se exportan con arcos circulares exactos y trazo, sin rellenos ni
máscaras. Se conserva el color de la tinta; el brillo usa tinta blanca explícita,
no un agujero transparente. El radio define el grosor del disco. Los pares de
pupila y brillo se pintan después del dibujo y de las sombras para mantenerlos
visibles. `--shadows-only` omite esta etapa y conserva su salida independiente.

El informe `pupils` contiene centros, radios, brillos y límites de análisis.
Se examinan como máximo 2048 componentes oscuros, de hasta 256 px por lado;
si hay más de 8192 regiones blancas, se omite la detección con una advertencia.
Las métricas de optimización corresponden a los contornos trazados; las métricas
`total_*` incluyen también los discos y las sombras.

La comparación de Indiana está en `examples/diagnostics/indiana-eye/`.
El renderizado de los arcos se ha comprobado en Chromium; su importación y
animación en VideoScribe permanecen pendientes para esos archivos exactos.

## Sombras opcionales

`--shadows` añade rayado fino y oscuro inspirado en `examples/referencias/sombreado/sombreado.png`. El cálculo
de sombras es una etapa independiente: conserva los caminos `stroke-*` del dibujo,
incluidos su orden, color y grosor, y añade después caminos `shadow-*`.
Sin esta opción, el SVG conserva exactamente el comportamiento anterior.

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/designer/Designer.png -o examples/shadows/designer-shadows.svg --shadows --report examples/shadows/designer-shadows.json
```

| Opción | Efecto |
| --- | --- |
| `--shadows` | Activa el sombreado geométrico experimental. |
| `--shadows-only` | Exporta únicamente las sombras, sin contornos ni fondo. Activa el sombreado por sí solo. |
| `--shadow-color '#333333'` | Color del rayado; puede cambiarse sin recolorear el dibujo. |
| `--shadow-spacing 6` | Separación entre líneas, en píxeles de la imagen original. |
| `--shadow-strength 0.65` | Intensidad entre 0 y 1; con 0 no se generan sombras. |
| `--shadow-light-angle 225` | Dirección de la luz: 0 derecha, 90 abajo, 180 izquierda, 270 arriba. |
| `--shadow-light-elevation 45` | Elevación sobre el plano, mayor que 0 y hasta 90 grados. |

En Python: `TraceOptions(shadows=True, shadow_light_angle=180)`.
Para obtener solo el rayado, usar `TraceOptions(shadows_only=True)` o:

```powershell
.\.venv\Scripts\python.exe -m svg_generator imagen.png -o sombras.svg --shadows-only
```

Para una capa raster con fondo transparente, usa una salida `.png`:

```powershell
.\.venv\Scripts\python.exe -m svg_generator examples/referencias/julio-cesar/julio-cesar.png -o examples/referencias/julio-cesar/julio-cesar-sombras.png --shadows-only --threshold 55 --report examples/referencias/julio-cesar/julio-cesar-sombras-png.json
```

El PNG conserva el tamaño del lienzo y rasteriza los mismos recorridos de sombra
con bordes suavizados; no contiene los trazos del dibujo. Es una imagen fija: la
animación de cada recorrido requiere el SVG. La biblioteca ofrece esta salida con
`TraceOptions(shadows_only=True, shadow_format="png")` en `result.png`. El
informe incluye `png_sha256` y el factor de sobremuestreo utilizado, que disminuye
en imágenes grandes para limitar la memoria. La importación y alineación en
VideoScribe requieren una prueba real.

Con `--shadows`, `result.strokes` contiene el dibujo seguido de las sombras.
Con `--shadows-only`, contiene exclusivamente las sombras y no se ejecuta el
trazado de contornos. Si se indican ambos flags, prevalece `--shadows-only`.
Los controles `--shadow-*` funcionan en ambos modos. Si no hay regiones sombreables
o la intensidad es cero, el modo solo sombras devuelve un SVG vacío del mismo tamaño.
`result.shadow_strokes` contiene solo las sombras. El informe separa `drawing_path_count`,
`shadow_path_count` y los parámetros de análisis en `shadows`.
El campo `output_mode` identifica el modo y los contadores corresponden a los
caminos exportados: `drawing_path_count` es cero con `--shadows-only`.
La comparación entre `pen_up_distance` y `baseline_pen_up_distance` corresponde
solo al dibujo; `total_pen_up_distance` incluye las sombras y el salto entre etapas.

El algoritmo estima un relieve convexo en regiones cerradas y calcula iluminación
direccional. Deja blancas las zonas iluminadas y recorta el rayado para evitar la
tinta original. No utiliza coordenadas específicas del soldado ni necesita un
agente o un servicio externo para cada conversión. Cambiar `--stroke-color` o
`--stroke-width` no cambia el rayado generado.

Es una aproximación ilustrativa: no reconoce semánticamente caras, ropa, ventanas
o huecos, ni calcula sombras proyectadas al suelo o entre objetos. Las regiones
abiertas pueden quedar sin sombrear; los detalles pequeños se omiten en esta etapa.
El análisis intenta cerrar discontinuidades de uno o dos píxeles de análisis;
una abertura intencional pequeña también puede interpretarse como un cierre.
El análisis tiene un máximo de 1024 px por lado, 2048 regiones y 12000 caminos;
el informe y las advertencias indican límites alcanzados. La separación mínima
efectiva es de dos píxeles de análisis para evitar una densidad descontrolada.
El rayado aumenta los movimientos y puede alargar la animación.

La comparación visual y los SVG con y sin sombras están en `examples/shadows/`.
Su importación y animación en VideoScribe requieren una prueba real.

La CLI valida que entrada, salida e informe sean archivos distintos. Las entradas inválidas terminan con código distinto de cero. Se preparan archivos temporales antes de reemplazar los destinos.
Si falla un reemplazo posterior, se restauran los archivos anteriores; si la restauración también falla por una causa del sistema, el error identifica las copias de recuperación conservadas.

## Biblioteca

```python
from pathlib import Path
from svg_generator import TraceOptions, convert_image

result = convert_image(
    Path("imagen.png").read_bytes(),
    TraceOptions(simplify_tolerance=0.65),
)
Path("resultado.svg").write_text(result.svg, encoding="utf-8")
print(result.report)
```

La función no lee rutas, no escribe archivos ni ejecuta llamadas de red. Devuelve la salida solicitada (`result.svg` o `result.png`), trazos ordenados cuando corresponda, dimensiones, advertencias y estadísticas. El SVG es determinista para la misma imagen y opciones; el informe incluye una duración medida que puede variar.

## Funcionamiento y alcance

La conversión separa tinta y fondo, extrae un esqueleto, reconstruye un grafo, agrupa continuaciones, estima anchuras, ajusta curvas y reduce desplazamientos entre trazos. Todo ello utiliza reglas generales: el motor no contiene regiones ni curvas específicas del unicornio.

La capa `strokes` está orientada a dibujos de líneas oscuras sobre blanco o transparencia. Reconoce PNG y JPEG y aplica su orientación EXIF. Las imágenes multicolor se reducen a un color con una advertencia cuando se detectan tintas distintas. La capa opcional `colors` procesa ilustraciones de paleta plana; los píxeles RGB ocultos bajo transparencia no se convierten en trazos ni rellenos.

El SVG de trazos contiene caminos con `fill="none"`, color explícito, grosor positivo y fondo transparente. El grosor es uniforme por camino; los cambios de anchura pueden aumentar la cantidad de caminos. Los puntos pequeños y los huecos se conservan mediante reglas de conectividad y límites geométricos. La variante opcional de color en SVG utiliza rellenos y tiene un propósito distinto.

El orden del dibujo es una aproximación geométrica por proximidad, no una identificación semántica de sus partes. Los cruces ambiguos y las zonas sólidas pueden requerir mejoras. Fotografías, recuperación de sombras existentes, texturas y conservación multicolor quedan fuera del trazado base. La generación opcional de nuevas sombras se describe arriba.

## Pruebas y evidencia

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Las pruebas cubren entradas inválidas, transparencia, separación y exportación del color en PNG y SVG, JPEG, curvas, cruces, bucles, grosores, huecos, puntos, orden, determinismo, CLI, sombreado y pupilas. Algunas regresiones usan una representación geométrica de los trazos; las comprobaciones de SVG en Chromium se conservan junto a las muestras revisadas.

- `examples/unicorn/unicorn.svg`: muestra previa generada con intervención del agente; el usuario confirmó que funciona en VideoScribe. Se conserva intacta.
- `examples/unicorn/engine/`: resultado de la CLI automática, informe y revisión del renderizado.
- `examples/engine-cases/`: segundo dibujo independiente y su conversión por la misma CLI.
- `examples/referencias/fidel/`: imagen de referencia, trazos SVG y capa de color PNG para revisar juntos.
- `examples/referencias/julio-cesar/`: ilustración cartoon generada, trazos SVG, color PNG, sombras independientes PNG y SVG e informes para la prueba en VideoScribe.

La confirmación en VideoScribe de la muestra anterior no se traslada al nuevo archivo del motor. Su importación y animación permanecen pendientes de esa prueba real. Las comparaciones raster describen proximidad visual y no certifican por sí solas el comportamiento de la mano.

El contrato detallado de salida está en `.agents/skills/videoscribe-svg/references/contrato-svg.md`.

### Resultado de la primera versión

La ejecución automática del unicornio de 588 × 664 px produjo 133 caminos en aproximadamente 0,3 s en este equipo. El resultado conserva el color azul y los blancos de los ojos sin instrucciones específicas para ellos. Los valores exactos de esa ejecución están en `examples/unicorn/engine/conversion.json`.

El SVG real renderizado en Chromium alcanza un 99,97 % de cobertura de la tinta de origen y un 100 % de soporte de los trazos, con tolerancia cuadrada de 2 px; el área de tinta es un 91,7 % de la original. Son medidas de aproximación visual, no de animación. La comparación y su definición están en `examples/unicorn/engine/validation.json` y `comparison.png`.

La primera entrega contenía 34 pruebas. La revisión independiente encontró fallos que se reprodujeron mediante pruebas y se corrigieron; su registro y los límites pendientes están en `docs/superpowers/reviews/2026-11-27-svg-engine.md`. La revisión del sombreado y sus correcciones están en `docs/superpowers/reviews/2026-11-27-shadows.md`.

Dos mejoras menores quedan pendientes: acelerar la ordenación de imágenes con miles de movimientos y añadir una advertencia específica cuando la variación de grosor provoca particiones. Actualmente esa partición se observa en la lista y cantidad de caminos. La versión no promete un orden semántico ni la misma cantidad de movimientos que un calco manual.
