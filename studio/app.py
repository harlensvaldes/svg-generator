"""Local HTTP interface for image conversion."""

import base64
from dataclasses import replace
import io
import json
import math
from pathlib import Path
import re
import unicodedata
import zipfile
from xml.etree import ElementTree
from concurrent.futures import CancelledError, ThreadPoolExecutor
from threading import Event, Lock
from time import monotonic, perf_counter
from typing import Annotated
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image
import numpy as np
from starlette.concurrency import run_in_threadpool

from svg_generator import ConversionError, TraceOptions, convert_image
from svg_generator.image import decode_rgba, prepare_image
from svg_generator.engine import _prepare_tracing_image
from svg_generator.color_regions import _color_selection, color_layer
from svg_generator.mask_color import edited_color_selection
from svg_generator.paint_reveal import paint_outline_svg, paint_reveal_svg, prepare_paint_image
from studio.animation import encode_gif, MAX_FRAME_BYTES, MAX_FRAMES, MAX_TOTAL_BYTES
from studio.grouping import router as grouping_router
from studio.flat_color_api import router as flat_color_router

ROOT = Path(__file__).resolve().parent.parent
STATIC = Path(__file__).parent / "static"
MAX_UPLOAD_BYTES = 12 * 1024 * 1024
MAX_ARCHIVE_BYTES = 64 * 1024 * 1024
JOBS = {}
JOB_LOCK = Lock()
WORKERS = ThreadPoolExecutor(max_workers=2)
JOB_TTL = 600

app = FastAPI(title="Trazo Studio", docs_url=None, redoc_url=None)
app.include_router(grouping_router)
app.include_router(flat_color_router)
app.mount("/static", StaticFiles(directory=STATIC), name="static")
app.mount("/herramientas/trazos-deterministas", StaticFiles(directory=ROOT / "studio" / "herramientas" / "trazos-deterministas"), name="trazos-deterministas")


def _studio_error(error):
    message = str(error)
    if message == "No ink selected with the current settings":
        return "No se ha seleccionado tinta con estos ajustes. Ajusta la máscara antes de generar capas; se conservan las capas anteriores."
    if message == "No visible magenta ink found; use magenta outlines on the image":
        return "No se encontró tinta magenta visible. Utiliza una imagen con trazos magenta."
    return message


@app.get("/api/animation/gif")
def animation_gif_status():
    return {"available": True}


@app.post("/api/animation/gif")
async def animation_gif(frames: list[UploadFile] = File(...), fps: int = Form(10)):
    if not 2 <= len(frames) <= MAX_FRAMES:
        raise HTTPException(422, "Número de fotogramas no válido.")
    payloads = []
    total = 0
    try:
        for frame in frames:
            data = await frame.read(MAX_FRAME_BYTES + 1)
            total += len(data)
            if len(data) > MAX_FRAME_BYTES or total > MAX_TOTAL_BYTES:
                raise HTTPException(413, "La animación supera el tamaño permitido.")
            payloads.append(data)
        result = await run_in_threadpool(encode_gif, payloads, fps)
        return Response(result, media_type="image/gif")
    except ValueError as error:
        raise HTTPException(422, str(error)) from error
    finally:
        for frame in frames:
            await frame.close()


def _package_name(filename):
    """Produce a portable, safe name for the archive and its contents."""
    leaf = (filename or "imagen").replace("\\", "/").rsplit("/", 1)[-1]
    stem = leaf.rsplit(".", 1)[0] if "." in leaf else leaf
    ascii_name = unicodedata.normalize("NFKD", stem).encode("ascii", "ignore").decode("ascii")
    name = re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")[:80].rstrip("-")
    return name or "imagen"


def _outer_width_limit(root):
    """Conservative width bound from SVG line/curve control point hulls."""
    view = [float(n) for n in root.get("viewBox", "").split()]
    if len(view) != 4 or not all(math.isfinite(n) for n in view) or view[2] <= 0 or view[3] <= 0:
        raise ValueError("El lienzo SVG no es válido.")
    left, top, canvas_width, canvas_height = view
    limit = 12.0
    found = False
    for path in root.findall("{http://www.w3.org/2000/svg}path"):
        if path.get("data-outline") != "outer":
            continue
        found = True
        data = path.get("d", "")
        if any(command not in "MLC" for command in re.findall(r"[a-df-zA-DF-Z]", data)):
            raise ValueError("El trazado exterior contiene comandos no compatibles.")
        values = [float(n) for n in re.findall(r"[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?", data)]
        if not values or len(values) % 2 or not all(math.isfinite(v) for v in values):
            raise ValueError("El trazado exterior no es válido.")
        for x, y in zip(values[::2], values[1::2]):
            limit = min(limit, 2 * (x-left), 2 * (left+canvas_width-x),
                        2 * (y-top), 2 * (top+canvas_height-y))
    return max(0.0, math.floor(limit * 2 + 1e-7) / 2) if found else None


