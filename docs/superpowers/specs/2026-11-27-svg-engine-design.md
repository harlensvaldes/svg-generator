# Motor de generación de SVG para VideoScribe — primera versión

Fecha: 2026-11-27. Estado: aprobado por el usuario mediante «Aprobar e implementar»; implementación autorizada.

## Objetivo y contexto

Convertir imágenes de dibujos de líneas en SVG de líneas centrales con grosor y recorridos ordenados. La conversión completa debe ejecutarse mediante código general, sin que un agente dibuje partes de cada imagen o decida manualmente cómo agruparlas.

El producto final será una web accesible. Esta entrega construye su motor Python independiente, utilizable desde una función y una línea de comandos. La interfaz web y la API se conectarán al mismo motor en una fase posterior.

El usuario ha probado `examples/unicorn/unicorn.svg` en VideoScribe y comunica que funciona perfectamente. Esta confirmación corresponde a esa muestra creada con intervención del agente: no acredita todavía un motor automático ni otros SVG. La versión de VideoScribe no se ha indicado.

## Alcance acordado y decisiones propuestas

El usuario ha pedido crear el motor, después de comprobar una muestra, y ha establecido un entorno virtual para DEV. Se mantienen Python 3.12 y el contrato de `.agents/skills/videoscribe-svg/`.

Las elecciones técnicas siguientes son propuestas del implementador:

- Primera versión para dibujos de líneas oscuras sobre blanco o transparencia, de un color de tinta, en PNG o JPEG. El unicornio constituye el caso de referencia.
- Proceso geométrico determinista. El orden representa una aproximación razonable por continuidad y proximidad; no identifica objetos ni reconstruye la intención original del dibujante.
- Las pequeñas zonas sólidas se aproximan mediante trazos de grosor estimado. Sus huecos y detalles deben evaluarse; no se reemplazarán con rellenos sin informar.
- Se conserva el tamaño de la imagen una vez aplicada su orientación. El SVG tiene fondo transparente.
- Se admiten parámetros generales de contraste, simplificación, grosor y color. No se admiten coordenadas, regiones o caminos especiales para el unicornio.

## Enfoques considerados

1. **Motor geométrico Python:** separación de tinta, esqueletización, grafo de recorridos, grosores, curvas y ordenación. Reutiliza conceptos ya probados y permite pruebas reproducibles. Su límite es la interpretación de cruces y masas sólidas ambiguas. Es el enfoque propuesto para esta versión, conforme a la petición de automatizar el procedimiento.
2. **Reconstrucción mediante modelos de visión o agentes durante cada conversión:** podría aportar interpretación semántica, pero introduce inferencia externa, variabilidad y requisitos de operación distintos. Se descarta para esta primera versión.
3. **Vectorización de siluetas con relleno:** reproduce áreas, pero produce recorridos de contorno que no satisfacen el objetivo de líneas centrales. Se descarta como representación principal.

## Entradas y salidas

La interfaz de biblioteca será `convert_image(image_bytes, options=None) -> TraceResult`. Los bytes evitan acoplar el motor a rutas de disco o al futuro servidor HTTP. No ejecutará llamadas de red.

`TraceResult` contendrá el SVG, la lista ordenada de trazos con identificador y grosor, dimensiones, estadísticas de conversión y advertencias observadas. El esquema concreto de estas clases queda al implementador, manteniendo separadas las opciones de entrada y los resultados.

La CLI permitirá:

```powershell
.\.venv\Scripts\python.exe -m svg_generator imagen.png --output resultado.svg
```

Admitirá un informe JSON opcional y opciones de umbral, tolerancia, color y grosor. Validará los argumentos, comunicará errores con código de salida distinto de cero y evitará sobrescribir el archivo de entrada. El motor no escribirá archivos por su cuenta.

Imágenes corruptas, vacías, completamente transparentes o sin tinta reconocible producirán un error explicativo, sin un SVG aparentemente exitoso. Se fijará un límite documentado de tamaño de entrada para acotar memoria y tiempo; su valor queda al implementador y se probará.

