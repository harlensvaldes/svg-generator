"""Local HTTP interface for image conversion."""

import base64
import io
from pathlib import Path
import zipfile

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool

from svg_generator import ConversionError, TraceOptions, convert_image

ROOT = Path(__file__).resolve().parent.parent
STATIC = Path(__file__).parent / "static"
MAX_UPLOAD_BYTES = 12 * 1024 * 1024

app = FastAPI(title="Trazo Studio", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/api/demo")
def demo():
    return FileResponse(ROOT / "examples/referencias/julio-cesar/julio-cesar.png", media_type="image/png")


def _convert(data, threshold, width, pupils, shadows, strength, spacing, simplify=0.65):
    common = {"threshold": threshold}
    strokes = convert_image(data, TraceOptions(**common, stroke_color="#000000", stroke_width=width, pupils=pupils,
                                                simplify_tolerance=simplify))
    color = convert_image(data, TraceOptions(layer="colors", color_format="png"))
    files = {"trazos.svg": (strokes.svg.encode("utf-8"), "image/svg+xml"),
             "color.png": (color.png, "image/png")}
    reports = [strokes.report, color.report]
    if shadows:
        shade = convert_image(data, TraceOptions(**common, shadows_only=True, shadow_format="png",
                                                 shadow_strength=strength, shadow_spacing=spacing))
        files["sombras.png"] = (shade.png, "image/png")
        reports.append(shade.report)
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for name, (payload, _) in files.items():
            z.writestr(name, payload)
    return {
        "width": strokes.width, "height": strokes.height,
        "paths": len(strokes.strokes),
        "warnings": list(dict.fromkeys(w for report in reports for w in report["warnings"])),
        "files": {name: {"mime": mime, "data": base64.b64encode(payload).decode("ascii")}
                  for name, (payload, mime) in files.items()},
        "zip": base64.b64encode(archive.getvalue()).decode("ascii"),
    }


@app.post("/api/convert")
async def convert(file: UploadFile = File(...), threshold: int | None = Form(None),
                  width: float | None = Form(None), pupils: str = Form("trace"),
                  shadows: bool = Form(True), strength: float = Form(0.65),
                  spacing: float = Form(6), simplify: float = Form(0.65)):
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    await file.close()
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "La imagen supera el límite de 12 MB.")
    try:
        return await run_in_threadpool(_convert, data, threshold, width, pupils, shadows, strength, spacing, simplify)
    except (ConversionError, ValueError) as error:
        raise HTTPException(422, str(error)) from error
