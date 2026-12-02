# Instalación · trazos-deterministas 0.1.0-rc.4

## Requisitos

- Node.js 20 o posterior (probado con 22.17.0). Sin dependencias de npm.
- Para el visor: un navegador actual. No necesita servidor ni conexión.
- Para reconstruir el paquete: Python 3 (solo biblioteca estándar).

## Dentro del repositorio de TrazoStudio

El módulo vive en `studio/herramientas/trazos-deterministas/` y usa directamente `studio/static/editor-document.js`. No hay nada que instalar:

```powershell
cd studio\herramientas\trazos-deterministas
node --test
node bin\trazos.js help
```

## Desde el paquete distribuible

1. Comprobar el SHA-256 del ZIP con el archivo `.sha256` que lo acompaña.
2. Extraerlo en una carpeta nueva. La carpeta raíz es `trazos-deterministas/`.
3. Verificar el contenido con `SHA256SUMS.txt`. Con PowerShell, desde la carpeta raíz:

   ```powershell
   Get-Content SHA256SUMS.txt | ForEach-Object { $h, $f = $_ -split '  ', 2; if ((Get-FileHash $f -Algorithm SHA256).Hash.ToLower() -ne $h) { "DIFERENTE: $f" } }
   ```

   Sin salida significa que todos los archivos coinciden. Donde exista, `sha256sum -c SHA256SUMS.txt` hace lo mismo.
4. Ejecutar las pruebas: `node --test`. Las comprobaciones sobre los proyectos del repositorio se omiten si esos archivos no están.
5. Usar `node bin/trazos.js` o abrir `viewer/index.html`.

Fuera del repositorio, el módulo carga `vendor/editor-document.js`, una copia literal del archivo de TrazoStudio. `MANIFEST.json` y `editor-document.lock.json` indican su SHA-256. Si se coloca el paquete dentro de un repositorio de TrazoStudio, en `studio/herramientas/`, se usa el archivo del repositorio.

## Comprobar qué EditorDocument se está usando

```powershell
node -e "console.log(require('./src/node.js').toolkit().editorDocument)"
```

`matches: true` indica que coincide con la versión fijada. Si es `false`, el validador devuelve `INDETERMINADO` en `herramienta.editor-document`: hay que revisar los cambios de `EditorDocument`, volver a ejecutar las pruebas y, si procede, actualizar `editor-document.lock.json`.

rc.3 fija el archivo que añade `EditorDocument.pruneEmpty` y mantiene los contratos anteriores. El SHA-256 se calcula con finales de línea LF y el tamaño normalizado figura en `bytesLf`; la construcción verifica la huella antes de copiar el archivo a `vendor/`. El manifiesto de esta candidata identifica `TS-OT-STUDIO-INTEGRATION-001`. Conservar la distribución rc.2 en su ubicación histórica y extraer rc.3 en otra carpeta.

## Actualizar o retirar

El módulo no escribe fuera de las rutas de salida que se le indican y no modifica ningún otro componente. Para retirarlo basta borrar su carpeta. Antes de sustituir una versión por otra, conservar los resultados y registros de inversiones que se quieran mantener: un registro pertenece a la huella de un D0 concreto y sigue siendo válido con cualquier versión que conserve el contrato `1`.
