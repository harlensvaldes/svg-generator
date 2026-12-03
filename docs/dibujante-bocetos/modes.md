# Contrato candidato de modos — 1.1.0-rc.1

Este contrato integra las capacidades existentes bajo el mandato TS-DB-EVOLVED-CANDIDATE-IMPLEMENTATION-001. No modifica la base 1.0.0, los paquetes aceptados ni contratos históricos. Prevalece en este candidato sobre las instrucciones de concatenación y sobre reglas cromáticas de un modo inactivo. Los requisitos del usuario y limitaciones reales de herramientas siguen prevaleciendo.

| Rama | Tinta y superficies | Representación ocular |
|---|---|---|
| boceto-regions | Trazos #FF00FF; fondo e interiores #FFFFFF; ningún relleno, punto sólido, sombra o textura | Ojos anatómicos representados con contornos; esclerótica, iris y pupila representados como regiones blancas separadas. No inventar anatomía no requerida; no sólidos. Sin ojos si no corresponden al sujeto |
| color-plano | Tinta estructural #FF00FF; un relleno opaco por región; fondo blanco; sin sombras, gradientes ni texturas | Si hay pupila, contorno cerrado magenta y centro oscuro no magenta, sin reflejo añadido; iris distinto de pupila cuando se represente. Esclerótica distinguible, no rellenar el ojo completo como si fuera pupila |
| cel-shading | Tinta estructural #FF00FF; base, sombra y luz por familias cromáticas pertinentes, bordes duros y luz coherente; fondo blanco | Misma distinción ocular de color-plano; el acabado no redefine anatomía ni permite rellenos magenta |
| boceto-mark-v21 | Solo encargo experimental explícitamente autorizado: las marcas compactas enumeradas pueden ser magenta sólido; demás superficies blancas | Elegir puntos para ojos simplificados o pupilas compactas en ojos anatómicos; nunca ambos contratos a la vez. No convertir superficies de coloreado independiente en marcas |

En todos los modos: geometría reconocible, extremidades protegidas, cierres regionales pertinentes, espacio blanco/separación legible, líneas continuas y opacas, sin duplicados ni masas accidentales. Basic: grosor estructural uniforme y detalle esencial. Advanced: contorno grueso, estructura media y detalle fino legible. El diámetro de una marca autorizada no redefine grosor estructural. Fondo vacío, sin sombras proyectadas, texto, símbolos o decoraciones externas salvo requisito explícito resuelto; no añadir accesorios por defecto. Conservar regiones requeridas por el brief y señalar conflictos, no degradarlas silenciosamente.

No usar #FF00FF ni colores confundibles con la tinta como relleno; el agente elige paleta separable y registra cualquier conflicto con colores explícitos del usuario. La proximidad cromática efectiva debe medirse con la configuración real de extracción; no inventar un radio RGB universal. Los bordes entre tonos del cel-shading no son trazos: no dibujarlos en magenta salvo límite estructural real. Pedir RGB exacto no demuestra que se obtenga; medir y conservar desviaciones. Sin requisito explícito vinculante, desviación cromática sola no acredita daño funcional ni conformidad general.

La dirección Doodle V2.1 es artística y está aceptada. El archivo marks-v2.1-experimental.md documenta una excepción técnica que permanece apagada por defecto. La autorización del piloto previo no sigue activa. El wrapper rechaza MARK en modos a color: las marcas magenta sólidas no forman parte del contrato de separación cromática evaluado. No sumar la cláusula de pupila oscura a un boceto monocromo.

## Autorización natural de marcas por encargo

La solicitud explícita del usuario de **pupilas sólidas**, **pupilas puntuales**, **ojos puntuales** o **marcas compactas** constituye autorización suficiente para aplicar la excepción experimental MARK V2.1 exclusivamente a los rasgos solicitados en el encargo actual. No pedir que el usuario conozca esa denominación ni que confirme una autorización técnica adicional. Seleccionar Doodle, delegar la dirección artística o reutilizar un permiso de otro encargo no activa la excepción.

- **Pupila sólida o puntual:** `compact-pupils`; la marca representa la pupila, no todo el ojo. Conservar el contorno ocular y las regiones de esclerótica e iris cuando estén representadas o sean requeridas. No convertir el ojo completo en un punto ni inventar anatomía no solicitada.
- **Ojo puntual:** `dot-eyes`; cada marca representa el ojo completo intencionalmente simplificado. No añadir contorno ocular, iris o pupila separados por defecto.
- **Otras marcas compactas:** limitar la excepción a los rasgos indicados, por ejemplo pecas. Esto no autoriza pupilas, ojos, nariz u otras superficies no solicitadas. Mantener la representación ocular correspondiente al resto del encargo.

El agente extrae y registra la lista concreta de rasgos a partir de la petición; no exige al usuario que la formule como un parámetro técnico. Si «marcas compactas» no identifica su ubicación ni su función y el contexto tampoco lo resuelve, aclarar únicamente qué rasgos desea, sin pedir otra autorización. Una negación, una cita de ejemplo o una pregunta sobre la capacidad no equivalen a solicitar esos rasgos. Un encargo nuevo sin esa solicitud vuelve al contrato ordinario.

La excepción conserva tinta magenta, interiores blancos de las regiones, superficies destinadas a coloreado, variante gráfica y fondo vacío. No permite masas extensas, sombras ni decoración externa. Este criterio interpreta la autorización del contrato de boceto existente: no amplía MARK al modo coloreado. Allí siguen vigentes las pupilas oscuras no magenta y la separación cromática; resolver cualquier conflicto real de modo o de regiones sin pedir una fórmula técnica de autorización.

## Verificación posterior de separación cromática

Reutilizar `validacion-boceto/references/technical-validation.md`: identificar original/hash, versión del motor y opciones efectivas; inspeccionar la API real `svg_generator.engine.convert_image`, `TraceOptions` y `layer="strokes"` antes de usarla. Capturar máscara real mediante interfaz diagnóstica disponible, SVG sin alterar y render compatible. No se distribuye ni reimplementa el motor en este paquete.

Comparar original → máscara → SVG renderizado en contornos, pupilas y límites de tonos: falsos trazos provenientes del relleno, líneas estructurales perdidas, cierres, fusiones y superficies destinadas a color. Registrar paleta y opciones, sin ajustar el motor por sujeto para ocultar fallos. Si hay mapa de regiones disponible, verificar correspondencia con tinta y superficies; no inferir editabilidad solo del número de componentes. Sin máscara real, esa etapa NO VERIFICADA; sin render, SVG NO VERIFICADO; sin prueba funcional, separación cromática NO VERIFICADA. No ejecutar coloreado o animación por inferencia de un resultado estático.

Atribución: ficha equivocada → dirección; obligación perdida/contradictoria → compositor; instrucción correcta incumplida en raster → generador; pérdida original→vector → extracción; dictamen sin evidencia → validación; defecto temporal con fuentes correctas → animación. Sin evidencia suficiente, origen indeterminado. Mantener todos los dictámenes previos.
