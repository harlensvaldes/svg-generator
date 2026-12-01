# Propuesta de aceptación orientada al producto

FUNCTIONAL-QUALITY-REVIEW-001 · Estado: propuesta pendiente de aprobación del Owner. No aplicada para aprobar retrospectivamente las 22 imágenes ni sus SVG. C0, C1, sus rúbricas y el INCONCLUSO del piloto permanecen intactos.

## 1. Declarar la finalidad antes de evaluar

El evaluador debe registrar el producto, su destinatario, tamaño de uso, estilo requerido, rasgos esenciales y funciones que se prometen. Esta revisión observa un SVG de línea terminado y su render estático. El coloreado y la animación son finalidades adicionales que necesitan evidencia propia.

| Perfil solicitado | Pregunta de aceptación futura | Evidencia necesaria |
|---|---|---|
| S — Ilustración SVG estática | ¿El SVG representa de forma legible y artísticamente coherente el sujeto, pose, expresión y detalles requeridos en el tamaño de uso acordado? | SVG íntegro, render en visor identificado, inspección completa y de rasgos esenciales a tamaño de uso; comparación con original si debe conservarlo |
| C — Superficies para coloreado | ¿Las superficies que se pidió colorear son independientes y alcanzables, y se conserva la tinta protegida? | Intención de coloreado por región, etiquetas/áreas y permisos; prueba real del flujo de aplicación/exportación de color si se promete funcionamiento completo |
| A — Dibujo animado | ¿El archivo se importa y se dibuja con secuencia, duración y resultado aceptables en el destino? | Aplicación/versión y configuración identificadas; importación y reproducción reales. Los paths y su orden solo permiten formular riesgos antes de reproducir |

Se pueden solicitar S, S+C, S+A o S+C+A. Un perfil adicional no probado se registra como NO VERIFICADO; no se transforma en un fallo estético demostrado del render. Si ese perfil es requisito obligatorio de entrega, su ausencia de verificación impide afirmar que se ha cumplido. El Owner debe fijar esos perfiles antes de la futura evaluación.

No se adopta 512 px como tamaño universal: fue una vista de inspección del piloto. Un icono, una impresión o una animación proyectada pueden exigir otra escala. El juicio artístico depende del brief y del destinatario; no se pretende demostrarlo con un umbral de píxeles.

## 2. Separar hechos, conformidad y consecuencias

Por incidencia se registran: localización y archivo; instrucción histórica o actual afectada; hecho confirmado, disputado o indeterminado; origen anterior a máscara o alteración posterior; consecuencia observada por perfil; evidencia; gravedad propuesta; hipótesis y comprobación pendiente.

La conformidad con un contrato de entrada y la utilidad del SVG final se informan en campos distintos. Una pupila sólida puede incumplir el contrato de entrada y seguir siendo una marca legible; una región blanca puede cumplir la intención del boceto y perder su separación en la reconstrucción. Ninguno de esos hechos se resuelve por el número de paths o por un XML válido.

Una misma incidencia física puede incumplir varias instrucciones. Se conserva la trazabilidad de cada instrucción sin contabilizarla varias veces como daño. La falta de un rasgo de la lista contractual se distingue de una pérdida material de identidad o expresión en una ilustración estilizada; el brief puede exigir explícitamente ese detalle anatómico y cambiar su importancia.

## 3. Clasificación propuesta de defectos

| Clase | Definición operativa propuesta | Evidencia mínima y cautela |
|---|---|---|
| CRÍTICO | Impide usar el producto para una finalidad declarada obligatoria | Ejemplo: SVG no renderizable, sujeto/acción esencial irreconocible, pérdida general de contenido, o fallo de una función indispensable demostrado. Se identifica qué uso queda impedido; no basta incumplir una instrucción |
| MAYOR | Deterioro significativo de calidad o funcionalidad en un perfil requerido | Ejemplo: expresión esencial alterada, rasgo importante ilegible a tamaño de uso, fusión que impide separar dos regiones que deben recibir colores distintos. Se muestra la consecuencia, su extensión y por qué importa al brief |
| MENOR | Desviación localizada con efecto pequeño observado | Ejemplo: abultamiento o unión irregular que conserva la lectura del rasgo. La observación debe indicar la escala y no ocultar una consecuencia mayor en otro perfil |
| NORMATIVO | Instrucción incumplida sin perjuicio funcional significativo demostrado en el ámbito inspeccionado | Ejemplo: anchura básica no uniforme con un SVG legible y coherente cuando la uniformidad no es un requisito artístico esencial del destinatario. No significa ausencia de todo riesgo ni autoriza incumplir el contrato |
| INDETERMINADO | Evidencia insuficiente para confirmar el defecto o su impacto | Ejemplo: pupila parcialmente oculta, intención línea/banda ambigua, o comportamiento animado sin reproducción. Se especifica qué falta comprobar; no cuenta como aprobación ni se convierte automáticamente en CRÍTICO |

