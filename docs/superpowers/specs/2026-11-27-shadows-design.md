# Sombreado opcional para VideoScribe

## Peticion y alcance

El usuario acepta probar el relieve aproximado propuesto, aporta `Designer.png`
y pide que las sombras sean independientes del dibujo, activadas con `--shadows`.
Implementar una primera version geometrica y experimental en el motor Python.

Sin la opcion, el SVG debe conservar exactamente sus bytes anteriores. Con ella,
los caminos `stroke-*` deben conservar geometria, grosor, color y orden. Se agregan
despues caminos `shadow-*`, todos con `fill="none"`, color explicito y ancho positivo.
El resultado contiene todos los caminos; las sombras tambien se devuelven por separado.

Ampliacion solicitada: `--shadows-only` y `TraceOptions(shadows_only=True)` activan
el sombreado y exportan exclusivamente los caminos `shadow-*`, en un lienzo del
mismo tamano y fondo transparente. Si se combinan ambos flags, prevalece la salida
de solo sombras. Los controles de sombras se conservan; no se trazan ni exportan
contornos. Si no hay zonas sombreables o la intensidad es cero, el SVG queda vacio.
Los contadores y las distancias del informe describen los caminos exportados.

## Enfoques

- Relieve geometrico por regiones: local, reproducible y sin nuevos modelos o
  servicios. Es el enfoque propuesto en la conversacion y elegido para esta prueba.
- Estimacion mediante un modelo entrenado: puede aportar significado y profundidad,
  pero exige pesos, recursos y validacion propia; queda para otra etapa.
- Desplazar contornos: barato, pero no produce volumen interior coherente; descartado.

## Diseno

Nuevo modulo `svg_generator/shadows.py`: identifica regiones interiores cerradas,
excluye regiones que tocan el borde y detalles demasiado pequenos, estima un relieve
convexo a partir de distancias interiores y calcula iluminacion difusa direccional.
Las regiones se procesan por separado y a resolucion acotada para limitar memoria.
La mascara original no se modifica. No se interpreta semanticamente el soldado.

El sombreado se convierte a rayado diagonal ordenado por barrido, recortado dentro
de la region y separado de toda la tinta original. Se limita la cantidad de caminos
y se informa si se alcanza el limite. No se ordenan conjuntamente dibujo y sombras.

`TraceOptions` agrega `shadows=False`, `shadow_color='#333333'`,
`shadow_spacing=6.0` pixeles de origen, `shadow_strength=0.65`,
`shadow_light_angle=225.0` grados (0=derecha, 90=abajo) y
`shadow_light_elevation=45.0` grados sobre el plano. Validar tipos, finitud,
color, espaciado positivo, intensidad [0,1] y elevacion (0,90].
CLI equivalente con prefijo `--shadow-`. Las opciones del dibujo no cambian
la geometria del rayado. Una intensidad cero no produce sombras.

Mantener Python 3.12 y las dependencias ya instaladas: numpy, scipy y scikit-image.
No instalar nada. Registrar algoritmo, regiones, caminos, limites y advertencias
en el informe. La estimacion es convexa, no determina huecos ni profundidad real.
Las sombras proyectadas al suelo y la reconstruccion semantica quedan pendientes.

## Referencia de estilo recibida durante la implementacion

El usuario aporta `sombreado.png` y expresa preferencia por ese rayado. Adoptar
lineas finas oscuras ascendentes de izquierda a derecha, sombras concentradas
y superficies iluminadas blancas. Descartar el color azul grisaceo del primer
prototipo. La referencia incluye sombras de contacto y suelo; esta etapa prueba
el rayado de volumen interior y no afirma reproducir esas sombras proyectadas.

## Validacion

- Repeticion exacta y regresion del SVG sin sombras.
- Igualdad exacta de los trazos de dibujo al activar sombras o cambiar la luz.
- En una figura circular, cambiar la luz invierte el lado sombreado.
- Los trazos no salen al fondo ni atraviesan tinta; segmentos rectos impiden
  que una curva suavizada abandone el recorte.
- Figuras abiertas, diminutas y al borde: comportamiento conservador y advertencias.
- CLI real, parametros invalidos y suite existente.
- Generar y renderizar `Designer.png`: original, motor sin sombras y con sombras.
  Conservar SVG, comparacion e informe. VideoScribe requiere prueba real del usuario.
