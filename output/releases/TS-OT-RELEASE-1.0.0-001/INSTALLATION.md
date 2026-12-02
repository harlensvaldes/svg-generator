# Instalación y comprobación de la release

Verificar primero `packages/SHA256SUMS.txt` contra los cuatro ZIP. Cada uno contiene `INVENTORY.txt`, `MANIFEST.json` y `SHA256SUMS.txt`; el manifiesto excluye su propio hash y el de las sumas, y las sumas incluyen el manifiesto. Conservar distribuciones anteriores y respaldar los destinos. No sustituir configuración ni otros perfiles.

Para un skill independiente, extraer su carpeta raíz en un destino nuevo, verificar su manifiesto y copiar la carpeta completa a `.agents/skills/<nombre>/`. Seguir su `INSTALLATION.md`: no requiere los otros dos skills ni instala un agente. Las tres cargas independientes coinciden exactamente con las incluidas en el agente completo.

Para el agente, extraer `organizador-trazos-1.0.0.zip` en una carpeta nueva y seguir su guía. Copiar solamente `agents/organizador-trazos/`, `.codex/agents/organizador-trazos.toml` y los tres skills. Incorporar la tabla de `adapters/codex/config.fragment.toml` únicamente si falta; si ya existe correctamente, conservar `.codex/config.toml`. No reemplazar el dibujante. La instalación de esta release es de alcance de proyecto, no global.

Conservar una única instalación compartida de las dependencias externas candidatas descritas en [dependency-pins.json](dependency-pins.json). Contratos 1; EditorDocument v2 y pin LF exacto. El ZIP de integración Studio no es un servidor instalable independiente. Node.js 20+ y Python 3.11+ son necesarios para los verificadores documentados. No copiar JS ni algoritmos dentro de los skills.

Desde la raíz del proyecto instalado:

```powershell
python agents/organizador-trazos/verify_install.py --target . --module studio/herramientas/trazos-deterministas --organization-root . --manifest output/releases/TS-OT-RELEASE-1.0.0-001/installed-payload.json
```

En una instalación extraída portable, usar `verify_install.py` y `installed-payload.json` de la raíz del ZIP, indicando las rutas de las dependencias existentes. El verificador comprueba bytes instalados, núcleo embebido, registro nativo y fuentes compartidas fijadas; no modifica el destino. Un PASS no prueba acceso a Studio ni competencia artística.

Abrir una sesión nativa nueva del entorno compatible y seleccionar `organizador-trazos`; separar la identidad recibida antes de leer disco de la comprobación de archivos. No sustituir un rechazo de selector por un agente genérico. Esta release acredita el entorno descrito en [NATIVE-RECOGNITION.md](NATIVE-RECOGNITION.md); no garantiza otros runtimes. Cada trabajo real requiere validar por separado integridad, narrativa y guardado/reapertura según los procedimientos conservados.

Comprobación de paquetes en este repositorio:

```powershell
python scripts/check_organizer_packages.py --generated output/releases/TS-OT-RELEASE-1.0.0-001 --out artifacts/generated/TS-OT-RELEASE-1.0.0-001/package-recheck.json
```

La verificación de esquemas usa `scripts/check_organizer_release.py`, Skill Creator `quick_validate.py`, PyYAML y jsonschema como dependencias de comprobación, fuera del producto. Se ensayó la instalación extraída y los tres skills separados. No ejecutar de nuevo prepare/build/install sobre una release sellada: esos pasos preservan baselines y paquetes existentes y están destinados a esta construcción autorizada.
