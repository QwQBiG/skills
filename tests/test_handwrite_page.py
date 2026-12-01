import json
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image, ImageChops, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
compose = run_path(str(ROOT / "skills/handwrite-page/scripts/compose.py"))["compose"]


class InkOnPaperTest(unittest.TestCase):
    def test_bent_stroke_on_two_tone_paper(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            sheet = Image.new("RGB", (68, 34), (224, 217, 202))
            sheet.paste((198, 196, 191), (34, 0, 68, 34))
            sheet.save(folder / "paper.png")
            stroke = Image.new("RGBA", (49, 7))
            stroke.paste((0, 0, 0, 255), (1, 1, 48, 6))
            stroke.save(folder / "ink.png")
            job = {"lines": [{"row": 1, "file": "ink.png", "baseline": 1}]}
            (folder / "job.json").write_text(json.dumps(job), encoding="utf-8")
            template = {"photo": "paper.png", "size_px": [68, 34], "ink_height_px": 5,
                        "x_samples": [8, 54], "baselines": [[17, 19]]}

            # Reference stroke drawn directly in page coordinates, prior to camera blur.
            mask = Image.new("L", sheet.size)
            draw = ImageDraw.Draw(mask)
            for x in range(8, 55):
                bottom = round(17 + (x - 8) / 23)
                draw.line((x, bottom - 5, x, bottom - 1), fill=255)

            for optics in [{}, {"ink_blur_px": 2, "ink_opacity": 0.85}]:
                with self.subTest(optics=optics):
                    template_path = folder / "template.json"
                    template_path.write_text(json.dumps({**template, **optics}), encoding="utf-8")
                    softened = mask.filter(ImageFilter.GaussianBlur(2)) if optics else mask
                    opacity = optics.get("ink_opacity", 0.91)
                    light = softened.point(lambda p: 255 - round(opacity * p)).convert("RGB")
                    expected = ImageChops.multiply(sheet, light)
                    output = folder / ("soft.png" if optics else "sharp.png")
                    compose(template_path, folder / "job.json", output)
                    with Image.open(output) as actual:
                        self.assertIsNone(ImageChops.difference(actual, expected).getbbox())


if __name__ == "__main__":
    unittest.main()
