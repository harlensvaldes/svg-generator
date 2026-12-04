"""CLI for the image-to-centerline SVG library."""

import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

from . import ConversionError, TraceOptions, convert_image


def _same_file(a, b):
    return a.resolve() == b.resolve() or (a.exists() and b.exists() and a.samefile(b))


def _write_outputs(outputs):
    pending, committed, backups = [], [], {}
    preserve_backups = False
    try:
        for destination, content in outputs:
            if destination.exists() and not destination.is_file():
                raise ConversionError(f"Output destination is not a file: {destination}")
            destination.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(mode="wb", dir=destination.parent,
                                             prefix=f".{destination.name}.", suffix=".tmp", delete=False) as stream:
                pending.append((Path(stream.name), destination))
                stream.write(content.encode("utf-8") if isinstance(content, str) else content)
        for _, destination in pending:
            if destination.exists():
                with tempfile.NamedTemporaryFile(dir=destination.parent, prefix=f".{destination.name}.", suffix=".bak", delete=False) as stream:
                    backup = Path(stream.name)
                backups[destination] = backup
                shutil.copy2(destination, backup)
        try:
            for temporary, destination in pending:
                os.replace(temporary, destination)
                committed.append(destination)
        except OSError as error:
            rollback_errors = []
            for destination in reversed(committed):
                try:
                    if destination in backups:
                        os.replace(backups[destination], destination)
                    else:
                        destination.unlink(missing_ok=True)
                except OSError as rollback_error:
                    rollback_errors.append(str(rollback_error))
            if rollback_errors:
                preserve_backups = True
                locations = ", ".join(str(p) for p in backups.values() if p.exists())
                raise OSError(f"Output replacement failed; recovery copies retained at {locations}. {'; '.join(rollback_errors)}") from error
            raise
    finally:
        for temporary, _ in pending:
            temporary.unlink(missing_ok=True)
        if not preserve_backups:
            for backup in backups.values():
                backup.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Convert a line drawing to centerline SVG for VideoScribe.")
    parser.add_argument("input", type=Path, help="PNG or JPEG line drawing")
    parser.add_argument("--output", "-o", type=Path, required=True, help="SVG destination, or PNG for colors or shadows-only")
    parser.add_argument("--report", type=Path, help="Optional JSON conversion report")
    parser.add_argument("--threshold", type=int, help="Ink threshold, 0-255 (automatic by default)")
    parser.add_argument("--ink-mode", choices=("all", "neutral", "magenta"), default="all",
                        help="Select all dark colors, neutral black and gray ink, or magenta hues (threshold ignored)")
    parser.add_argument("--suppress-dark-texture", action="store_true",
                        help="Experimental: suppress marks inside broad dark-gray fills; may remove details")
    parser.add_argument("--preprocessing", choices=("none", "hysteresis", "components", "sauvola", "median", "closing", "aligned_gaps", "ridge"), default="none",
                        help="Experimental stroke mask preprocessing method (default: none)")
    parser.add_argument("--stroke-color", help="Override output color, e.g. #183449")
    parser.add_argument("--stroke-width", type=float, help="Fixed width instead of local estimates")
    parser.add_argument("--outer-stroke-width", type=float, help="Experimental width for estimated exterior strokes")
    parser.add_argument("--simplify-tolerance", type=float, default=0.65, help="Curve simplification tolerance in pixels")
    parser.add_argument("--min-path-length", type=float, default=0.0,
                        help="Experimental: remove traced paths shorter than this length in pixels (0-50; default 0)")
    parser.add_argument("--stroke-order", choices=("proximity", "standing", "width"), default="proximity",
                        help="Stroke ordering: proximity, experimental standing zones, or source width bands")
    parser.add_argument("--max-pixels", type=int, default=16_000_000, help="Maximum decoded image pixels")
    parser.add_argument("--pupils", choices=("trace", "circles"), default="trace",
                        help="Trace pupils normally or reconstruct detected pupils as circles with white highlights")
    parser.add_argument("--layer", choices=("strokes", "colors"), default="strokes",
                        help="Export animated centerline strokes or fill-only color regions")
    parser.add_argument("--color-count", type=int, default=32,
                        help="Maximum palette colors for --layer colors (2-256)")
    parser.add_argument("--color-background", choices=("auto", "keep"), default="auto",
                        help="Remove a uniform border background and keep main objects, or retain all visible pixels")
    parser.add_argument("--color-format", choices=("svg", "png"),
                        help="Color output format (inferred from output extension if omitted)")
    parser.add_argument("--color-fill-under-ink", action=argparse.BooleanOptionalAction, default=None, help="Extend nearby color under interior ink (default for color layers)")
    parser.add_argument("--color-smooth", action="store_true", help="Experimentally soften small color variations")
    parser.add_argument("--shadows", action="store_true", help="Append experimental geometric shadow hatching")
    parser.add_argument("--shadows-only", action="store_true",
                        help="Export only shadow hatching, without drawing contours (implies shadows)")
    parser.add_argument("--shadow-format", choices=("svg", "png"),
                        help="Format for --shadows-only (inferred from output extension if omitted)")
    parser.add_argument("--shadow-color", default="#333333", help="Shadow stroke color (six-digit hex)")
    parser.add_argument("--shadow-spacing", type=float, default=6.0, help="Hatch spacing in source pixels")
    parser.add_argument("--shadow-strength", type=float, default=0.65, help="Shadow strength, 0-1")
    parser.add_argument("--shadow-light-angle", type=float, default=225.0,
                        help="Light direction: 0=right, 90=down, 225=upper left")
    parser.add_argument("--shadow-light-elevation", type=float, default=45.0,
                        help="Light elevation above drawing plane, greater than 0 and at most 90")
    args = parser.parse_args(argv)
    try:
        color_format = args.color_format or ("png" if args.layer == "colors" and args.output.suffix.lower() == ".png" else "svg")
        shadow_format = args.shadow_format or ("png" if args.shadows_only and args.output.suffix.lower() == ".png" else "svg")
        if args.shadow_format and not args.shadows_only:
            raise ConversionError("--shadow-format requires --shadows-only")
        if args.layer == "strokes" and (args.color_format == "png" or (args.output.suffix.lower() == ".png" and not args.shadows_only)):
            raise ConversionError("PNG output requires --layer colors or --shadows-only")
        expected_suffix = "." + color_format
        if args.layer == "colors" and args.output.suffix.lower() != expected_suffix:
            raise ConversionError(f"Color output must use the {expected_suffix} extension")
        if args.shadows_only and args.output.suffix.lower() != "." + shadow_format:
            raise ConversionError(f"Shadow output must use the .{shadow_format} extension")
        paths = [args.input, args.output] + ([args.report] if args.report else [])
        for index, path in enumerate(paths):
            for other in paths[index + 1:]:
                if _same_file(path, other):
                    raise ConversionError("Input, SVG output and JSON report must be different files")
        for destination in paths[1:]:
            if destination.exists() and not destination.is_file():
                raise ConversionError(f"Output destination is not a file: {destination}")
        options = TraceOptions(threshold=args.threshold, ink_mode=args.ink_mode, suppress_dark_texture=args.suppress_dark_texture, preprocessing=args.preprocessing, min_path_length=args.min_path_length, stroke_order=args.stroke_order, stroke_color=args.stroke_color,
                               stroke_width=args.stroke_width, outer_stroke_width=args.outer_stroke_width, simplify_tolerance=args.simplify_tolerance,
                               max_pixels=args.max_pixels, pupils=args.pupils, layer=args.layer, color_count=args.color_count,
                               color_background=args.color_background,
                               color_format=color_format, color_fill_under_ink=args.color_fill_under_ink, color_smooth=args.color_smooth,
                               shadow_format=shadow_format,
                               shadows=args.shadows, shadows_only=args.shadows_only,
                               shadow_color=args.shadow_color, shadow_spacing=args.shadow_spacing,
                               shadow_strength=args.shadow_strength, shadow_light_angle=args.shadow_light_angle,
                               shadow_light_elevation=args.shadow_light_elevation)
        result = convert_image(args.input.read_bytes(), options)
        outputs = [(args.output, result.png if result.png is not None else result.svg)]
        if args.report:
            outputs.append((args.report, json.dumps(result.report, indent=2, ensure_ascii=False) + "\n"))
        _write_outputs(outputs)
        detail = f"{len(result.png)} bytes" if result.png is not None else f"{result.report['path_count']} paths"
        print(f"Generated {args.output}: {detail} in {result.report['elapsed_ms']:.1f} ms")
        for notice in result.warnings:
            print(f"Warning: {notice}", file=sys.stderr)
        return 0
    except (OSError, ConversionError, ValueError) as error:
        print(f"Conversion failed: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
