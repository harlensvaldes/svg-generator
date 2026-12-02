# Instalación del agente completo · 1.0.0

1. Verificar el SHA-256 externo y extraer dibujante-bocetos-1.0.0.zip en una carpeta nueva. Revisar MANIFEST.json, INVENTORY.txt y SHA256SUMS.txt desde la carpeta raíz `dibujante-bocetos/`.
2. Elegir un proyecto destino y respaldar las carpetas de los tres skills y el perfil si ya existen. No borrar evidencias ni mezclar versiones.
3. Copiar `.agents/skills/formatos-boceto/`, `.agents/skills/trazostudio-magenta/` y `.agents/skills/validacion-boceto/` completas al proyecto conservando esa estructura. Las tres son obligatorias para el agente completo.
4. Copiar `.codex/agents/dibujante-bocetos.toml`. En un proyecto nuevo puede copiarse `.codex/config.toml` incluido. Si ya hay configuración, incorporar solo la tabla siguiente sin duplicarla ni reemplazar otras tablas:

```toml
[agents.dibujante-bocetos]
description = "Especialista en crear dibujos y bocetos para TrazoStudio."
config_file = "agents/dibujante-bocetos.toml"
```

5. Verificar bytes y versiones contra manifiestos. Abrir una sesión nueva de un runtime Codex con soporte de perfiles de agentes y comprobar selección nativa y versión recibida antes de generar. El reconocimiento puede depender de configuración/habilitación del entorno; no se garantiza por copiar archivos.
6. Suministrar el brief y herramientas disponibles; aplicar SKILL.md de cada dependencia. Sin soporte nativo, el perfil puede consultarse como documentación, declarando explícitamente esa modalidad; no presentarla como integración nativa acreditada.

Instalación individual: cada ZIP de skill contiene una carpeta raíz con su nombre; copiarla completa al directorio de skills del entorno elegido. Consultar su INSTALLATION.md y dependencias; los tres se pueden instalar por separado. validacion-boceto recibe el contrato del consumidor; trazostudio-magenta utiliza su validación local si el skill hermano no existe. No instalar paquetes Python automáticamente: Python/Pillow y herramientas de generación, visión/extracción/render dependen del alcance solicitado. PyMuPDF es opcional, con procedimiento en las referencias del validador y generador.

Comprobación de paquetes realizada en directorios extraídos independientes del proyecto: manifiestos, referencias operativas, validación estructural y pruebas del resolver/adaptador. Eso prueba transporte de archivos y ejecución acotada; no prueba registro nativo en Claude, Gemini, otros proveedores o todas las versiones de Codex.
