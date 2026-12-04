# Persistencia de proyectos

TS-PROJECT-PERSISTENCE-INTEGRITY-001. El formato `.trazo` continúa en versión 1. No se introduce una migración ni se modifica el validador de integridad.

- **Datos recibidos:** se conserva una copia del proyecto abierto y de sus opciones literales. Los campos JSON desconocidos compatibles de raíz, opciones y envoltorios source/ui/layers/editor/colorEditor se conservan al guardar, superponiendo los valores conocidos vigentes.
- **Ejecución:** `effectiveProjectOptions` añade a una vista nueva los defaults de compatibilidad. Validar o hidratar controles no escribe esos defaults en el proyecto ni en las versiones guardadas. Un valor presente inválido, incluido null, sigue siendo inválido.
- **Edición:** se guardan las opciones originales más las elecciones explícitas input/change y los cambios efectivos de controles realizados por presets u otros controles existentes. Elegir explícitamente el valor por defecto puede materializarlo. Los eventos de restauración no son ediciones.
- **Serialización:** una opción ausente e intacta permanece ausente; una opción existente e intacta conserva su valor literal, aunque el DOM represente de otra forma una cadena numérica válida. Un default ya persistido es un dato legítimo y no se elimina.
- **Proyecto nuevo:** guarda su configuración inicial completa. Cambiar realmente de imagen reinicia la procedencia; una validación rechazada no instala la base del proyecto rechazado.
- **Versiones internas:** la hidratación usa los mismos defaults efectivos y sustituye la fuente literal de opciones por la versión elegida. Las firmas funcionales usan controles efectivos, separadas de las opciones serializadas.
- **Migraciones y normalizaciones:** una futura migración persistente exige un contrato identificable, finalidad y verificación. Ni utilizar un default ni cambiar espacios/orden de claves JSON autoriza modificar datos protegidos. Esta corrección no altera reglas para hacer pasar un resultado esperado.

No se prometen equivalencias para formatos o extensiones que la validación rechaza. Los límites preexistentes de firmas de generación antiguas y de extensiones de color al activar una versión diferente se distinguen en el [informe de la corrección](closures/TS-PROJECT-PERSISTENCE-INTEGRITY-001/RESULTS.md); no se borran datos históricos para ocultarlos.

## Modalidad de microtrazos

`options['animation-microstrokes']` admite `draw` o `reveal`. Su ausencia histórica
se ejecuta como `draw` y permanece ausente al cargar/guardar sin selección
explícita, también en las opciones de versiones. Seleccionar explícitamente
`draw` o `reveal` materializa únicamente esa opción mediante el seguimiento de
configuración existente; marca el proyecto para guardar y no crea historial
geométrico ni altera la firma de opciones de extracción. Los valores presentes
inválidos, incluido `null`, se rechazan. No cambia la versión del formato.

Al crear un proyecto desde una imagen nueva se utiliza `reveal`, salvo que la
preferencia general **Animación en proyectos nuevos** indique `draw`. Esta
preferencia usa el almacenamiento local del navegador (`trazostudio.playback.v1`),
como las preferencias existentes de interfaz, y no pertenece al archivo.
Cambiarla no modifica el proyecto actual. La carga histórica sin propiedad usa
siempre `draw`, independientemente de esta preferencia. Una elección explícita
guardada siempre prevalece. Si el almacenamiento está bloqueado, la preferencia
explícita dura durante la sesión; sin preferencia válida, los nuevos usan `reveal`.
