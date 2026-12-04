# Candidatos reconciliados con el runtime consolidado

TS-IA-RUNTIME-RECONCILIATION-001. Nuevas distribuciones, sin promoción estable:

- [optimizacion-geometrica 0.1.0-rc.2](packages/optimizacion-geometrica-0.1.0-rc.2.zip)
- [organizador-trazos 1.1.0-rc.2](packages/organizador-trazos-1.1.0-rc.2.zip)
- [dibujante-bocetos 1.1.0-rc.2](packages/dibujante-bocetos-1.1.0-rc.2.zip)

Los tres ZIP de skills estables incluidos son copias exactas de sus distribuciones previas. [SHA256SUMS](packages/SHA256SUMS.txt), [paquetes del organizador](packages.json) y [paquete del dibujante](drawing-package.json). Cada archivo contiene licencia, MANIFEST, INVENTORY y sumas internas. Los ZIP históricos no se sustituyeron.

## Instalación y preflight

Extraer en una carpeta nueva. Verificar primero CRC, SHA externo, manifiesto y sumas internas. Conservar los bytes extraídos: no transformar finales de línea, encoding, BOM ni JSON. Incorporar el fragmento `adapters/codex/config.fragment.toml` a la configuración existente; no sustituir otras tablas. Instalar las rutas de skills/agente indicadas en el INSTALLATION.md de cada paquete. El runtime de Studio/toolkit es externo, no está duplicado dentro de los ZIP.

Organizador, desde la raíz de la instalación extraída:

```text
python verify_install.py --target . --module RUTA_TOOLKIT --organization-root RUTA_STUDIO --manifest installed-payload.json
```

Dibujante, desde su instalación extraída:

```text
python -B scripts/candidate_integration.py dependencies
```

En el checkout reconciliado, `python -B scripts/reconcile_runtime_candidates.py verify` comprueba los seis ZIP, la equivalencia del skill independiente con el incluido, ambas instalaciones extraídas, snapshots y ausencia de cambios en instrucciones salvo versiones. Las pruebas focalizadas están en `tests/test_runtime_reconciliation.py`. `prepare` y `build` son pasos de creación de esta revisión: rechazan una preparación/salida existente; no se usan para reconstruir paquetes históricos.

## Política de finales de línea

El compositor 0.1.0-rc.1 se conserva exacto: sus 26 archivos coinciden byte a byte con su ZIP histórico y pasan sus sumas originales. Antes del nuevo lock, se comprobó que las 24 discrepancias se debían únicamente a CRLF frente a LF. El nuevo lock fija los bytes reales de ese payload archivado. No se convierte el compositor ni se cambia su versión.

La distribución ZIP preserva exactamente los LF/CRLF de cada archivo; los hashes de payload/dependencias siguen siendo SHA-256 de bytes crudos. La comparación LF utilizada para demostrar equivalencia no se incorpora al preflight del dibujante. Cambiar una sola terminación de línea, alterar contenido o retirar un archivo sigue rechazándose. El snapshot de fuentes del runtime mantiene su política LF explícita preexistente, junto con el pin de EditorDocument.

El reconocimiento nativo requiere una sesión nueva; fue comprobado para los dos perfiles rc.2, por separado del verificador. No se autoriza generación ni producción al instalar. [Informe](../../../docs/closures/TS-IA-RUNTIME-RECONCILIATION-001/RESULTS.md).
