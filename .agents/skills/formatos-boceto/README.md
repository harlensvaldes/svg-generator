# formatos-boceto · 0.3.0

Primera distribución estable de este componente en DB-RELEASE-1.0.0-001, por decisión del Owner y del arquitecto. Promoción documental: no cambia comportamiento ni reclasifica campañas anteriores.

## Capacidades

Resuelve relación de aspecto, orientación, dimensiones y composición; interpreta destinos de publicación mediante catálogo; produce contratos de salida y adapta lienzos PNG RGB/RGBA opacos sin escalar ni recortar tinta. No decide sujeto, pose, expresión, técnica artística ni aprobación.

## Instalación individual

Extraer el ZIP conservando la carpeta `formatos-boceto/` completa y colocarla en `.agents/skills/formatos-boceto/` de un proyecto o en el directorio de skills soportado por el entorno. Consultar [INSTALLATION.md](INSTALLATION.md). Entrada: [SKILL.md](SKILL.md). No necesita los expedientes históricos del repositorio.

## Dependencias

Obligatorio: lector de instrucciones/JSON; para ejecutar resolver, Python 3 (probado en 3.12). El adaptador y pruebas de imagen requieren Pillow (probado 13.0.0). Opcional: herramientas de medición de imagen. No requiere TrazoStudio ni otro skill.

## Limitaciones

Variabilidad inherente a la generación artística y posibles incumplimientos del generador; dificultades locales en ojos, pestañas y detalles densos; posibles irregularidades de extracción; dependencia de herramientas visuales y renderizadores disponibles. Es necesario validar cada encargo. Coloreado y animación quedan fuera de la responsabilidad del dibujante. Las zonas seguras internas siguen pendientes de evaluación empírica. Estas limitaciones se comunican cuando afectan al resultado concreto; la promoción no aprueba retrospectivamente candidatos indeterminados.

## Portabilidad y evidencia

Las instrucciones y referencias son transportables como documentos. La release verifica estructura, referencias operativas, integridad de copias e instalación; el resolver/adaptador se prueban en Python 3.12 con Pillow disponible. Esto no demuestra integración nativa ni resultados artísticos equivalentes en todos los entornos/proveedores. Una función sin herramienta o evidencia se declara NO VERIFICADA.

## Integridad

`INVENTORY.txt` lista el contenido; `MANIFEST.json` identifica componente/versión y hashes de carga; `SHA256SUMS.txt` cubre todos los archivos excepto a sí mismo. Verificar el SHA-256 externo del ZIP antes de instalar. No se incluyen credenciales, sesiones o campañas experimentales.

## Catálogo y uso

Desde esta carpeta:

```text
python scripts/resolve_format.py validate
python scripts/resolve_format.py list
python scripts/resolve_format.py resolve "tortuga karateka para YouTube Shorts"
python -m unittest discover -s tests -v
```

El catálogo conserva su revisión de datos `2026.12.01-rc.2` y contrato `2.0`; son identificadores de datos y esquema, no versiones del componente. No se han reverificado ni cambiado las especificaciones de plataforma en esta promoción. Se conservan las fechas y clasificaciones de fuentes oficiales, presets internos y datos no verificados. El catálogo incluye YouTube, Meta/Instagram/Facebook, TikTok, LinkedIn, Pinterest, Snapchat, X y formatos genéricos/presentación; consultar `resolve_format.py list` para la lista exacta. La resolución de publicación no acredita la capacidad del exportador: las capacidades registradas de GIF/MP4 siguen limitadas a 640 px de lado mayor. Los datos pueden cambiar y requieren reverificación antes de afirmarlos vigentes.
