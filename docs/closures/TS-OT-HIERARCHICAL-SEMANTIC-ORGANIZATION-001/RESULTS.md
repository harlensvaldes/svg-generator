# TS-OT-HIERARCHICAL-SEMANTIC-ORGANIZATION-001

Entregada candidata **organizador-estudio 2.1.0-rc.1**, integrada en la identidad
nativa existente **organizador-trazos 1.2.0-rc.3**. No es promoción estable.

La guía organiza comprensión global → partición con IDs/cobertura → construcción
interna de cada elemento → continuidad local → transiciones globales y acabado/
validación. Adapta profundidad a la complejidad; no impone anatomía universal.
Zonas/grupos existentes siguen planos. La jerarquía se conserva en razonamiento y
`decisions`/nota; la salida ejecutable es una permutación plana completa.

## Auditoría y cambio

La versión 2.0.0 ya enseñaba soporte de detalles, narrativa, paths mixtos y distancias
subordinadas al arte. Faltaba una pauta explícita y trazable que exigiera examinar
cada elemento por dentro antes de enlazarlo con los demás. La nueva referencia
`references/organizacion-jerarquica.md` desarrolla esa pauta y se enlaza desde la
entrada y la heurística, sin duplicar operaciones o validadores.

OFICIOS se usó como referencia documental: cinco figuras, cinco rótulos, 766 IDs;
su informe conservó proximidad dentro del resto de cada figura y cada rótulo tras
seleccionar soportes. Esto orienta el diseño y no acredita una reorganización nueva.
No se abrió, reordenó, modificó ni exportó esa producción durante esta tarea.

Contrato de intercambio **1**: misma forma y campos; solo cambia `skillVersion`.
EditorDocument v2, formato `.trazo`, fuentes/pines del runtime y operaciones no cambian.
Inspección 0.1.0, validación 0.1.0 y acabado micro 0.1.0-rc.2 son reutilización exacta.
Dibujante y registro `.codex/config.toml` intactos. Se actualizan el núcleo, adaptador,
dependencias y documentación de integración de la misma identidad, sin agentes
permanentes nuevos ni herramientas del producto.

## Verificación focalizada

- **9 pruebas automáticas PASS**: identidad y adaptación nativa, contrato/ejemplo,
  igualdad de payload aislado/integrado, instalación aislada y checkout, reutilización,
  preservación, inmutabilidad de ZIP y rechazo de referencia alterada o ausente.
- **5 controles y 5 muestras candidatas**, con cinco casos sintéticos cada una:
  escena compleja, vaso sencillo, path mixto, texto con punto y presión por distancia.
  Revisión manual: ambas guías cumplen. **No se observó un fallo conductual previo
  ni se demostró mejora antes/después**. La candidata formaliza el mandato; no se
  presenta como superioridad artística medida. Las decisiones/extractos y la rúbrica
  quedan en `methodology-tests.json`; respuestas completas en el transcript.
- Verificador existente de paquetes: CRC, inventario, manifiestos, SHA y reutilización
  exacta de cuatro skills. Verificador existente de instalación: aislada y checkout,
  fuentes/pin/descriptor offline compatibles. No se modifican esos verificadores.
- **700 archivos protegidos sin cambios**, incluidos producto, dibujante, otros skills,
  paquetes anteriores y OFICIOS; índice Git y registro nativo preservados.
- `quick_validate.py`: PASS ejecutado con UTF-8 explícito en Windows.
  `git diff --check`: PASS. No se ejecutó una campaña integral de producto.

Inicialización CLI fresca: el llamador declara selección nativa aceptada y el
especialista declara versión 1.2.0-rc.3 antes de leer disco. El JSONL exportado solo
expone esperas, sin evento de aceptación de spawn ni llamadas del hijo; por ello
el reconocimiento nativo estricto queda **INDETERMINADO**, no PASS por autodeclaración.
`native-recognition.json` conserva esta distinción. La integración de fuentes y
payload sí está verificada; nada de ello prueba operación en Studio o arte.

## Distribución y límites

Entrega final en `output/releases/TS-OT-HIERARCHICAL-SEMANTIC-ORGANIZATION-001/candidate-3/`:
ZIP aislado 2.1.0-rc.1 y ZIP integrado 1.2.0-rc.3, dependencias reutilizadas,
`packages.json`, `installed-payload.json` y sumas externas. Paquetes iniciales rc.1
y candidate-2 se conservaron al corregir una limitación heredada y el CRLF introducido
en el adaptador; ninguno se sobrescribió. El skill permanece idéntico en las tres
distribuciones. Backup de instalación en `artifacts/backups/<mandato>/`.

Evidencia local en `artifacts/evidence/<mandato>/`: baseline, preservación de builds,
casos, rúbrica/muestras, resultados focalizados, verificación de distribución y
revisión independiente. Logs brutos de inicialización se conservan en
`artifacts/private/<mandato>/`, separados de los paquetes portables.

Los verificadores históricos de reconciliación version-only conservan su alcance
anterior y sus bytes: sus expectativas no certifican esta evolución semántica.
Las pruebas focalizadas actuales requieren los paquetes y snapshots conservados
de este expediente; la instalación portable se valida con su manifiesto incluido.

No se demuestra todavía mejora artística, continuidad local efectiva o naturalidad
temporal en producción. Eso queda para una evaluación futura autorizada. Sin nuevas
imágenes, producción integral, cambios de producto, commits o push. Árbol con cambios
previos del Owner preservados y cambios propios delimitados. Trabajo detenido para
evaluación del arquitecto y del Owner.
