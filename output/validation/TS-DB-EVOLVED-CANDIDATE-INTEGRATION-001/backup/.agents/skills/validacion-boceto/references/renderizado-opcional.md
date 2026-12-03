# Renderizado SVG opcional · PyMuPDF/MuPDF

Vía observada en FINAL-EVIDENCE-REVIEW-001: PyMuPDF/MuPDF **1.26.6**, disponible en el Python de aquella revisión. Cinco SVG existentes se renderizaron secuencialmente a dimensiones nativas y sin advertencias del renderizador. No se repitió extracción ni se desactivó sandbox. La disponibilidad en otra máquina debe comprobarse; no es dependencia obligatoria de este skill.

Comprobar disponibilidad en el entorno autorizado: `python -c "import fitz; print(fitz.VersionBind)"` (módulo proporcionado por PyMuPDF; no confundir con otro paquete llamado fitz). Si no está disponible, usar otro renderizador aprobado o declarar SVG NO VERIFICADO; este documento no autoriza instalar dependencias.

Procedimiento reproducible, sobre un SVG existente y con destino nuevo:

```python
from pathlib import Path
import fitz
source = Path('diagnostico.svg')
destination = Path('render-nuevo.png')
if destination.exists():
    raise FileExistsError(destination)
fitz.TOOLS.mupdf_warnings(reset=True)
with fitz.open(source) as document:
    if len(document) != 1:
        raise ValueError('Expected one SVG page')
    document[0].get_pixmap(matrix=fitz.Matrix(1, 1), alpha=False).save(destination)
print(fitz.VersionBind, fitz.TOOLS.mupdf_warnings(reset=True))
```

Registrar hashes del SVG y PNG, versión, dimensiones, matriz, fondo blanco (`alpha=False`) y advertencias. Inspeccionar visualmente el render frente a original y máscara real. Esta vía rasteriza el SVG; no verifica por sí sola fidelidad, superficies editables, animación, coloreado, compatibilidad de VideoScribe ni equivalencia con todos los visores. Funciones SVG no soportadas, fuentes externas o avisos del visor requieren declarar sus límites. Los fallos de Chromium con sandbox en aquella revisión no justifican desactivarlo. Sin una vía válida, declarar la comprobación correspondiente NO VERIFICADA.
