# Inventario de modificaciones

**TS-OT-DETERMINISTIC-TOOLS-001 · generado por `build_inventory.py`.** Los hashes completos están en [inventario-modificaciones.json](inventario-modificaciones.json).

## Resumen

- **Archivos existentes modificados: 0.**
- **Archivos existentes eliminados: 0.**
- Archivos creados: 45 en el módulo y 93 en la carpeta de entregables.
- Sin commits, sin push y sin cambios en el índice de Git.

## Comprobación frente al estado previo

Antes de empezar se registró el SHA-256 de 10273 archivos del repositorio (2353210381 bytes), rastreados y no ignorados, más el proyecto y el GIF de la cabra en Descargas. Al terminar se repitió el registro, excluyendo las dos carpetas creadas por este mandato.

| Comprobación | Resultado |
|---|---|
| Rama | `main`, sin cambios |
| HEAD | `b6336ee921a8ec32fee76b9e4f00c9c6bd9f782e`, sin cambios |
| Archivos en el índice (staged) antes y después | 0 y 0 |
| Archivos previos con contenido distinto | 0 |
| Archivos previos que ya no existen | 0 |
| Archivos nuevos fuera de las dos carpetas del mandato | 0 |
| Proyecto y GIF de la cabra en Descargas | sin cambios |

## Carpetas creadas

| Carpeta | Contenido |
|---|---|
| `studio/herramientas/trazos-deterministas/` | El módulo: código, visor, pruebas, ejemplos, esquemas y documentación. |
| `output/implementation/TS-OT-DETERMINISTIC-TOOLS-001/` | Entregables y evidencias del mandato. |

`studio/herramientas/` no existía. La aplicación solo sirve `studio/static`, de modo que el módulo no forma parte de la interfaz.

Desviación respecto al plan aprobado: `MANIFEST.json`, `INVENTORY.txt`, `SHA256SUMS.txt` y la copia fijada `vendor/editor-document.js` no están en la carpeta del módulo. Los genera `scripts/build_package.py` y existen solo dentro del paquete distribuible, para que el repositorio no tenga una segunda copia de `EditorDocument` ni manifiestos que caduquen con cada edición. El paquete incluye además una copia de `LICENSE` de la raíz del repositorio y omite `.gitattributes`.

## Efectos fuera del repositorio

- **Navegador:** se abrieron pestañas de prueba del Studio y del visor y se cerraron al terminar. En la pestaña de la cabra del Owner solo se ejecutó la captura de solo lectura; su estado se comprobó antes y después. En la pestaña de Julio César solo se leyó el estado: estaba en su pantalla inicial y no se generó nada.
- **Navegador sin interfaz:** la comprobación final del visor inició Microsoft Edge con un perfil temporal, que se eliminó al terminar. No usa el perfil ni las pestañas del Owner.
- **Servidor local:** un servidor estático de solo lectura en el puerto 8799 para comprobar el visor; se detuvo.
- **Carpeta temporal del sistema:** las pruebas y la verificación del paquete crean carpetas temporales y las eliminan al acabar.
- **Descargas:** no se escribió nada.

## Módulo · 45 archivos

| Carpeta | Archivos | Bytes |
|---|---:|---:|
| `(raíz)` | 6 | 29016 |
| `bin` | 1 | 12884 |
| `examples` | 6 | 25139 |
| `schemas` | 4 | 9654 |
| `scripts` | 2 | 6542 |
| `src` | 10 | 98617 |
| `tests` | 12 | 100594 |
| `viewer` | 4 | 26401 |

