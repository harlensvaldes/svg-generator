---
name: formatos-boceto
description: Use when resolving canvas geometry, aspect ratio, orientation, dimensions, framing or safety margins for raster sketches.
metadata:
  version: "0.2.0-rc.1"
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
Para ampliar a proporción exacta, usa si está disponible [el adaptador](scripts/canvas_adapter.py) con presupuesto explícito de píxeles y el procedimiento de la referencia. Requiere Python y Pillow; sin ellos o ante entradas no soportadas, entrega la propuesta geométrica y declara la operación no ejecutada. Nunca sobrescribas el original.

## Salida
Registra formato solicitado, capacidades confirmadas y su fuente, dimensiones
obtenidas y de entrega, encuadre, bordes protegidos, márgenes objetivo y medidos,
y limitaciones. Usa «desconocido» o «no medido» cuando falte evidencia.
Para un derivado, añade original padre, hashes, operaciones, transformación y
resultado comprobado de conservación. No declares una verificación no ejecutada.

Producción y diagnóstico tienen la misma exigencia de calidad y comprobaciones;
solo cambia el detalle documental. La interpretación artística, las variantes,
la política de evaluación y el coloreado son responsabilidades externas.