## Proceso de conversión

1. **Carga y normalización.** Decodificar con Pillow, resolver orientación, tamaño, modo de color y alfa. Los valores RGB ocultos bajo transparencia no se interpretan como tinta. Distinguir fondo blanco opaco de tinta visible sobre transparencia.
2. **Máscara y color.** Separar tinta de fondo con umbral automático o configurable. Inferir un color representativo de la tinta o usar el configurado. Si aparecen varios colores relevantes, advertir que esta versión los unifica.
3. **Líneas centrales y grosores.** Utilizar scikit-image para la esqueletización y SciPy/NumPy para operaciones de imagen y estimación de distancia al fondo. Estimar grosores sobre la máscara y, cuando corresponda, su contraste. La elección concreta del estimador se verificará con líneas de grosor conocido.
4. **Grafo y movimientos.** Construir conectividad de ocho vecinos evitando conexiones diagonales redundantes. Recorrer cada arista sin duplicarla. Resolver continuaciones por tangente, proximidad y grosor; tratar cruces sin inventar conexiones entre componentes separados. Conservar bucles y detalles pequeños. La poda será conservadora y parametrizada.
5. **Curvas y variación de grosor.** Simplificar con tolerancia explícita y ajustar curvas sin desplazar extremos o crear recortes. Cada camino utiliza un grosor uniforme. Dividir recorridos cuando la variación lo justifique, evitando fragmentación innecesaria. Los puntos aislados se representan con geometría de longitud positiva y extremos redondos.
6. **Orden y orientación.** Agrupar por conectividad y elegir secuencia por una heurística determinista de proximidad y continuidad. Permitir invertir caminos y elegir el inicio de bucles, conservando geometría y cobertura. No conectar posiciones separadas para evitar levantar el lápiz.
7. **Exportación y comprobaciones.** Serializar SVG básico con `width` y `height` enteros en px, `viewBox="0 0 W H"`, caminos de una subtrayectoria, `fill="none"`, color explícito, grosores positivos y extremos/uniones redondos. Comprobar datos finitos y límites teniendo en cuenta el trazo. Los recorridos no se recortan silenciosamente: se corrige su geometría o se comunica la limitación.

Se fijan criterios de desempate para que la misma entrada y opciones produzcan el mismo orden y SVG. La duración medida se guarda en el informe, no en el SVG determinista.

### Criterios observables de los recorridos

- Una línea o curva aislada, sin bifurcaciones y de grosor uniforme, se exporta como un solo movimiento. Los nodos de grado dos no justifican por sí solos fragmentarla.
- En un cruce de dos líneas rectas del mismo grosor se conservan las dos continuaciones rectas; una bifurcación ambigua se separa en movimientos sin añadir aristas.
- Un cambio de grosor puede justificar dividir un recorrido; se informa de esa aproximación. Los detalles pequeños se conservan.
- La ordenación y orientación no alteran la geometría ni vuelven a recorrer aristas ya cubiertas. Su distancia total de desplazamiento sin dibujar no supera la de una secuencia base estable ordenada por posición; se comparan ambas sobre los mismos recorridos.
- Se verifican casos de componentes separados donde la elección del siguiente extremo más cercano es inequívoca. No se impone una cota universal al salto máximo porque dos partes válidas pueden estar muy alejadas.
- La secuencia es geométrica. No se exige que el algoritmo identifique cabeza, cara, cola o patas, como hizo el agente en la muestra.

## Reutilización y estructura

El prototipo temporal de la prueba contiene adelgazamiento Zhang–Suen, extracción de cadenas, estimación de anchura por normales, simplificación y curvas. Puede consultarse como referencia. Las listas manuales de segmentos, anchuras y curvas de ojos no se incorporarán al motor.

El paquete se organizará por responsabilidades: opciones/resultados, preparación de imagen, extracción de recorridos, curvas y grosores, ordenación, SVG y CLI. No se prescribe un archivo por cada paso si una división menor mantiene interfaces claras.

