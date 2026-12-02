# Operación de organización en Studio

Usa una sesión compatible ya accesible; no presupongas puerto fijo ni cierres el trabajo del usuario. [Herramientas reales](herramientas.md) distingue servicios puros, selección y edición. Abrir un .trazo ya extraído no requiere generar otra vez ni tocar máscara o color.

Antes de editar, recupera el archivo inicial descargado y vincula su documento con la captura vigente; ambos deben referirse al D0 de esta intervención. Si el primer guardado de un proyecto antiguo añade flatColor, conserva también el original recibido y el FAIL de contexto correspondiente, según [entrega](exportacion.md). Las versiones internas y el historial de sesión no sustituyen ese archivo inicial externo.

Elige los controles pertinentes al plan:

- Identifica IDs con inspector/visor; selecciona por lista/lienzo/lazo o llamada explícita a StudioEditor.select(ids). Verifica el lote y su huella antes de asignar metadatos.
- En Zonas y grupos revisa la propuesta existente. Proponer/Recalcular zonas solo si hace falta una nueva propuesta geométrica y el encargo autoriza cambiar organización; no reconoce objetos y puede cambiar metadatos no fijados. Conserva lo anterior y verifica el resultado.
- Crea o asigna zona desde selección, renombra por contenido observado y ordena zonas con arrastre o Alt+flecha. Si retiras todos los miembros, la zona puede quedar vacía: no la confundas con pérdida de trazos.
- Agrupar/Desagrupar reutiliza selecciones, con pertenencias solapadas posibles. Las colecciones calculadas no se convierten en grupos ordenables.
- Cambia Pasada por función visual; verifica las fijaciones. Aplica la política elegida y compara la secuencia efectiva. En Manual usa Subir/Bajar o arrastre. No uses restore ni un historial paralelo para aplicar documentos calculados fuera de la UI.
- Invierte solo si mejora el gesto y se puede registrar con el servicio compartido. Captura antes/después, IDs y evento en orden; undo/redo recuperan el estado real y no se simulan invirtiendo otra vez.
- Usa deshacer ante un error reversible y recaptura después. Una petición interrumpida exige reconciliar lo realmente aplicado antes de repetirla; no presupongas que un clic o un toast certifica éxito.

La limpieza final es **Limpiar vacías**, no Eliminar seleccionados ni la papelera de Microdetalles. Cuando existan vacías, el botón debe retirar solo entidades sin trazos/miembros, conservar todos los IDs y permitir deshacer el conjunto como una acción. Verifica recuentos y contenido. Si no existen, está desactivado; no hace falta crear una entrada vacía.

Para revisar, usa Reproducir, Avance o la Vista previa existente; no exportes una animación nueva. El slider #editor-seek usa 0–1000; la automatización que lo ajuste debe emitir sus eventos input y change, esperar la actualización y comprobar el estado antes de capturar. Ese valor no es un porcentaje del tiempo total de un archivo.

Al cerrar una operación, comprueba cambio real y estado de orden. Ante falta de control, captura incoherente o documento inválido, informa la limitación sin cambiar fuente, máscara, d, ancho, color, lienzo ni capas para resolverla.
