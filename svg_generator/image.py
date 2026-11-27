"""Decode visible ink while keeping transparent RGB out of the mask."""

from dataclasses import dataclass
import io
import warnings

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError
from skimage.filters import threshold_otsu

from .models import ConversionError, TraceOptions


@dataclass
class PreparedImage:
    width: int
    height: int
    mask: np.ndarray
    gray: np.ndarray
    color: str
    ink_luminance: float
    warnings: tuple[str, ...]
    rgb: np.ndarray
    alpha: np.ndarray
    rgba: np.ndarray


def prepare_image(image_bytes: bytes, options: TraceOptions) -> PreparedImage:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(image_bytes)) as original:
                if original.format not in {"PNG", "JPEG"}:
                    raise ConversionError("Only PNG and JPEG images are supported")
                if original.width * original.height > options.max_pixels:
                    raise ConversionError(f"Image exceeds the {options.max_pixels:,} pixel limit")
                oriented = ImageOps.exif_transpose(original)
                if oriented.mode in {"I;16", "I;16B", "I;16L", "I"}:
                    values = np.asarray(oriented, dtype=np.float64)
                    normalized = np.rint(np.clip(values, 0, 65535) * (255 / 65535)).astype(np.uint8)
                    oriented = Image.fromarray(normalized)
                rgba = np.asarray(oriented.convert("RGBA"))
    except ConversionError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, TypeError,
            Image.DecompressionBombError, Image.DecompressionBombWarning) as error:
        raise ConversionError(f"Cannot decode the image: {error}") from error

    alpha = rgba[..., 3].astype(np.float32) / 255
    composite = rgba[..., :3].astype(np.float32) * alpha[..., None] + 255 * (1 - alpha[..., None])
    gray = np.dot(composite, np.array([0.299, 0.587, 0.114], dtype=np.float32))
    gray8 = np.clip(np.rint(gray), 0, 255).astype(np.uint8)
    threshold = options.threshold
    if threshold is None:
        threshold = min(245, int(threshold_otsu(gray8)))
    mask = (gray8 <= threshold) & (gray8 < 255) & (alpha > 0)
    if options.ink_mode == "neutral":
        mask &= np.ptp(composite, axis=2) < 35
    if not np.any(mask):
        raise ConversionError("No visible dark ink found; use a line drawing on white or transparency")

    # Use the same visible-on-white color space as the contrast measurement.
    colors = np.clip(np.rint(composite[mask]), 0, 255).astype(np.uint8)
    values, counts = np.unique(colors, axis=0, return_counts=True)
    dominant = values[np.argmax(counts)]
    color = options.stroke_color or "#" + "".join(f"{int(value):02x}" for value in dominant)
    # Compositing one ink over white changes brightness, not its hue.
    spans = np.ptp(colors.astype(np.int16), axis=1)
    chromatic = spans > 20
    if np.ptp(dominant.astype(np.int16)) > 20:
        directions = (colors.astype(float) - np.min(colors, axis=1)[:, None]) / np.maximum(spans[:, None], 1)
        reference = (dominant.astype(float) - np.min(dominant)) / np.ptp(dominant.astype(float))
        different = np.max(np.abs(directions - reference), axis=1) > 0.3
    else:
        different = chromatic
    notices = ()
    if np.count_nonzero(chromatic & different) >= max(8, len(colors) * 0.03):
        notices = ("Multiple ink colors were reduced to one stroke color.",)
    height, width = mask.shape
    luminance = float(dominant @ np.array([0.299, 0.587, 0.114]))
    return PreparedImage(width, height, mask, gray, color.lower(), luminance, notices,
                         np.clip(np.rint(composite), 0, 255).astype(np.uint8), alpha, rgba)
