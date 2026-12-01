===== SKILL.md =====
---
name: formatos-boceto
description: Use when resolving canvas geometry, aspect ratio, orientation, dimensions, framing or safety margins for raster sketches.
---

# Formatos de boceto

Resuelve lienzo y composición espacial a partir de la interpretación del agente.
No decide sujeto, estilo, pose, expresión, variantes ni aprobación del boceto.

## Entrada
Recibe formato y dimensiones solicitados, encuadre, geometría descrita por el
agente, extremos protegidos y cortes intencionales. Cuando exista una imagen,
recibe su identificación y las dimensiones medidas disponibles.

## Resolver
Lee [formatos y composición](references/formatos-y-composicion.md).
Prioriza la petición explícita y el destino indicado. Selecciona automáticamente
solo por delegación del usuario; en otro caso, sin formato indicado, usa 1:1.
Distingue formato solicitado, capacidades nativas confirmadas del generador,
formato obtenido y formato de entrega. Una instrucción de prompt no demuestra
soporte nativo. Declara contradicciones y limitaciones sin resolverlas mediante
redondeos o cambios silenciosos.

Protege los extremos exigidos por el encuadre, incluidos accesorios. Distingue
bordes protegidos y cortes intencionales. Los márgenes exteriores del 5 % y la
separación del 3 % son objetivos experimentales, no umbrales de aprobación.

## Adaptación condicionada
Conserva siempre el original. Si procede estudiar un derivado, lee
[adaptación del lienzo](references/adaptacion-lienzo.md).
Comprueba que exista una herramienta ejecutable que implemente y verifique la
operación. Disponer de primitivas de imagen no equivale a disponer de un adaptador.
Sin esa herramienta, entrega la propuesta geométrica y declara la operación no
ejecutada. Este skill no incluye un adaptador ni exige una instalación externa
para resolver formatos y composición.

## Salida
Registra formato solicitado, capacidades confirmadas y su fuente, dimensiones
obtenidas y de entrega, encuadre, bordes protegidos, márgenes objetivo y medidos,
y limitaciones. Usa «desconocido» o «no medido» cuando falte evidencia.
Para un derivado, añade original padre, hashes, operaciones, transformación y
resultado comprobado de conservación. No declares una verificación no ejecutada.

Producción y diagnóstico tienen la misma exigencia de calidad y comprobaciones;
solo cambia el detalle documental. La interpretación artística, las variantes,
la política de evaluación y el coloreado son responsabilidades externas.


===== references/formatos-y-composicion.md =====
# Formatos y composición

## Catálogo geométrico
| Relación | Orientación | Ejemplo aritmético en píxeles |
| --- | --- | --- |
| 1:1 | Cuadrada | 1200 × 1200 |
| 16:9 | Horizontal | 1600 × 900 |
| 9:16 | Vertical | 900 × 1600 |
| 4:3 | Horizontal | 1600 × 1200 |
| 3:4 | Vertical | 1200 × 1600 |
| 4:5 | Vertical | 1200 × 1500 |
| 3:2 | Horizontal | 1500 × 1000 |
| 2:3 | Vertical | 1000 × 1500 |
| 21:9 | Horizontal panorámica | 2100 × 900 |
| Personalizado | Según proporción | Enteros positivos compatibles |

Los ejemplos no son resoluciones predeterminadas ni capacidades del proveedor.
Conserva la etiqueta solicitada y una fracción reducida para calcular: 21:9
equivale a 7:3. Rechaza como especificación numérica valores nulos, negativos,
no finitos o dimensiones no enteras; solicita aclaración sin generar sustitutos.

## Prioridad de selección
1. Petición explícita de formato y dimensiones.
2. Destino explícito compatible con la petición.
3. Selección automática delegada por el usuario.
4. Sin lo anterior, predeterminado 1:1.

Si petición, destino u orientación se contradicen, expón el conflicto.
No cambies de formato solo por inferir la naturaleza del sujeto.
En selección delegada considera inicialmente: geometría compacta → 1:1;
vertical → 3:4; horizontal → 4:3. Justifica formatos más extremos mediante la
extensión espacial y el destino. Son preferencias pendientes de evaluación.

## Dimensiones y generador
Distingue solicitado, capacidades nativas confirmadas, obtenido y entrega.
Registra la fuente de las capacidades confirmadas; si no existe, son desconocidas.
No traslades capacidades de otro proveedor, interfaz o modo de ejecución.
Un prompt que pide un formato no confirma que se haya seleccionado un modo nativo.

Para ancho W, alto H y relación p:q, la coherencia exacta exige W*q = H*p.
Si solo hay dimensiones, su cociente define la relación. Si solo hay proporción,
no inventes una resolución obligatoria. Deduce una dimensión únicamente cuando
la otra y la proporción produzcan un entero exacto.
Mide la salida realmente obtenida cuando haya herramienta; no la deduzcas del
prompt. Registra desajustes y devuelve la limitación al agente.

## Encuadre
El agente aporta el contenido y los límites artísticos. El skill dispone ese
contenido y distingue bordes protegidos de cortes intencionales del encuadre.

| Caso | Regla espacial |
| --- | --- |
| Sujeto vertical | Proteger cabeza, pies y extremos superiores/inferiores requeridos |
| Sujeto horizontal | Proteger ambos extremos y apéndices laterales |
| Objeto compacto | Considerar su extensión completa y una colocación equilibrada |
| Cuerpo completo | Incluir todos los extremos requeridos por el agente |
| Busto o retrato | Proteger cabeza y accesorios; registrar el corte inferior deliberado |
| Plano americano | Usar el límite inferior resuelto por el agente |
| Primer plano | Identificar las partes que pueden quedar fuera de campo |
| Accesorios sobresalientes | Usar la unión espacial del sujeto y sus accesorios |
| Varios sujetos | Tratar el grupo conjuntamente y conservar separaciones intencionales |

