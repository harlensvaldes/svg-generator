"""Compare the newly generated bicycle at two working resolutions."""
import hashlib
import io
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image, ImageDraw

from svg_generator import TraceOptions, convert_image


def main():
    root = Path("examples/referencias/estudio-nuevo/bicicleta")
    source = root / "original.png"
    original = Image.open(source).convert("RGB")
    stats, panels = [], []
    for size in (512, 1024):
        image = original.copy()
        image.thumbnail((size, size), Image.Resampling.LANCZOS)
        stream = io.BytesIO()
        image.save(stream, format="PNG")
        data = stream.getvalue()
        (root / f"resolucion-{size}.png").write_bytes(data)
        mask = None
        def record(value):
            nonlocal mask
            mask = value.copy()
        start = perf_counter()
        result = convert_image(data, TraceOptions(threshold=90, ink_mode="neutral", simplify_tolerance=1.5), _diagnostic=record)
        elapsed = perf_counter() - start
        (root / f"resolucion-{size}.svg").write_text(result.svg, encoding="utf-8")
        mask_image = Image.fromarray(255 - mask.astype(np.uint8) * 255)
        mask_image.save(root / f"resolucion-{size}-mascara.png")
        display = mask_image.convert("RGB")
        display.thumbnail((512, 512), Image.Resampling.LANCZOS)
        panels.append(display)
        stats.append({"max_dimension": size, "dimensions": list(image.size), "paths": len(result.strokes),
                      "short_paths_under_8px": sum(s.length < 8 for s in result.strokes),
                      "ink_pixels": int(mask.sum()), "elapsed_seconds": round(elapsed, 2)})
        print(stats[-1], flush=True)
    canvas = Image.new("RGB", (1024, 370), "white")
    draw = ImageDraw.Draw(canvas)
    for index, panel in enumerate(panels):
        draw.text((index * 512 + 8, 5), f"Mascara a {stats[index]['max_dimension']} px (visualizada a 512 px)", fill="black")
        canvas.paste(panel, (index * 512, 24))
    canvas.save(root / "comparacion-resoluciones.png")
    (root / "comparacion-resoluciones.json").write_text(json.dumps({
        "original_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "options": {"threshold": 90, "ink_mode": "neutral", "simplify_tolerance": 1.5},
        "results": stats, "note": "Un mismo valor de simplificacion en pixeles no representa la misma tolerancia relativa. Sin mascara de referencia etiquetada."
    }, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
