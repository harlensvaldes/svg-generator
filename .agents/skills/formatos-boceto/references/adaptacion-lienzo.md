# Adaptación conservadora del lienzo

## Disponibilidad y alcance
El skill incluye `scripts/canvas_adapter.py` para ampliar un PNG con blanco opaco y verificar la copia; requiere Python y Pillow. Invoca `python scripts/canvas_adapter.py origen.png derivado-nuevo.png p q --max-pixels N`, con N entero positivo fijado según los recursos disponibles. El límite se comprueba antes de reservar el lienzo de salida; si se supera, no genera derivado. Si falta capacidad, declara «no ejecutado».

Perfil inicial del adaptador: PNG de una imagen RGB o RGBA con alfa completamente opaco, sin orientación no trivial ni metadatos de transparencia o gestión cromática. Si el modo no está soportado, declara la limitación. No convierte modos ni aplana transparencia; no garantiza otros metadatos.
Respeta los límites comprobados de las herramientas conectadas; no inventes
límites del proveedor ni los supongas iguales entre entornos.
Este adaptador fija la proporción del lienzo de trabajo; no escala. La resolución final de
publicación se trata como una operación posterior sobre un derivado, nunca como modificación del
original (véase [formatos de publicación](publication-formats.md)). `resolve_format.py resolve --image`
llama a este adaptador sin duplicar su algoritmo.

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
