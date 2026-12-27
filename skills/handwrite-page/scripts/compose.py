"""Place transparent handwriting on the measured baselines of a paper photo."""

import argparse
from functools import lru_cache
from itertools import groupby
import json
from math import ceil, isfinite
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def paper_for_page(path, number):
    if type(number) is not int or number < 1:
        raise ValueError("Expected a positive page number")
    paper = read_json(path)
    if "templates" in paper:
        choices = paper["templates"]
        if not isinstance(choices, list) or not choices:
            raise ValueError("Expected a nonempty list of paper templates")
        path = path.parent / choices[(number - 1) % len(choices)]
        paper = read_json(path)
    return paper, path.parent / paper["photo"]


def curve(x, xs, ys):
    for i in range(1, len(xs)):
        if x <= xs[i]:
            t = (x - xs[i - 1]) / (xs[i] - xs[i - 1])
            return round(ys[i - 1] + t * (ys[i] - ys[i - 1]))
    return ys[-1]


def load_sheet(path):
    with Image.open(path) as source:
        return source.convert("RGBA")


def ink_darkness(image, path):
    alpha = image.getchannel("A")
    if alpha.getextrema()[0] == 255:
        raise ValueError(f"Expected transparent ink: {path}")
    # Effective darkness discards invisible RGB and retains antialiased edges.
    return ImageChops.multiply(ImageChops.invert(image.convert("L")), alpha)


def visible_ink(darkness):
    return darkness.point(lambda p: 255 if p >= 12 else 0)


def read_ink(path, crop, *, load_image=load_sheet):
    image = load_image(path)
    if crop is not None:
        left, top, right, bottom = crop
        if not (0 <= left < right <= image.width and 0 <= top < bottom <= image.height):
            raise ValueError(f"Crop outside image: {path}")
        image = image.crop(crop)
    darkness = ink_darkness(image, path)
    bounds = visible_ink(darkness).getbbox()
    if not bounds:
        raise ValueError(f"No visible ink: {path}")
    return darkness.crop(bounds)


def compose(template_path, job_path, output):
    job = read_json(job_path)
    paper, photo = paper_for_page(template_path, job.get("page_number", 1))
    with Image.open(photo) as source:
        page = source.convert("RGB")
    xs, rows = paper["x_samples"], paper["baselines"]
    blur = paper.get("ink_blur_px", 0)
    opacity = paper.get("ink_opacity", 0.91)
    if not isfinite(blur) or blur < 0:
        raise ValueError("Expected a finite nonnegative ink_blur_px")
    if not 0 < opacity <= 1:
        raise ValueError("Expected ink_opacity in (0, 1]")
    padding = ceil(3 * blur)
    transmission = [255 - round(opacity * p) for p in range(256)]
    if (list(page.size) != paper["size_px"] or len(xs) < 2
            or not 0 <= xs[0] < xs[-1] < page.width
            or any(a >= b for a, b in zip(xs, xs[1:]))
            or any(len(row) != len(xs) for row in rows)):
        raise ValueError("Invalid paper coordinates or photo size")
    entries = job["lines"]
    if not entries:
        raise ValueError("Expected at least one line")
    # Consecutive crops usually share a sheet. Keep only the latest one for this page.
    page_sheet = lru_cache(maxsize=1)(load_sheet)
    used = set()
    for entry in entries:
        row = entry["row"]
        if type(row) is not int or not 1 <= row <= len(rows) or row in used:
            raise ValueError(f"Invalid or repeated row: {row}")
        used.add(row)
        ink = read_ink(job_path.parent / entry["file"], entry.get("crop"), load_image=page_sheet)
        height = entry.get("height_px", paper["ink_height_px"])
        indent = entry.get("indent_px", 0)
        if type(height) is not int or height <= 0 or type(indent) is not int or indent < 0:
            raise ValueError(f"Invalid height or indent on row {row}")
        start = xs[0] + indent
        width = max(1, round(ink.width * height / ink.height))
        if start + width - 1 > xs[-1]:
            raise ValueError(f"Line exceeds writing area on row {row}. Rewrap the text.")
        ink = ink.resize((width, height), Image.Resampling.LANCZOS)
        baseline = entry.get("baseline", 0.92)
        if not isfinite(baseline) or not 0 <= baseline <= 1:
            raise ValueError(f"Invalid baseline on row {row}")
        offset = round(height * baseline)
        tops = [curve(x, xs, rows[row - 1]) - offset for x in range(start, start + width)]
        first_y, last_y = min(tops), max(tops)
        if first_y < 0 or last_y + height > page.height:
            raise ValueError(f"Line outside photo on row {row}")

        # Bend the ink first so the camera softens the edges across column shifts.
        mask = Image.new("L", (width + 2 * padding, height + last_y - first_y + 2 * padding))
        left = 0
        for y, columns in groupby(tops):
            right = left + len(list(columns))
            mask.paste(ink.crop((left, 0, right, height)), (left + padding, y - first_y + padding))
            left = right
        if blur:
            mask = mask.filter(ImageFilter.GaussianBlur(blur))
        box = (start - padding, first_y - padding, start + width + padding, last_y + height + padding)
        ink_rgb = mask.point(transmission).convert("RGB")
        page.paste(ImageChops.multiply(page.crop(box), ink_rgb), box)
    if output.suffix.lower() != ".png":
        raise ValueError("Expected a PNG output path")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as dest:
        page.save(dest, format="PNG")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("template", "job", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    try:
        compose(args.template, args.job, args.output)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"{error}\n")
