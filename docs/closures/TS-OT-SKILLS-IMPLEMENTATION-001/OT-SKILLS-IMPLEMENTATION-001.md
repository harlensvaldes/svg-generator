# OT-SKILLS-IMPLEMENTATION-001

2026-12-02. Tres skills preparados en `.agents/skills/`, instalados localmente en el proyecto y distribuidos como candidatos. **Pendiente de evaluación del arquitecto y del Owner.** No se registra organizador-trazos, no se crea commit ni se realiza push. Base y HEAD final: `d112c6d5326f065223afe29cab9785110f57982d`.

| Skill | Versión | Responsabilidad |
|---|---|---|
| inspeccion-trazos | 0.1.0-rc.1 | Comprensión visual, IDs reales e inventario; observaciones trazables de solo lectura. |
| organizador-estudio | 2.0.0-rc.1 | Intención narrativa, zonas/grupos/pasadas, orden/direcciones, autocorrección y limpieza explícita de vacías. |
| validacion-secuencia | 0.1.0-rc.1 | Integridad D0/Df, calidad artística y persistencia como dimensiones independientes. |

## Qué cambió y por qué

Se evolucionan seis archivos existentes del organizador, incluidos los metadatos de invocación. Se conserva el conocimiento útil de continuidad, nombres coherentes, lateralidad explícita, identificación visual de zonas, paths mixtos y revisión temporal secuencial. Se retiran generación/regeneración, máscara, color y exportación audiovisual final. La referencia antes llamada exportacion.md pasa a describir entrega editable y esos límites, conservando su ruta y sin dejar instrucciones activas obsoletas.

Se sustituyen las reglas universales de «detalles nunca al inicio» y «identidad en el primer tercio» por juicio adaptativo según encargo y evidencia. Longitud/grosor y desplazamientos son auxiliares; no definen ruido ni calidad artística. Los paths permanecen enteros, con inversiones explícitas acreditadas como única variación permitida del texto geométrico. Grupos actuales no son Drawing Units. El cierre ordinario incluye Limpiar vacías cuando existan, con historial y conservación de todos los recorridos; no se usa como reparación ni para eliminar microtrazos.

Los dos skills nuevos separan lectura y revisión final de la edición. Los tres pueden consumirse individualmente sin dependencias circulares ni necesidad de instalar sus hermanos. Cada uno tiene versión, instrucciones, README, instalación, referencias, esquema JSON de intercambio, ejemplo explícitamente limitado, licencia e inventarios SHA-256. Los esquemas no constituyen una API ni un nuevo validador geométrico: los servicios reales siguen en el módulo existente.

## Dependencia compartida y capacidades reales

Los tres exigen una sola copia externa de **trazos-deterministas 0.1.0-rc.3, contrato1, documento v2**. No incorporan su implementación ni scripts alternativos. SHA del paquete compartido: `39627d0400dc4d82ae42daf7db7926a77e075ab06ce371b2af30de49dc80ab15`. Pin EditorDocument LF: `54db3247240286926e49d26750517090c37a56610431c9267fcdb2af59d8a355`; comprobado matches=true.

Las instrucciones identifican módulo, visor auxiliar independiente, inspector integrado, selección explícita, zonas/grupos/colecciones/pasadas/fijaciones, políticas, inversión, historial, pruneEmpty y guardar/abrir. Se documentan límites reales: no hay API pública general de commit de organización, no se usa restore como edición, ni filtros UI de grosor/longitud, unión/división o MCP. Una copia de herramientas compartidas en cada paquete es documentación con la misma huella canónica, no otro algoritmo. El consumidor localiza la dependencia por la raíz del proyecto o su distribución externa y verifica versión, contrato y lock. No hay proveedor IA obligatorio.

## Fuentes y reserva histórica

Se reutilizan contrato profesional, organizador anterior, documentación del módulo, informes de cabra/serpiente y fricción, cierre de integración y política de artefactos. `sources.json` registra rutas relativas y hashes. Los informes de producción describen experiencias concretas; las atribuciones Fable/Opus proceden del contexto del Owner, no de autenticación del modelo. La nota de utilidad de la serpiente es subjetiva e histórica; no se traslada como porcentaje de mejora de estos skills. Las propuestas de backlog permanecen identificadas como futuras.

No se localizó un documento estratégico separado en docs/output-design. El contrato aprobado y el mandato aportan la dirección disponible de capacidad compartida y futuras formas de acceso. No se inventa una aprobación de estrategia adicional.

