"""Reproduce the local VideoScribe experiment with the user's sample image."""
import base64
from pathlib import Path
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from studio.app import _convert, _paint_package

source = next((Path.home() / "Downloads").glob("Soldats*magenta.png"))
data = source.read_bytes()
result = _convert(data, 90, None, "trace", False, .65, 6, simplify=3,
                  filename="soldados.png", ink_mode="magenta")
package = _paint_package(data, base64.b64decode(result["mask_preview_png"]),
    base64.b64decode(result["files"]["trazos.svg"]["data"]), 48, "magenta", "soldados.png")
here = Path(__file__).resolve().parent
with zipfile.ZipFile(__import__("io").BytesIO(package)) as archive:
    for name in archive.namelist():
        (here / Path(name).name).write_bytes(archive.read(name))
print("Trazos:", result["paths"], "Paquete:", len(package), "bytes")
