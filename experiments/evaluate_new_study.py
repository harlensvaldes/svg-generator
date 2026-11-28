"""Evaluate newly generated, independent images at a fixed working size.

Run from the repository root: python -m experiments.evaluate_new_study
Only writes files under examples/referencias/estudio-nuevo; originals are kept.
"""

import base64
from dataclasses import replace
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw

from studio.app import _convert
from svg_generator import TraceOptions, convert_image
from svg_generator.image import prepare_image


ROOT = Path("examples/referencias/estudio-nuevo")
CASES = ("exploradora", "buho", "bicicleta")


def main():
    results = []
    for name in CASES:
        folder = ROOT / name
        original = (folder / "original.png").read_bytes()
        with Image.open(io.BytesIO(original)) as image:
            image = image.convert("RGB")
            image.thumbnail((512, 512), Image.Resampling.LANCZOS)
            buffer = io.BytesIO()
            image.save(buffer, format="PNG")
        data = buffer.getvalue()
        (folder / "trabajo-512.png").write_bytes(data)
        options = TraceOptions(threshold=90, ink_mode="neutral", simplify_tolerance=1.5, stroke_color="#000000")
        prepared = prepare_image(data, options)
        variants = {}
        for order in ("proximity", "standing"):
            traced = convert_image(data, replace(options, stroke_order=order), _prepared=prepared)
            (folder / f"trazos-{order}.svg").write_text(traced.svg, encoding="utf-8", newline="\n")
            variants[order] = {key: traced.report[key] for key in (
                "path_count", "pen_up_distance", "max_pen_up_jump", "elapsed_ms", "drawn_length_estimate")}
        bundle = _convert(data, 90, None, "trace", False, .65, 6, simplify=1.5,
                          ink_mode="neutral", color_canvas="full", filename=name + ".png")
        (folder / "color.png").write_bytes(base64.b64decode(bundle["color_export_png"]))
        (folder / "mascara.png").write_bytes(base64.b64decode(bundle["mask_preview_png"]))
        results.append({"case": name, "source_sha256": hashlib.sha256(original).hexdigest(),
                        "working_size": list(image.size), "threshold": 90, "ink_mode": "neutral",
                        "simplify": 1.5, "variants": variants, "studio_timings_ms": bundle["timings_ms"]})
        print(f"{name}: {variants}", flush=True)
    (ROOT / "resultados.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    comparison = Image.new("RGB", (900, len(CASES) * 320), "white")
    labels = ImageDraw.Draw(comparison)
    for row, name in enumerate(CASES):
        for column, filename in enumerate(("trabajo-512.png", "mascara.png", "color.png")):
            with Image.open(ROOT / name / filename) as original:
                thumbnail = original.convert("RGBA")
                thumbnail.thumbnail((290, 290), Image.Resampling.LANCZOS)
                background = Image.new("RGBA", thumbnail.size, "white")
                background.alpha_composite(thumbnail)
                comparison.paste(background.convert("RGB"), (column * 300, row * 320 + 22))
            labels.text((column * 300, row * 320), f"{name} - {filename}", fill="black")
    comparison.save(ROOT / "comparacion.png")


if __name__ == "__main__":
    main()
