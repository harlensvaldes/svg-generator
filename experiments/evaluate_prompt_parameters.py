"""Evaluate a single newly generated prompt-master illustration.

Writes only derived files under examples/referencias/estudio-parametros-mapache.
The original is never overwritten. This is an exploratory study, not a benchmark.
"""
from dataclasses import replace
import hashlib
import io
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image
from svg_generator import TraceOptions, convert_image

ROOT = Path("examples/referencias/estudio-parametros-mapache")
SVGNS = "{http://www.w3.org/2000/svg}"


def main():
    original = (ROOT / "original.png").read_bytes()
    image = Image.open(io.BytesIO(original)).convert("RGB")
    image.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    image.save(out, format="PNG")
    data = out.getvalue()
    (ROOT / "trabajo-1024.png").write_bytes(data)
    base = TraceOptions(threshold=90, ink_mode="neutral", stroke_color="#000000", simplify_tolerance=.65)
    variants = {
        "base": {}, "auto": {"threshold": None}, "umbral-55": {"threshold": 55},
        "umbral-130": {"threshold": 130}, "umbral-166": {"threshold": 166},
        "tinta-todos": {"ink_mode": "all"},
        "simplificar-0": {"simplify_tolerance": 0}, "simplificar-1_5": {"simplify_tolerance": 1.5},
        "simplificar-3": {"simplify_tolerance": 3},
        "pre-mediana": {"preprocessing": "median"}, "pre-cierre": {"preprocessing": "closing"},
        "pre-alineados": {"preprocessing": "aligned_gaps"}, "pre-componentes": {"preprocessing": "components"},
        "pre-histeresis": {"preprocessing": "hysteresis"}, "pre-sauvola": {"preprocessing": "sauvola"},
        "pre-ridge": {"preprocessing": "ridge"}, "textura": {"suppress_dark_texture": True},
        "borde-5": {"outer_stroke_width": 5}, "pupilas": {"pupils": "circles"},
        "orden-de-pie": {"stroke_order": "standing"}, "minimo-4": {"min_path_length": 4},
    }
    results = {"original_sha256": hashlib.sha256(original).hexdigest(), "working_size": list(image.size), "variants": {}, "colors": {}, "shadows": {}}
    for name, settings in variants.items():
        try:
            result = convert_image(data, replace(base, **settings))
            (ROOT / f"{name}.svg").write_text(result.svg, encoding="utf-8", newline="\n")
            root = ET.fromstring(result.svg)
            paths = root.findall(f"{SVGNS}path")
            geometry = [p.get("d") for p in paths]
            report = result.report
            results["variants"][name] = {"settings": settings, "paths": len(paths),
                "short_under_8px": sum(s.length < 8 for s in result.strokes),
                "segments": sum(sum(d.count(c) for c in "LC") for d in geometry),
                "bytes": len(result.svg.encode()), "pen_up": report["pen_up_distance"],
                "max_jump": report["max_pen_up_jump"], "elapsed_ms": report["elapsed_ms"],
                "threshold_used": report["threshold_used"], "preprocessing": report["preprocessing"],
                "duplicate_paths_removed": report["duplicate_paths_removed"], "pupils": report["pupils"],
                "outer_strokes": report["outer_strokes"], "warnings": report["warnings"],
                "profile_ok": bool(paths) and all(p.get("fill")=="none" and p.get("stroke") and float(p.get("stroke-width", 0)) > 0 and p.get("stroke-linecap")=="round" and p.get("stroke-linejoin")=="round" for p in paths)}
            print(name, results["variants"][name]["paths"], report["elapsed_ms"], flush=True)
        except Exception as exc:
            results["variants"][name] = {"error": f"{type(exc).__name__}: {exc}"}
            print(name, "ERROR", exc, flush=True)
    for name, fill, smooth in (("base", False, False), ("relleno", True, False), ("relleno-suavizado", True, True)):
        for fmt in ("png", "svg"):
            opts = TraceOptions(layer="colors", color_format=fmt, color_fill_under_ink=fill, color_smooth=smooth)
            result = convert_image(data, opts)
            payload = result.png if fmt == "png" else result.svg.encode()
            (ROOT / f"color-{name}.{fmt}").write_bytes(payload)
            results["colors"][f"{name}-{fmt}"] = {"bytes": len(payload), "elapsed_ms": result.report["elapsed_ms"], **result.report["colors"]}
    for fmt in ("png", "svg"):
        result = convert_image(data, TraceOptions(threshold=90, ink_mode="neutral", shadows_only=True, shadow_format=fmt))
        payload = result.png if fmt == "png" else result.svg.encode()
        (ROOT / f"sombras.{fmt}").write_bytes(payload)
        results["shadows"][fmt] = {"bytes": len(payload), "elapsed_ms": result.report["elapsed_ms"], "report": result.report["shadows"]}
    (ROOT / "resultados.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