def _resize_outer(archive_bytes, width):
    if not math.isfinite(width) or not 1 <= width <= 12:
        raise ValueError("El grosor exterior debe estar entre 1 y 12 px.")
    try:
        with zipfile.ZipFile(io.BytesIO(archive_bytes)) as source:
            infos = source.infolist()
            names = [entry.filename for entry in infos]
            legacy = {"trazos.svg", "color.png", "color.svg", "sombras.png"}
            if "trazos.svg" in names and set(names) <= legacy:
                stroke_name = "trazos.svg"
            else:
                match = re.fullmatch(r"([a-z0-9]+(?:-[a-z0-9]+)*)/\1-trazos\.svg", next(
                    (name for name in names if name.endswith("-trazos.svg")), ""))
                if not match:
                    raise ValueError("El archivo de capas no es válido.")
                base = match.group(1)
                stroke_name = f"{base}/{base}-trazos.svg"
                allowed = {stroke_name, f"{base}/{base}-color.png", f"{base}/{base}-color.svg", f"{base}/{base}-sombras.png"}
                if not set(names) <= allowed:
                    raise ValueError("El archivo de capas no es válido.")
            if (len(names) != len(set(names))
                    or sum(entry.file_size for entry in infos) > MAX_ARCHIVE_BYTES):
                raise ValueError("El archivo de capas no es válido.")
            files = {entry.filename: source.read(entry) for entry in infos}
        root = ElementTree.fromstring(files[stroke_name])
        if root.tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError("El SVG no es válido.")
        paths = [path for path in root if path.tag == "{http://www.w3.org/2000/svg}path"
                 and path.get("data-outline") == "outer"]
        if not paths:
            raise ValueError("No hay bordes exteriores detectados en este SVG.")
        limit = _outer_width_limit(root)
        if limit is None or width > limit:
            raise ValueError("El grosor excede el margen disponible del lienzo; genera de nuevo con ese grosor.")
        for path in paths:
            path.set("stroke-width", f"{width:g}")
        ElementTree.register_namespace("", "http://www.w3.org/2000/svg")
        files[stroke_name] = ElementTree.tostring(root, encoding="utf-8", xml_declaration=False)
        output = io.BytesIO()
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as target:
            for name, payload in files.items():
                target.writestr(name, payload)
        return {"svg": base64.b64encode(files[stroke_name]).decode("ascii"),
                "zip": base64.b64encode(output.getvalue()).decode("ascii")}
    except (zipfile.BadZipFile, ElementTree.ParseError, KeyError, RuntimeError, OSError) as error:
        raise ValueError("No se ha podido actualizar el archivo de capas.") from error


@app.post("/api/outer-width")
async def update_outer_width(file: UploadFile = File(...), width: float = Form(...)):
    data = await file.read(MAX_ARCHIVE_BYTES + 1)
    await file.close()
    if len(data) > MAX_ARCHIVE_BYTES:
        raise HTTPException(413, "El archivo de capas es demasiado grande.")
    try:
        return await run_in_threadpool(_resize_outer, data, width)
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


def _export_canvas(svg):
    """Read a bounded, integer-sized SVG canvas without expanding XML entities."""
    try:
        text = svg.decode("utf-8")
        if "<!" in text or "\x00" in text:
            raise ValueError
        root = ElementTree.fromstring(text)
        view = root.get("viewBox", "").split()
        if root.tag != "{http://www.w3.org/2000/svg}svg" or len(view) != 4:
            raise ValueError
        x, y, width, height = (float(value) for value in view)
        if (x != 0 or y != 0 or not math.isfinite(width) or not math.isfinite(height)
                or not width.is_integer() or not height.is_integer() or width < 1 or height < 1
                or width * height > 16000000):
            raise ValueError
        for attr, expected in (("width", width), ("height", height)):
            match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)(?:px)?", root.get(attr, ""))
            if not match or float(match.group(1)) != expected:
                raise ValueError
        return root, (int(width), int(height))
    except (ElementTree.ParseError, TypeError, ValueError, OverflowError, UnicodeDecodeError) as error:
        raise ValueError("El lienzo SVG no es válido.") from error


def _validate_export_strokes(svg):
    root, dimensions = _export_canvas(svg)
    if set(root.attrib) - {"version", "width", "height", "viewBox"}:
        raise ValueError("El SVG de trazos contiene atributos no admitidos.")
    allowed = {"id", "data-outline", "d", "fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin"}
    for path in root:
        try:
            width = float(path.get("stroke-width", ""))
        except ValueError as error:
            raise ValueError("El grosor de trazo no es válido.") from error
        if (path.tag != "{http://www.w3.org/2000/svg}path" or len(path)
                or set(path.attrib) - allowed or not math.isfinite(width) or width <= 0
                or not re.fullmatch(r"[MLCAZmlcaz0-9.,eE+\-\s]+", path.get("d", ""))
                or path.get("fill") != "none"
                or not re.fullmatch(r"#[0-9a-fA-F]{6}", path.get("stroke", ""))
                or any(path.get(name, "round") != "round" for name in ("stroke-linecap", "stroke-linejoin"))):
            raise ValueError("El SVG de trazos contiene elementos no admitidos.")
    return dimensions


