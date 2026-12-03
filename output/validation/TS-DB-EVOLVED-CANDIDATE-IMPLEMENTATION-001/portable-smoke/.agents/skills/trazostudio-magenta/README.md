# trazostudio-magenta · 1.0.0

Primera distribución estable de este componente en DB-RELEASE-1.0.0-001, por decisión del Owner y del arquitecto. Promoción documental: no cambia comportamiento ni reclasifica campañas anteriores.

## Capacidades

Interpreta brief y construye/ejecuta, si existe herramienta autorizada, bocetos raster magenta en variantes básica y avanzada; conserva prompts normativos y originales; inspecciona y corrige dentro del presupuesto autorizado. No extrae ni certifica automáticamente SVG, color o animación.

## Instalación individual

Extraer el ZIP conservando la carpeta `trazostudio-magenta/` completa y colocarla en `.agents/skills/trazostudio-magenta/` de un proyecto o en el directorio de skills soportado por el entorno. Consultar [INSTALLATION.md](INSTALLATION.md). Entrada: [SKILL.md](SKILL.md). No necesita los expedientes históricos del repositorio.

## Dependencias

Obligatorio para generación real: herramienta de imágenes disponible y autorizada; sin ella se entrega prompt y se declara ausencia de generación. Para inspección: visión/visor y, cuando proceda, lectura de píxeles. Opcional: validacion-boceto en carpeta hermana; sin él se aplica references/validation.md y se declaran límites. Formatos-boceto es dependencia del agente completo, no de esta instalación individual.

## Limitaciones

Variabilidad inherente a la generación artística y posibles incumplimientos del generador; dificultades locales en ojos, pestañas y detalles densos; posibles irregularidades de extracción; dependencia de herramientas visuales y renderizadores disponibles. Es necesario validar cada encargo. Coloreado y animación quedan fuera de la responsabilidad del dibujante. Las zonas seguras internas siguen pendientes de evaluación empírica. Estas limitaciones se comunican cuando afectan al resultado concreto; la promoción no aprueba retrospectivamente candidatos indeterminados.

## Portabilidad y evidencia

Las instrucciones y referencias son transportables como documentos. La release verifica estructura, referencias operativas, integridad de copias e instalación; el resolver/adaptador se prueban en Python 3.12 con Pillow disponible. Esto no demuestra integración nativa ni resultados artísticos equivalentes en todos los entornos/proveedores. Una función sin herramienta o evidencia se declara NO VERIFICADA.

## Integridad

`INVENTORY.txt` lista el contenido; `MANIFEST.json` identifica componente/versión y hashes de carga; `SHA256SUMS.txt` cubre todos los archivos excepto a sí mismo. Verificar el SHA-256 externo del ZIP antes de instalar. No se incluyen credenciales, sesiones o campañas experimentales.
