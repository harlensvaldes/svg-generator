"""Experimental, independent preprocessing methods for the stroke mask."""

import numpy as np
from scipy import ndimage
from skimage.filters import apply_hysteresis_threshold, meijering, threshold_sauvola
from skimage.morphology import skeletonize
from skimage.draw import line
from .models import ConversionError


METHODS = ("none", "hysteresis", "components", "sauvola", "median", "closing", "aligned_gaps", "ridge")


def _bridge_aligned_gaps(mask, visible):
    skeleton = skeletonize(mask)
    neighbors = ndimage.convolve(skeleton.astype(np.uint8), np.ones((3, 3), np.uint8), mode="constant")
    endpoints = [tuple(p) for p in np.argwhere(skeleton & (neighbors == 2))]
    lookup = set(endpoints)
    candidates = {}
    for y, x in endpoints:
        adjacent = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                    if (dy or dx) and 0 <= y + dy < mask.shape[0] and 0 <= x + dx < mask.shape[1] and skeleton[y + dy, x + dx]]
        if len(adjacent) != 1:
            continue
        dy, dx = adjacent[0]
        matches = []
        for oy in range(-3, 4):
            for ox in range(-3, 4):
                distance2 = oy * oy + ox * ox
                other = (y + oy, x + ox)
                if not (4 <= distance2 <= 9) or other not in lookup:
                    continue
                if (dy * oy + dx * ox) / (np.hypot(dy, dx) * np.sqrt(distance2)) > -0.8:
                    continue
                matches.append(other)
        if len(matches) == 1:
            candidates[(y, x)] = matches[0]
    result = mask.copy()
    for point, other in candidates.items():
        if point < other and candidates.get(other) == point:
            yy, xx = line(*point, *other)
            if visible[yy, xx].all():
                result[yy, xx] = True
    return result


def preprocess_stroke_mask(prepared, options):
    """Return a mask and comparison statistics without changing the source image."""
    method = options.preprocessing
    before = prepared.mask
    if method == "none":
        return before, {"method": method, "added_pixels": 0, "removed_pixels": 0}

    # Dark-ink filters must operate on the selected ink, not on unrelated
    # dark fills, when hue rather than luminance defined the source mask.
    gray = (np.where(before, 0, 255).astype(np.uint8) if options.ink_mode == "magenta" else
            np.clip(np.rint(prepared.gray), 0, 255).astype(np.uint8))
    threshold = prepared.threshold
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
    elif method == "aligned_gaps":
        mask = _bridge_aligned_gaps(before, visible)
    elif method == "ridge":
        if gray.size > 4_000_000:
            raise ConversionError("Experimental ridge preprocessing is limited to 4,000,000 pixels; resize the image")
        score = meijering(gray.astype(np.float32) / 255, sigmas=(1, 2), black_ridges=True)
        mask = before & (score >= 0.1)
    else:
        raise ValueError(f"Unknown preprocessing method: {method}")

    return mask, {"method": method, "added_pixels": int(np.count_nonzero(mask & ~before)),
                  "removed_pixels": int(np.count_nonzero(before & ~mask))}
