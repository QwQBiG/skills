import json
from pathlib import Path
from runpy import run_path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PIL import Image, ImageChops, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
compose = run_path(str(ROOT / "skills/handwrite-page/scripts/compose.py"))["compose"]


class InkOnPaperTest(unittest.TestCase):
    def test_size_body_and_rotate_paper_without_shrinking_formula(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            for name, shade, height in [("one", 200, 6), ("two", 240, 8)]:
                Image.new("RGB", (96, 80), (shade,) * 3).save(folder / f"{name}.png")
                paper = {"photo": f"{name}.png", "size_px": [96, 80],
                         "ink_height_px": 9, "body_height_px": height,
                         "x_samples": [2, 93], "baselines": [[18, 18], [40, 40], [62, 62]]}
                (folder / f"{name}.json").write_text(json.dumps(paper), encoding="utf-8")
            rotation = folder / "rotation.json"
            rotation.write_text('{"templates":["one.json","two.json"]}', encoding="utf-8")
            ink = Image.new("RGBA", (82, 62))
            for top in (3, 25, 47):
                ink.paste("black", (1, top, 81, top + 10))
            ink.paste("black", (30, 20, 36, 40))
            ink.save(folder / "ink.png")
            script = ROOT / "skills/handwrite-page/scripts/prepare_page.py"
            for page, height, shade in [(2, 8, 240), (3, 6, 200)]:
                job = folder / f"job-{page}.json"
                output = folder / f"result-{page}.png"
                subprocess.run([sys.executable, "-B", str(script), str(job), "--sheet", "ink.png", "3",
                                "--template", str(rotation), "--page-number", str(page),
                                "--paragraph", "1"], cwd=folder, check=True, capture_output=True)
                lines = json.loads(job.read_text(encoding="utf-8"))["lines"]
                self.assertEqual([line["height_px"] for line in lines], [height, 2 * height, height])
                self.assertLess(lines[1]["baseline"], lines[0]["baseline"])
                self.assertEqual(lines[0]["indent_px"], round(1.25 * height))
                compose(rotation, job, output)
                with Image.open(output) as rendered:
                    self.assertEqual(rendered.getpixel((0, 0)), (shade,) * 3)
                    for row in (18, 40, 62):
                        self.assertLess(rendered.getpixel((18, row - 2))[0], 100)

    def test_prepare_page_from_separate_and_ambiguous_rows(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            sheet = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
            sheet.paste((0, 0, 0, 255), (2, 1, 12, 4))
            sheet.paste((0, 0, 0, 255), (6, 9, 19, 12))
            sheet.paste((255, 255, 255, 255), (2, 4, 3, 9))
            sheet.save(folder / "ink.png")
            sheet.crop((0, 8, 32, 16)).save(folder / "single.png")
            script = ROOT / "skills/handwrite-page/scripts/prepare_page.py"
            command = [sys.executable, "-B", str(script), "job.json", "--sheet", "ink.png", "2"]
            result = subprocess.run(command + ["--sheet", "single.png", "1"], cwd=folder,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            job = folder / "job.json"
            saved = job.read_bytes()
            self.assertEqual(json.loads(saved)["lines"], [
                {"row": 1, "file": "ink.png", "crop": [0, 0, 32, 6]},
                {"row": 2, "file": "ink.png", "crop": [0, 6, 32, 16]},
                {"row": 3, "file": "single.png", "crop": [0, 0, 32, 8]},
            ])
            rerun = subprocess.run(command, cwd=folder, capture_output=True, text=True)
            self.assertNotEqual(rerun.returncode, 0)
            self.assertEqual(job.read_bytes(), saved)

            # A detached dot could be mistaken for another line.
            sheet.putpixel((4, 6), (0, 0, 0, 255))
            sheet.save(folder / "ink.png")
            result = subprocess.run([*command[:3], "ambiguous.json", *command[4:]],
                                    cwd=folder, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("3 ink bands for 2 lines", result.stderr)
            self.assertFalse((folder / "ambiguous.json").exists())

    def test_limits_follow_aligned_ink_only_when_unambiguous(self):
        script = ROOT / "skills/handwrite-page/scripts/prepare_page.py"
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            sheet = Image.new("RGBA", (80, 62))
            # The first row descends near the upper limit, but in other columns.
            sheet.paste("black", (2, 2, 27, 20))
            sheet.paste("black", (42, 22, 47, 28))
            sheet.paste("black", (15, 30, 70, 50))
            sheet.paste("black", (38, 52, 52, 58))
            sheet.save(folder / "ink.png")
            cmd = [sys.executable, "-B", str(script), "job.json", "--sheet", "ink.png", "2"]
            subprocess.run(cmd, cwd=folder, capture_output=True, check=True)
            lines = json.loads((folder / "job.json").read_text(encoding="utf-8"))["lines"]
            self.assertEqual([line["crop"] for line in lines],
                             [[0, 0, 80, 21], [0, 21, 80, 62]])

            # With ink close on both sides, do not guess where the limit belongs.
            sheet.paste("black", (27, 2, 55, 20))
            sheet.save(folder / "ink.png")
            cmd[3] = "unclear.json"
            result = subprocess.run(cmd, cwd=folder, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("4 ink bands for 2 lines", result.stderr)
            self.assertFalse((folder / "unclear.json").exists())

    def test_reuse_sheet_for_crops_and_reload_on_next_page(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            Image.new("RGB", (24, 20), "white").save(folder / "paper.png")
            template = {"photo": "paper.png", "size_px": [24, 20], "ink_height_px": 2,
                        "ink_opacity": 1, "x_samples": [2, 20], "baselines": [[7, 7], [14, 14]]}
            job = {"lines": [
                {"row": 1, "file": "sheet.png", "crop": [0, 0, 8, 4]},
                {"row": 2, "file": "sheet.png", "crop": [0, 4, 8, 8]},
            ]}
            for name, data in [("paper.json", template), ("job.json", job)]:
                (folder / name).write_text(json.dumps(data), encoding="utf-8")
            sheet_path = folder / "sheet.png"
            for shade in (0, 100):
                sheet = Image.new("RGBA", (8, 8))
                ink = (shade, shade, shade, 255)
                sheet.paste(ink, (1, 1, 3, 3))
                sheet.paste(ink, (4, 5, 7, 7))
                sheet.save(sheet_path)
                output = folder / f"page-{shade}.png"
                with patch.object(Image, "open", wraps=Image.open) as opened:
                    compose(folder / "paper.json", folder / "job.json", output)
                self.assertEqual(sum(call.args[0] == sheet_path for call in opened.call_args_list), 1)
                with Image.open(output) as page:
                    self.assertEqual(page.getpixel((3, 5)), ink[:3])
                    self.assertEqual(page.getpixel((4, 5)), (255, 255, 255))
                    self.assertEqual(page.getpixel((4, 12)), ink[:3])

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