La reserva flatColor se conserva explícitamente: un primer guardado actual de un proyecto antiguo puede añadir esa sección, con **FAIL de contexto histórico**. Se preservan original y primer guardado, se identifica el D0 de la intervención y se mantienen ambas comparaciones. Un PASS posterior no reclasifica el FAIL anterior. No se normalizan campos protegidos ni se atribuye toda discrepancia a migración. No se modifica serializador o validador.

## Verificación inicial realizada

- Tres fuentes instaladas y tres extracciones independientes: validación estructural favorable.
- **75 comprobaciones** de contratos, referencias, IDs y órdenes existentes con fixtures, más **4 estados de evidencia ausente**. Datos faltantes pueden representarse sin inventar huellas ni informe; PASS/FAIL sin informe técnico se rechazan.
- Ejemplos reales del módulo: PASS de organización, INDETERMINADO de inversión no registrada, PASS con registro y FAIL de geometría alterada. Se lee el informe completo de --out; no se crea otro comparador.
- Tres ZIP: CRC, **42 sumas y 39 entradas de manifiesto** verificadas; fuentes instaladas idénticas a distribución; reconstrucciones byte a byte; referencias y esquemas resueltos en carpetas separadas, sin otros skills instalados allí.
- Escaneo de rutas privadas/patrones de credenciales en las fuentes de los tres skills favorable. Dependencia compatible comprobada. Enlaces relativos, sin rutas del equipo del autor.
- Hashes de **10.680 archivos previos** contrastados: 10.674 intactos y seis modificaciones autorizadas del organizador; ningún archivo desaparece. Dibujante, módulo determinista, EditorDocument, UI, motor, exportador y evidencias históricas no cambian. Índice/HEAD intactos. Diff pertinente sin errores de whitespace con CRLF conservados.

`revision-inicial.md` registra los ejercicios de lectura, revisión independiente y correcciones. El escenario por escrito confirma interpretación coherente de apertura por remache, path mixto, microtrazos, vacías y captura cambiada, pero **no demuestra competencia profesional**. No se abrieron ni organizaron proyectos en Studio, ni se generaron ilustraciones/extracciones/animaciones o campaña artística. Una vista SVG de un fixture se obtuvo con el render existente para comprobar la sintaxis documentada; no es una nueva obra ni evaluación gráfica.

No se repiten suites del motor o campañas acreditadas porque no cambió su código. El fallo inicial del arnés por esperar el informe completo en stdout y el rechazo de borrado intermedio de referencias se conservan descritos, junto con sus alternativas seguras; no son defectos ocultados del módulo ni acciones pendientes.

## Distribuibles e integridad

| ZIP | SHA-256 |
|---|---|
| inspeccion-trazos-0.1.0-rc.1.zip | d22b27921ccbf9c9a93654b55779a95100889f8ae8a26ce7da3007d199a62371 |
| organizador-estudio-2.0.0-rc.1.zip | cae7150fe0a0bd3cdae4667e7857b8f086a464a2d3dae29dae0b86da1f763446 |
| validacion-secuencia-0.1.0-rc.1.zip | 8274791aa98fb08b23edcc4fb01e630aa4f394ba2dbe147edbb367e22af46acd |

Ubicación: `output/releases/TS-OT-SKILLS-IMPLEMENTATION-001/packages/`. Cada ZIP incluye su carpeta raíz, instalación y manifiestos. Comprobar la suma externa antes de instalar, extraer sin mezclar versiones y verificar la copia compartida del módulo. No se afirma registro nativo en otros entornos ni equivalencia entre modelos por superar estos controles.

## Estado y conservación

Los respaldos del organizador anterior están en `artifacts/backups/TS-OT-SKILLS-IMPLEMENTATION-001/`; pruebas, capturas de datos, fallos iniciales y expediente completo en `artifacts/evidence/TS-OT-SKILLS-IMPLEMENTATION-001/`; extracciones independientes en `artifacts/generated/TS-OT-SKILLS-IMPLEMENTATION-001/`. Se mantienen ignorados según política, sin mover ni borrar los originales. Fuentes, contratos, informe y distribuibles quedan visibles para revisión.

**Árbol con cambios intencionales sin consolidar**: seis archivos rastreados modificados del organizador y archivos nuevos de los tres skills, este cierre y tres paquetes. No se oculta esa diferencia: el mandato prohíbe commits y push. `modifications.json` inventaría hashes y el manifiesto del expediente cubre sus propios archivos sin circularidad. ZIP de evidencia: `artifacts/evidence/TS-OT-SKILLS-IMPLEMENTATION-001/OT-SKILLS-IMPLEMENTATION-001-evidencias.zip`; su verificación exterior queda en verificacion-entrega.json.

Se detiene la operación pendiente de evaluación del arquitecto y del Owner. No se ha registrado todavía organizador-trazos ni se promociona ningún candidato por estos controles documentales.
