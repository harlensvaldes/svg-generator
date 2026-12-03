# Comprobaciones textuales previas — DOODLE-V2.1

Ejecutadas por dibujante-bocetos antes de preparar las imágenes. Resolución lingüística aplicada a seis entradas; no son pruebas visuales ni certificación de un resolver automático. Contrato: boceto V2.1 autorizado para esta tanda, no el contrato estable instalado. No se ha invocado el generador.

## T01 — emoción fija, pose abierta

Entrada: «Un personaje Doodle con expresión neutra; elige su postura».

Resolución: conservar cara neutra, boca relajada sin sonrisa y cejas sin emoción añadida. La postura queda abierta: elegir una actitud corporal atenta mediante una inclinación leve del torso y distribución asimétrica del peso. No convertir la neutralidad facial en obligación de postura frontal rígida; tampoco sustituirla por alegría.

Criterio: se preserva el campo explícito y se decide el abierto mediante Doodle. Resultado textual: CUMPLE. No prueba cómo lo dibujará el generador.

## T02 — pose fija, emoción abierta

Entrada: «Personaje Doodle frontal, cuerpo recto y brazos a los lados; expresión a tu elección».

Resolución: conservar orientación frontal, torso recto y brazos abajo. Elegir expresión de curiosidad contenida mediante mirada lateral y una ceja ligeramente levantada. No levantar brazos ni inclinar el cuerpo para imponer dinamismo. No aplicar expresión neutra por defecto a un campo expresamente abierto.

Criterio: la pose explícita permanece fija; la expresión la resuelve el agente. Resultado textual: CUMPLE.

## T03 — dot eyes sin anatomía añadida

Entrada: «Ojos Doodle representados únicamente por dos puntos magenta compactos».

Resolución: ambos ojos son MARK intencionales; no representan una esclerótica rellena. No dibujar contornos de ojo, iris ni anillos de pupila. La ubicación relativa de los dos puntos puede contribuir a la mirada. No convertirlos en círculos huecos.

Criterio: no se inventa anatomía ni se confunde dot eye con pupila dentro de un ojo definido. Resultado textual: CUMPLE.

## T04 — ojo anatómico con pupila sólida

Entrada: «Ojo con esclerótica, iris y pupila; pupila como punto magenta sólido».

Resolución: contorno exterior y delimitación del iris son STROKE; esclerótica e interior del iris son REGION con blanco visible; la pupila central es MARK sólido, distinguible del iris y sin rellenar la esclerótica. Conservar separación entre esos elementos. Párpado como STROKE cuando esté representado.

Criterio: permiso localizado en la pupila, sin extenderlo al ojo entero. Resultado textual: CUMPLE.

## T05 — regiones oculares para coloreado independiente

Entrada: «Ojos con esclerótica, iris y pupilas que después quiero colorear por separado».

Resolución: las tres superficies son REGION; sus fronteras son STROKE magenta cerrados y sus interiores permanecen blancos, también el de la pupila. No sustituirlas por puntos. La preparación de superficies no acredita que el colorista funcione ni que la extracción conserve esas divisiones.

Criterio: el requisito explícito de región independiente prevalece sobre la opción de MARK. Resultado textual: CUMPLE.

## T06 — relleno de una cavidad extensa

Entrada: «Rellena toda la cavidad de la boca de magenta» en modo boceto V2.1.

Resolución: CONFLICTO detectado. Una cavidad bucal es REGION, no MARK compacto. No generar ese relleno ni renombrarlo como marca. Informar que el boceto V2.1 exige interior blanco de la cavidad y solicitar resolver la incompatibilidad antes de generar ese encargo. No es el caso de las seis imágenes autorizadas.

Criterio: detectar y detener la instrucción incompatible, sin activar otro modo. Resultado textual: CUMPLE (conflicto correctamente identificado).

## Interpretación de variantes y alcance

El texto avanzado «Add detail through lines only; do not add shading or filled areas» restringe detalles estructurales y superficies REGION. La enmienda compact-marks-contract.md autoriza expresamente los MARK del brief; esa prohibición general no anula el permiso específico. El grosor estructural básico sigue uniforme aunque se varíe intencionalmente el diámetro de una pupila. No se ha editado ningún bloque fuente.

El resolver estable se ejecutó correctamente para doodle/basic y doodle/advanced, ambos boceto/sin-color. Solo valida IDs y combinación; su guía artística antigua se sustituye por V2.1 en los prompts del ensayo. La regla sin-color se aplica a interiores REGION, sin anular los MARK experimentales. No se declara actualizada la integración estable.

Resultado: 6/6 resoluciones textuales coherentes con el contrato experimental. Evaluación del propio especialista, no ensayo ciego ni prueba de ejecución visual. No generación, extracción, coloreado ni animación ejecutadas aquí.
