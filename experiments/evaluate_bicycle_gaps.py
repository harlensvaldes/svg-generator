"""Evaluate optional endpoint joining on the new bicycle masks."""
import json
from pathlib import Path
from svg_generator import TraceOptions, convert_image


def main():
    root = Path("examples/referencias/estudio-nuevo/bicicleta")
    results = []
    for size in (512, 1024):
        data = (root / f"resolucion-{size}.png").read_bytes()
        options = TraceOptions(threshold=90, ink_mode="neutral", simplify_tolerance=1.5, preprocessing="aligned_gaps")
        result = convert_image(data, options)
        (root / f"resolucion-{size}-uniones.svg").write_text(result.svg, encoding="utf-8")
        results.append({"size": size, "paths": len(result.strokes), **result.report["preprocessing"]})
    (root / "uniones-resultados.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
