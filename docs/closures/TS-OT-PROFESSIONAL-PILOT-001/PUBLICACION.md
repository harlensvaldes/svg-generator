# Publicación autorizada — 2 de diciembre de 2026

El Owner solicitó «commit y push de todo el trabajo» después del cierre del piloto. Se publica la integración de organizador-trazos 1.0.0-rc.1, los tres skills candidatos, sus cuatro paquetes originales, los informes de implementación/integración y el piloto. La autorización no promueve versiones ni cambia los FAIL o la aceptación artística pendiente.

[ZIP portable del piloto](../../../output/releases/TS-OT-PROFESSIONAL-PILOT-001/packages/OT-PROFESSIONAL-PILOT-001-evidencias-publicacion.zip) · [SHA-256](../../../output/releases/TS-OT-PROFESSIONAL-PILOT-001/packages/OT-PROFESSIONAL-PILOT-001-evidencias-publicacion.zip.sha256) · [Verificación](../../../output/releases/TS-OT-PROFESSIONAL-PILOT-001/packages/publicacion-verificacion.json).

Extraer en una carpeta nueva y abrir INFORME.md y COMPARACION.md: contiene las variantes, proyectos, capturas, decisiones, inversiones y validaciones. Se preservan 172 archivos de evidencia sin cambios; únicamente el encargo de sesión sustituye rutas privadas del equipo por una referencia portable. Se añade una nota de publicación y se reconstruyen los manifiestos con las huellas originales y publicadas. El ZIP original local, sus 175 entradas y su SHA-256 permanecen intactos.

Comprobaciones previas sobre el contenido que se publica:

| Comprobación | Resultado |
|---|---|
| Python unittest | 293 PASS |
| JavaScript de Studio | 174 PASS |
| trazos-deterministas | 116 PASS |
| Instalación nativa, manifiesto del paquete | 52 archivos comprobados, PASS; dependencia y pin compatibles |
| Paquete portable del piloto | 176 entradas; CRC, inventario y sumas verificados |
| Protección de originales | Copia de los 82 archivos pendientes anterior a preparar la publicación; paquetes aceptados sin reescritura |

La revisión del índice detectó que `text=auto` convertía los 38 finales CRLF de `agents/organizador-trazos/dependencies.json` a LF. Se añade `agents/organizador-trazos/** -text` a `.gitattributes` y se vuelve a preparar esa carpeta, preservando los bytes aceptados y su manifiesto. No cambia el contenido profesional del agente. La advertencia previa de cinco líneas del README del skill también corresponde a CRLF, sin espacios finales reales; se comprueba whitespace respetando esos finales deliberadamente conservados.

Destino comprobado: `https://github.com/harlensvaldes/trazoStudio.git`, rama `main`, base remota `d112c6d5326f065223afe29cab9785110f57982d`, igual a la base local. Las otras cinco worktrees están limpias y sus ramas ya están incorporadas a main. El hook pre-push existente de Git LFS se conserva; el envío será ordinario, sin force-push.

Los caches, perfiles, respaldos y expedientes locales completos permanecen en sus ubicaciones ignoradas. El paquete portable seleccionado permite consultar el piloto desde otro clon sin publicar indiscriminadamente esos almacenes. El estado histórico «sin commits/push» del informe original corresponde a su cierre anterior a esta autorización.
