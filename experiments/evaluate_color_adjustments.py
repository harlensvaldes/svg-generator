"""Compare optional color cleanup on the three newly generated cases."""
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw
from svg_generator import TraceOptions, convert_image


def main():
    root = Path("examples/referencias/estudio-nuevo")
    sheet = Image.new("RGB", (768, 840), "white")
    draw = ImageDraw.Draw(sheet)
    results = {}
    for row, name in enumerate(("exploradora", "buho", "bicicleta")):
        data = (root / name / "trabajo-512.png").read_bytes()
        variants = [(False, False), (True, False), (True, True)]
        results[name] = []
        for col, (fill, smooth) in enumerate(variants):
            result = convert_image(data, TraceOptions(layer="colors", color_format="png", color_fill_under_ink=fill, color_smooth=smooth))
            image = Image.open(io.BytesIO(result.png)).convert("RGBA")
            image.thumbnail((250, 250), Image.Resampling.LANCZOS)
            background = Image.new("RGBA", image.size, "white")
            background.alpha_composite(image)
            sheet.paste(background.convert("RGB"), (col * 256 + 3, row * 280 + 22))
            draw.text((col * 256 + 3, row * 280 + 4), f"{name}: {('original', 'rellenar', 'rellenar + suavizar')[col]}", fill="black")
            label = ("base", "relleno", "relleno-suavizado")[col]
            (root / name / f"color-{label}.png").write_bytes(result.png)
            results[name].append({"variant": label, "filled": result.report["colors"]["filled_under_ink_pixels"],
                                  "smoothed": result.report["colors"]["smoothed_pixels"]})
    sheet.save(root / "comparacion-color-ajustes.png")
    (root / "comparacion-color-ajustes.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