No deduzcas el número de sujetos mediante componentes conectados de una máscara.
Un encuadre parcial previsto al dibujar no autoriza a recortar tinta ya generada.

## Márgenes experimentales
Objetivo inicial exterior por borde protegido: 5 % de W en izquierda/derecha y
5 % de H en superior/inferior. Separación inicial entre sujetos que deban verse
independientes: 3 % del lado menor del lienzo. Para expresarlos en píxeles
enteros usa redondeo hacia arriba y conserva también el objetivo porcentual.

Son objetivos compositivos experimentales, no umbrales de aprobación validados.
En un borde con corte intencional no exijas margen de cuerpo completo.
Incluye accesorios dentro de la envolvente protegida y registra excepciones
solicitadas por el usuario sin presentarlas como validación técnica.

Registra objetivo y medida real por separado, con dimensiones de referencia.
Una caja de máscara ayuda a medir, pero puede omitir tinta tenue y no sustituye
la inspección. Sin herramientas o medidas fiables, el margen real es «no medido».
La evaluación posterior debe estudiar extremos, ocupación, espacio vacío y
resultado de extracción en muestras variadas. La política de dictamen es externa.


===== references/adaptacion-lienzo.md =====
# Adaptación conservadora del lienzo

## Disponibilidad y alcance
El skill puede proponer geometría sin herramientas externas. Para operar sobre
un archivo debe existir una herramienta ejecutable que implemente la operación
y permita comprobar conservación de píxeles. Verifica sus capacidades y permisos.
No basta con que haya una biblioteca de imagen o primitivas de copia y recorte.
Este paquete no incluye un adaptador; sin herramienta, declara «no ejecutado».

Perfil inicial: RGB y RGBA con alfa completamente opaco. Si el modo no está
soportado, declara la limitación. No conviertas modos ni aplanes transparencia.
Respeta los límites comprobados de las herramientas conectadas; no inventes
límites del proveedor ni los supongas iguales entre entornos.

## Operaciones admisibles sobre derivados
- Ampliación: añadir blanco exacto opaco y copiar el raster sin interpolación.
- Traslación: desplazamientos enteros, sin pérdida de píxeles no blancos.
- Recorte: retirar solo franjas demostradas como blanco exacto opaco.

Escalado proporcional fuera del alcance inicial, incluso con vecino más próximo.
Deformación y recorte de tinta prohibidos. No corregir dibujo, color o continuidad.
El original permanece inmutable; cada adaptación produce un PNG derivado nuevo.

No uses la máscara de tinta como única prueba de seguridad del recorte:
ausencia de detección no equivale a blanco. Casi blanco y antialiasing no son
blanco eliminable. Para RGB exige (255,255,255); para RGBA exige además alfa 255.
Si la traslación deja franjas de origen fuera del destino, aplica la misma
comprobación de blanco a todo lo descartado; en otro caso no es admisible.

## Geometría
Usa rectángulos semiabiertos y desplazamientos enteros. Registra:

```text
x_entrega = x_original - x_recorte + desplazamiento_x
y_entrega = y_original - y_recorte + desplazamiento_y
```

Con relación p:q reducida y dimensiones libres, estudiar W=p*k, H=q*k con k
entero positivo. Busca un lienzo que contenga la región conservada y permita
la colocación prevista, respetando los límites disponibles. Ampliar no garantiza
una ocupación conveniente: registra el espacio vacío y la limitación compositiva.
Con dimensiones fijas incompatibles, devuelve la limitación al agente; no
escales para forzar el encaje ni cambies la petición silenciosamente.

El centrado es geométrico sobre una envolvente documentada. Los ajustes ópticos
corresponden al agente. Si el centro exige medio píxel, usa un desplazamiento
entero y registra la asimetría residual; no interpoles.

## Comprobaciones necesarias
Antes de operar: verificar identidad, hash, dimensiones y modo del original;
resolver destino, rectángulo conservado y transformación; comprobar capacidades.
Después:
1. Verificar que el original conserva su hash.
2. Comparar exactamente los arrays de la región conservada y su copia en destino.
3. Comprobar todos los píxeles descartados, si existen, como blanco autorizado.
4. Comprobar que los píxeles añadidos son blanco exacto opaco.
5. Verificar dimensiones de entrega y registrar cualquier discrepancia.

No declarar conservación verificada cuando estas comprobaciones no se ejecuten.
El hash del derivado identifica el nuevo archivo; no demuestra por sí solo
conservación de tinta. La codificación del PNG derivado puede diferir sin que
eso autorice a cambiar los valores de sus píxeles conservados.

## Evidencia mínima
Identificador del original y hash; derivado y hash; dimensiones antes/después;
operaciones en orden; rectángulo conservado y desplazamiento; herramienta y
versión disponibles; resultado de las comprobaciones y limitaciones.
Usa un nombre nuevo identificable, por ejemplo `boceto-lienzo-01.png`, sin
sobrescribir archivos. Registra «propuesto» o «no ejecutado» cuando corresponda.

Producción y diagnóstico requieren esta misma evidencia mínima; diagnóstico
puede añadir comparaciones extensas. La conservación raster no certifica calidad
de extracción. Un derivado tiene identidad propia y no hereda automáticamente
el dictamen del original; su evaluación corresponde al consumidor.
