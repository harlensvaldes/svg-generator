# MAGENTA-REFERENCES-DESIGN-001

TS-DB-MAGENTA-REFERENCES-001 · 1 de diciembre de 2026 · Estado: propuesta de diseño, sin ejecución.

Se propone una biblioteca de **tres módulos positivos**, una lámina diagnóstica separada y **dos composiciones derivadas para el generador**, una por variante. La biblioteca enseña relaciones geométricas —línea, hueco, cierre, grosor y separación— sin representar un personaje completo. La hipótesis se estudiaría con **48 llamadas generativas como máximo**, sin autocorrección y evaluando siempre la primera salida.

Este documento no crea los assets, no modifica el skill ni autoriza su aprobación definitiva. No se han generado imágenes, ejecutado pruebas ni alterado baselines en esta operación.

## 1. Fundamento y alternativas

MAGENTA-GENERATIVE-TEST-001 se acepta como evidencia experimental, conforme a la decisión comunicada por el Owner. Documentó prompts conformes y fallos recurrentes de huecos, márgenes, anchuras y densidad. Hubo 31 llamadas, 29 imágenes, dos bloqueos y once finales; seis finales obtuvieron PASS visual local y cinco FAIL. La ausencia de píxeles magenta exacto coexistió con detección tolerante de tinta y extracción efectiva. Estos resultados no aprueban definitivamente el skill ni demuestran que añadir referencias mejore el generador.

Fuente: [informe anterior](../TS-DB-MAGENTA-GENERATIVE-001/MAGENTA-GENERATIVE-TEST-001.md), especialmente sus apartados 3–9; [parámetros originales](../TS-DB-MAGENTA-GENERATIVE-001/requests.json) y [perfil técnico](../TS-DB-MAGENTA-GENERATIVE-001/technical-configuration.json). Se consultaron las referencias textuales actuales de trazostudio-magenta, sin modificarlas.

Alternativas consideradas:

| Alternativa | Ventaja | Coste o riesgo | Decisión propuesta |
|---|---|---|---|
| Una gran lámina con todas las reglas y ambas variantes | Un único archivo | Mezcla uniformidad y jerarquía; demasiados elementos y mayor riesgo de copiar la composición | Descartada para el ensayo principal |
| Un archivo independiente por regla | Selección muy precisa | Demasiadas referencias, combinaciones y dependencias; distinta carga visual según sujeto | Reservada para una futura investigación de mecanismos |
| Tres módulos positivos y una composición pertinente por variante | Reutiliza geometría común; una sola imagen adjunta por llamada B; excluye la variante contraria | No permite atribuir el efecto a un módulo individual | Recomendada para esta primera comparación |

Las decisiones geométricas y umbrales de este documento son propuestas para revisión, no requisitos históricos ni mejoras acreditadas.

## 2. Contrato gráfico común

Los maestros serían SVG autocontenidos con coordenadas explícitas, sin fuentes, imágenes enlazadas, scripts, filtros, dependencias externas ni recursos de TrazoStudio. El fondo sería un rectángulo blanco opaco; toda tinta, exclusivamente `#FF00FF`. Los motivos usarían `fill="none"`, trazos opacos y extremos/uniones redondeados, salvo los vértices geométricos necesarios para cerrar una región. La única superficie rellena de las referencias positivas sería el fondo blanco.

Se evitarían siluetas de persona o animal, ojos dispuestos como una cara, nombres de personajes, accesorios reconocibles, flechas, rótulos, marcas de aprobación, cuadros de panel o rejillas visibles. La posición de los motivos sólo organiza la lectura de la lámina; no prescribe la composición del dibujo solicitado. Los motivos anatómicos serían aislados y esquemáticos: enseñan un hueco legible, no una anatomía correcta por sí mismos.

Unidad de diseño: `u = 8` unidades SVG. Separación blanca entre bordes de trazos no conectados: al menos **3 veces el grosor mayor de los dos trazos**. Diámetro o anchura blanca mínima de los huecos didácticos: **4u = 32 unidades**. Estas cifras son una elección conservadora para los assets; no se trasladan como mínimo anatómico universal ni como criterio retroactivo de aprobación de imágenes.

