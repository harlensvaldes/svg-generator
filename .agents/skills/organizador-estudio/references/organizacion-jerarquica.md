# Organización semántica jerárquica · candidata 2.1.0-rc.1

## Del propósito a recorridos verificables

La unidad de decisión es la relación visible que el dibujo necesita construir.
Comprender la escena precede a partirla; partirla no sustituye comprender cada parte.
La jerarquía pertenece al razonamiento y a la nota de trabajo. Zonas primarias y
grupos siguen planos, sin padres/hijos nuevos, y `strokes[]` conserva una sola
entrada por ID. No simules anidamiento con estructuras o APIs inexistentes.

| Nivel | Decisión verificable | Herramientas existentes |
| --- | --- | --- |
| Global | Elementos, relaciones, foco y aparición | Vista completa, referencia, encargo |
| Partición | IDs por elemento, cobertura y conflictos | Inspector, lazo, zoom, query, zonas/grupos |
| Individual | Estructuras, IDs, soportes y orden de construcción | Selección/aislamiento y vistas enfocadas |
| Local | Secuencia y sentido del gesto por estructura | Extremos/dirección, permute, reverseStrokes acreditado |
| Acabado | Estrategia preservada y dictámenes separados | Skills de acabado/validación y reproducción existentes |

## Partir sin multiplicar entidades

Cada path de la partición primaria tiene una pertenencia principal o una excepción
explícita. Comprueba unión de IDs frente al documento vigente y diferencias: omitidos,
desconocidos, duplicados incompatibles o asignaciones que contradicen la lectura.
Los grupos pueden solaparse legítimamente y un path mixto puede relacionarse con
varias estructuras de la nota; eso no autoriza duplicarlo en la secuencia final.
La cobertura solo demuestra pertenencia, no construcción natural.

Reutiliza zonas/grupos útiles. Una estructura interna puede existir solo en la nota
con sus IDs verificados, sin nueva zona o grupo. Elige lazo/zoom para relaciones
visuales y consultas colectivas para atributos conocidos; no infieras semántica
solo por longitud, grosor, índices, cajas o nombres automáticos. No hace falta
inspeccionar individualmente todos los recorridos si la pertenencia y función
pueden observarse por conjunto. Revisa las excepciones con foco.

## Construir cada elemento

Para cada elemento global decide qué partes explican su identidad y acción, qué
soporte requiere un detalle y cuál es el gesto de cierre. Registra estructuras
relevantes con sus IDs reales y una dependencia o razón de orden. Si no existen
partes útiles diferenciables, documenta esa sencillez y conserva un solo nivel.

- **Personaje:** el gesto puede empezar por cabeza, mano, postura, accesorio u otro
  foco. Examina expresión, cuerpo, extremidades, ropa y detalles que de verdad
  intervengan. Cabeza→cuerpo→extremidades es una opción, no una plantilla obligatoria.
- **Objeto/escenario:** relaciona estructura portante y componentes funcionales;
  no conviertas una pieza significativa pequeña en un remate tardío por su tamaño.
- **Texto:** conserva el sentido de lectura del encargo, líneas, palabras y glifos
  observados. Vincula puntos, acentos y segmentos desconectados a su letra/palabra;
  decide su remate sin ordenarlos globalmente por distancia ni tratarlos como ruido.
  Relaciona un rótulo con su sujeto; no impongas que todos los textos vayan al final.
- **Path mixto:** inspecciónalo completo, incluidos sus extremos. Elige una etapa
  justificable para todo su contenido y declara la mezcla. Asignación, pasada y
  grupos no cortan ni separan temporalmente regiones del mismo recorrido.

## Resolver continuidad local antes de continuidad global

Dentro de cada estructura, escoge órdenes y sentidos por gesto y dependencia.
Entre alternativas válidas reduce desplazamientos; conserva dirección si una
inversión no puede acreditarse con el servicio existente. Une las estructuras del
elemento y luego revisa las transiciones globales. No ejecutes una minimización
global que deshaga la construcción individual ya decidida.

Conserva bloques semánticos cuando favorezcan la lectura. Una interacción entre
personajes o un retorno puede exigir intercalar elementos: explica qué relación
lo justifica y revisa esa transición. No basta alegar cercanía. Usa una permutación
completa cuando el orden esté resuelto; los nombres/listas de grupos no lo ejecutan.
Simula, aplica con tokens vigentes y conserva recibos según operacion-studio.md.

## Cierre proporcional y evidencia

La nota mínima enlaza cada elemento con estructuras/IDs, dependencias, secuencias
locales, transición global y observación pertinente. Puede integrarse en `decisions`
sin nuevos campos ni otro esquema. Una tabla larga no sustituye observar el dibujo.
Valida cobertura e integridad con los servicios existentes; comprueba en reproducción
el soporte de rasgos, acción, lectura de texto y cambios de elemento. Los eventos
seleccionados ayudan a detectar problemas; no certifican observación continua.
Si el encargo exige naturalidad de toda la reproducción, exige evidencia temporal
completa; con solo capturas o medidas deja ese alcance INDETERMINADO.

El acabado micro, cuando proceda y esté autorizado, mantiene estas dependencias,
bloques y remates dentro de su presupuesto propio; cero cambios sigue siendo válido.
Después revisa solo relaciones afectadas y guarda/reabre cuando corresponda.
No certifiques mejora artística, ahorro ni naturalidad por menos recorridos, menor
distancia, cobertura completa, plan redactado o PASS técnico.