def _validate_edited_color_svg(svg, canvas):
    root, dimensions = _export_canvas(svg)
    if dimensions != canvas:
        raise ValueError("Las dimensiones de las capas no coinciden.")
    if set(root.attrib) - {"version", "width", "height", "viewBox"}:
        raise ValueError("El SVG de color contiene atributos no admitidos.")
    allowed = {"id", "d", "fill", "fill-rule", "stroke"}
    for path in root:
        if (path.tag != "{http://www.w3.org/2000/svg}path" or len(path)
                or set(path.attrib) - allowed
                or not re.fullmatch(r"[MLCAZmlcaz0-9.,eE+\-\s]+", path.get("d", ""))
                or not re.fullmatch(r"#[0-9a-fA-F]{6}", path.get("fill", ""))
                or path.get("stroke") != "none"
                or path.get("fill-rule", "evenodd") != "evenodd"):
            raise ValueError("El SVG de color contiene trazados no admitidos.")


def _replace_archive_strokes(archive_bytes, strokes_svg):
    """Replace only the stroke member; retain source color/shadow bytes."""
    try:
        with zipfile.ZipFile(io.BytesIO(archive_bytes)) as source:
            infos = source.infolist()
            names = [entry.filename for entry in infos]
            if (len(names) != len(set(names)) or not 1 <= len(names) <= 4
                    or sum(entry.file_size for entry in infos) > MAX_ARCHIVE_BYTES):
                raise ValueError('El archivo de capas no es válido.')
            candidates = [name for name in names if name == 'trazos.svg' or name.endswith('-trazos.svg')]
            if len(candidates) != 1:
                raise ValueError('El archivo de capas no contiene trazos únicos.')
            stroke_name = candidates[0]
            if stroke_name == 'trazos.svg':
                allowed = {'trazos.svg', 'color.png', 'color.svg', 'sombras.png'}
            else:
                match = re.fullmatch(r'([a-z0-9]+(?:-[a-z0-9]+)*)/\1-trazos\.svg', stroke_name)
                if not match:
                    raise ValueError('El archivo de capas no es válido.')
                base = match.group(1)
                allowed = {f'{base}/{base}-{name}' for name in ('trazos.svg', 'color.png', 'color.svg', 'sombras.png')}
            if not set(names) <= allowed:
                raise ValueError('El archivo de capas contiene entradas no admitidas.')
            if _validate_export_strokes(source.read(stroke_name)) != _validate_export_strokes(strokes_svg):
                raise ValueError('Las dimensiones de los trazos no coinciden.')
            output = io.BytesIO()
            with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as target:
                for name in names:
                    target.writestr(name, strokes_svg if name == stroke_name else source.read(name))
            return output.getvalue()
    except (zipfile.BadZipFile, KeyError) as error:
        raise ValueError('El archivo de capas no es válido.') from error


def _export_edited(archive_bytes, color_svg, color_png, strokes_svg=None):
    """Create a separate archive, preserving original strokes and shadows."""
    try:
        if strokes_svg is not None:
            archive_bytes = _replace_archive_strokes(archive_bytes, strokes_svg)
        with zipfile.ZipFile(io.BytesIO(archive_bytes)) as source:
            infos = source.infolist()
            names = [entry.filename for entry in infos]
            if (len(names) != len(set(names)) or len(infos) > 4
                    or sum(entry.file_size for entry in infos) > MAX_ARCHIVE_BYTES):
                raise ValueError("El archivo de capas no es válido.")
            legacy = {"trazos.svg", "color.png", "color.svg", "sombras.png"}
            if "trazos.svg" in names and set(names) <= legacy:
                stroke_name, shadow_name = "trazos.svg", "sombras.png"
                svg_name, png_name = "color-simplificado.svg", "color-simplificado.png"
            else:
                candidates = [name for name in names if name.endswith("-trazos.svg")]
                match = re.fullmatch(r"([a-z0-9]+(?:-[a-z0-9]+)*)/\1-trazos\.svg", candidates[0] if len(candidates) == 1 else "")
                if not match:
                    raise ValueError("El archivo de capas no es válido.")
                base = match.group(1)
                stroke_name, shadow_name = f"{base}/{base}-trazos.svg", f"{base}/{base}-sombras.png"
                allowed = {stroke_name, shadow_name, f"{base}/{base}-color.png", f"{base}/{base}-color.svg"}
                if not set(names) <= allowed:
                    raise ValueError("El archivo de capas no es válido.")
                svg_name, png_name = f"{base}/{base}-color-simplificado.svg", f"{base}/{base}-color-simplificado.png"
            strokes = source.read(stroke_name)
            shadows = source.read(shadow_name) if shadow_name in names else None
        canvas = _validate_export_strokes(strokes)
        _validate_edited_color_svg(color_svg, canvas)
        with Image.open(io.BytesIO(color_png)) as image:
            if image.format != "PNG" or image.size != canvas:
                raise ValueError("El PNG de color no coincide con el lienzo.")
            image.load()
        output = io.BytesIO()
        with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as target:
            target.writestr(stroke_name, strokes)
            target.writestr(svg_name, color_svg)
            target.writestr(png_name, color_png)
            if shadows is not None:
                target.writestr(shadow_name, shadows)
        return output.getvalue()
    except (zipfile.BadZipFile, ElementTree.ParseError, KeyError, RuntimeError, OSError, Image.DecompressionBombError) as error:
        raise ValueError("No se ha podido preparar el archivo de capas editadas.") from error