Las líneas que deban formar una región cerrada compartirían extremos exactos. Un segmento compartido por dos regiones se dibujaría una sola vez. Las líneas abiertas intencionales tendrían extremos visibles, apartados de otros contornos. No se usarían rectángulos blancos superpuestos para ocultar tinta o simular un cierre inexistente.

## 3. Catálogo y diseño geométrico

### P01 — Formas huecas e interiores blancos

Maestro propuesto: `positive/hollow-regions.svg`, `viewBox 0 0 1024 512`. Trazo único de anchura `u`. Seis espacios de trabajo invisibles, de 288 × 208, con orígenes (48,32), (368,32), (688,32), (48,272), (368,272) y (688,272). Cada motivo se centra dentro de su espacio; no se dibujan sus límites.

| Motivo | Construcción propuesta dentro de su espacio | Regla y alcance |
|---|---|---|
| Pupila | Un círculo de radio 36, sin iris ni párpado y sin punto central; centro local (144,104) | Centro blanco inequívoco; no implica que todos los ojos deban ser círculos |
| Fosa nasal | Una elipse de radios 44 y 28, rotada 20° alrededor de su centro local (144,104) | Apertura pequeña cerrada con centro blanco; sin dibujo de una nariz completa |
| Ceja | Banda curva cerrada de anchura interior mínima 32; dos curvas de Bézier cuadráticas paralelas, separadas 48 unidades entre sus ejes, unidas por extremos redondeados | Una ceja puede ser una región delimitada; no una cuña sólida. No usar taper que cierre el espacio blanco |
| Cavidad y órganos internos | Cavidad esquemática de 232 × 160 centrada en (144,104), hecha con cuatro curvas suaves. Dos dientes de base 40 y altura 32 se unen al borde superior; una lengua de anchura 64 y altura 40 se une al inferior. Se mantienen los compartimentos blancos y la separación libre entre dientes y lengua | Boca abierta, dientes y lengua distinguibles. El borde común con cada órgano se comparte una sola vez; la cavidad restante permanece blanca y conectada. La topología manda sobre una silueta anatómica concreta |
| Región normalmente oscura | Una mancha irregular cerrada, delimitada por seis curvas cúbicas en una envolvente de 160 × 112; sin textura, puntos o sombreado | Pelo, manchas, neumáticos u otras superficies oscuras se representan por contorno. El motivo no imita una raza o accesorio |
| Cierre y anidación | Un rectángulo redondeado de 184 × 136 y radio 32, con otro de 104 × 56 y radio 20 centrado dentro; separación blanca de 32 entre bordes de tinta | Límites cerrados e interiores blancos, también entre contornos anidados; no representa un objeto |

La construcción exacta de Bézier de ceja, mancha y cavidad se fijaría por coordenadas en la fase de creación, respetando las envolventes y separaciones anteriores. No se dejaría al azar ni a generación de imágenes. La ceja tendría un tramo central curvo, sin punta de grosor decreciente. No se agruparían pupila, fosa y ceja para formar un rostro.

### P02 — Uniformidad y separación básica

Maestro propuesto: `positive/basic-strokes.svg`, `viewBox 0 0 1024 512`. **Todos los segmentos tienen anchura u = 8**, tanto exteriores como interiores. Sin escala local que cambie el grosor.

Dos grupos, sin marcos:

- Izquierda: contorno cerrado abstracto de 360 × 312 con esquinas y curvas suaves, centrado en (256,256). Dentro, dos arcos abiertos de radio aproximado 72 y un óvalo cerrado de 72 × 104, separados del contorno y entre sí por al menos 24 unidades blancas. Demuestra que lo interno no recibe un grosor menor.
- Derecha: tres segmentos paralelos de 240 unidades, centrados en x=752, con direcciones horizontal, diagonal y curva distribuidas en tres niveles. La distancia mínima blanca entre segmentos es 24. Un grupo inferior de tres pequeños contornos cerrados, cada uno con hueco mínimo de 32, demuestra detalle simplificado y separado; no una trama densa.

Las envolventes de ambos grupos se mantienen dentro de x=48…976 e y=48…464. El constructor resolvería posiciones sin intersecciones entre los subgrupos, manteniendo las distancias. No hay un ejemplo de jerarquía en este módulo.

### P03 — Jerarquía y separación avanzada

