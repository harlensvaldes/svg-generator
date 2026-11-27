"""Deterministic, illustrative volume shading, independent of line tracing.

Closed white regions are treated as convex reliefs. This is a geometric
assumption, not semantic reconstruction or a physical depth estimate.
"""

from dataclasses import dataclass, replace
import io
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

from .models import Stroke


MAX_ANALYSIS_SIDE = 1024
MAX_SHADOW_PATHS = 12000
MAX_REGIONS = 2048


@dataclass(frozen=True)
class ShadowResult:
    strokes: tuple[Stroke, ...]
    report: dict
    warnings: tuple[str, ...]


def render_shadow_png(strokes, width, height, color):
    """Rasterize independent hatch strokes with antialiased transparent edges."""
    # Limit the supersampled mask to 64 million pixels for large source images.
    scale = max(1, min(4, int(math.sqrt(64_000_000 / (width * height)))))
    mask = Image.new("L", (width * scale, height * scale), 0)
    draw = ImageDraw.Draw(mask)
    for stroke in strokes:
        points = [(round(x * scale), round(y * scale)) for x, y in stroke.points]
        line_width = max(1, round(stroke.width * scale))
        draw.line(points, fill=255, width=line_width, joint="curve")
        radius = line_width / 2
        for x, y in (points[0], points[-1]):
            draw.ellipse((round(x-radius), round(y-radius), round(x+radius), round(y+radius)), fill=255)
    if scale > 1:
        mask = mask.resize((width, height), Image.Resampling.LANCZOS)
    rgb = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
    image = Image.new("RGBA", (width, height), (*rgb, 0))
    image.putalpha(mask)
    output = io.BytesIO()
    image.save(output, format="PNG", optimize=True)
    return output.getvalue(), scale


def _relief_shade(region, options):
    """Spherical/cylindrical profile from distance to the outer silhouette."""
    silhouette = ndi.binary_fill_holes(region)
    distance = ndi.distance_transform_edt(silhouette)
    radius = float(distance.max())
    height = np.sqrt(np.maximum(0, 2 * radius * distance - distance * distance))
    height = ndi.gaussian_filter(height, sigma=max(0.8, radius * 0.025))
    dy, dx = np.gradient(height)
    azimuth = math.radians(options.shadow_light_angle % 360)
    elevation = math.radians(options.shadow_light_elevation)
    lx = math.cos(azimuth) * math.cos(elevation)
    ly = math.sin(azimuth) * math.cos(elevation)
    lz = math.sin(elevation)
    illumination = (-dx * lx - dy * ly + lz) / np.sqrt(dx * dx + dy * dy + 1)
    return np.clip((0.72 - illumination) / 0.72, 0, 1) * options.shadow_strength


def _hatch_region(region, shade, clearance, origin, scale, spacing, color, remaining):
    """Scan parallel diagonals; split at ink, region boundaries and tone changes.

    Each emitted path is a straight segment. Checking its complete sampled run
    avoids smoothing a clipped polyline back across the original ink.
    """
    height, width = region.shape
    sx, sy = scale
    step = min(spacing / max(sx, sy), 2 * sum(origin + (width, height))) * math.sqrt(2)
    # Global diagonal phase is stable across regions; avoid a per-region restart.
    x0, y0 = origin
    lower, upper = x0 + y0, x0 + width - 1 + y0 + height - 1
    levels_width = (0, spacing * 0.10, spacing * 0.15, spacing * 0.20)
    for diagonal in np.arange(math.ceil(lower / step) * step, upper + 0.001, step):
        local_diagonal = diagonal - x0 - y0
        start_y = max(0.0, local_diagonal - width + 1)
        end_y = min(height - 1.0, local_diagonal)
        if end_y <= start_y:
            continue
        ys = np.arange(start_y, end_y + 0.001, 0.35)
        xs = local_diagonal - ys
        iy, ix = np.rint(ys).astype(int), np.rint(xs).astype(int)
        values = shade[iy, ix]
        tones = np.where(values >= 0.52, 3, np.where(values >= 0.36, 2, np.where(values >= 0.18, 1, 0)))
        widths = np.take(levels_width, tones)
        safe = region[iy, ix] & (clearance[iy, ix] > widths / (2 * min(sx, sy)) + 1.8)
        tones = np.where(safe, tones, 0)
        changes = np.flatnonzero(np.diff(np.pad(tones, (1, 1), constant_values=0)))
        for begin, end in zip(changes, changes[1:]):
            tone = int(tones[begin])
            if tone == 0 or end - begin < 3:
                continue
            a = ((xs[begin] + x0 + 0.5) * sx - 0.5, (ys[begin] + y0 + 0.5) * sy - 0.5)
            b = ((xs[end-1] + x0 + 0.5) * sx - 0.5, (ys[end-1] + y0 + 0.5) * sy - 0.5)
            if math.dist(a, b) < max(1.5, levels_width[tone] * 1.5):
                continue
            yield Stroke((a, b), levels_width[tone], color)
            remaining -= 1
            if remaining <= 0:
                return


