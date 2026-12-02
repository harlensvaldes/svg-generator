# Contrato de inspección · 1

Entrada: referencia al documento real v2 (archivo `.trazo` o captura coherente), pregunta del usuario, referencia visual disponible y datos opcionales del inventario `trazos-inventario` contrato1. Los nombres de archivo del encargo son datos, no rutas privadas fijadas en el skill.

Salida estructurada opcional: [contrato.schema.json](contrato.schema.json). `document.fingerprint` es la huella canónica del documento calculada por el módulo, no el SHA del ZIP. `source` distingue activo/offline y `artifact` localiza la evidencia. `observations` asocia afirmación, IDs reales, procedencia y certeza; las observaciones generales pueden tener `ids: []`. `mixedPaths` identifica las regiones cruzadas y explica el límite. `visualStatus` acredita solo la lectura visual pedida; INDETERMINADO si falta la vista. No es un veredicto artístico ni de integridad.

Comprobar que los IDs citados pertenecen al inventario con esa huella. Si cambia el documento, recapturar las regiones afectadas y actualizar las observaciones; no transportar automáticamente IDs de otra extracción. El esquema comprueba la forma del intercambio, no identifica el sujeto ni certifica que las afirmaciones visuales sean ciertas. Los JSON de la aplicación y del módulo permanecen sin cambios.

La respuesta natural puede ser una nota compacta cuando no se pide JSON; conserva la misma trazabilidad sin duplicar todo el inventario en prosa. Falta de información se expresa en `limitations` y observaciones pendientes. No inventes un PASS para rellenar el formato. [Ejemplo de forma](example.json) sobre un fixture del módulo, sin juicio visual ni producción acreditada.