@app.post("/api/export-edited")
async def export_edited(file: UploadFile = File(...), color_svg: UploadFile = File(...),
                        color_png: UploadFile = File(...),
                        strokes: Annotated[UploadFile | None, File()] = None):
    uploads = (file, color_svg, color_png) + ((strokes,) if strokes is not None else ())
    try:
        parts = [await upload.read(MAX_ARCHIVE_BYTES + 1) for upload in uploads]
        if any(len(part) > MAX_ARCHIVE_BYTES for part in parts) or sum(map(len, parts)) > MAX_ARCHIVE_BYTES:
            raise HTTPException(413, "Las capas superan el tamaño permitido.")
        try:
            archive = await run_in_threadpool(_export_edited, *parts)
        except ValueError as error:
            raise HTTPException(422, str(error)) from error
        return Response(archive, media_type="application/zip")
    finally:
        for upload in uploads:
            await upload.close()


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})


@app.get("/api/demo")
def demo():
    return FileResponse(ROOT / "examples/referencias/julio-cesar/julio-cesar.png", media_type="image/png")


@app.post('/api/export-strokes')
async def export_strokes(file: UploadFile = File(...), strokes: UploadFile = File(...)):
    try:
        archive_data = await file.read(MAX_ARCHIVE_BYTES + 1)
        stroke_data = await strokes.read(MAX_UPLOAD_BYTES + 1)
        if len(archive_data) > MAX_ARCHIVE_BYTES or len(stroke_data) > MAX_UPLOAD_BYTES:
            raise HTTPException(413, 'Las capas superan el tamaño permitido.')
        try:
            archive = await run_in_threadpool(_replace_archive_strokes, archive_data, stroke_data)
        except ValueError as error:
            raise HTTPException(422, str(error)) from error
        return Response(archive, media_type='application/zip')
    finally:
        await file.close()
        await strokes.close()


def _parse_mask_edits(value):
    try:
        if not isinstance(value, str) or len(value) > 4 * 1024 * 1024:
            raise ValueError()
        edits = json.loads(value)
        if not isinstance(edits, list) or len(edits) > 2000:
            raise ValueError()
        return edits
    except (ValueError, TypeError) as error:
        raise HTTPException(422, "Las correcciones de tinta no son válidas.") from error


def _processing_image(data, options, ink_source=None, *, allow_empty=False):
    if ink_source is None: return prepare_image(data, options, allow_empty=allow_empty)
    prepared = prepare_image(ink_source, options, allow_empty=allow_empty)
    rgba = decode_rgba(data, options.max_pixels)
    if rgba.shape != prepared.rgba.shape or not np.array_equal(rgba[:, :, 3], prepared.rgba[:, :, 3]):
        raise ValueError('La fuente de color no coincide con el lienzo y alfa del boceto original.')
    alpha = rgba[:, :, 3].astype(np.float32) / 255
    rgb = np.clip(np.rint(rgba[:, :, :3] * alpha[:, :, None] + 255 * (1-alpha[:, :, None])), 0, 255).astype(np.uint8)
    return replace(prepared, rgb=rgb, rgba=rgba, alpha=alpha)


async def _ink_source_bytes(upload):
    if upload is None: return None
    try: raw = await upload.read(MAX_UPLOAD_BYTES + 1)
    finally: await upload.close()
    if len(raw) > MAX_UPLOAD_BYTES: raise HTTPException(413, 'El boceto original supera el limite de 12 MB.')
    return raw


def _preview_mask(data, threshold, ink_mode, preprocessing, suppress_dark_texture, pupils, mask_edits=None, ink_source=None, magenta_sensitivity=50, neutral_sensitivity=50, magenta_detector="classic", magenta_amplitude=15.0, magenta_minimum=20.0, magenta_luminance=None):
    options = TraceOptions(threshold=threshold, ink_mode=ink_mode, magenta_sensitivity=magenta_sensitivity, neutral_sensitivity=neutral_sensitivity, magenta_detector=magenta_detector, magenta_amplitude=magenta_amplitude, magenta_minimum=magenta_minimum, magenta_luminance=magenta_luminance, preprocessing=preprocessing,
                           suppress_dark_texture=suppress_dark_texture, pupils=pupils)
    prepared = _processing_image(data, options, ink_source, allow_empty=True)
    tracing, _, _, _ = _prepare_tracing_image(prepared, options, mask_edits, allow_empty=True)
    output = io.BytesIO()
    Image.fromarray(255 - tracing.mask.astype("uint8") * 255).save(output, format="PNG", optimize=True)
    return {"mask_preview_png": base64.b64encode(output.getvalue()).decode("ascii"),
            "width": prepared.width, "height": prepared.height, "ink_pixels": int(tracing.mask.sum()),
            "threshold_used": None if ink_mode == "magenta" else prepared.threshold}


