"""Compare experimental stroke masks on the repository's reference images.

Run from the repository root with: python -m experiments.compare_preprocessing
Images are resized to 512 pixels wide for a bounded comparison; these are not
measurements of full-resolution output or quality against a ground truth.
"""

import io
import json
from dataclasses import replace
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from svg_generator import TraceOptions, convert_image
from svg_generator.image import prepare_image
from svg_generator.preprocessing import METHODS, preprocess_stroke_mask


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "examples/referencias/preprocesamiento"
SOURCES = {
    "raton": "examples/referencias/raton-filosofo/raton-original.png",
    "robot": "examples/referencias/robot-explorador/robot-original.png",
    "perro": "examples/referencias/steampunk-dog/steampunk-dog-original.png",
    "marti": "examples/referencias/Marti/Marti.jpg",
}


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    findings = {"width": 512, "options": {"threshold": 90, "ink_mode": "neutral", "simplify_tolerance": 1.5},
                "caveat": "Single run, resized references, no ground truth or VideoScribe validation.", "cases": {}}
    for name, source in SOURCES.items():
        with Image.open(ROOT / source) as original:
            original = original.convert("RGB")
            size = (512, max(1, round(original.height * 512 / original.width)))
            original = original.resize(size, Image.Resampling.LANCZOS)
        data = io.BytesIO()
        original.save(data, format="PNG")
        payload = data.getvalue()
        base = TraceOptions(threshold=90, ink_mode="neutral", simplify_tolerance=1.5)
        prepared = prepare_image(payload, base)
        # Two rows of four masks, each with its actual image aspect ratio.
        sheet = Image.new("RGB", (512 * 4, (size[1] + 30) * 2), "white")
        draw = ImageDraw.Draw(sheet)
        case = {"source": source, "size": size, "methods": {}}
        for index, method in enumerate(METHODS):
            options = replace(base, preprocessing=method)
            start = perf_counter()
            mask, stats = preprocess_stroke_mask(prepared, options)
            mask_ms = (perf_counter() - start) * 1000
            _, components = ndimage.label(mask, structure=np.ones((3, 3), dtype=bool))
            start = perf_counter()
            result = convert_image(payload, options, _prepared=prepared)
            conversion_ms = (perf_counter() - start) * 1000
            if name in ("robot", "marti") and method in ("none", "sauvola", "ridge"):
                (OUTPUT / f"{name}-{method}.svg").write_text(result.svg, encoding="utf-8")
            case["methods"][method] = {**stats, "ink_pixels": int(mask.sum()),
                                       "components": int(components), "paths": result.report["drawing_path_count"],
                                       "mask_ms": round(mask_ms, 1), "conversion_ms": round(conversion_ms, 1)}
            x, y = (index % 4) * 512, (index // 4) * (size[1] + 30)
            draw.text((x + 8, y + 8), method, fill="black")
            sheet.paste(Image.fromarray(np.where(mask, 0, 255).astype(np.uint8)), (x, y + 30))
            print(name, method, case["methods"][method], flush=True)
        sheet.save(OUTPUT / f"{name}-mascaras.png", optimize=True)
        findings["cases"][name] = case
    (OUTPUT / "resultados.json").write_text(json.dumps(findings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
