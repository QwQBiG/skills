"""Draft a page manifest from transparent ink sheets separated by blank rows."""

import argparse
import json
import os
from itertools import groupby
from pathlib import Path
from statistics import median

from compose import ink_darkness, load_sheet, paper_for_page, visible_ink


def detached_limits(mask, bands):
    """Return boundaries to skip for small marks close to just one aligned row."""
    joins = set()
    tallest = max(end - start for start, end in bands)
    for i, (top, bottom) in enumerate(bands):
        height = bottom - top
        if 3 * height > tallest:
            continue
        left, _, right, _ = mask.crop((0, top, mask.width, bottom)).getbbox()
        if right - left > 3 * height:
            continue

        # A descender in another column can make the wrong row look closer.
        above = mask.crop((left, top - height, right, top)).getbbox()
        below = mask.crop((left, bottom, right, bottom + height)).getbbox()
        if bool(above) == bool(below):
            continue
        neighbour = i - 1 if above else i + 1
        gap = height - above[3] if above else below[1]
        start, end = bands[neighbour]
        if 2 * gap <= height and 3 * height <= end - start:
            joins.add(max(i, neighbour))
    return joins


def line_crops(mask, path, expected):
    if expected < 1:
        raise ValueError("Expected a positive line count")
    _, occupied = mask.getprojection()
    if not any(occupied):
        raise ValueError(f"No visible ink: {path}")
    bands = []
    for active, group in groupby(enumerate(occupied), key=lambda item: item[1]):
        if active:
            start = next(group)[0]
            bands.append((start, start + 1 + sum(1 for _ in group)))
    joins = detached_limits(mask, bands) if len(bands) > expected else set()
    if len(bands) - len(joins) != expected:
        raise ValueError(f"{path}: found {len(bands)} ink bands for {expected} lines. "
                         "Set crops manually in the page manifest.")
    cuts = [0]
    for i in range(1, len(bands)):
        if i not in joins:
            cuts.append((bands[i - 1][1] + bands[i][0]) // 2)
    cuts.append(mask.height)
    return [[0, top, mask.width, bottom] for top, bottom in zip(cuts, cuts[1:])]


def line_profile(mask):
    # A fraction or descender can extend well beyond the surrounding text.
    ink = mask.crop(mask.getbbox())
    step = max(1, round(ink.height / 2))
    boxes = []
    for x in range(0, ink.width, step):
        box = ink.crop((x, 0, min(x + step, ink.width), ink.height)).getbbox()
        if box and box[3] - box[1] >= 0.2 * ink.height:
            boxes.append(box)
    if not boxes:
        return ink.width, ink.height, ink.height, 0.92
    bottom = median(box[3] for box in boxes)
    body = max(1, bottom - median(box[1] for box in boxes))
    # Ordinary strokes end slightly below the ruled line.
    baseline = max(0, bottom - 0.07 * body) / ink.height
    return ink.width, ink.height, body, round(baseline, 4)


def size_lines(lines, mask, paper):
    profiles = [line_profile(mask.crop(line["crop"])) for line in lines]
    # Estimate the usual writing size from longer lines on this sheet.
    bodies = [body for width, _, body, _ in profiles if width >= 3 * body]
    if not bodies:
        bodies = [body for _, _, body, _ in profiles]
    target = paper["body_height_px"]
    if type(target) is not int or target <= 0:
        raise ValueError("Expected a positive integer body_height_px")
    scale = target / median(bodies)
    span = paper["x_samples"][-1] - paper["x_samples"][0] + 1
    for line, (width, height, _, baseline) in zip(lines, profiles):
        available = span - line.get("indent_px", 0)
        desired = max(1, round(height * scale))
        limit = available * height // width
        # A long phrase can take a slightly smaller hand. Never shrink its neighbours.
        if limit < 0.88 * desired:
            raise ValueError(f"Line exceeds writing area on row {line['row']}. Rewrap the text.")
        line["height_px"] = min(desired, limit)
        line["baseline"] = baseline


def prepare(output, sheets, template=None, page_number=1, paragraphs=()):
    if output.exists():
        raise FileExistsError(f"Page manifest already exists: {output}")
    if not template and (paragraphs or page_number != 1):
        raise ValueError("Page numbers and paragraph indents require --template")
    paper = paper_for_page(template, page_number)[0] if template else None
    lines = []
    for filename, count in sheets:
        path = Path(filename).resolve()
        try:
            stored_path = Path(os.path.relpath(path, output.parent))
        except ValueError:  # Windows paths on different drives have no relative form.
            stored_path = path
        mask = visible_ink(ink_darkness(load_sheet(path), path))
        start = len(lines)
        for crop in line_crops(mask, path, int(count)):
            row = len(lines) + 1
            line = {"row": row, "file": stored_path.as_posix(), "crop": crop}
            if row in paragraphs:
                line["indent_px"] = round(1.25 * paper.get("body_height_px", paper["ink_height_px"]))
            lines.append(line)
        if paper and len(lines) > len(paper["baselines"]):
            raise ValueError("More lines than baselines. Start another page.")
        if paper and "body_height_px" in paper:
            size_lines(lines[start:], mask, paper)
    if any(row < 1 or row > len(lines) for row in paragraphs):
        raise ValueError("Paragraph starts outside the page")
    job = {"lines": lines}
    if page_number != 1:
        job["page_number"] = page_number
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="\n") as dest:
        json.dump(job, dest, ensure_ascii=False, indent=2)
        dest.write("\n")
    return len(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--template", type=Path, help="paper template or rotation list for automatic sizing")
    parser.add_argument("--page-number", type=int, default=1, help="one-based page in the rotation")
    parser.add_argument("--paragraph", type=int, action="append", default=[], help="row starting a paragraph")
    parser.add_argument("--sheet", nargs=2, action="append", required=True,
                        metavar=("PNG", "LINES"), help="ink file and expected line count, in reading order")
    args = parser.parse_args()
    try:
        count = prepare(args.output, args.sheet, args.template, args.page_number, args.paragraph)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{args.output}: {count} lines")