La gravedad se asigna por perfil. Un punto de tinta puede ser NORMATIVO para S y MAYOR para C si se exige recolorear su interior. Una comunicación lengua-cavidad puede ser MENOR para S y MAYOR para C cuando deben recibir colores diferentes. A permanece INDETERMINADO hasta la prueba pertinente. Estos son ejemplos de razonamiento, no nuevos dictámenes aplicados al piloto.

## 4. Criterios propuestos por perfil

### S — Forma final y calidad visual

1. El archivo se abre y representa completo en el visor identificado. Geometría válida y recursos necesarios disponibles; sin desapariciones, recortes ni contenidos ajenos que impidan el uso.
2. Se conservan el sujeto, pose, expresión, proporciones y extremos declarados esenciales. Si hay una comparación de fidelidad con original, se observan rasgos concretos además de la silueta global.
3. La lectura de rostro, manos/patas, accesorios y regiones relevantes se mantiene a tamaño de uso. La ampliación sirve para diagnosticar; una diferencia visible solo con gran aumento no recibe automáticamente gravedad alta.
4. El grosor, densidad y simplificación son coherentes con el brief artístico. Uniformidad o jerarquía se exigen como requisitos de estilo cuando se hayan acordado, sin presumir que una proporción numérica sea necesaria para el motor.
5. Se registra la fidelidad local de los acentos sólidos y huecos. Una marca no debe perder su función expresiva ni convertirse en otro rasgo. El color magenta exacto del boceto se informa como condición de entrada; el render negro final se juzga según la salida solicitada.

### C — Regiones y protección

1. Se enumera antes qué superficies requieren coloreado independiente. Un MARK deliberadamente no coloreable no se somete a una exigencia de hueco que el producto no solicita.
2. Se comprueba cada región requerida con localización/área y conectividad. El total de etiquetas, una región de un píxel o el cierre topológico automático no acreditan por sí solos una superficie útil.
3. La tinta y sus permisos se contrastan con la fuente real de coloreado. Se conserva el original; no se sustituye por la reconstrucción sin demostrar el efecto de ese cambio.
4. Si se promete coloreado completo, se prueba aplicación y exportación con conservación de tinta y ausencia de fugas relevantes. Un mapa sin solapamiento protegido/editable solo acredita una propiedad de permisos, no ese flujo E2E.

### A — Importación y animación

1. Se identifica destino, versión, escala, secuencia esperada y duración si son requisitos del brief.
2. Antes de probar, se pueden señalar hipótesis a partir de recorridos cortos/gruesos, fragmentación, orden y saltos de pluma. Un gran número de paths no determina por sí solo si la animación es buena o mala.
3. Se conserva evidencia de importación y reproducción reales. La visualización estática y el perfil de líneas centrales no certifican VideoScribe.

## 5. Regla futura de decisión, pendiente de aprobación

El Owner debería aprobar el perfil y esta regla antes de usarla:

- Un CRÍTICO confirmado en un perfil obligatorio impediría aceptar ese uso.
- Un MAYOR confirmado requeriría corrección o una decisión explícita del Owner que identifique la limitación; no se ocultaría mediante una nota media alta.
- Los MENOR se registrarían con su alcance; el Owner decidiría si su acumulación afecta al conjunto.
- Un NORMATIVO no sería por sí solo una razón automática de rechazo del SVG en el perfil inspeccionado. Se conservaría la no conformidad contractual y cualquier consecuencia en otros perfiles.
- Un INDETERMINADO sobre una función obligatoria mantendría esa función pendiente de verificación; se propondría una comprobación concreta. Sobre una función no solicitada no invalidaría sin evidencia el producto estático observado.

No se propone una suma ponderada que permita compensar un rasgo esencial perdido con buenas puntuaciones en el resto. No se asignan umbrales universales de d/w, número de paths, IoU, márgenes o diámetro de pupila.

## 6. Registro propuesto para futuras evaluaciones

| Campo | Contenido que debe completar la futura evaluación |
|---|---|
| Finalidad y brief aprobados | Perfiles obligatorios, tamaño/visor/destino, estilo y rasgos esenciales |
| Conformidad de entrada | Contrato/versión, incumplimientos y evidencia, con su dictamen propio |
| Calidad S | Evidencia de aspecto y legibilidad; incidencias/gravedad, sin absorber condiciones de entrada |
| Disponibilidad C | Regiones requeridas, permisos y alcance de prueba; E2E realizado o pendiente |
| Comportamiento A | Hipótesis iniciales y pruebas de reproductor realizadas o pendientes |
| Decisión del Owner | Uso autorizado, reservas y comprobaciones pendientes, vinculadas a la evidencia |

La tabla queda como plantilla vacía: no contiene aprobaciones nuevas de las 22 imágenes. Aprobar esta rúbrica no reescribe C0/C1, no cambia el skill, no vuelve concluyente el piloto ni autoriza nuevas llamadas. Una revisión de instrucciones del generador o del motor requeriría otra operación explícita.
