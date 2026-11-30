"""HTTP boundary for analysis of the currently generated ink and SVG samples."""
import io
import json
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError
import numpy as np
from starlette.concurrency import run_in_threadpool

from svg_generator import TraceOptions
from svg_generator.image import decode_rgba
from svg_generator.grouping import analyze_zones

router = APIRouter()
LIMIT = 12 * 1024 * 1024


def _analyze(data, mask_data, strokes, ink_mode):
    if not isinstance(strokes, str) or len(strokes) > LIMIT:
        raise ValueError('Las muestras de trazos superan el tamaño permitido.')
    samples = json.loads(strokes)
    options = TraceOptions(ink_mode=ink_mode)
    rgba = decode_rgba(data, options.max_pixels)
    height, width = rgba.shape[:2]
    alpha = rgba[...,3:4].astype(float)/255
    rgb = np.clip(np.rint(rgba[...,:3]*alpha+255*(1-alpha)),0,255).astype(np.uint8)
    with Image.open(io.BytesIO(mask_data)) as image:
        if image.format != 'PNG' or image.size != (width, height):
            raise ValueError('La máscara debe ser PNG y coincidir con la imagen.')
        image.load()
        mask = np.array(image.convert('L')) < 128
    return analyze_zones(rgb, mask, samples)


@router.post('/api/stroke-zones')
async def stroke_zones(file: UploadFile = File(...), mask: UploadFile = File(...),
                       strokes: UploadFile = File(...), ink_mode: Annotated[str, Form()] = 'all'):
    try:
        data, mask_data, geometry = await file.read(LIMIT+1), await mask.read(LIMIT+1), await strokes.read(LIMIT+1)
        if max(len(data), len(mask_data), len(geometry)) > LIMIT:
            raise HTTPException(413, 'Los datos de agrupación superan el tamaño permitido.')
        try:
            return await run_in_threadpool(_analyze, data, mask_data, geometry.decode('utf-8'), ink_mode)
        except (ValueError, OSError, UnidentifiedImageError, Image.DecompressionBombError) as error:
            raise HTTPException(422, str(error)) from error
    finally:
        await file.close()
        await mask.close()
        await strokes.close()
