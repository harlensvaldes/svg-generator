# Informe 3 — Determinismo, automatización y razonamiento

## 1. Qué significa cada cosa

- **Determinismo:** una operación devuelve exactamente el mismo resultado ante el mismo estado, entrada, configuración y entorno. Repetir dos veces con idéntico resultado aporta evidencia limitada; no demuestra determinismo universal.
- **Automatización:** una herramienta ejecuta pasos sin interacción continua. Un proceso automático puede ser determinista o no.
- **Razonamiento/juicio:** interpretar el encargo y la imagen, decidir una narrativa, detectar defectos y escoger correcciones. Puede apoyarse en reglas explícitas, pero no se reduce a una única respuesta necesariamente correcta.

Este informe se refiere tanto al ejercicio anterior de la cabra como a la revisión actual. No es posible asignar con rigor un porcentaje de «inteligencia» o «determinismo» al resultado sin definir unidades de medida y recoger datos; cualquier porcentaje aquí sería inventado.

## 2. Evidencia experimental limitada

Se ejecutó dos veces la CLI local con el mismo PNG aplanado de la cabra y las mismas opciones `--layer strokes --ink-mode magenta`, en el mismo entorno:

| Ejecución | Paths | SHA-256 del SVG |
|---|---:|---|
| A | 166 | `FFAACBF6A4B13E185613B2DFC27A01D0A9DD274EA8D8A6684C5609B3E5D9243A` |
| B | 166 | `FFAACBF6A4B13E185613B2DFC27A01D0A9DD274EA8D8A6684C5609B3E5D9243A` |

**Conclusión justificada:** en estas dos ejecuciones, la salida CLI fue idéntica byte a byte. **No demuestra:** estabilidad entre equipos, versiones de Python/dependencias, plataformas, entradas distintas, concurrencia, ni identidad exacta de la salida de la UI. La UI mostró también 166 trazos, pero coincidir en número no prueba geometría idéntica.

La generación de imágenes con un modelo es una etapa distinta: no se hicieron repeticiones controladas de esa generación y no puede suponerse que reproducir el mismo prompt produzca el mismo PNG. Tampoco se realizaron repeticiones para comparar zonas, orden completo, GIF o transferencia de color byte a byte.

## 3. Desglose del ejercicio de la cabra

| Etapa | Trabajo automático o reglado | Juicio ejercido | Evidencia y límites |
|---|---|---|---|
| Entender el encargo | Contrato de valores por defecto para variante y encuadre. | Elegir composición cuadrada, pose, expresión y rasgos de cabra/paracaídas a partir de la petición. | Otras composiciones habrían sido razonables; el formato no fue impuesto por el usuario. |
| Boceto | Herramienta generativa a partir del prompt. | Redactar prompt, seleccionar rasgos esenciales y valorar visualmente el resultado. | Una imagen; no se midió repetibilidad ni se completó una validación integral de todos los contornos. |
| Preparar PNG | Composición RGBA sobre blanco y medición de píxeles. | Elegir qué medir y valorar si la imagen era utilizable. | El cálculo es repetible bajo las mismas condiciones; la aptitud de una imagen no se deduce solo del RGB. |
| Máscara y extracción | Selección de magenta y generación local de paths. | Escoger modo de tinta y revisar la máscara. | Dos ejecuciones CLI idénticas en esta prueba; UI: 166 trazos. |
| Zonas | Propuesta geométrica automática con 10 nombres genéricos. | Identificar las partes reales, corregir pertenencias y nombrarlas. | La propuesta no reconoce semántica; algunos paths cruzaban partes. |
| Pasadas y orden | Algoritmo Por objeto organiza por zona y pasada; la UI ofrece ajustes. | Decidir estructura antes que rasgos, separar detalles, elegir secuencia narrativa y resolver zonas mixtas. | Se asignaron 68 Principal, 62 Interior y 36 Micro. Clasificar no garantiza por sí solo calidad artística. |
| Selección y apoyo | API `StudioEditor.select`, datos serializados, SVG CLI y láminas auxiliares numeradas. | Interpretar geometría y escoger qué IDs corresponden a cada zona/pasada. | No fue un flujo exclusivamente manual de UI; esas ayudas no prueban que otra persona no pudiera usar lazo y lista. |
| Vista previa | El reproductor representa la secuencia configurada. | Observar si la cara aparece primero, si existen elementos huérfanos y si el orden resulta explicable. | Algunas capturas concurrentes no garantizaban el porcentaje; se revisó luego el GIF real por tiempo. |
| GIF | Exportación del Studio y descarga del navegador. | Seleccionar 12 s, 640 px y mano; evaluar fotogramas. | Archivo verificado: 640 × 640, 115 fotogramas y 12 s. No se comprobó repetibilidad de exportación. |
| Guardado | La UI ofrece guardar `.trazo`. | Debí guardar el proyecto antes de dar el trabajo por persistente. | No se guardó en la sesión anterior; el GIF no conserva el proyecto editable. |