@app.post("/api/mask-preview")
async def preview_mask(file: UploadFile = File(...), threshold: int | None = Form(None),
                       ink_mode: str = Form("all"), magenta_sensitivity: int = Form(50), neutral_sensitivity: int = Form(50), preprocessing: str = Form("none"),
                       suppress_dark_texture: bool = Form(False), pupils: str = Form("trace"),
                       magenta_detector: Annotated[str, Form()] = "classic", magenta_amplitude: Annotated[float, Form()] = 15.0, magenta_minimum: Annotated[float, Form()] = 20.0, magenta_luminance: Annotated[float | None, Form()] = None,
                       mask_edits: Annotated[str, Form()] = "[]", ink_source: Annotated[UploadFile | None, File()] = None):
    try:
        data = await file.read(MAX_UPLOAD_BYTES + 1)
        if len(data) > MAX_UPLOAD_BYTES:
            raise HTTPException(413, "La imagen supera el tamaño permitido.")
        try:
            return await run_in_threadpool(_preview_mask, data, threshold, ink_mode, preprocessing,
                                           suppress_dark_texture, pupils, _parse_mask_edits(mask_edits), await _ink_source_bytes(ink_source), magenta_sensitivity, neutral_sensitivity, magenta_detector, magenta_amplitude, magenta_minimum, magenta_luminance)
        except (ConversionError, ValueError, OSError) as error:
            raise HTTPException(422, _studio_error(error)) from error
    finally:
        await file.close()


def _color_group_variants(data, fill_under_ink=False, smooth=False, inset=2, simplified_only=False, ink_mode="all", mask_edits=None, ink_source=None, magenta_sensitivity=50, neutral_sensitivity=50, magenta_detector="classic", magenta_amplitude=15.0, magenta_minimum=20.0, magenta_luminance=None):
    """Generate an independent comparison without modifying exported layers."""
    if type(inset) is not int or not 0 <= inset <= 3:
        raise ValueError("El margen debe estar entre 0 y 3 px.")
    prepared = _processing_image(data, TraceOptions(ink_mode=ink_mode, magenta_sensitivity=magenta_sensitivity, neutral_sensitivity=neutral_sensitivity, magenta_detector=magenta_detector, magenta_amplitude=magenta_amplitude, magenta_minimum=magenta_minimum, magenta_luminance=magenta_luminance), ink_source)
    selection = _color_selection(prepared, "auto")
    selection = edited_color_selection(prepared, mask_edits, selection=selection)
    variants = {}
    modes = (("simplified", {"merge_distance": 20, "min_component_pixels": 6,
                              "merge_island_pixels": 48, "inset_pixels": inset}),)
    if not simplified_only:
        modes = (("actual", {}),) + modes
    for name, settings in modes:
        # The simplified export can be drawn after the strokes. Leave the ink
        # transparent even when the general color export uses under-ink fill.
        svg, _ = color_layer(prepared, _selection=selection, fill_under_ink=fill_under_ink if name == "actual" else False,
                             smooth=smooth, **settings)
        variants[name] = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return {"width": prepared.width, "height": prepared.height, **variants}


@app.post("/api/color-groups")
async def color_groups(file: UploadFile = File(...), fill_under_ink: bool = Form(False),
                       smooth: bool = Form(False), inset: int = Form(2), simplified_only: bool = Form(False),
                       ink_mode: Annotated[str, Form()] = "all", mask_edits: Annotated[str, Form()] = "[]", ink_source: Annotated[UploadFile | None, File()] = None, magenta_sensitivity: Annotated[int, Form()] = 50, neutral_sensitivity: Annotated[int, Form()] = 50, magenta_detector: Annotated[str, Form()] = "classic", magenta_amplitude: Annotated[float, Form()] = 15.0, magenta_minimum: Annotated[float, Form()] = 20.0, magenta_luminance: Annotated[float | None, Form()] = None):
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    await file.close()
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "La imagen supera el límite de 12 MB.")
    try:
        return await run_in_threadpool(_color_group_variants, data, fill_under_ink, smooth, inset, simplified_only, ink_mode,
                                       _parse_mask_edits(mask_edits), await _ink_source_bytes(ink_source), magenta_sensitivity, neutral_sensitivity, magenta_detector, magenta_amplitude, magenta_minimum, magenta_luminance)
    except (ConversionError, ValueError) as error:
        raise HTTPException(422, _studio_error(error)) from error