| Archivo | Bytes | SHA-256 |
|---|---:|---|
| `.gitattributes` | 77 | `8b0bf996fcb06cb8…` |
| `bin/trazos.js` | 12884 | `72963599aed79eba…` |
| `CONTRACT.md` | 16334 | `4384480895e5f95b…` |
| `editor-document.lock.json` | 355 | `c0bf74999094231a…` |
| `examples/alterado.trazo` | 5814 | `7a6efc3ca7f3e17b…` |
| `examples/inversiones.json` | 433 | `b74216a60225276b…` |
| `examples/organizado-con-inversion.trazo` | 5831 | `ebe51cd49fe755f4…` |
| `examples/organizado.trazo` | 5816 | `2d1f3e00ecd6db77…` |
| `examples/original.trazo` | 5277 | `67cd13322f9c895f…` |
| `examples/README.md` | 1968 | `1587a951f662d167…` |
| `INSTALLATION.md` | 2495 | `f1fb8ceb72850e2f…` |
| `package.json` | 564 | `51f36afd43b0f232…` |
| `README.md` | 9191 | `dcf7d763d800c98d…` |
| `schemas/captura.schema.json` | 1878 | `b05a064f5f81abbc…` |
| `schemas/inventario.schema.json` | 4612 | `3fc159f0f902f55a…` |
| `schemas/inversiones.schema.json` | 1086 | `b716144ada2b4e94…` |
| `schemas/validacion.schema.json` | 2078 | `2ffd75d194f7ce6d…` |
| `scripts/build-examples.cjs` | 2463 | `5f93898b985731d4…` |
| `scripts/build_package.py` | 4079 | `1cdb40dcbf15e39c…` |
| `src/canonical.js` | 6453 | `462c9c4df83bcb4a…` |
| `src/capture.js` | 3119 | `d3d6d3bc6d871593…` |
| `src/geometry.js` | 9108 | `802b4c90114827c8…` |
| `src/index.js` | 1772 | `0f06e710f616c3c8…` |
| `src/inspector.js` | 13625 | `f737754cb2767372…` |
| `src/integrity.js` | 27961 | `8a5514e93c8040d0…` |
| `src/inversions.js` | 6804 | `8819dd464f931703…` |
| `src/node.js` | 2471 | `f862c9dbb65d1493…` |
| `src/project.js` | 11528 | `0fb8492fd12b11ed…` |
| `src/render.js` | 15776 | `891a4983207d3587…` |
| `tests/canonical.test.cjs` | 2863 | `619a219f1db77bb1…` |
| `tests/cli.test.cjs` | 7275 | `6e617177cf7db21d…` |
| `tests/contract.test.cjs` | 6750 | `3595414b31887e1a…` |
| `tests/geometry.test.cjs` | 4590 | `2b62a96dcdbf4e9a…` |
| `tests/hardening.test.cjs` | 16724 | `aafb527f2b038179…` |
| `tests/helpers.cjs` | 6411 | `b817a333773ffb6b…` |
| `tests/inspector.test.cjs` | 9619 | `ee65e19475afbd8b…` |
| `tests/integrity.test.cjs` | 16209 | `aa8c6c231c62b93d…` |
| `tests/inversions.test.cjs` | 10295 | `6a3ad58b5ae1d49a…` |
| `tests/real-cases.test.cjs` | 3930 | `aee3b1410813914a…` |
| `tests/render.test.cjs` | 8266 | `35dcc3dc22dac481…` |
| `tests/snapshot.test.cjs` | 7662 | `e175f2df1a7ab49a…` |
| `viewer/boot.js` | 1263 | `5bf8a66092277b2e…` |
| `viewer/index.html` | 4961 | `55db962772a3d96a…` |
| `viewer/viewer.css` | 3969 | `a29d92f69f0c05ae…` |
| `viewer/viewer.js` | 16208 | `4ec047ae488b451d…` |

## Entregables · 93 archivos

Este inventario, el ZIP de evidencias y su manifiesto se generan después y no figuran en la lista.

| Carpeta | Archivos | Bytes |
|---|---:|---:|
| `(raíz)` | 4 | 43130 |
| `analisis` | 5 | 67512 |
| `backlog` | 3 | 67276 |
| `ejemplos` | 39 | 2594879 |
| `paquete` | 5 | 131929 |
| `prestate` | 4 | 4086720 |
| `pruebas` | 27 | 1196832 |
| `referencias` | 6 | 68038 |

