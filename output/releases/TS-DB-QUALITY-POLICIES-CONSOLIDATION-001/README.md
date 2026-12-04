# Candidatas consolidadas de calidad del dibujante

Distribución final: [candidate-3/packages](candidate-3/packages/MANIFEST.json).
Siete ZIP: el dibujante integrado y sus seis skills individuales, con manifiesto,
inventario, sumas SHA-256, licencia MIT e instrucciones de instalación internas.

| Componente | Versión |
| --- | --- |
| dibujante-bocetos | 1.2.0-rc.3 |
| composicion-prompt-imagen | 0.2.0-rc.3 |
| trazostudio-magenta | 1.1.0-rc.2 |
| formatos-boceto | 0.4.0-rc.2 |
| estilos-ilustracion | 0.2.0-rc.2 |
| estilos-coloreado | 0.2.0-rc.2 |
| validacion-boceto | 0.2.0-rc.2 |

El SHA-256 del paquete integrado es
`be1e884a6f09fbc032625fa4317e51580228c71b9706bd26829c6037d82d51e0`.
Las sumas de los siete ZIP están en [SHA256SUMS.txt](candidate-3/packages/SHA256SUMS.txt).
No se promueve ninguna candidata a estable.

Instalar como superposición sobre un checkout de TrazoStudio, conservando primero
la instalación anterior. Extraer a una carpeta nueva y copiar exclusivamente los
archivos de `MANIFEST.json.files` a su destino. La raíz operativa conserva su
registro `.codex/config.toml` para `agents/dibujante-bocetos.toml`; el paquete no
reemplaza la configuración de otros agentes. Las skills individuales requieren
las dependencias y contratos adyacentes; el integrado es la unidad completa.

Desde la raíz, verificar:

```powershell
.venv/Scripts/python.exe -B -X utf8 scripts/candidate_integration.py dependencies
.venv/Scripts/python.exe -B -X utf8 scripts/package_dibujante_candidate.py verify output/releases/TS-DB-QUALITY-POLICIES-CONSOLIDATION-001/candidate-3/packages/dibujante-bocetos-1.2.0-rc.3-integrado.zip --installed-root .
```

Las cinco skills rc.2 se reutilizaron byte a byte. El primer conjunto de ZIP de
este mandato se conserva localmente, sin sobrescribirlo: contenía rutas personales
heredadas en el compositor y el integrado. La copia portable tiene identidades
rc.3 nuevas. También se conservan intactos los siete paquetes predecesores; cinco
copias revisadas están en `previous-packages/`, y las dos con rutas personales
permanecen locales. Su manifiesto original enumera los siete y sirve como registro
histórico, no como inventario de archivos publicados en esa carpeta.

`retired-source-metadata/` conserva los 17 metadatos de instalación obsoletos que
ya estaban ausentes de la fuente activa al iniciar el mandato. Son copias exactas
del HEAD previo, no instrucciones para la instalación actual.

Resultados, procedencia, preservación y límites:
[cierre](../../../docs/closures/TS-DB-QUALITY-POLICIES-CONSOLIDATION-001/RESULTS.md).