def generate_shadows(prepared, options) -> ShadowResult:
    """Return only new shadow strokes; never mutate the raster or drawing paths."""
    ratio = min(1.0, MAX_ANALYSIS_SIDE / max(prepared.width, prepared.height))
    width = max(1, round(prepared.width * ratio))
    height = max(1, round(prepared.height * ratio))
    sx, sy = prepared.width / width, prepared.height / height
    # Logical max pooling retains EVERY source ink pixel, even when one pixel
    # occupies less than 1/255 of a reduced cell. uint8 BOX averaging can lose it.
    rows = (np.arange(height, dtype=np.int64) * prepared.height + height - 1) // height
    columns = (np.arange(width, dtype=np.int64) * prepared.width + width - 1) // width
    ink = np.logical_or.reduceat(np.logical_or.reduceat(prepared.mask, rows, axis=0), columns, axis=1)
    spacing = max(float(options.shadow_spacing), 2 * max(sx, sy))
    report = {"algorithm": "convex-relief-hatch-v1", "analysis_size": [width, height],
              "region_count": 0, "path_count": 0, "path_limit": MAX_SHADOW_PATHS,
              "effective_spacing": spacing, "light_angle": options.shadow_light_angle % 360,
              "light_elevation": options.shadow_light_elevation, "strength": options.shadow_strength,
              "truncated": False}
    notices = ["Experimental shadows assume convex closed regions; depth, holes and cast shadows are not inferred."]
    if spacing > options.shadow_spacing:
        notices.append("Shadow spacing increased to the analysis resolution to keep hatching bounded.")
    if options.shadow_strength == 0:
        return ShadowResult((), report, tuple(notices))
    if min(width, height) < 8:
        notices.append("No suitable closed regions for shadows.")
        return ShadowResult((), report, tuple(notices))
    # Minimal gap repair is confined to analysis. The original ink is still
    # the clipping barrier, and regions connected to the canvas are excluded.
    barrier = ndi.binary_closing(np.pad(ink, 2), iterations=1)[2:-2, 2:-2]
    labels, count = ndi.label(~barrier)
    exterior = np.unique(np.concatenate((labels[0], labels[-1], labels[:, 0], labels[:, -1])))
    areas = np.bincount(labels.ravel(), minlength=count + 1)
    bounds = ndi.find_objects(labels)
    clearance = ndi.distance_transform_edt(~ink)
    minimum_area = max(64, width * height / 1500)
    candidates = [i for i in range(1, count+1) if areas[i] >= minimum_area and i not in exterior]
    # Largest regions first when bounded, with stable tie breaking.
    candidates.sort(key=lambda i: (-int(areas[i]), i))
    if len(candidates) > MAX_REGIONS:
        candidates = candidates[:MAX_REGIONS]
        report["truncated"] = True
    strokes = []
    for index in candidates:
        ys, xs = bounds[index - 1]
        y0, y1 = max(0, ys.start-2), min(height, ys.stop+2)
        x0, x1 = max(0, xs.start-2), min(width, xs.stop+2)
        region = labels[y0:y1, x0:x1] == index
        # Tiny enclosed features are not interpreted as little convex objects.
        if ndi.distance_transform_edt(region).max() < 4:
            continue
        report["region_count"] += 1
        shade = _relief_shade(region, options)
        strokes.extend(_hatch_region(region, shade, clearance[y0:y1, x0:x1],
                                     (x0, y0), (sx, sy), spacing,
                                     options.shadow_color.lower(), MAX_SHADOW_PATHS-len(strokes)))
        if len(strokes) >= MAX_SHADOW_PATHS:
            report["truncated"] = True
            break
    report["path_count"] = len(strokes)
    if report["truncated"]:
        notices.append("Shadow region/path limit reached; some shading was omitted.")
    if not strokes:
        notices.append("No suitable closed regions or sufficiently dark regions for shadows.")
    return ShadowResult(tuple(replace(s, identifier=f"shadow-{i:04d}")
                              for i, s in enumerate(strokes, 1)), report, tuple(notices))
