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
    threshold: int
    ink_mode: str = "all"


def magenta_ink_mask(composite: np.ndarray, alpha: np.ndarray, sensitivity: int = 50) -> np.ndarray:
    """Identify visible magenta hues, including moderately antialiased edges.

    RGB differences make the hue test stable as ink blends with white, while
    a minimum chroma prevents neutral pixels and very faint JPEG noise from
    being classified as ink. Magenta-like artwork fills remain ambiguous and
    should be avoided in the source palette.
    """
    rgb = composite.astype(np.float32)
    red = rgb[..., 0] - rgb[..., 1]
    blue = rgb[..., 2] - rgb[..., 1]
    # At 50 preserve the original selection exactly. Higher values accept
    # lighter and more varied hues; lower values are more selective.
    minimum = 20 + (50 - sensitivity) * (0.30 if sensitivity <= 50 else 0.28)
    ratio = 0.30 + (50 - sensitivity) * 0.003
    return ((alpha > 0) & (red >= minimum) & (blue >= minimum)
            & (blue >= ratio * red) & (red >= ratio * blue))



def magenta_ink_mask_v2(composite: np.ndarray, alpha: np.ndarray, amplitude: float = 15,
                        minimum: float = 20, luminance: float | None = None) -> np.ndarray:
    """Experimental RGB cone, operating on the same white composite as classic."""
    rgb = composite.astype(np.float32)
    x, y = rgb[..., 0] - rgb[..., 1], rgb[..., 2] - rgb[..., 1]
    q = 1.0 - amplitude / 60.0
    result = (alpha > 0) & ((x > 0) | (y > 0)) & (x >= minimum) & (y >= minimum) & (y >= q*x) & (x >= q*y)
    if luminance is not None:
        result &= np.max(rgb, axis=-1) >= luminance
    return result

def _automatic_threshold(gray8: np.ndarray, composite: np.ndarray) -> int:
    """Favor very dark ink when a global split includes a substantial tonal range."""
    counts = np.bincount(gray8.ravel(), minlength=256)
    if np.count_nonzero(counts) == 1:
        return min(245, int(np.flatnonzero(counts)[0]))
    global_threshold = min(245, int(threshold_otsu(hist=(counts, np.arange(256)))))
    # Only refine when there is enough genuinely dark ink. With a light pencil
    # drawing or colored lines, the global split is the safer fallback.
    if global_threshold < 75 or counts[:36].sum() < max(32, gray8.size * 0.001):
        return global_threshold
    dark_core = composite[gray8 <= 35]
    if np.count_nonzero(np.ptp(dark_core, axis=1) < 35) < max(32, gray8.size * 0.001):
        return global_threshold
    dark_counts = counts[:global_threshold + 1]
    if np.count_nonzero(dark_counts) < 2:
        return global_threshold
    dark_threshold = int(threshold_otsu(hist=(dark_counts, np.arange(len(dark_counts)))))
    refined = max(55, dark_threshold)
    # Small tonal differences usually come from antialiasing or fine gray
    # lines; tightening them can fragment the drawing instead of removing fill.
    ambiguous_area = counts[refined + 1:global_threshold + 1].sum()
    return refined if refined <= global_threshold - 20 and ambiguous_area >= gray8.size * 0.05 else global_threshold


def decode_rgba(image_bytes: bytes, max_pixels: int) -> np.ndarray:
    """Decode/orient source pixels without making a fresh ink selection."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(image_bytes)) as original:
                if original.format not in {"PNG", "JPEG"}:
                    raise ConversionError("Only PNG and JPEG images are supported")
                if original.width * original.height > max_pixels:
                    raise ConversionError(f"Image exceeds the {max_pixels:,} pixel limit")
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
    return rgba


def prepare_image(image_bytes: bytes, options: TraceOptions, *, allow_empty: bool = False) -> PreparedImage:
    rgba = decode_rgba(image_bytes, options.max_pixels)
    alpha = rgba[..., 3].astype(np.float32) / 255
    composite = rgba[..., :3].astype(np.float32) * alpha[..., None] + 255 * (1 - alpha[..., None])
    gray = np.dot(composite, np.array([0.299, 0.587, 0.114], dtype=np.float32))
    gray8 = np.clip(np.rint(gray), 0, 255).astype(np.uint8)
    threshold = options.threshold
    if options.ink_mode == "magenta":
        # Threshold is not used to select this chromatic ink. Keep an integer
        # internally for mask preprocessing; the report exposes it as unused.
        threshold = 127
        mask = (magenta_ink_mask_v2(composite, alpha, options.magenta_amplitude, options.magenta_minimum, options.magenta_luminance)
                if options.magenta_detector == "v2" else magenta_ink_mask(composite, alpha, options.magenta_sensitivity))
    else:
        if threshold is None:
            threshold = _automatic_threshold(gray8, composite)
        mask = (gray8 <= threshold) & (gray8 < 255) & (alpha > 0)
        if options.ink_mode == "neutral":
            mask &= np.ptp(composite, axis=2) < 10 + options.neutral_sensitivity * 0.5
    if not np.any(mask) and not allow_empty:
        if options.ink_mode == "magenta":
            raise ConversionError("No visible magenta ink found; use magenta outlines on the image")
        raise ConversionError("No visible dark ink found; use a line drawing on white or transparency")

    if not np.any(mask):
        height, width = mask.shape
        return PreparedImage(width, height, mask, gray, options.stroke_color or "#000000", 0.0, (),
                             np.clip(np.rint(composite), 0, 255).astype(np.uint8), alpha, rgba,
                             threshold, options.ink_mode)

    # Use the same visible-on-white color space as the contrast measurement.
    colors = np.clip(np.rint(composite[mask]), 0, 255).astype(np.uint8)
    values, counts = np.unique(colors, axis=0, return_counts=True)
    dominant = values[np.argmax(counts)]
    color = options.stroke_color or ("#000000" if options.ink_mode == "magenta" else
                                      "#" + "".join(f"{int(value):02x}" for value in dominant))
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
                         np.clip(np.rint(composite), 0, 255).astype(np.uint8), alpha, rgba, threshold,
                         options.ink_mode)
