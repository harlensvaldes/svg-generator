"""Public, IO-independent conversion pipeline."""

from dataclasses import asdict, replace
import hashlib
from math import dist, isfinite
from time import perf_counter

import numpy as np
from skimage.filters import threshold_otsu

from .image import prepare_image
from .color_regions import color_layer, color_png
from .geometry import number, path_data
from .models import ConversionError, Stroke, TraceOptions, TraceResult
from .ordering import order_strokes, order_standing_strokes, order_width_strokes
from .outline import style_outer_strokes
from .pupils import reconstruct_pupils
from .shadows import generate_shadows, render_shadow_png
from .svg import serialize
from .tracing import extract_strokes, suppress_dark_fill_texture
from .preprocessing import preprocess_stroke_mask
from .mask_edits import apply_mask_edits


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


def _remove_duplicate_paths(strokes, width, height, tolerance):
    """Remove only identical, equally styled open SVG paths after ordering."""
    def endpoint(point):
        return tuple(number(value) for value in point)

    def candidate(stroke):
        ends = tuple(sorted((endpoint(stroke.start), endpoint(stroke.end))))
        return (ends, number(stroke.width),
                stroke.color, stroke.outer)

    def geometry(data):
        # path_data emits only M, L and C with space-separated coordinates.
        # Compare the actual serialized geometry in both directions; reversing
        # cubic controls keeps exact visual equivalence rather than guessing
        # from the original polyline or its endpoints alone.
        tokens = data.split()
        current = tuple(tokens[1:3])
        index, segments = 3, []
        while index < len(tokens):
            command = tokens[index]
            if command == 'L':
                end = tuple(tokens[index + 1:index + 3])
                segments.append(('L', current, end))
                index += 3
            elif command == 'C':
                control1 = tuple(tokens[index + 1:index + 3])
                control2 = tuple(tokens[index + 3:index + 5])
                end = tuple(tokens[index + 5:index + 7])
                segments.append(('C', current, control1, control2, end))
                index += 7
            else:
                raise ConversionError('Unexpected command in generated stroke')
            current = end
        reverse = []
        for segment in reversed(segments):
            if segment[0] == 'L':
                reverse.append(('L', segment[2], segment[1]))
            else:
                reverse.append(('C', segment[4], segment[3], segment[2], segment[1]))
        return min(tuple(segments), tuple(reverse))

    counts = {}
    for stroke in strokes:
        if not stroke.closed and stroke.circle is None:
            key = candidate(stroke)
            counts[key] = counts.get(key, 0) + 1
    seen = set()
    result = []
    for stroke in strokes:
        if stroke.closed or stroke.circle is not None or counts[candidate(stroke)] < 2:
            result.append(stroke)
            continue
        radius = stroke.width / 2
        data = path_data(stroke.points, tolerance, (radius, radius, width - radius, height - radius))
        key = (candidate(stroke), geometry(data))
        if key not in seen:
            seen.add(key)
            result.append(stroke)
    return result, len(strokes) - len(result)


def _prepare_tracing_image(prepared, options, mask_edits=None, *, allow_empty=False):
    """Apply the exact mask stages shared by tracing and Studio's preview."""
    if mask_edits:
        # Manual corrections target the fully prepared ink selection. Rebuild
        # pupils only from that corrected selection, never from the source.
        tracing, _, report, removed = _prepare_tracing_image(prepared, replace(options, pupils="trace"), allow_empty=allow_empty)
        corrected = apply_mask_edits(tracing.mask, mask_edits)
        # Width fitting also samples luminance. Added ink must have matching
        # strength in this tracing-only copy, otherwise it collapses to 1 px.
        gray = np.where(corrected & ~tracing.mask, tracing.ink_luminance, tracing.gray)
        tracing = replace(tracing, mask=corrected, gray=gray)
        pupils = reconstruct_pupils(tracing) if options.pupils == "circles" and (tracing.mask.any() or not allow_empty) else None
        if pupils is not None:
            tracing = replace(tracing, mask=pupils.mask)
        return tracing, pupils, report, removed
    pupil_result = None
    tracing_image = prepared
    processed_mask, preprocessing_report = preprocess_stroke_mask(prepared, options)
    if options.preprocessing != "none":
        if not processed_mask.any() and not allow_empty:
            raise ConversionError("Preprocessing removed all visible ink; try another method")
        tracing_image = replace(prepared, mask=processed_mask)
    if options.pupils == "circles" and not options.shadows_only and (tracing_image.mask.any() or not allow_empty):
        pupil_result = reconstruct_pupils(tracing_image)
        if (not pupil_result.strokes and options.threshold is None and options.preprocessing == "none"
                and options.ink_mode != "magenta"):
            gray8 = np.clip(np.rint(prepared.gray), 0, 255).astype(np.uint8)
            global_threshold = min(245, int(threshold_otsu(gray8)))
            context = (gray8 <= global_threshold) & (gray8 < 255) & (prepared.alpha > 0)
            if options.ink_mode == "neutral":
                context &= np.ptp(prepared.rgb, axis=2) < 35
            fallback = reconstruct_pupils(replace(tracing_image, mask=context))
            if fallback.strokes:
                removed = context & ~fallback.mask
                pupil_result = replace(fallback, mask=tracing_image.mask & ~removed)
        tracing_image = replace(tracing_image, mask=pupil_result.mask)
    texture_pixels_removed = 0
    if options.suppress_dark_texture and options.ink_mode != "magenta":
        filtered_mask, texture_pixels_removed = suppress_dark_fill_texture(tracing_image)
        tracing_image = replace(tracing_image, mask=filtered_mask)
    return tracing_image, pupil_result, preprocessing_report, texture_pixels_removed


