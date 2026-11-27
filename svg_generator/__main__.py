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
        for destination, text in outputs:
            if destination.exists() and not destination.is_file():
                raise ConversionError(f"Output destination is not a file: {destination}")
            destination.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=destination.parent,
                                             prefix=f".{destination.name}.", suffix=".tmp", delete=False) as stream:
                pending.append((Path(stream.name), destination))
                stream.write(text)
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
    parser.add_argument("--output", "-o", type=Path, required=True, help="SVG destination")
    parser.add_argument("--report", type=Path, help="Optional JSON conversion report")
    parser.add_argument("--threshold", type=int, help="Ink threshold, 0-255 (automatic by default)")
    parser.add_argument("--stroke-color", help="Override output color, e.g. #183449")
    parser.add_argument("--stroke-width", type=float, help="Fixed width instead of local estimates")
    parser.add_argument("--simplify-tolerance", type=float, default=0.65, help="Curve simplification tolerance in pixels")
    parser.add_argument("--max-pixels", type=int, default=16_000_000, help="Maximum decoded image pixels")
    parser.add_argument("--pupils", choices=("trace", "circles"), default="trace",
                        help="Trace pupils normally or reconstruct detected pupils as circles with white highlights")
    parser.add_argument("--shadows", action="store_true", help="Append experimental geometric shadow hatching")
    parser.add_argument("--shadows-only", action="store_true",
                        help="Export only shadow hatching, without drawing contours (implies shadows)")
    parser.add_argument("--shadow-color", default="#333333", help="Shadow stroke color (six-digit hex)")
    parser.add_argument("--shadow-spacing", type=float, default=6.0, help="Hatch spacing in source pixels")
    parser.add_argument("--shadow-strength", type=float, default=0.65, help="Shadow strength, 0-1")
    parser.add_argument("--shadow-light-angle", type=float, default=225.0,
                        help="Light direction: 0=right, 90=down, 225=upper left")
    parser.add_argument("--shadow-light-elevation", type=float, default=45.0,
                        help="Light elevation above drawing plane, greater than 0 and at most 90")
    args = parser.parse_args(argv)
    try:
        paths = [args.input, args.output] + ([args.report] if args.report else [])
        for index, path in enumerate(paths):
            for other in paths[index + 1:]:
                if _same_file(path, other):
                    raise ConversionError("Input, SVG output and JSON report must be different files")
        for destination in paths[1:]:
            if destination.exists() and not destination.is_file():
                raise ConversionError(f"Output destination is not a file: {destination}")
        options = TraceOptions(threshold=args.threshold, stroke_color=args.stroke_color,
                               stroke_width=args.stroke_width, simplify_tolerance=args.simplify_tolerance,
                               max_pixels=args.max_pixels, pupils=args.pupils, shadows=args.shadows, shadows_only=args.shadows_only,
                               shadow_color=args.shadow_color, shadow_spacing=args.shadow_spacing,
                               shadow_strength=args.shadow_strength, shadow_light_angle=args.shadow_light_angle,
                               shadow_light_elevation=args.shadow_light_elevation)
        result = convert_image(args.input.read_bytes(), options)
        outputs = [(args.output, result.svg)]
        if args.report:
            outputs.append((args.report, json.dumps(result.report, indent=2, ensure_ascii=False) + "\n"))
        _write_outputs(outputs)
        print(f"Generated {args.output}: {len(result.strokes)} paths in {result.report['elapsed_ms']:.1f} ms")
        for notice in result.warnings:
            print(f"Warning: {notice}", file=sys.stderr)
        return 0
    except (OSError, ConversionError, ValueError) as error:
        print(f"Conversion failed: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