| Archivo | Bytes | SHA-256 |
|---|---:|---|
| `analisis/datos-microtrazos.json` | 7917 | `2b050be303070f56…` |
| `analisis/escenarios-entidades-vacias.json` | 8203 | `6123b14cdcbff4e7…` |
| `analisis/escenarios.cjs` | 18207 | `2bcf8f7e77e042fa…` |
| `analisis/limpieza-entidades-vacias.md` | 14706 | `ffa932552be3afd5…` |
| `analisis/optimizacion-microtrazos.md` | 18479 | `442c8f60d1ee15fa…` |
| `backlog/backlog-producto.json` | 30561 | `b88a48b5d3cb150d…` |
| `backlog/backlog-producto.md` | 33568 | `3bf7f97f9aa9b8b9…` |
| `backlog/build_backlog.py` | 3147 | `729bf0a91f89f9c2…` |
| `build_evidence_zip.py` | 2153 | `0eb8cba7b79e370d…` |
| `build_inventory.py` | 7385 | `a36d19aecaff8bfa…` |
| `ejemplos/build_examples.cjs` | 14637 | `e9eec6090055d89c…` |
| `ejemplos/cabra/01-completa-por-zonas.png` | 132523 | `40f6bc46b9007fcc…` |
| `ejemplos/cabra/01-completa-por-zonas.svg` | 47442 | `cece27fbb2ed33e3…` |
| `ejemplos/cabra/02-mapa-de-identificadores-p1.png` | 149284 | `fb6ab4cd061d9958…` |
| `ejemplos/cabra/02-mapa-de-identificadores-p1.svg` | 63727 | `e050629520b456dd…` |
| `ejemplos/cabra/02-mapa-de-identificadores-p2.svg` | 63653 | `8401ded0b077e347…` |
| `ejemplos/cabra/02-mapa-de-identificadores-p3.svg` | 63656 | `96629c79cce6d535…` |
| `ejemplos/cabra/02-mapa-de-identificadores-p4.svg` | 62925 | `7d273179a56d6df8…` |
| `ejemplos/cabra/03-zona-ampliada.png` | 221586 | `0a266b7962fdebc0…` |
| `ejemplos/cabra/03-zona-ampliada.svg` | 67188 | `073227b21b2ce5c1…` |
| `ejemplos/cabra/04-pasada-microdetalle.svg` | 63124 | `10f0f7abc4ac3a99…` |
| `ejemplos/cabra/05-trazo-individual-recorrido.png` | 82167 | `bdfed5176ecac758…` |
| `ejemplos/cabra/05-trazo-individual-recorrido.svg` | 56531 | `88b67384310e3c88…` |
| `ejemplos/cabra/06-secuencia-por-posicion.svg` | 63933 | `5834f62177bebd84…` |
| `ejemplos/cabra/07-recorte.svg` | 54173 | `0cee4620ee1c5c04…` |
| `ejemplos/cabra/08-conjunto-aislado.png` | 45225 | `01b6aabf02c611b0…` |
| `ejemplos/cabra/08-conjunto-aislado.svg` | 7823 | `b30944839690a666…` |
| `ejemplos/cabra/inventario.csv` | 27311 | `e7d4d2e8424c9cb1…` |
| `ejemplos/cabra/inventario.json` | 182201 | `e7a12ec853531675…` |
| `ejemplos/cabra/resumen.json` | 15001 | `57eadd88e678efae…` |
| `ejemplos/indice.json` | 755 | `a4884ffa02437fb7…` |
| `ejemplos/maniqui/01-completa-por-zonas.png` | 130243 | `aa3609986468a372…` |
| `ejemplos/maniqui/01-completa-por-zonas.svg` | 40768 | `a671531944f0fd69…` |
| `ejemplos/maniqui/02-mapa-de-identificadores-p1.svg` | 56738 | `61ab897f56fcfbe6…` |
| `ejemplos/maniqui/02-mapa-de-identificadores-p2.svg` | 56538 | `227f06accf266e83…` |
| `ejemplos/maniqui/02-mapa-de-identificadores-p3.svg` | 56579 | `73d0768245a43d5c…` |
| `ejemplos/maniqui/02-mapa-de-identificadores-p4.svg` | 43929 | `eb823839d4003a0d…` |
| `ejemplos/maniqui/03-zona-ampliada.svg` | 46669 | `8543b142ee42c050…` |
| `ejemplos/maniqui/04-pasada-microdetalle.png` | 108621 | `5df307d1c42865f1…` |
| `ejemplos/maniqui/04-pasada-microdetalle.svg` | 46666 | `2d8d2ebdcfa1688f…` |
| `ejemplos/maniqui/05-trazo-individual-recorrido.svg` | 50258 | `6c9fef628b130443…` |
| `ejemplos/maniqui/06-secuencia-por-posicion.svg` | 56935 | `3d59ad34c64c31ad…` |
| `ejemplos/maniqui/07-recorte.svg` | 46062 | `a286a304d689b0f5…` |
| `ejemplos/maniqui/09-grupo.png` | 132566 | `534bf46a6af30702…` |
| `ejemplos/maniqui/09-grupo.svg` | 42756 | `e13409e7dc5d85ec…` |
| `ejemplos/maniqui/inventario.csv` | 21799 | `aefcae768774e3e6…` |
| `ejemplos/maniqui/inventario.json` | 154980 | `b7e490c798c8705e…` |
| `ejemplos/maniqui/resumen.json` | 16972 | `b9236378fd5f70dd…` |
| `ejemplos/render_png.py` | 935 | `1875a0ec5fbd3b26…` |
| `experiencia-operativa.md` | 11787 | `f5089b2d80592e86…` |
| `OT-DETERMINISTIC-TOOLS-001.md` | 21805 | `5bd31f994605f7b0…` |
| `paquete/normalize_line_endings.py` | 959 | `daaae71b071bee0d…` |
| `paquete/trazos-deterministas-0.1.0-rc.1.zip` | 126166 | `8f630d588149b09c…` |
| `paquete/trazos-deterministas-0.1.0-rc.1.zip.sha256` | 103 | `23ca20340e52e450…` |
| `paquete/verificacion-paquete.json` | 1204 | `da45f62d6d9e354c…` |
| `paquete/verify_package.py` | 3497 | `14ea447175178f69…` |
| `prestate/capture_state.py` | 4210 | `823a51545d6c1d40…` |
| `prestate/poststate.json` | 2040881 | `feed706616225b5b…` |
| `prestate/preservation.json` | 748 | `b8f346e67e80544b…` |
| `prestate/prestate.json` | 2040881 | `feed706616225b5b…` |
| `pruebas/RESULTADOS.md` | 13605 | `1a8c0f938088acf6…` |
| `pruebas/revision-independiente.md` | 7171 | `e770ab0274d20658…` |
| `pruebas/studio-activo/01-no-mutacion-maniqui.json` | 3218 | `45743cb8e975fe03…` |
| `pruebas/studio-activo/02-captura-maniqui.json` | 182395 | `20fc9c0075851066…` |
| `pruebas/studio-activo/03-inversion-undo-redo.json` | 6492 | `a3149f257645b842…` |
| `pruebas/studio-activo/04-no-mutacion-cabra.json` | 1130 | `25bf33d0ccfcd0a5…` |
| `pruebas/studio-activo/05-captura-cabra.json` | 191518 | `d2b4e67c6cc631be…` |
| `pruebas/studio-activo/06-cabra-activo-vs-guardado.json` | 7301 | `0238d15c46a13bcf…` |
| `pruebas/studio-activo/07-entidades-vacias-interfaz.json` | 4278 | `26a4ec5f4128f54a…` |
| `pruebas/studio-activo/08-guiones-subrecorridos.json` | 2523 | `6ba228928a651afa…` |
| `pruebas/studio-activo/capture-script.js` | 2050 | `6f39e3b47f403fc8…` |
| `pruebas/studio-activo/extract_tool_result.py` | 857 | `56e604b917d765a2…` |
| `pruebas/studio-activo/split_probe_capture.py` | 953 | `5af035a2affb9cec…` |
| `pruebas/studio-activo/verify_inversion.cjs` | 3225 | `f9bb639ff56aacf8…` |
| `pruebas/suite-existente-node.log` | 32450 | `756b18436d8b1b43…` |
| `pruebas/suite-existente-python.log` | 5811 | `2fa498db2fd1dfe5…` |
| `pruebas/suite-modulo.log` | 19106 | `9f373a563c67e1a6…` |
| `pruebas/validador-casos-reales.json` | 10774 | `0ea617f1b948a29b…` |
| `pruebas/visor/comprobacion-visor-final.json` | 5863 | `35a4b20dfabe09f0…` |
| `pruebas/visor/comprobacion-visor-trazo.json` | 1219 | `0aa2d8c00fb1943d…` |
| `pruebas/visor/comprobacion-visor.json` | 1412 | `41d7df2e9b091dce…` |
| `pruebas/visor/save_viewer_check.py` | 675 | `4c3c0caa710718de…` |
| `pruebas/visor/verify_viewer.cjs` | 12613 | `faaa6922c9154851…` |
| `pruebas/visor/visor-cabra-trazo-0003.png` | 121273 | `45abb22eb6cc1c21…` |
| `pruebas/visor/visor-cabra-zona-cabeza.png` | 198420 | `12a3763f52b05a85…` |
| `pruebas/visor/visor-final-cabra-trazo-0003.png` | 149445 | `6c7a3db6c3315c5f…` |
| `pruebas/visor/visor-final-cabra-zona.png` | 211055 | `efa67f4583a3a89e…` |
| `referencias/collect_references.py` | 2423 | `aa83a789695664ad…` |
| `referencias/informe-determinismo-razonamiento.md` | 8926 | `0c24ae41732f5987…` |
| `referencias/informe-friccion-humana-sin-color.md` | 29165 | `d6324c73796a2373…` |
| `referencias/informe-herramientas-ux.md` | 12767 | `564046d80218b2cb…` |
| `referencias/informe-mejoras-ui.md` | 12334 | `906f3d0d0f50dc66…` |
| `referencias/referencias.json` | 2423 | `f5c5eac9df14e835…` |
