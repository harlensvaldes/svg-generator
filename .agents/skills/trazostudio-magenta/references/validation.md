# Inspección posterior a generación

## Comprobaciones

Inspeccionar conjunto y escala de uso: sujeto, pose, expresión, extremos/encuadre, técnica básica o avanzada y legibilidad. Seleccionar regiones críticas pertinentes y usar recortes/ampliaciones deterministas cuando el detalle lo necesite; conservar caja, fuente, escala y remuestreo. Volver al contexto global antes de valorar impacto. No sustituir visión localizada por métricas.

Mantener las comprobaciones gráficas obligatorias:

- Todos los trazos exteriores e interiores magenta; fondo e interiores blancos, sin rellenos.
- Pupilas, fosas y cavidades huecas; lengua y dientes delimitados cuando corresponda; conservar superficies explícitamente requeridas e independencia de compartimentos.
- Sin discontinuidades accidentales, duplicados, garabatos, sombras ni texturas.
- Visibilidad de principales y detalles, continuidad, contraste, separación cromática y ausencia de líneas estructurales excesivamente débiles. Básica: grosor uniforme y detalles esenciales; avanzada: jerarquía perceptible de principales gruesos y dominantes, secundarios robustos y detalles más finos pero visibles y extraíbles. Conservar terminaciones afinadas cuando la extracción sea satisfactoria.
- Fidelidad al usuario y ausencia de recortes involuntarios. Márgenes compositivos experimentales no son umbrales universales de rechazo.

Con acceso a píxeles, medir dimensiones, aspecto, RGB y opacidad; distinguir solicitud, color obtenido, antialiasing y relleno real. La falta de RGB exacto no bloquea por sí sola si existe evidencia suficiente para la finalidad evaluada; no inventar tolerancias universales. Si el usuario exige RGB exacto, comprobarlo como requisito vinculante. La detección no acredita por sí sola fidelidad, fondo o superficies. Si falta evidencia, declarar NO VERIFICADA la comprobación correspondiente.

## Dictámenes y acción

Separar **conformidad gráfica** (CONFORME / NO CONFORME / INDETERMINADA), **calidad funcional estática** (APTO / APTO CON OBSERVACIONES / NO APTO / NO VERIFICADO, con alcance) y **recomendación de entrega**. No reescribir los PASS/FAIL históricos con estos nombres.

Una obligación incumplida puede bloquear entrega sin demostrar por sí sola daño funcional significativo. MAYOR requiere consecuencia observada, finalidad afectada e importancia a escala de uso. Conservar diferencias razonables de juicio sin exigir consenso. No compensar pérdidas esenciales con una media o un alto IoU.

Una preferencia no vinculante sin daño significativo no obliga a regenerar. Una obligación vigente o daño bloqueante requieren corrección proporcionada dentro de autoridad/presupuesto, o declaración del límite; techo de dos intentos adicionales o límite autorizado menor, ninguno iniciado por el validador. Corregir etapa responsable y revalidar evidencias afectadas. No modificar motor ni atribuir al original defectos posteriores sin evidencia.

Aplicar la [política obligatoria de máscara, calibración y regeneración](../../validacion-boceto/references/stroke-visibility-policy.md) antes de aceptar definitivamente para producción. Sin herramientas oficiales directas, delegar al operador de máscara y mantener aceptación PROVISIONAL; una comprobación visual favorable no prueba extractabilidad. Comparar original → máscara real → SVG renderizado según el alcance estático, registrando origen de defectos. Intentar controles oficiales del detector activo antes de regenerar por pérdidas de máscara; rechazar recuperaciones que contaminen significativamente rellenos legítimos. Si no basta, el responsable de generación puede reforzar trazos dentro del presupuesto sin alterar el encargo. Agotado este con pérdidas relevantes, declarar NO CONFORME o producción PARCIAL.

Usar renderer aprobado disponible, incluso secuencial; sin render, SVG NO VERIFICADO. No desactivar sandbox como solución ordinaria. No ejecutar ni certificar coloreado E2E, animación o VideoScribe. Trabajo ordinario: informe compacto relevante; evaluación experimental: expediente exhaustivo solo cuando el mandato lo pida. Ambas modalidades conservan igual exigencia técnica.