Maestro propuesto: `positive/advanced-strokes.svg`, `viewBox 0 0 1024 512`. Mismas envolventes, disposición y geometría abstracta principal que P02, para reducir cambios de contenido entre las referencias de variantes.

Tres clases explícitas de trazo:

| Función | Anchura | Relación |
|---|---:|---:|
| Contorno exterior | 12 | 3 |
| Estructura interna principal | 8 | 2 |
| Detalle interior | 4 | 1 |

El contorno izquierdo recibe 12; los dos arcos principales, 8; el óvalo y dos curvas interiores adicionales, 4. A la derecha, los tres trazos equivalentes muestran las tres anchuras. Los contornos pequeños siguen siendo cerrados, con blanco visible; ningún detalle se introduce como punteado o hachurado. Se conserva al menos 36 unidades blancas junto al exterior, 24 junto a estructura y 12 entre detalles de 4, aplicando siempre la regla del grosor mayor. Las curvas adicionales se colocarían sólo donde esa distancia cabe; no se reduciría la separación para añadirlas.

La proporción 3:2:1 es un ejemplo legible para enseñar jerarquía. No exige que un personaje tenga esas anchuras absolutas ni que el motor reproduzca exactamente esa proporción.

### D01 — Lámina diagnóstica humana, excluida del generador

Maestro propuesto: `diagnostic/violations-human-only.svg`. Pares de ejemplos correctos/incorrectos derivados de las mismas geometrías: anillo frente a disco, ceja hueca frente a cuña, cavidad blanca frente a rellena, contorno cerrado frente a abertura accidental, uniformidad frente a cambios de anchura, detalle separado frente a líneas fusionadas. Se permiten rótulos y avisos para humanos; toda tinta seguiría siendo magenta y el fondo blanco.

Esta lámina tendría función de formación de evaluadores y documentación. **No se incorporaría a la ruta de selección de referencias positivas ni al contexto de los agentes que generen imágenes.** Un nombre de archivo que diga «incorrecto» no evita que el modelo imite su contenido. El riesgo de reproducción negativa permanece sin evaluar; por ello queda excluida de A y B. Una futura condición con ejemplos negativos sería otro experimento y necesitaría evaluación específica previa, sin incorporarla silenciosamente a éste.

### Composiciones derivadas para B

Una composición de 1024 × 1024 por variante, sin rótulos:

| Derivado | Mitad superior | Mitad inferior | Uso |
|---|---|---|---|
| `positive-basic` | P01 a escala 1:1 | P02 trasladado 512 unidades en y | Todas las peticiones básicas de B |
| `positive-advanced` | P01 a escala 1:1 | P03 trasladado 512 unidades en y | Todas las peticiones avanzadas de B |

Los espacios vacíos de los módulos dejan una separación visible en la unión. Las composiciones son productos derivados de los tres maestros, no nuevas ilustraciones independientes. Se exportaría **un PNG por composición** para la batería principal. No se adjuntarían simultáneamente los módulos, el SVG compuesto y su PNG: contienen información redundante y aumentarían la exposición visual.

Así se cubren las seis materias solicitadas con tres módulos positivos. No se proponen láminas por sujeto ni ejemplos específicos de Disney, humanos, leones o perros.

## 4. Distribución y exportación previstas

La biblioteca sería un paquete portable con rutas relativas, un índice de roles y variante, los tres SVG maestros, las dos composiciones positivas derivadas, sus PNG y D01 en un directorio distinto. Un manifiesto SHA-256 identificaría los bytes distribuidos. El índice positivo enumeraría sólo `positive-basic` y `positive-advanced`; el consumidor no descubriría archivos mediante un patrón que incluya `diagnostic/`.

Los derivados llevarían versión y procedencia de sus módulos. No necesitarían TrazoStudio instalado, rutas de este equipo, nombres de proveedor, conexión a una cuenta ni recursos de red. El paquete sólo contendría geometrías originales construidas para este fin. La distribución junto al skill se estudiaría después de la evaluación; este diseño no cambia su carga automática ni sus instrucciones.

SVG conserva colores y geometría declarados de forma determinista. Para PNG se propone RGB de 8 bits, fondo blanco opaco, 1024 × 1024, sin compresión con pérdida ni reescalado posterior. Se fijarían rasterizador y versión para producir una exportación canónica, que se distribuiría ya creada: la geometría determinista no garantiza PNG idénticos entre rasterizadores distintos.