def _paint_package(data, mask_data, strokes, brush_width, ink_mode, filename, edited_color_data=None, ink_source=None):
    canvas = _validate_export_strokes(strokes)
    prepared = _processing_image(data, TraceOptions(ink_mode=ink_mode), ink_source) if ink_source is not None else None
    artwork = prepare_paint_image(data, ink_mode=ink_mode, _prepared=prepared)
    color_artwork = artwork
    if edited_color_data is not None:
        with Image.open(io.BytesIO(edited_color_data)) as edited:
            if edited.format != "PNG" or edited.size != canvas:
                raise ValueError("El color editado debe ser un PNG con el mismo lienzo.")
            edited.load()
            color_artwork = edited.convert("RGBA")
    with Image.open(io.BytesIO(mask_data)) as mask:
        if mask.format != "PNG" or mask.size != canvas or artwork.size != canvas:
            raise ValueError("Las capas y la máscara deben tener el mismo lienzo.")
        mask.load()
        outline = paint_outline_svg(artwork, mask, strokes)
        color, _ = paint_reveal_svg(color_artwork, brush_width=brush_width, ink_mask=mask,
                                    artwork_bbox=artwork.getchannel("A").getbbox())
    name = _package_name(filename)
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(f"{name}/{name}-linea-guiada.svg", outline)
        archive.writestr(f"{name}/{name}-color-guiado.svg", color)
    return output.getvalue()


@app.post("/api/paint-reveal")
async def paint_reveal(file: UploadFile = File(...), mask: UploadFile = File(...),
                       strokes: UploadFile = File(...), brush_width: int = Form(24), ink_mode: str = Form("all"),
                       edited_color: Annotated[UploadFile | None, File()] = None, ink_source: Annotated[UploadFile | None, File()] = None):
    uploads = (file, mask, strokes) + ((edited_color,) if edited_color is not None else ())
    try:
        parts = [await upload.read(MAX_UPLOAD_BYTES + 1) for upload in uploads]
        data, mask_data, stroke_data = parts[:3]
        if any(len(part) > MAX_UPLOAD_BYTES for part in parts):
            raise HTTPException(413, "Las capas superan el tamaño permitido.")
        try:
            archive = await run_in_threadpool(_paint_package, data, mask_data, stroke_data, brush_width,
                                              ink_mode, file.filename, parts[3] if edited_color is not None else None, await _ink_source_bytes(ink_source))
        except (ConversionError, ValueError, OSError, Image.DecompressionBombError) as error:
            raise HTTPException(422, _studio_error(error)) from error
        return Response(archive, media_type="application/zip")
    finally:
        for upload in uploads:
            await upload.close()


