# validacion-boceto · 0.1.2

Primera distribución estable de este componente en DB-RELEASE-1.0.0-001, por decisión del Owner y del arquitecto. Promoción documental: no cambia comportamiento ni reclasifica campañas anteriores.

## Capacidades

Inspecciona fidelidad al brief, técnica, encuadre, tinta y utilidad estática; separa conformidad gráfica, calidad funcional y recomendación de entrega; compara original, máscara y render cuando existan herramientas. No genera imágenes ni certifica coloreado o animación.

## Instalación individual

Extraer el ZIP conservando la carpeta `validacion-boceto/` completa y colocarla en `.agents/skills/validacion-boceto/` de un proyecto o en el directorio de skills soportado por el entorno. Consultar [INSTALLATION.md](INSTALLATION.md). Entrada: [SKILL.md](SKILL.md). No necesita los expedientes históricos del repositorio.

## Dependencias

Obligatorio: brief y contrato gráfico suministrados por el consumidor; visión/visor para juicio visual. Para mediciones, extracción o render: herramientas respectivas disponibles y autorizadas; sin ellas, comprobaciones NO VERIFICADAS. Opcional: Pillow, motor TrazoStudio o equivalente identificado, navegador/CairoSVG/PyMuPDF u otro renderizador aprobado. No exige otro skill: puede recibir el contrato como entrada.

## Limitaciones

Variabilidad inherente a la generación artística y posibles incumplimientos del generador; dificultades locales en ojos, pestañas y detalles densos; posibles irregularidades de extracción; dependencia de herramientas visuales y renderizadores disponibles. Es necesario validar cada encargo. Coloreado y animación quedan fuera de la responsabilidad del dibujante. Las zonas seguras internas siguen pendientes de evaluación empírica. Estas limitaciones se comunican cuando afectan al resultado concreto; la promoción no aprueba retrospectivamente candidatos indeterminados.

## Portabilidad y evidencia

Las instrucciones y referencias son transportables como documentos. La release verifica estructura, referencias operativas, integridad de copias e instalación; el resolver/adaptador se prueban en Python 3.12 con Pillow disponible. Esto no demuestra integración nativa ni resultados artísticos equivalentes en todos los entornos/proveedores. Una función sin herramienta o evidencia se declara NO VERIFICADA.

## Integridad

`INVENTORY.txt` lista el contenido; `MANIFEST.json` identifica componente/versión y hashes de carga; `SHA256SUMS.txt` cubre todos los archivos excepto a sí mismo. Verificar el SHA-256 externo del ZIP antes de instalar. No se incluyen credenciales, sesiones o campañas experimentales.
