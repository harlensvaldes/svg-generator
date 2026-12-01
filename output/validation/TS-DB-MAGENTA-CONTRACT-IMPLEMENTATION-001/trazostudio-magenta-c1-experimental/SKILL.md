---
name: trazostudio-magenta-c1-experimental
description: Use when explicitly requesting the experimental TrazoStudio C1 magenta sketch contract with STROKE, MARK and REGION. Do not use for coloring existing images, SVG export, or as a replacement for the production skill.
---

# TrazoStudio magenta C1 experimental

Candidato experimental independiente. No instalado como sustituto del skill de producción. Sin aprobación funcional ni eficacia generativa acreditada. Leer el [README](README.md) para alcance, dependencias y referencias opcionales.

## Entrada y resolución

SUBJECT obligatorio; inferirlo si es inequívoco. FRAMING: sujeto completo por defecto. POSE: natural y sencilla. EXPRESSION: neutra, o not applicable para objetos. ASPECT_RATIO: 1:1. VARIANT: basic por defecto, o advanced si se solicita. Interpretar cualquier idioma y componer instrucciones generativas en inglés. Preguntar solo si falta el sujeto o existe una contradicción material no resoluble.

## Contrato común y permisos

- Tinta objetivo #FF00FF; fondo blanco opaco #FFFFFF. Sin sombras, degradados, hachurado ni texturas densas.
- STROKE comunica una trayectoria lineal con grosor. REGION es una superficie/cavidad delimitada, potencialmente coloreable, con interior blanco y frontera cerrada. MARK es un acento compacto deliberadamente no coloreable; su definición común no lo habilita.
- Básica: anchura uniforme en líneas y fronteras. Solo permite MARK simples de punto/disco local, incluidos candidatos de pupila o fosa icónica; no obliga a utilizarlos. Preferir cejas de línea y bocas cerradas lineales. Las cavidades abiertas y superficies coloreables permanecen huecas.
- Avanzada: jerarquía de grosor y anatomía delineada; no habilita MARK sólidos. Pupilas, fosas y cavidades abiertas huecas.
- MARK no autoriza elipses alargadas, blobs, cuñas, bandas, ojos enteros rellenos, manchas de pelaje, sombras o superficies sólidas. Una REGION no se convierte en MARK por ser pequeña. No hay un umbral universal en píxeles ni en d/w.
- Una intención de colorear el interior exige REGION. No borrar rasgos esenciales ni cerrar una boca pedida abierta para aparentar conformidad.

La definición operativa completa está en [clases y decisiones](references/classes.md). Ninguna variante puede anular la prohibición de rellenar REGION; el permiso básico es específico de MARK y no se extiende a avanzada.

## Uso autorizado

1. Resolver parámetros. Leer [COMMON](references/common-prompt.md) y solo [BASIC](references/basic-variant.md) o [ADVANCED](references/advanced-variant.md). Sustituir los cinco marcadores del común y concatenar común + dos saltos de línea + variante. Nunca concatenar ambas variantes ni incluir esta lista operativa en el prompt.
2. Referencias visuales opcionales: solo si la petición o un protocolo autorizado las solicita, leer [índice explícito](generator-index.json), seleccionar la entrada de la variante, comprobar su hash y utilizar únicamente su PNG. No elegir por glob, no adjuntar módulos redundantes, láminas diagnósticas ni la variante contraria. La referencia enseña reglas, no es el sujeto que se deba editar. Si la herramienta solo puede editar la lámina, declarar incompatible ese modo, sin fingir condicionamiento genérico.
3. Generar solo ante una petición de generación explícitamente autorizada. La presencia o revisión de este candidato no autoriza ninguna llamada. Si no hay herramienta, entregar prompt resuelto e indicar que no se generó imagen. No prometer tamaño nativo, RGB exacto ni control de semilla que la herramienta no exponga.
4. Inspeccionar según [validación](references/validation.md). En uso individual, hasta dos correcciones adicionales si están autorizadas y no existe otro límite. Conservar originales y dictámenes. En baterías, respetar el protocolo explícito de primera salida y su presupuesto; no aplicar regeneraciones automáticas que lo contradigan.
5. Si la revisión disponible pasa, entregar la ilustración; si hay FAIL o NO VERIFICADO, informar la limitación sin certificar cumplimiento. PASS visual no certifica color exacto, extracción, coloreado ni animación.

Si se piden ambas variantes, construir dos prompts independientes con iguales parámetros y referencias de su propia variante, nunca un prompt mixto. Conservar ambas imágenes; cualquier composición comparativa requiere una herramienta real y no debe cambiar sus trazos.

## Límite experimental vigente

La construcción y verificación de este paquete tienen cero llamadas generativas. El factorial del diseño no está autorizado. La futura batería requiere una operación independiente y comenzará con un máximo de 24 llamadas de viabilidad; ese número no autoriza ejecutar llamadas al leer el paquete. No se convierte el diseño histórico de 96/120 llamadas en presupuesto activo.

## Integración opcional

No se necesita TrazoStudio para leer estas instrucciones o usar los PNG. Si está disponible, seleccionar Tinta magenta (tonos), revisar la máscara real y ejecutar el perfil existente. Su detección tolerante no certifica #FF00FF exacto; el SVG de trazos es negro por defecto. Las clases son semántica de autoría, no etiquetas que el motor identifique automáticamente. Colorear desde el original, manteniendo protegida toda su tinta, incluidos MARK; no sustituirlo automáticamente por el raster del SVG.