Los trazos tendrían un núcleo magenta exacto y los interiores grandes un núcleo blanco exacto. Los bordes raster pueden contener colores intermedios por antialiasing. Se comprobarían esos núcleos y se registraría la distribución completa; **no se afirmaría que un PNG suavizado sólo contiene dos RGB**. No se propone desactivar antialiasing para obtener dos colores a costa de bordes escalonados. Nada de ello garantiza que el generador produzca magenta exacto.

## 5. Incorporación y compatibilidad

### Condiciones experimentales

- **A:** prompt textual actual resuelto, common + una variante, sin referencia visual.
- **B:** exactamente los mismos bytes del prompt textual, acompañados de una sola composición positiva de la variante correspondiente.

Se congelaría el texto antes de asignar condiciones. No se añadiría únicamente a B una frase como «copia estos huecos» o «no copies la lámina»: introduciría simultáneamente un cambio textual. Tampoco se modificaría el skill para que detecte la condición. La referencia se seleccionaría mediante el índice externo de la batería, con función prevista de ejemplo técnico, y no como objetivo de edición.

Después de esta comparación, si fuera necesario estudiar una frase que explique el papel de la referencia, se diseñaría otra prueba con esa misma frase controlada en ambas condiciones. Sus resultados no se mezclarían con A/B actual.

### Capacidades conocidas y pendientes

La herramienta disponible `image_gen.imagegen` expone `prompt`, `transparent_background`, `referenced_image_paths` y `num_last_images_to_include`. No expone un parámetro independiente de peso de referencia, estilo, rol de imagen, semilla, calidad o modelo interno. El formato se pide en el prompt, sin confundirlo con una resolución seleccionable acreditada. La batería anterior acreditó generación textual y conservación de PNG; **no acreditó eficacia ni semántica de condicionamiento con estas referencias**.

| Entrada o mecanismo | Conocido | Límite y uso propuesto |
|---|---|---|
| SVG maestro | Formato vectorial portable del diseño | La declaración de la herramienta no acredita aceptación de SVG como referencia. No se presupone soporte |
| PNG positivo | Puede preservarse y visualizarse con las herramientas actuales; se prevé como entrada raster | Su aceptación efectiva y utilidad como referencia siguen pendientes de ejecución futura |
| `referenced_image_paths` | Admite rutas locales de imágenes | Preferido para identificar exactamente el PNG. No tiene selector explícito «referencia técnica, no editar» |
| `num_last_images_to_include` | Permite incluir imágenes recientes | Alternativa sólo si no hay ruta utilizable; contexto nuevo, sólo la positiva pertinente, mínimo una imagen. Nunca junto al mecanismo de rutas |

Antes de una ejecución futura se revisaría la capacidad declarada del adaptador, **sin consumir una generación exploratoria oculta**. Si requiere inspeccionar el PNG antes de usarlo, esa inspección se haría únicamente en el contexto de B, una vez congelado el prompt. A no cargaría ni vería referencias. La lectura adicional de la referencia forma parte de la intervención B y se documentaría.

El uso de una imagen puede ser interpretado por un proveedor como edición o composición. No se garantiza que el mecanismo disponible sea una referencia de reglas sin arrastre de contenido. Si el adaptador sólo permite editar la lámina, se marcaría B como no ejecutable bajo el protocolo principal; una prueba de edición requeriría un diseño distinto. Si permite entradas visuales pero no distingue su papel, podría ejecutarse como **condicionamiento visual experimental**, declarando esa incertidumbre y midiendo copia/arrastre como efecto secundario. No se presentaría como un mecanismo ya validado.

No se cambiaría de proveedor, API o modo a mitad de batería para rescatar B. Con otro proveedor se conservarían paquete, textos, protocolo y registros, pero se abriría un bloque experimental separado y se declararía la semántica de entrada de ese adaptador.

## 6. Batería comparativa propuesta

### Sujetos y parámetros

Se reducen los seis sujetos anteriores a tres que cubren defectos distintos:

| Sujeto | Defectos que permite observar | Parámetros que se congelarían para A y B |
|---|---|---|
| Druida celta anciano | Fosas, cejas, cabello/barba, pliegues y densidad avanzada | Larga barba, túnica, bastón de madera; estilo Disney; cuerpo completo; de pie, postura natural sencilla sosteniendo bastón; expresión neutra; 1:1 |
| Perro dálmata | Pupilas, fosas, cejas, manchas normalmente oscuras y separación | Estilo Disney; cuerpo completo; postura natural sencilla; expresión neutra; 1:1 |
| León rugiendo | Boca, dientes, lengua, cejas, melena y puntas próximas | Estilo Disney; cuerpo completo; postura natural sencilla; rugiendo con boca abierta; 1:1 |

Se recuperaría para cada sujeto/variante el prompt inicial, sin sufijos de corrección, conservado en MAGENTA-GENERATIVE-TEST-001. Los archivos exactos se fijarían por hash antes de la ejecución: `DB-006/{basic,advanced}/initial-prompt.txt`, `DB-003/{basic,advanced}-initial.prompt.txt` y `DB-004/{basic,advanced}-initial.prompt.txt`. La tabla describe sus parámetros; si el archivo resuelto difiere en un detalle, se resolvería y documentaría **antes** de lanzar llamadas, nunca después de ver resultados. No se cargarían los prompts ampliados del especialista histórico ni imágenes de baseline en los contextos generativos.

Se conservan ambas variantes por sujeto. El pistolero añade cobertura humana parcialmente redundante con druida; Porsche introduce mecánica y el antecedente de bloqueo. Se excluyen del ensayo reducido, no se afirma cobertura de vehículos ni de todos los sujetos originales.

### Repeticiones, orden y presupuesto

Diseño factorial: **3 sujetos × 2 variantes × 2 condiciones × 4 repeticiones = 48 llamadas**, 24 A y 24 B. Hay seis estratos sujeto/variante, con cuatro bloques A/B en cada uno. Una repetición corresponde a dos llamadas independientes, no a dos imágenes del mismo resultado ni a reutilizar un candidato histórico.

Cada llamada se ejecutaría en un contexto genérico nuevo sin historial de otras salidas; sólo skill actual, referencia textual de la variante, instrucciones generales imprescindibles y, en B, la referencia positiva. No se cargarían formatos-boceto ni dibujante-bocetos. El mismo modelo de agente y las mismas herramientas se usarían en A/B; el modelo interno de imagen se registraría si se expone y se declararía desconocido si no.

Antes de ejecutar se guardaría un orden aleatorio reproducible de los 24 bloques y del orden A/B dentro de cada bloque. Esa semilla sería **del orden experimental**, no del generador. El calendario se equilibraría con doce bloques A primero y doce B primero. Las dos llamadas de cada bloque se harían próximas en el tiempo, sin depender de sus resultados. Se conservarían hora, proveedor/modo, argumentos exactos, hashes, identificación de sesión y latencia disponible.

El límite de 48 incluye **todos los intentos generativos enviados**, bloqueos y errores, aunque el proveedor no devuelva imagen o no permita confirmar si la produjo. No hay llamadas de calentamiento, prueba de referencia, sustituciones, regeneraciones ni autocorrecciones. Una petición fallida se registra como tal y no se reemplaza. Los errores inequívocamente anteriores al envío no consumen llamada generativa, pero se registran; los ambiguos sí se descuentan conservadoramente. No se excede el presupuesto para completar una tabla.

Sólo se evalúa la primera imagen devuelta por petición; si la herramienta devuelve varias inesperadamente, se conservan todas y se evalúa la primera en orden de respuesta, sin selección estética. Todos los originales permanecen intactos. Se mantienen constantes textos por estrato, aspecto solicitado, variante, parámetros expuestos, selección de referencia por variante y formato de referencia. Los parámetros no expuestos y cambios del proveedor son limitaciones, no controles supuestamente mantenidos.

## 7. Evaluación y criterios fijados antes de ejecutar

### Unidades, ciego y registro

Dos evaluadores revisarían independientemente las 48 posiciones planificadas. Recibirían imágenes con identificadores neutros, sujeto/variante y criterios, sin condición, referencias ni orden de llamada. El ciego es práctico: una copia de la lámina puede revelar B. Las discrepancias se conservarían y adjudicarían con razón explícita; no se sustituirían los dictámenes originales. No habría nuevas llamadas de imagen para resolverlas.