`requirements.txt` permanece como base de dependencias. Las herramientas de desarrollo se separarán de las dependencias de ejecución. Toda instalación necesaria se hará dentro de `.venv`; el Python global no se modificará.

Se preservan el PNG original, el SVG de referencia y su evidencia. Los nuevos resultados se guardarán con nombres diferentes para poder comparar ambos métodos.

## Pruebas y aceptación

### Casos generales

- Línea recta, curva, esquina, bucle y cruce: conservar recorrido, extremos y conectividad esperados.
- Dos trazos separados: no aparece una línea que los una.
- Línea de grosor conocido y cambio de anchura: estimación razonable y grosores siempre positivos.
- Punto pequeño y figura con hueco: conservar ambos sin convertirlos en ruido o tapar el hueco.
- Tinta sobre transparencia y la misma tinta sobre blanco opaco: ambas se reconocen; el RGB de los píxeles transparentes no afecta al resultado.
- Entradas corruptas, sin tinta, demasiado grandes y opciones inválidas: error explícito y salida de CLI fallida.
- Repetición y cambios de escala: determinismo para la misma entrada y comportamiento equivalente dentro de las tolerancias documentadas.

Se usarán imágenes sintéticas construidas en los tests y varias imágenes distintas entre sí. No se considerará generalidad el éxito exclusivo del unicornio.

### Unicornio como regresión

- Ejecutar la conversión completa desde el PNG sin intervención manual, etiquetas semánticas ni datos específicos de ojos, patas o crin.
- Renderizar el SVG producido y compararlo con el PNG sobre blanco, a 588 × 664 px.
- Criterios de aceptación propuestos para esta muestra, ejecutada con las opciones por defecto: cobertura de al menos el 97 % de la tinta del original y al menos el 97 % de la tinta del SVG respaldada por el original, con tolerancia cuadrada de 2 px. Definir tinta como luminancia inferior a 150, igual que en la comparación de la muestra anterior. Las opciones generales pueden utilizarse para explorar mejoras, pero no sustituyen la regresión con valores por defecto.
- Revisar visualmente la figura y los blancos de los ojos en ese resultado por defecto. Su conservación es parte de la aceptación: una buena puntuación global no compensa la pérdida de esos detalles. La revisión puede emplear regiones de la imagen de referencia; el algoritmo de producción no recibe esas regiones ni coordenadas especiales.
- Informar cantidad de caminos, longitud dibujada, desplazamientos sin dibujo, grosores y duración. No imponer los 68 caminos o las curvas exactas de la muestra manual.

Estas métricas cuantifican proximidad raster. No certifican por sí mismas la animación en VideoScribe.

### Evidencia y límites

Ejecutar las pruebas unitarias y de CLI, renderizar las muestras finales y conservar los resultados comparativos. Una comprobación estructural, un renderizado, una simulación y una reproducción real en VideoScribe son evidencias diferentes.

La implementación técnica puede concluir cuando pasen los criterios automáticos y la revisión visual anteriores. La validación de importación y animación es una comprobación posterior del nuevo SVG en VideoScribe, que el usuario ya ha podido realizar con la muestra anterior; no se presupone acceso a ese programa en el entorno de desarrollo. Hasta que exista esa nueva prueba, su compatibilidad funcional se informará pendiente. No es necesario conocer la versión para implementar el motor; se registrará al comprobar la reproducción. La confirmación del usuario sobre la muestra anterior permanece intacta y separada.

## Fuera de esta entrega

Interfaz web, endpoints HTTP, cuentas, persistencia, publicación remota, interpretación semántica mediante IA, fotografías, conservación multicolor y revelado mediante bitmaps o rellenos. Se mantienen disponibles las reglas de la habilidad para esas variantes, sin atribuirlas como funcionalidades ya implementadas.

## Decisiones que quedan al implementador

Nombres internos y distribución de archivos; umbrales y límites documentados; heurística concreta de continuidad y orden; estimación de anchura; ajuste de curvas y segmentación por grosor; herramienta de renderizado para las comparaciones. Deben satisfacer las pruebas anteriores y documentar las aproximaciones que persistan.