def _convert(data, threshold, width, pupils, shadows, strength, spacing, simplify=0.65, progress=None, ink_mode="all", outer_width=None, filename=None, color_format="png", suppress_dark_texture=False, preprocessing="none", min_path_length=0.0, color_canvas="full", stroke_order="proximity", color_fill_under_ink=False, color_smooth=False, mask_edits=None, ink_source=None, magenta_sensitivity=50, neutral_sensitivity=50, magenta_detector="classic", magenta_amplitude=15.0, magenta_minimum=20.0, magenta_luminance=None):
    if color_format not in {"png", "svg", "both"}:
        raise ValueError("El formato de color debe ser PNG, SVG o ambos.")
    # Accept the former "crop" value from older clients, but always export
    # the full canvas so PNG and SVG share the same pixel coordinates.
    if color_canvas not in {"crop", "full"}:
        raise ValueError("El lienzo de color debe ser ajustado o completo.")
    common = {"threshold": threshold}
    trace_options = TraceOptions(**common, stroke_color="#000000", stroke_width=width, pupils=pupils,
                                 simplify_tolerance=simplify, ink_mode=ink_mode, magenta_sensitivity=magenta_sensitivity, neutral_sensitivity=neutral_sensitivity, magenta_detector=magenta_detector, magenta_amplitude=magenta_amplitude, magenta_minimum=magenta_minimum, magenta_luminance=magenta_luminance, outer_stroke_width=outer_width,
                                 suppress_dark_texture=suppress_dark_texture, preprocessing=preprocessing, min_path_length=min_path_length, stroke_order=stroke_order)
    timing_started = perf_counter()
    timing_last = timing_started
    timing_stage = None
    timings = {}
    def measured_progress(stage, count):
        nonlocal timing_last, timing_stage
        now = perf_counter()
        if timing_stage != stage:
            if timing_stage is not None:
                timings[timing_stage] = timings.get(timing_stage, 0.0) + (now - timing_last) * 1000
            timing_stage, timing_last = stage, now
        if progress:
            progress(stage, count)
    measured_progress("preparing", None)
    prepared = _processing_image(data, trace_options, ink_source, allow_empty=True)
    selected, _, _, _ = _prepare_tracing_image(prepared, trace_options, mask_edits, allow_empty=True)
    if not selected.mask.any():
        raise ConversionError("No ink selected with the current settings")
    mask_preview = None
    def record_mask(mask):
        nonlocal mask_preview
        output = io.BytesIO()
        Image.fromarray(255 - mask.astype("uint8") * 255).save(output, format="PNG", optimize=True)
        mask_preview = base64.b64encode(output.getvalue()).decode("ascii")
    strokes = convert_image(data, trace_options, _prepared=prepared, _progress=measured_progress, _diagnostic=record_mask, _mask_edits=mask_edits)
    files = {"trazos.svg": (strokes.svg.encode("utf-8"), "image/svg+xml")}
    reports = [strokes.report]
    preview_color_png = None
    export_color_png = None
    color_bounds = None
    shared_color_selection = None
    if color_format == "both" or mask_edits:
        measured_progress("color", None)
        shared_color_selection = _color_selection(prepared, "auto")
        shared_color_selection = edited_color_selection(prepared, mask_edits, selection=shared_color_selection)
    for fmt in ("png", "svg"):
        if color_format not in (fmt, "both"):
            continue
        color = convert_image(data, TraceOptions(layer="colors", color_format=fmt, color_fill_under_ink=color_fill_under_ink, color_smooth=color_smooth, ink_mode=ink_mode), _prepared=prepared, _progress=measured_progress,
                              _color_selection=shared_color_selection)
        payload = color.png if fmt == "png" else color.svg.encode("utf-8")
        if fmt == "png":
            preview_color_png = payload
            export_color_png = payload
            with Image.open(io.BytesIO(payload)) as image:
                color_bounds = image.getchannel("A").getbbox()
        files[f"color.{fmt}"] = (payload,
                                 "image/png" if fmt == "png" else "image/svg+xml")
        reports.append(color.report)
    if shadows:
        shade = convert_image(data, TraceOptions(**common, shadows_only=True, shadow_format="png",
                                                 shadow_strength=strength, shadow_spacing=spacing, ink_mode=ink_mode),
                              _prepared=prepared, _progress=measured_progress)
        files["sombras.png"] = (shade.png, "image/png")
        reports.append(shade.report)
    measured_progress("packaging", None)
    archive = io.BytesIO()
    package_name = _package_name(filename)
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for name, (payload, _) in files.items():
            if name == "color.png":
                payload = export_color_png
            z.writestr(f"{package_name}/{package_name}-{name}", payload)
    measured_progress("completed", None)
    return {
        "width": strokes.width, "height": strokes.height, "package_name": package_name,
        "threshold_used": strokes.report["threshold_used"], "threshold_automatic": threshold is None,
        "outer_width_max": _outer_width_limit(ElementTree.fromstring(strokes.svg)),
        "paths": len(strokes.strokes),
        "suggest_texture_reduction": len(strokes.strokes) >= 200 and sum(s.length < 8 for s in strokes.strokes) >= max(80, len(strokes.strokes) * 0.30),
        "warnings": list(dict.fromkeys(w for report in reports for w in report["warnings"])),
        "files": {name: {"mime": mime, "data": base64.b64encode(payload).decode("ascii")}
                  for name, (payload, mime) in files.items()},
        "color_preview_png": base64.b64encode(preview_color_png).decode("ascii") if preview_color_png else None,
        "mask_preview_png": mask_preview,
        "color_export_png": base64.b64encode(export_color_png).decode("ascii") if export_color_png else None,
        "color_png_bounds": color_bounds, "color_canvas": "full",
        "color_group_options": {"fill_under_ink": color_fill_under_ink, "smooth": color_smooth, "ink_mode": ink_mode,
                                **({"magenta_sensitivity": magenta_sensitivity, "magenta_detector": magenta_detector, "magenta_amplitude": magenta_amplitude, "magenta_minimum": magenta_minimum, "magenta_luminance": magenta_luminance} if ink_mode == "magenta" else {}),
                                **({"neutral_sensitivity": neutral_sensitivity} if ink_mode == "neutral" else {}),
                                **({"mask_edits": json.loads(json.dumps(mask_edits))} if mask_edits else {})},
        "timings_ms": {**{name: round(value, 3) for name, value in timings.items()}, "total": round((perf_counter() - timing_started) * 1000, 3)},
        "zip": base64.b64encode(archive.getvalue()).decode("ascii"),
    }


def _run_job(job_id, data, options):
    def progress(stage, count):
        with JOB_LOCK:
            job = JOBS[job_id]
            if job["cancel"].is_set():
                raise CancelledError()
            job.update(stage=stage, count=count, updated=monotonic())

    try:
        result = _convert(data, **options, progress=progress)
        with JOB_LOCK:
            job = JOBS[job_id]
            if job["cancel"].is_set():
                raise CancelledError()
            job.update(status="completed", result=result, updated=monotonic())
    except CancelledError:
        with JOB_LOCK:
            JOBS[job_id].update(status="cancelled", updated=monotonic())
    except Exception as error:
        with JOB_LOCK:
            JOBS[job_id].update(status="failed", error=_studio_error(error), updated=monotonic())