Cada rasgo sería PASS, FAIL, NO APLICA o NO VERIFICADO, con localización de evidencia. Se inspeccionaría la imagen completa a resolución nativa y una vista común de 512 × 512 para legibilidad, sin cambiar el original. Un rasgo exigido que el generador omita es FAIL; no se convierte en NO APLICA. Boca/dientes/lengua son obligatorios en el león rugiendo; una boca cerrada en otro sujeto no exige inventarlos. Anatomía no observable no se presume hueca.

### Resultado primario: cumplimiento gráfico por primera salida

Una salida supera el resultado primario sólo si cumple todos sus criterios aplicables:

1. Pupilas, fosas, cejas/regiones delineadas y cavidad expuesta conservan centro o compartimentos blancos visibles; no hay rellenos semánticos de tinta. El simple engrosamiento en un cruce no se clasifica automáticamente como región rellena.
2. Contornos de regiones cerradas continuos; interiores blancos; líneas intencionales abiertas distinguibles de roturas accidentales.
3. Sin detalles fundidos que eliminen un hueco o vuelvan ilegible un rasgo requerido. Se registra por separado si sólo se pierde legibilidad a 512 × 512.
4. Básica: anchura visualmente uniforme en contornos e interiores, sin jerarquía deliberada ni patrones densos añadidos. Avanzada: exterior más grueso que estructura, y estructura más gruesa que detalle cuando existan esas tres clases, con detalles opacos y separados.

La evaluación de grosor es visual bajo reglas fijas, no una certificación metrológica de uniformidad. Se compararían al menos tres segmentos largos exteriores y tres internos, lejos de cruces y puntas, en cada salida. La desigualdad clara debe repetirse en varios segmentos para atribuirla a jerarquía; un píxel aislado de antialiasing no basta. Se guardan los segmentos observados. No se inventan umbrales de anchura tras ver resultados. La proporción 3:2:1 del asset no se exige literalmente al dibujo.

### Variables secundarias y efectos adversos

Se registrarían individualmente fidelidad al sujeto y estilo pedido, anatomía, pose/expresión, encuadre, márgenes/extremos y densidad. También:

- Transferencia de estilo: salida convertida en pictograma/diagrama técnico, pérdida del estilo solicitado o simplificación anatómica ajena a la variante.
- Transferencia de composición: filas, columnas, múltiples viñetas, sujeto repetido o reorganizado como la lámina.
- Copia de motivos: anillos, elipses o formas abstractas flotantes sin función en el sujeto. Una pupila circular normal no demuestra copia involuntaria por sí sola.
- Otros efectos: órganos añadidos, cambio de número de ojos/dientes/extremidades, regiones blancas obtenidas deformando anatomía, o pérdida de detalles esenciales para conseguir más separación.

Cada efecto se clasificaría como ausente, menor o grave. Grave: altera identificación, anatomía requerida, pose/encuadre o añade una lámina/objeto ajeno destacado; menor: alteración localizada que no impide reconocer la solicitud. Se registran tanto A como B con la misma rúbrica. Se audita después si un defecto se corresponde específicamente con un motivo de la referencia; la semejanza sola no prueba causalidad.

La distribución RGB, magenta exacto, blanco exacto, dimensiones y opacidad se medirían por separado. El cumplimiento visual primario no acredita paleta exacta; se conserva FAIL cromático aunque mejore geometría.

Si se ejecuta la evaluación técnica secundaria, se aplicarían a todas las primeras salidas disponibles el **motor existente y el perfil íntegro de SKETCH-EXTRACTION-BASELINE-001**, sin ajustes por sujeto, variante o condición. Máxima carga prevista: 48 extracciones, no llamadas generativas adicionales. Se recogerían máscara real, márgenes, componentes de conectividad 8, paths, tiempo y calidad visual original/máscara/SVG. Ni cantidad de paths ni éxito de extracción equivalen a calidad. Los fallos del original se separan de los posteriores a máscara. No se presupone que una mayor jerarquía mejore la extracción.

### Reglas propuestas para interpretar el experimento

