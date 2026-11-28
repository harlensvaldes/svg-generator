"""Experimental, independent preprocessing methods for the stroke mask."""

import numpy as np
from scipy import ndimage
from skimage.filters import apply_hysteresis_threshold, meijering, threshold_otsu, threshold_sauvola
from .models import ConversionError


METHODS = ("none", "hysteresis", "components", "sauvola", "median", "closing", "ridge")


def preprocess_stroke_mask(prepared, options):
    """Return a mask and comparison statistics without changing the source image."""
    method = options.preprocessing
    before = prepared.mask
    if method == "none":
        return before, {"method": method, "added_pixels": 0, "removed_pixels": 0}

    gray = np.clip(np.rint(prepared.gray), 0, 255).astype(np.uint8)
    threshold = options.threshold
    if threshold is None:
        threshold = min(245, int(threshold_otsu(gray)))
    visible = prepared.alpha > 0
    if options.ink_mode == "neutral":
        visible &= np.ptp(prepared.rgb, axis=2) < 35

    if method == "hysteresis":
        # Select weak candidates at the normal threshold, retaining them only
        # if they connect to ink at least 30 levels darker.
        darkness = np.where(before, 255 - gray.astype(np.int16), 0)
        low = max(0, 254.5 - threshold)
        high = 254.5 - max(0, threshold - 30)
        mask = apply_hysteresis_threshold(darkness, low, high) & before
    elif method == "components":
        labels, _ = ndimage.label(before, structure=np.ones((3, 3), dtype=bool))
        sizes = np.bincount(labels.ravel())
        keep = sizes >= 4
        keep[0] = False
        mask = keep[labels]
    elif method == "sauvola":
        local = threshold_sauvola(gray, window_size=31, k=0.2)
        mask = (gray <= np.minimum(local, threshold)) & (gray < 255) & visible
    elif method == "median":
        filtered = ndimage.median_filter(gray, size=3)
        mask = (filtered <= threshold) & (filtered < 255) & visible
    elif method == "closing":
        closed = ndimage.binary_closing(before, structure=ndimage.generate_binary_structure(2, 1))
        mask = before | (closed & visible)
    elif method == "ridge":
        if gray.size > 4_000_000:
            raise ConversionError("Experimental ridge preprocessing is limited to 4,000,000 pixels; resize the image")
        score = meijering(gray.astype(np.float32) / 255, sigmas=(1, 2), black_ridges=True)
        mask = before & (score >= 0.1)
    else:
        raise ValueError(f"Unknown preprocessing method: {method}")

    return mask, {"method": method, "added_pixels": int(np.count_nonzero(mask & ~before)),
                  "removed_pixels": int(np.count_nonzero(before & ~mask))}
