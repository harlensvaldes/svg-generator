import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

from scripts.resolve_style_catalogs import ROOT, SKILLS, load_profiles, resolve


class StyleCatalogTests(unittest.TestCase):
    def test_illustration_profiles(self):
        profiles = load_profiles("estilos-ilustracion", "illustration")
        self.assertEqual(set(profiles), {"toon", "doodle", "anime", "semi-realista"})
        for profile in profiles.values():
            expected = {"id", "name", "guidance", "basic", "advanced"}
            if profile["id"] == "doodle":
                expected.add("direction_reference")
                self.assertEqual(profile["direction_reference"], "docs/dibujante-bocetos/doodle-v2.1.md")
                self.assertTrue((ROOT / profile["direction_reference"]).is_file())
            self.assertEqual(set(profile), expected)
            self.assertTrue(all(isinstance(value, str) and value for value in profile.values()))
            self.assertNotEqual(profile["basic"], profile["advanced"])

    def test_coloring_profiles(self):
        profiles = load_profiles("estilos-coloreado", "coloring")
        self.assertEqual(set(profiles), {"sin-color", "color-plano", "cel-shading"})
        for profile in profiles.values():
            self.assertEqual(set(profile), {"id", "name", "guidance", "mode"})
            self.assertTrue(all(isinstance(value, str) and value for value in profile.values()))

    def test_skill_names_and_links(self):
        for name in ("estilos-ilustracion", "estilos-coloreado"):
            with self.subTest(name=name):
                path = SKILLS / name / "SKILL.md"
                text = path.read_text(encoding="utf-8")
                self.assertIn(f"\nname: {name}\n", text)
                for target in re.findall(r"\]\(([^)]+)\)", text):
                    self.assertTrue((path.parent / target).is_file(), target)

    def test_every_supported_combination(self):
        for style in ("toon", "doodle", "anime", "semi-realista"):
            for variant in ("basic", "advanced"):
                for mode, coloring in (
                    ("boceto", "sin-color"),
                    ("ilustracion-color", "color-plano"),
                    ("ilustracion-color", "cel-shading"),
                ):
                    with self.subTest(style=style, variant=variant, coloring=coloring):
                        result = resolve(mode=mode, illustration=style, variant=variant, coloring=coloring)
                        self.assertEqual(result["illustration"]["id"], style)
                        self.assertEqual(result["variant"], variant)
                        self.assertEqual(result["coloring"]["id"], coloring)

    def test_hippo_coloring_does_not_change_doodle(self):
        for variant in ("basic", "advanced"):
            sketch = resolve(mode="boceto", variant=variant, illustration="doodle")
            colored = resolve(mode="ilustracion-color", variant=variant,
                              illustration="doodle", coloring="color-plano")
            self.assertEqual(sketch["illustration"], colored["illustration"])

    def test_hippo_variant_does_not_change_coloring(self):
        basic, advanced = [resolve(mode="ilustracion-color", variant=variant,
                                   illustration="doodle", coloring="color-plano")
                           for variant in ("basic", "advanced")]
        self.assertEqual(basic["coloring"], advanced["coloring"])
        self.assertNotEqual(basic["illustration"]["variant_guidance"],
                            advanced["illustration"]["variant_guidance"])

    def test_defaults_do_not_infer_style(self):
        result = resolve(mode="boceto", variant="basic")
        self.assertIsNone(result["illustration"])
        self.assertEqual(result["coloring"]["id"], "sin-color")

    def test_rejects_coloring_in_sketch_mode(self):
        for coloring in ("color-plano", "cel-shading"):
            with self.subTest(coloring=coloring), self.assertRaisesRegex(ValueError, "incompatible"):
                resolve(mode="boceto", variant="advanced", coloring=coloring)

    def test_color_mode_requires_explicit_compatible_finish(self):
        with self.assertRaisesRegex(ValueError, "explícito"):
            resolve(mode="ilustracion-color", variant="basic", illustration="toon")
        with self.assertRaisesRegex(ValueError, "incompatible"):
            resolve(mode="ilustracion-color", variant="basic", coloring="sin-color")

    def test_rejects_unknown_selections(self):
        base = {"mode": "boceto", "variant": "basic"}
        for key in ("mode", "variant", "illustration", "coloring"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                resolve(**(base | {key: "desconocido"}))

    def test_cli_json(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "resolve_style_catalogs.py"),
             "--illustration", "doodle", "--variant", "advanced"],
            capture_output=True, text=True, check=True,
        )
        self.assertEqual(json.loads(result.stdout)["variant"], "advanced")

    def test_cli_conflict_exits_nonzero(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "resolve_style_catalogs.py"),
             "--coloring", "color-plano"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("incompatible", result.stderr)
        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
