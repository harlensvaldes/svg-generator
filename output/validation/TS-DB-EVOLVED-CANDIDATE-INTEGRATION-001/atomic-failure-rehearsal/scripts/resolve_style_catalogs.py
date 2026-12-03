"""Resolve TrazoStudio style profiles without generating or editing images."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"
VARIANTS = ("basic", "advanced")
MODES = ("boceto", "ilustracion-color")


def load_profiles(skill: str, dimension: str) -> dict:
    data = json.loads((SKILLS / skill / "catalogo.json").read_text(encoding="utf-8"))
    if data["schema_version"] != 1 or data["dimension"] != dimension:
        raise ValueError(f"Catálogo incompatible: {skill}.")
    profiles = {profile["id"]: profile for profile in data["styles"]}
    if not profiles or len(profiles) != len(data["styles"]):
        raise ValueError(f"IDs vacíos o duplicados en {skill}.")
    return profiles


def resolve(
    *, variant: str, mode: str, illustration: str | None = None,
    coloring: str | None = None,
) -> dict:
    """Return separate decisions; reject contradictory or unknown selections."""
    if variant not in VARIANTS:
        raise ValueError(f"Variante no admitida: {variant}.")
    if mode not in MODES:
        raise ValueError(f"Modo no admitido: {mode}.")

    drawings = load_profiles("estilos-ilustracion", "illustration")
    finishes = load_profiles("estilos-coloreado", "coloring")
    if illustration is not None and illustration not in drawings:
        raise ValueError(f"Estilo de ilustración no catalogado: {illustration}.")
    if coloring is None:
        if mode != "boceto":
            raise ValueError("Ilustración a color requiere un acabado explícito.")
        coloring = "sin-color"
    if coloring not in finishes:
        raise ValueError(f"Estilo de coloreado no catalogado: {coloring}.")

    finish = finishes[coloring]
    if finish["mode"] != mode:
        raise ValueError(f"{coloring} es incompatible con el modo {mode}.")

    drawing = drawings[illustration] if illustration is not None else None
    return {
        "mode": mode,
        "variant": variant,
        "illustration": None if drawing is None else {
            "id": drawing["id"],
            "guidance": drawing["guidance"],
            "variant_guidance": drawing[variant],
        },
        "coloring": {"id": finish["id"], "guidance": finish["guidance"]},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=VARIANTS, default="basic")
    parser.add_argument("--mode", choices=MODES, default="boceto")
    parser.add_argument("--illustration")
    parser.add_argument("--coloring")
    args = parser.parse_args()
    try:
        result = resolve(**vars(args))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
