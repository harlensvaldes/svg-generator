# Diseño: aplicar automáticamente los colores de referencia

## Objetivo

Al pulsar **Proponer colores**, TrazoStudio debe analizar la referencia y aplicar la transferencia al proyecto sin pedir que el usuario confirme colores o regiones. Elegir la referencia sigue siendo independiente para poder ajustar alineación y barreras antes de iniciar el análisis.

## Enfoques considerados

- **Aplicar al elegir la referencia:** elimina un paso, pero inicia antes de que el usuario pueda ajustar la alineación o dibujar barreras. No elegido.
- **Analizar y aplicar al pulsar Proponer colores:** conserva la preparación actual y convierte esa acción en el inicio de toda la transferencia. Elegido por el usuario.
- **Auto confirmar y conservar el botón Aplicar:** elimina la confirmación por región, pero mantiene un paso explícito innecesario después del análisis.

## Comportamiento

- Toda región editable con un color candidato recibe automáticamente el candidato principal, aunque el análisis la marque con baja confianza.
- Una región sin color candidato o sin píxeles editables conserva el original.
- La revisión y la corrección manual pueden seguir disponibles como acciones opcionales; no bloquean la primera aplicación.
- Los avisos de alineación, cobertura o ambigüedad se conservan como información, sin pedir confirmación.
- Una transferencia correcta se renderiza y queda aplicada al proyecto al terminar el análisis.
- El proyecto solo muestra como aplicada la transferencia correspondiente a su revisión actual; un render anterior no se presenta como éxito si una nueva transferencia falla.
- Las regiones sin píxeles editables conservan el original y no admiten correcciones manuales.

## Límites

No se cambia la segmentación, la referencia elegida, las barreras, la geometría del boceto ni las protecciones de píxeles. La validación de hash de propuesta y la protección de píxeles no editables siguen siendo obligatorias. Este cambio no implica publicar ni sincronizar código.