Se publican conteos por sujeto, variante y condición, diferencias B−A, y las 24 parejas de resultados (ambos pasan, sólo B, sólo A, ninguno). Las imágenes históricas sólo contextualizan: no sustituyen A contemporánea. Se mostrarían proporciones e incertidumbre muestral sin tratar los distintos rasgos de una imagen como observaciones independientes. El tamaño es exploratorio; no está calculado para demostrar un efecto pequeño ni para generalizar a otros modelos/proveedores.

**Señal suficiente para proponer una confirmación posterior**, sin aprobar todavía el skill, sólo si se cumplen conjuntamente:

| Condición previa | Umbral propuesto |
|---|---|
| Datos completos para la decisión principal | Las 48 posiciones producen primera imagen evaluable. Si hay pérdidas, se informa análisis descriptivo y resultado inconcluso respecto de esta regla; no se reponen llamadas |
| Cumplimiento B | Al menos 18/24 primeras salidas superan el resultado primario |
| Diferencia global | B obtiene al menos 6 éxitos más que A, equivalentes a 25 puntos porcentuales en este diseño completo |
| Cobertura de variantes | B alcanza al menos 8/12 en cada variante |
| Cobertura de sujetos | B mejora el conteo primario en al menos dos de los tres sujetos y no empeora el tercero |
| Efectos secundarios | Cero efectos graves de copia/composición/anatomía/estilo en B; como máximo dos salidas B con efectos menores, y sin aumento de fallos de fidelidad global frente a A |
| Calidad técnica si se mide | Sin nuevos defectos graves posteriores a máscara exclusivos de B; las mejoras gráficas no se compensan con pérdida sistemática de detalle o extracción |

Estos umbrales son criterios pragmáticos de avance, no significancia estadística ni certificación. Si B y A empatan o B mejora menos, no se demuestra beneficio bajo la regla: puede haber un efecto insuficientemente estimado o un techo en A. Si B empeora o introduce efectos adversos, la propuesta no pasa a incorporación con esta evidencia. Si faltan imágenes, se informan disponibilidad por condición, éxitos sobre 24 peticiones como medida operativa y éxitos entre imágenes disponibles como descripción susceptible de sesgo; no se declara éxito primario ocultando pérdidas.

Una mejora observada en una sola generación o una única pareja nunca fundamenta atribución causal. Incluso cumpliendo todos los umbrales, el dictamen sería «evidencia exploratoria favorable para confirmación», limitado a esta intervención combinada, sujetos y entorno. No demostraría que P01, P02 o P03 aislados causan la mejora ni que el efecto proviene exclusivamente de entender la regla y no de copiar formas.

## 8. Riesgos, límites y decisiones pendientes

La lámina puede competir con el sujeto, introducir un estilo diagramático o convertirse en objetivo de edición. Incluso una referencia positiva puede enseñar sin querer formas, composición o número de elementos. La elección abstracta reduce contenido narrativo, pero no elimina estos riesgos; el protocolo los mide explícitamente.

Un solo ejemplo positivo por variante no cubre toda anatomía ni todos los tamaños. El cambio de escala de una referencia de 1024 a la resolución interna desconocida puede cerrar huecos o borrar líneas de 4 unidades. La calidad del PNG exportado debe revisarse antes de congelarlo en una fase futura, no presumirse por sus coordenadas SVG.

La ausencia de semilla de imagen reproducible, posible actualización del generador y semántica de referencias dependiente del adaptador limitan causalidad y portabilidad de resultados. La independencia del paquete respecto al proveedor no equivale a equivalencia del condicionamiento entre proveedores. El efecto de los módulos se evaluaría como conjunto; aislarlos requeriría otra batería.

Si la propuesta se acepta, los pasos posteriores serían crear determinísticamente los maestros y derivados, revisar su geometría/exportación, congelar paquete/textos/orden/rúbrica por hash y ejecutar la comparación autorizada. **Esos pasos no se realizan ni quedan autorizados por este entregable de diseño.** No se propone modificar aún trazostudio-magenta ni otros skills. Compatibilidad con VideoScribe: fuera del alcance, sin certificación.

Se entrega exclusivamente este documento. La operación se detiene aquí, pendiente de evaluación del arquitecto y decisión del Owner sobre una eventual fase posterior.
