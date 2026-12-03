# Comprobación técnica estática

## Reutilizar antes de ejecutar

Comprueba correspondencia original/hash, máscara, SVG, render, configuración y versión del motor. Reutiliza evidencia compatible; su antigüedad sola no la invalida. Si falta correspondencia, no atribuyas el artefacto a otra fuente. Conserva todos los originales y escribe diagnósticos nuevos aparte. No ajustes parámetros por sujeto para ocultar una pérdida; cualquier configuración distinta debe estar autorizada y declarada, sin alterar baselines.

## Con TrazoStudio

Usa la conversión existente de trazos (`svg_generator.engine.convert_image`, opciones `TraceOptions`, `layer="strokes"`, selección de tinta que corresponda) mediante API/UI disponible. Inspecciona interfaz y configuración reales de la versión instalada antes de ejecutar; no presupongas que los valores por defecto coinciden con la baseline ni fuerces un perfil archivado incompatible.

Registra fuente, hashes de código/configuración, versiones/dependencias y opciones completas; captura máscara real de esa ejecución, SVG sin alterar, informe y render. La API local dispone de callback diagnóstico `_diagnostic` para máscara; es interfaz interna, dependiente de versión, y puede sustituirse por una captura equivalente verificable de la herramienta. Sin acceso a máscara real, esa etapa queda NO VERIFICADA: una máscara reconstruida desde SVG no la sustituye.

El SVG de trazos puede ser negro aunque el original sea magenta. Esa diferencia prevista no es pérdida de fidelidad geométrica. No recolorees el original ni cambies tinta de salida para hacer pasar comparaciones. Fija escala/visor/versión y conserva el render identificado.

Compara globalmente y en regiones críticas:

- Original frente a máscara: tinta omitida o añadida, huecos cerrados, fusión de vecinos, extremos.
- Máscara frente a SVG renderizado: desaparición/deformación de acentos, unión al párpado, duplicados, continuidad, grosor y blancos conservados.
- Original frente a salida: sujeto/expresión y detalles esenciales a escala de uso, además de la silueta.

Una omisión ya visible en original es ORIGINAL; una alteración nueva en máscara/vectorización es EXTRACCIÓN, indicando etapa observada. Sin evidencia suficiente, origen INDETERMINADO. Si el defecto aparece solo en un render, distinguir limitación de visor de geometría cuando se pueda; no inventar causalidad. El motor es una herramienta de comprobación, no el objeto de perfeccionamiento de este skill.

## Regiones y riesgos posteriores

Reutiliza mapas disponibles o un segmentador existente compatible cuando sean necesarios para una superficie requerida. Registra fuente y configuración, muestras/coordenadas, conectividad y permisos por superficie relevante; no equipares cantidad de componentes con superficies útiles. La protección debe corresponder a la tinta real de la fuente utilizada. No sustituyas sobre el original su protección por un mapa reconstruido sin demostrar equivalencia.

Interiores ausentes, regiones comunicadas o tinta expuesta pueden fundamentar un hallazgo estático o un riesgo C según el brief. Un mapa sin solapamiento protegido/editable no certifica aplicación/exportación de pintura. Para A, orden/fragmentación/saltos son diagnósticos y riesgos, no duración real ni compatibilidad probada. C/A permanecen NO VERIFICADOS cuando se soliciten; no ejecutar sus flujos en este alcance.

## Herramientas alternativas o ausentes

Sin TrazoStudio, permite extracción/render/segmentación compatibles si están disponibles y autorizados; registra implementación, parámetros y diferencias de alcance. No presentes sus resultados como validación del motor TrazoStudio. Sin herramientas equivalentes, conserva las conclusiones visuales del original y declara extracción/máscara/render NO VERIFICADOS por separado. Sin visión, XML, hashes y métricas no permiten declarar calidad visual apta.

IoU, colores, número de paths/regiones y rangos de grosor describen; no sustituyen inspección ni deciden por umbral universal. Para reproducibilidad, compara máscara/geometría/artefactos estables bajo iguales entradas/configuración; informes con tiempo de ejecución requieren excluir previamente esos campos de la comparación, conservando el informe íntegro. No atribuyas determinismo a la generación artística.

Vía opcional documentada: [PyMuPDF/MuPDF](renderizado-opcional.md), sin dependencia obligatoria.
