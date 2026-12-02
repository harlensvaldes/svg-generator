# Publicación del organizador 1.0.0 y consolidación aceptada

El Owner autoriza expresamente crear commit, hacer push al remoto y dejar el árbol limpio. Esta orden sustituye el punto de parada de publicación de los cierres anteriores, que se conservan como registros históricos sin reescribirlos.

Destino comprobado: `origin/main`, repositorio `harlensvaldes/trazoStudio`. Base previa `3aef75b0dfd11fd93362faa551c0024df70a5ee1`, coincidente con el remoto tras fetch. Publicación ordinaria, sin force push ni tags.

Se seleccionan los 129 archivos del inventario de release correspondientes a fuentes, pruebas, documentación, perfiles, skills y cuatro paquetes estables, junto con este cierre y sus dos inventarios. Incluyen las operaciones estructuradas, su endurecimiento, la corrección diferenciada de persistencia flatColor, la adaptación profesional y los cierres artísticos. No se modifica la implementación durante esta consolidación. Las dependencias siguen siendo studio-organization 0.1.0-rc.2 y trazos-deterministas 0.1.0-rc.4; no se promueven. Los FAIL y reservas históricos permanecen.

[Selección exacta](publication-selection.json) · [98 artefactos conservados localmente](excluded-artifacts.json). Estos últimos son descargas, capturas, multimedia y auxiliares de sesiones anteriores: se mantienen en sus rutas con sus hashes, y se excluyen individualmente mediante `.git/info/exclude`. No se borra, traslada ni oculta ningún archivo rastreado. Las exclusiones son locales y no afectan a nuevos mandatos ni al código. Los expedientes completos siguen bajo las rutas ignoradas de `artifacts/`, conforme a la política permanente.

Comprobaciones previas a publicación:

- 218 pruebas JavaScript del producto pasan.
- Módulo determinista: 116 pruebas, 115 pasan y una omisión conservada; cero fallos.
- Cuatro ZIP verificados: CRC, inventarios, 109 entradas de manifiesto y 113 sumas internas; skills individuales idénticos a los del agente.
- Instalación: 57 archivos exactos, contratos y dependencias fijadas correctos.
- Revisión de fuentes y distribución más escaneo de 225 textos, incluidos los ZIP: sin credenciales o rutas privadas detectadas en la selección.
- Controles positivos de las 98 exclusiones y diez negativos de fuentes, tests, skills, agentes, documentación y futuros destinos: correctos. `git diff --check` correcto.

Tras preparar el índice, los 57 archivos de instalación coinciden también con sus hashes publicados. El chequeo del índice con `git -c core.whitespace=cr-at-eol diff --cached --check` pasa: la comprobación predeterminada señala los CRLF de artefactos bajo `-text`, conservados deliberadamente byte a byte. No se normalizan paquetes o evidencias ni se cambia la configuración de Git para silenciarlo.

La prueba omitida es «cabra paracaidista: inventory, self-consistency and detection on a real document», porque el fixture esperado por esa prueba no está disponible en su ruta. No se presenta como PASS. No se repiten campañas artísticas. El manifiesto de selección describe el estado revisado antes de publicar; los paquetes y evidencias históricas no se regeneran.

El recibo local de ejecución en `artifacts/evidence/TS-OT-PUBLICATION-1.0.0-001/` conserva salidas de comprobación, estado previo, copia de las exclusiones anteriores y verificación posterior de HEAD/remoto y árbol limpio. Este documento no introduce autorreferencias al hash del commit que lo contiene.
