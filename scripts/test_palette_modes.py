"""Run with python scripts/test_palette_modes.py. Browser parity requires Node."""
import itertools
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from PIL import Image
from palette_engine import (MOODS, FILL_TONES, browser_core, contrast_ratio,
                            derive_from_image, derive_palette, hex_to_oklch, resolve_theme)
from validate_pptx import _role_floor, _worst_ratio, _vivid_fraction, Rect


class PaletteTests(unittest.TestCase):
    def test_legacy_and_safe_fills(self):
        t = derive_palette(135)
        self.assertIn("mid", t["fills"])
        for group in ("primary", "secondary", "accent"):
            self.assertEqual(list(t["fills_by_role"][group]), list(FILL_TONES))
            for tile in t["fills_by_role"][group].values():
                self.assertGreaterEqual(contrast_ratio(tile["fill"], tile["ink"]), 7)
        self.assertNotEqual(t["fills_by_role"]["primary"]["mid"]["fill"], t["fills"]["mid"]["fill"])

    def test_protected_ground_and_split(self):
        theme = resolve_theme("paper:split_triad:#ADF415:vivid")
        self.assertEqual(theme["derivation"]["ground"], "paper")
        self.assertEqual(theme["derivation"]["seed_hex"], "#ADF415")
        c = theme["colors"]
        self.assertLess(hex_to_oklch(c["secondary_decor"])[1], .1)
        self.assertGreater(hex_to_oklch(c["primary_decor"])[1], .16)
        self.assertGreaterEqual(contrast_ratio(c["primary_display"], c["bg"]), 3)
        self.assertNotEqual(c["primary_ink"], c["primary_decor"])

    def test_photo_routing_and_lock(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "sample.png"
            for color, mode in [("#AAFF00", "vivid"), ("#EBB9B9", "pastel"), ("#888888", "mineral")]:
                image = Image.new("RGB", (96, 96), "white")
                image.paste(color, (32, 16, 64, 80))
                image.save(path)
                theme = derive_from_image(path)
                self.assertEqual(theme["derivation"]["mood"], mode)
                if mode == "vivid":
                    self.assertEqual(theme["derivation"]["ground"], "pure")
                    self.assertGreater(hex_to_oklch(theme["colors"]["primary_decor"])[1], .16)
                forced = derive_from_image(path, mood="crisp", ground="paper")["derivation"]
                self.assertEqual((forced["mood"], forced["ground"]), ("crisp", "paper"))

    def test_checker(self):
        self.assertEqual(_role_floor("vivid", "title", 24, True), 3)
        self.assertEqual(_role_floor("vivid", "title", 24, False), 7)
        self.assertEqual(_role_floor("crisp", "title", 24, True), 4.5)
        self.assertEqual(_role_floor("vivid", "body:headline", 28, True), 7)
        self.assertEqual(_role_floor("vivid", "secondary:legend", 12, False), 4.5)
        img = Image.new("RGB", (16, 9), "#FFFFFF")
        img.putpixel((0, 0), (0, 0, 0))
        self.assertEqual(_worst_ratio(img, Rect(0, 0, 3, 3), 16, 9, "000000"), 1)
        self.assertEqual(_worst_ratio(img, Rect(3, 0, 3, 3), 16, 9, "000000"), 21)
        self.assertEqual(_vivid_fraction(Image.new("RGB", (24, 14), "red")), 1)

    def test_labs_are_up_to_date(self):
        for name in ["moods", "palette_preview", "editorial_preview"]:
            html = (Path(__file__).resolve().parents[1] / "labs" / (name + ".html")).read_text(encoding="utf-8")
            self.assertTrue(browser_core() in html, name)

    @unittest.skipUnless(shutil.which("node"), "Node is optional")
    def test_browser_parity(self):
        cases = [dict(mood=m, relation=r, ground=g, hue=h)
                 for m,r,g,h in itertools.product(MOODS, ["adjacent", "split_triad", "complement", "tonal_signal"],
                                                 ["paper","dark","pure","washi"], [35,99,155,205,252,325])]
        script = browser_core() + "\nconsole.log(JSON.stringify(" + json.dumps(cases) + ".map(derivePalette)))"
        output = subprocess.run(["node"], input=script, text=True, check=True, capture_output=True)
        results = json.loads(output.stdout)
        self.assertEqual(len(results), len(cases))
        for spec, js in zip(cases, results):
            h = spec.pop("hue")
            py = derive_palette(h, **spec)
            for key in ("colors", "fills", "fills_by_role", "baseline_muted", "data_palette"):
                self.assertEqual(js[key], py[key], (h, spec, key))


if __name__ == "__main__":
    unittest.main()
