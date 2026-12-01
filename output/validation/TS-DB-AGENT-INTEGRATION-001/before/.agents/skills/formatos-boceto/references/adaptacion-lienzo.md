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