def convert_image(image_bytes: bytes, options: TraceOptions | None = None, *, _prepared=None, _progress=None, _diagnostic=None, _color_selection=None, _mask_edits=None) -> TraceResult:
    started = perf_counter()
    if options is None:
        options = TraceOptions()
    if not isinstance(options, TraceOptions):
        raise ValueError("options must be a TraceOptions instance")
    def progress(stage, count=None):
        if _progress is not None:
            _progress(stage, count)

    progress("preparing")
    prepared = _prepared if _prepared is not None else prepare_image(image_bytes, options)
    if options.layer == "colors":
        progress("color")
        if options.color_format == "png":
            png, color_report = color_png(prepared, options.color_background, _selection=_color_selection, fill_under_ink=options.color_fill_under_ink, smooth=options.color_smooth)
            svg = ""
            color_warnings = ["Magenta outlines are omitted from the PNG." if prepared.ink_mode == "magenta" else
                              "Dark neutral outlines are omitted from the PNG."]
        else:
            svg, color_report = color_layer(prepared, options.color_count, options.color_background, _selection=_color_selection, fill_under_ink=options.color_fill_under_ink, smooth=options.color_smooth)
            png = None
            color_warnings = ["Color regions are quantized; magenta outlines are omitted." if prepared.ink_mode == "magenta" else
                              "Color regions are quantized; dark neutral outlines are omitted."]
        if color_report["reconstructed_dark_pixels"]:
            color_warnings.append("Dense dark areas were reconstructed approximately; inspect the color layer.")
        if color_report["background"]["status"] == "undetected":
            color_warnings.append("Background could not be identified reliably; all visible regions were retained.")
        report = {
            "engine_version": "0.3.0",
            "output_mode": "colors_only",
            "source_sha256": hashlib.sha256(image_bytes).hexdigest(),
            "width": prepared.width, "height": prepared.height,
            "path_count": color_report.get("region_path_count", 0),
            "drawing_path_count": color_report.get("region_path_count", 0),
            "shadow_path_count": 0,
            "colors": color_report,
            "elapsed_ms": round((perf_counter() - started) * 1000, 3),
            "options": asdict(options),
            "warnings": color_warnings,
            "videoscribe": "Import and animation in VideoScribe pending for this generated file.",
        }
        if png is not None:
            report["png_sha256"] = hashlib.sha256(png).hexdigest()
        else:
            report["svg_sha256"] = hashlib.sha256(svg.encode("utf-8")).hexdigest()
        return TraceResult(svg, (), prepared.width, prepared.height, report, tuple(report["warnings"]), png=png)
    tracing_image, pupil_result, preprocessing_report, texture_pixels_removed = _prepare_tracing_image(prepared, options, _mask_edits)
    if _diagnostic is not None and not options.shadows_only:
        _diagnostic(tracing_image.mask)
    strokes = []
    boundary_adjusted = False
    baseline_distance = 0.0
    outline_report = None
    duplicates_removed = 0
    short_paths_removed = 0
    if not options.shadows_only:
        progress("tracing")
        traced_strokes = extract_strokes(tracing_image, options)
        if options.stroke_order == "width":
            traced_strokes = [replace(s, source_width=s.source_width if s.source_width is not None else s.width)
                              for s in traced_strokes]
        if options.min_path_length:
            before = len(traced_strokes)
            traced_strokes = [s for s in traced_strokes if s.length >= options.min_path_length]
            short_paths_removed = before - len(traced_strokes)
        if options.outer_stroke_width is not None:
            progress("outlining")
            traced_strokes, outline_report = style_outer_strokes(traced_strokes, tracing_image.mask, options.outer_stroke_width)
        for stroke in traced_strokes:
            fitted, changed = _fit_canvas(stroke, prepared.width, prepared.height,
                                          options.stroke_width is not None or options.outer_stroke_width is not None)
            if not isfinite(fitted.width) or not all(isfinite(v) for p in fitted.points for v in p):
                raise ConversionError("Non-finite stroke geometry")
            strokes.append(fitted)
            boundary_adjusted |= changed
        if not strokes and not (pupil_result and pupil_result.strokes):
            raise ConversionError("No central paths could be reconstructed")
        progress("ordering", len(strokes))
        ordering = {"standing": order_standing_strokes, "width": order_width_strokes}.get(options.stroke_order, order_strokes)
        strokes, baseline_distance = ordering(strokes, lambda: progress("ordering", len(strokes)))
        strokes, duplicates_removed = _remove_duplicate_paths(
            strokes, prepared.width, prepared.height, options.simplify_tolerance
        )
    strokes = tuple(replace(s, identifier=f"stroke-{i:04d}") for i, s in enumerate(strokes, 1))
    ordered_trace_strokes = strokes
    notices = list(prepared.warnings)
    if options.ink_mode == "magenta" and options.suppress_dark_texture:
        notices.append("Dark texture suppression is ignored for magenta ink selection.")
    if options.ink_mode == "magenta" and options.pupils == "circles":
        notices.append("Circular pupil detection uses magenta ink only; dark filled pupils may not be detected.")
    if options.min_path_length:
        notices.append("Short stroke filtering may remove intentional details; inspect the result.")
    if options.preprocessing != "none":
        notices.append("Experimental stroke preprocessing may add or remove details; inspect the result.")
    if texture_pixels_removed:
        notices.append("Dark fill texture was suppressed; interior details may be lost.")
    if boundary_adjusted:
        notices.append("Boundary stroke geometry was adjusted to keep its full width inside the canvas.")
    if outline_report is not None and (outline_report["status"] == "undetected" or not outline_report["outer_segments"]):
        notices.append("Exterior silhouette could not be identified reliably; stroke widths were retained.")
    if pupil_result is not None:
        notices.extend(pupil_result.warnings)
    pupil_strokes = pupil_result.strokes if pupil_result is not None else ()
    drawing_path_count = len(strokes) + len(pupil_strokes)
    shadow_strokes = ()
    shadow_report = None
    if options.shadows or options.shadows_only:
        progress("shadows")
        shadows = generate_shadows(prepared, options)
        shadow_strokes, shadow_report = shadows.strokes, shadows.report
        strokes += shadow_strokes
        notices.extend(shadows.warnings)
    # Paint the disc/highlight pairs last so independent shadow hatching cannot
    # cover their white highlights. Shadow geometry itself stays unchanged.
    strokes += pupil_strokes
    if options.shadows_only and options.shadow_format == "png":
        png, scale = render_shadow_png(shadow_strokes, prepared.width, prepared.height, options.shadow_color)
        svg = ""
        shadow_report["png_supersampling"] = scale
    else:
        png = None
        progress("exporting")
        svg = serialize(strokes, prepared.width, prepared.height, options.simplify_tolerance)
    progress("completed")
    report = {
        "engine_version": "0.3.0",
        "output_mode": "shadows_only" if options.shadows_only else "drawing_and_shadows" if options.shadows else "drawing",
        "source_sha256": hashlib.sha256(image_bytes).hexdigest(),
        "width": prepared.width, "height": prepared.height,
        "ink_pixels": int(prepared.mask.sum()), "threshold_used": None if options.ink_mode == "magenta" else prepared.threshold, "path_count": len(strokes),
        "preprocessing": preprocessing_report,
        "duplicate_paths_removed": duplicates_removed,
        "short_paths_removed": short_paths_removed,
        "dark_texture": {"enabled": options.suppress_dark_texture, "applied": options.suppress_dark_texture and options.ink_mode != "magenta", "removed_ink_pixels": texture_pixels_removed},
        "drawing_path_count": drawing_path_count, "shadow_path_count": len(shadow_strokes),
        "pupils": pupil_result.report if pupil_result is not None else None,
        "outer_strokes": outline_report,
        "shadows": shadow_report,
        "drawn_length_estimate": round(sum(s.length for s in strokes), 3),
        "ordering_metrics_scope": "traced_contours_only" if pupil_result is not None else "drawing_only",
        "pen_up_distance": round(sum(dist(a.end, b.start) for a, b in zip(ordered_trace_strokes, ordered_trace_strokes[1:])), 3),
        "baseline_pen_up_distance": round(baseline_distance, 3),
        "max_pen_up_jump": round(max((dist(a.end, b.start) for a, b in zip(ordered_trace_strokes, ordered_trace_strokes[1:])), default=0), 3),
        "total_pen_up_distance": round(sum(dist(a.end, b.start) for a, b in zip(strokes, strokes[1:])), 3),
        "total_max_pen_up_jump": round(max((dist(a.end, b.start) for a, b in zip(strokes, strokes[1:])), default=0), 3),
        "elapsed_ms": round((perf_counter() - started) * 1000, 3),
        "options": asdict(options), "warnings": notices,
        "videoscribe": "Import and animation in VideoScribe pending for this generated file.",
    }
    if png is None:
        report["svg_sha256"] = hashlib.sha256(svg.encode("utf-8")).hexdigest()
    else:
        report["png_sha256"] = hashlib.sha256(png).hexdigest()
    return TraceResult(svg, strokes, prepared.width, prepared.height, report, tuple(notices), shadow_strokes, png)