En términos cualitativos, **la extracción y el ordenamiento mecánico realizaron mucho trabajo automáticamente**, mientras que **la interpretación semántica y la organización narrativa dependieron considerablemente del operador**. No se midió tiempo humano frente a máquina ni número de decisiones suficientes para convertir esto en un porcentaje.

## 4. Por qué las reglas no sustituyen al juicio

Una regla como «contorno antes de detalles» ayuda, pero hay que decidir qué parte de un trazo es contorno, qué objeto es protagonista y qué hacer cuando un path recorre oreja y cuerda. La secuencia de la cabra priorizó la cara y después el paracaídas; otra intención narrativa podría priorizar la cúpula. Una propuesta geométrica correcta para un algoritmo no es necesariamente una agrupación adecuada para un dibujante.

El resultado además depende del objetivo: una secuencia aceptable para una vista previa puede no ser suficiente para producción en VideoScribe, una salida de mayor resolución o una animación con ritmo editado por escenas. La vista del Studio no certifica reproducción externa.

## 5. Determinismo y razonamiento durante esta auditoría

| Actividad | Componente verificable | Interpretación y límites |
|---|---|---|
| Inventario de controles | Lectura de textos, estados visibles y documentación. | Decidir qué controles son relevantes y si están ausentes o solo ocultos requiere contrastar estados. |
| Prueba de referencia | Antes de generar: botón habilitado; después: deshabilitado con diálogo cerrado; reproducido en dos sesiones de prueba. | Es un fallo observado para ese flujo. La explicación por estado no refrescado está apoyada por código, pero no se ha demostrado como causa. |
| Prueba de color | Con el mismo boceto como referencia: 67 regiones, 20 de baja confianza, aplicación automática. | Sirve para explorar la UI; no prueba calidad con una referencia cromática real. La discrepancia con la guía requiere decidir intención y versión. |
| Evaluación de UI | Capturas y vistas en escritorio y 390 × 844 emulados. | La dificultad, prioridad y propuesta son hipótesis profesionales, no resultados de pruebas de usabilidad con usuarios. |
| Priorización | Datos observados y alcance de cada flujo. | P0/P1/P2 son recomendaciones, no resultados estadísticos ni compromisos de desarrollo. |

## 6. Cómo medirlo de forma útil en el futuro

1. **Repetibilidad del motor:** fijar imagen por hash, opciones, versión del repositorio, dependencias y plataforma; ejecutar varias veces y comparar geometría, atributos y orden, además del hash.
2. **Reproducibilidad entre entornos:** repetir la prueba en sistemas y versiones definidos; registrar diferencias y tolerancias geométricas justificadas.
3. **Estabilidad de la propuesta:** comparar zonas, membresías y pasadas bajo la misma entrada; distinguir IDs diferentes de geometría o secuencia diferentes.
4. **Ahorro de trabajo:** registrar tiempo, número de acciones y correcciones por personas con niveles de experiencia distintos, con y sin herramientas propuestas.
5. **Calidad narrativa:** evaluadores revisan inicio, identidad, continuidad de mano, detalles y remate con criterios acordados; reportar desacuerdos, no fingir que hay una única secuencia artística correcta.
6. **Exportación:** comparar metadatos y fotogramas, probar formatos y reproductores de destino; separar variaciones de codificación de variaciones visibles.
7. **IA generativa:** fijar lo que el proveedor realmente permite fijar, repetir generaciones autorizadas y evaluar variación de sujeto, encuadre y rasgos. Un prompt idéntico no es garantía de imagen idéntica.

## 7. Conclusión

El trabajo combina un motor que mostró repetibilidad en una prueba acotada, herramientas automáticas de clasificación y exportación, y decisiones humanas o asistidas que dieron significado a los trazos. La oportunidad de TrazoStudio consiste en reducir el esfuerzo de esas decisiones sin ocultarlas ni prometer automatización perfecta. Los tres conceptos —automatización, determinismo y calidad artística— deben medirse por separado.
