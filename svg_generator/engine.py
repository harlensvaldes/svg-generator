"""Public, IO-independent conversion pipeline."""

from dataclasses import asdict, replace
import hashlib
from math import dist, isfinite
from time import perf_counter

from .image import prepare_image
from .models import ConversionError, Stroke, TraceOptions, TraceResult
from .ordering import order_strokes
from .svg import serialize
from .tracing import extract_strokes


def _fit_canvas(stroke, width, height, explicit_width):
    if explicit_width and stroke.width >= min(width, height):
        raise ConversionError("Requested stroke width is too large for this canvas")
    fitted_width = min(stroke.width, max(0.05, min(width, height) - 0.1))
    radius = fitted_width / 2 + 0.001
    points = []
    for x, y in stroke.points:
        p = (min(max(x, radius), width - radius), min(max(y, radius), height - radius))
        if not points or dist(points[-1], p) > 1e-6:
            points.append(p)
    if len(points) < 2:
        x, y = points[0]
        epsilon = min(0.025, (width - 2 * radius) / 4)
        if epsilon > 0:
            points = [(max(radius, x - epsilon), y), (min(width - radius, x + epsilon), y)]
        else:
            raise ConversionError("The stroke cannot fit inside the canvas")
    fitted = replace(stroke, points=tuple(points), width=fitted_width,
                     closed=stroke.closed and points[0] == points[-1])
    changed = fitted_width != stroke.width or fitted.points != stroke.points
    return fitted, changed


def convert_image(image_bytes: bytes, options: TraceOptions | None = None) -> TraceResult:
    started = perf_counter()
    if options is None:
        options = TraceOptions()
    if not isinstance(options, TraceOptions):
        raise ValueError("options must be a TraceOptions instance")
    prepared = prepare_image(image_bytes, options)
    strokes = []
    boundary_adjusted = False
    for stroke in extract_strokes(prepared, options):
        fitted, changed = _fit_canvas(stroke, prepared.width, prepared.height, options.stroke_width is not None)
        if not isfinite(fitted.width) or not all(isfinite(v) for p in fitted.points for v in p):
            raise ConversionError("Non-finite stroke geometry")
        strokes.append(fitted)
        boundary_adjusted |= changed
    if not strokes:
        raise ConversionError("No central paths could be reconstructed")
    strokes, baseline_distance = order_strokes(strokes)
    strokes = tuple(replace(s, identifier=f"stroke-{i:04d}") for i, s in enumerate(strokes, 1))
    notices = list(prepared.warnings)
    if boundary_adjusted:
        notices.append("Boundary stroke geometry was adjusted to keep its full width inside the canvas.")
    svg = serialize(strokes, prepared.width, prepared.height, options.simplify_tolerance)
    report = {
        "engine_version": "0.1.0",
        "source_sha256": hashlib.sha256(image_bytes).hexdigest(),
        "svg_sha256": hashlib.sha256(svg.encode("utf-8")).hexdigest(),
        "width": prepared.width, "height": prepared.height,
        "ink_pixels": int(prepared.mask.sum()), "path_count": len(strokes),
        "drawn_length_estimate": round(sum(s.length for s in strokes), 3),
        "pen_up_distance": round(sum(dist(a.end, b.start) for a, b in zip(strokes, strokes[1:])), 3),
        "baseline_pen_up_distance": round(baseline_distance, 3),
        "max_pen_up_jump": round(max((dist(a.end, b.start) for a, b in zip(strokes, strokes[1:])), default=0), 3),
        "elapsed_ms": round((perf_counter() - started) * 1000, 3),
        "options": asdict(options), "warnings": notices,
        "videoscribe": "Import and animation in VideoScribe pending for this generated file.",
    }
    return TraceResult(svg, strokes, prepared.width, prepared.height, report, tuple(notices))