@app.post("/api/jobs")
async def create_job(file: UploadFile = File(...), threshold: int | None = Form(None),
                     width: float | None = Form(None), pupils: str = Form("trace"),
                     shadows: bool = Form(True), strength: float = Form(0.65),
                     spacing: float = Form(6), simplify: float = Form(0.65), ink_mode: str = Form("all"),
                     outer_width: float | None = Form(None), color_format: str = Form("png"),
                     suppress_dark_texture: bool = Form(False), preprocessing: str = Form("none"),
                     min_path_length: Annotated[float, Form()] = 0.0,
                     color_canvas: Annotated[str, Form()] = "full",
                     stroke_order: Annotated[str, Form()] = "proximity",
                     color_fill_under_ink: Annotated[bool, Form()] = False,
                     color_smooth: Annotated[bool, Form()] = False,
                  mask_edits: Annotated[str, Form()] = "[]", ink_source: Annotated[UploadFile | None, File()] = None, magenta_sensitivity: Annotated[int, Form()] = 50, neutral_sensitivity: Annotated[int, Form()] = 50, magenta_detector: Annotated[str, Form()] = "classic", magenta_amplitude: Annotated[float, Form()] = 15.0, magenta_minimum: Annotated[float, Form()] = 20.0, magenta_luminance: Annotated[float | None, Form()] = None):
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    await file.close()
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "La imagen supera el límite de 12 MB.")
    if color_format not in {"png", "svg", "both"}:
        raise HTTPException(422, "El formato de color debe ser PNG, SVG o ambos.")
    if color_canvas not in {"crop", "full"}:
        raise HTTPException(422, "El lienzo de color debe ser ajustado o completo.")
    options = dict(threshold=threshold, width=width, pupils=pupils, shadows=shadows,
                   strength=strength, spacing=spacing, simplify=simplify, ink_mode=ink_mode, magenta_sensitivity=magenta_sensitivity, neutral_sensitivity=neutral_sensitivity, magenta_detector=magenta_detector, magenta_amplitude=magenta_amplitude, magenta_minimum=magenta_minimum, magenta_luminance=magenta_luminance, outer_width=outer_width,
                   filename=file.filename, color_format=color_format, suppress_dark_texture=suppress_dark_texture,
                   preprocessing=preprocessing, min_path_length=min_path_length, color_canvas=color_canvas, stroke_order=stroke_order,
                   color_fill_under_ink=color_fill_under_ink, color_smooth=color_smooth, mask_edits=_parse_mask_edits(mask_edits), ink_source=await _ink_source_bytes(ink_source))
    job_id = uuid4().hex
    with JOB_LOCK:
        now = monotonic()
        for key in [key for key, value in JOBS.items() if value["status"] != "running" and now - value["updated"] > JOB_TTL]:
            del JOBS[key]
        if sum(job["status"] == "running" for job in JOBS.values()) >= 2:
            raise HTTPException(429, "Hay dos conversiones en curso. Espera o cancela una.")
        JOBS[job_id] = dict(status="running", stage="preparing", count=None, cancel=Event(), updated=now)
    WORKERS.submit(_run_job, job_id, data, options)
    return {"id": job_id}


@app.get("/api/jobs/{job_id}")
def job_status(job_id: str):
    with JOB_LOCK:
        job = JOBS.get(job_id)
        if job is None:
            raise HTTPException(404, "Conversión no encontrada.")
        return {key: job[key] for key in ("status", "stage", "count", "result", "error") if key in job}


@app.delete("/api/jobs/{job_id}")
def cancel_job(job_id: str):
    with JOB_LOCK:
        job = JOBS.get(job_id)
        if job is None:
            raise HTTPException(404, "Conversión no encontrada.")
        if job["status"] == "running":
            job["cancel"].set()
        else:
            del JOBS[job_id]
    return {"ok": True}


@app.post("/api/convert")
async def convert(file: UploadFile = File(...), threshold: int | None = Form(None),
                  width: float | None = Form(None), pupils: str = Form("trace"),
                  shadows: bool = Form(True), strength: float = Form(0.65),
                  spacing: float = Form(6), simplify: float = Form(0.65), ink_mode: str = Form("all"),
                  outer_width: float | None = Form(None), color_format: str = Form("png"),
                  suppress_dark_texture: bool = Form(False), preprocessing: str = Form("none"),
                  min_path_length: Annotated[float, Form()] = 0.0,
                  color_canvas: Annotated[str, Form()] = "full",
                  stroke_order: Annotated[str, Form()] = "proximity",
                  color_fill_under_ink: Annotated[bool, Form()] = False,
                  color_smooth: Annotated[bool, Form()] = False,
                  mask_edits: Annotated[str, Form()] = "[]", ink_source: Annotated[UploadFile | None, File()] = None, magenta_sensitivity: Annotated[int, Form()] = 50, neutral_sensitivity: Annotated[int, Form()] = 50, magenta_detector: Annotated[str, Form()] = "classic", magenta_amplitude: Annotated[float, Form()] = 15.0, magenta_minimum: Annotated[float, Form()] = 20.0, magenta_luminance: Annotated[float | None, Form()] = None):
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    await file.close()
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "La imagen supera el límite de 12 MB.")
    try:
        return await run_in_threadpool(_convert, data, threshold, width, pupils, shadows, strength, spacing, simplify, None, ink_mode, outer_width, file.filename, color_format, suppress_dark_texture, preprocessing, min_path_length, color_canvas, stroke_order, color_fill_under_ink, color_smooth, _parse_mask_edits(mask_edits), await _ink_source_bytes(ink_source), magenta_sensitivity, neutral_sensitivity, magenta_detector, magenta_amplitude, magenta_minimum, magenta_luminance)
    except (ConversionError, ValueError) as error:
        raise HTTPException(422, _studio_error(error)) from error
