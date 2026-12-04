# Políticas obligatorias de calidad — candidata 1.2.0-rc.3

Aplicar conjuntamente en cada producción, con el contrato de modo activo y la
autorización del encargo. No promover candidatas ni importar permisos históricos.

| Política | Responsable y fuente operativa |
| --- | --- |
| MASTER IMAGE QUALITY | El dibujante resuelve personalidad, composición, expresividad, detalle significativo y preparación para procesamiento. `formatos-boceto` resuelve capacidad nativa/encuadre; `validacion-boceto` comprueba la imagen obtenida |
| MAGENTA COLOR SEPARATION | `estilos-coloreado` y el contrato de modos reservan la banda; `trazostudio-magenta` define tinta estructural; el compositor transmite su alcance completo |
| STROKE VISIBILITY AND EXTRACTABILITY | `estilos-ilustracion` define jerarquía; `trazostudio-magenta` exige visibilidad/contraste; el compositor conserva instrucciones y `validacion-boceto` exige evidencia de máscara oficial |

## Imagen maestra

Buscar la máxima calidad artística y técnica razonablemente disponible para el
encargo. Elegir la mayor resolución nativa soportada por la herramienta entre
las opciones reales compatibles con el formato y presupuesto; escoger el mayor
nivel de calidad razonable si existe ese control. Consultar el esquema real en
cada entorno. Sin controles expuestos, no inventar parámetros ni afirmar que se
seleccionó una resolución nativa máxima: registrar esa capacidad NO VERIFICADA.
Una instrucción textual puede pedir detalle y encuadre, pero no acredita tamaño.
Conservar byte a byte el original nativo, medir la salida y separar originales,
adaptaciones y escalados. Preparar contornos, regiones y detalles legibles para
TrazoStudio sin certificar procesos posteriores por apariencia.

## Reserva cromática en todos los acabados

La banda magenta pertenece exclusivamente a la tinta estructural y a las marcas
expresamente autorizadas por el contrato activo. Bases, sombras, luces, reflejos,
texturas, fondos y efectos deben quedar suficientemente separados de la banda
real de detección. Obliga a color plano, Cel Shading y cualquier acabado admitido.
No inventar umbrales universales ni deducir seguridad del nombre de un color.
En el prompt efectivo enumerar el alcance pertinente completo; una referencia
externa al catálogo no sustituye la instrucción al generador.

MARK permanece limitado a la rama y rasgos autorizados en [modos](modes.md).
No permite rellenos confundibles, líneas débiles ni omitir la máscara. El contrato
actual no admite MARK magenta en color: resolver un conflicto real antes de generar.

## Visibilidad y aceptación

Aplicar la [política de trazos](../../.agents/skills/validacion-boceto/references/stroke-visibility-policy.md):
básica uniforme y robusta; avanzada con principales gruesos, secundarios robustos
y detalles finos visibles, sin reducir extractabilidad para aumentar riqueza.
Conservar las [siete exigencias visuales](../../.agents/skills/composicion-prompt-imagen/references/stroke-visibility.md)
durante la condensación del prompt. No compensar pérdidas relevantes con atractivo.

La aceptación definitiva para producción requiere máscara oficial funcional.
Sin acceso directo, delegar al operador responsable y mantener aceptación
PROVISIONAL. Ante pérdidas, probar controles oficiales existentes, sin contaminar
rellenos legítimos; si no basta, regenerar correctivamente dentro del presupuesto,
conservando composición, personalidad y estilo. Agotado este con pérdidas relevantes,
declarar NO CONFORME o producción PARCIAL. No modificar motor ni otros componentes.

## Conservación y pruebas por encargo

Usar [registro](record.md) con obligaciones atómicas, fuentes, cláusulas y payload
exacto. Los IDs mínimos del wrapper no sustituyen el desglose de cada exigencia.
Separar instrucciones visuales de obligaciones operativas: resolución nativa,
conservación del original y máscara son controles del agente, no garantías del prompt.
Una cobertura estructural correcta exige además revisión semántica del texto
efectivo, incluidas negaciones, jerarquía, color, MARK y límites del modo.
