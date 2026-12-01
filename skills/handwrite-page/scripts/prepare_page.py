"""Draft a page manifest from transparent ink sheets separated by blank rows."""

import argparse
import json
import os
from itertools import groupby
from pathlib import Path

from compose import ink_darkness, load_sheet, visible_ink


def line_crops(path, expected):
    if expected < 1:
        raise ValueError("Expected a positive line count")
    sheet = load_sheet(path)
    mask = visible_ink(ink_darkness(sheet, path))
    _, occupied = mask.getprojection()
    if not any(occupied):
        raise ValueError(f"No visible ink: {path}")
    bands = []
    for active, group in groupby(enumerate(occupied), key=lambda item: item[1]):
        if active:
            start = next(group)[0]
            bands.append((start, start + 1 + sum(1 for _ in group)))
    if len(bands) != expected:
        raise ValueError(f"{path}: found {len(bands)} ink bands for {expected} lines. "
                         "Set crops manually in the page manifest.")
    cuts = [0]
    cuts.extend((end + start) // 2 for (_, end), (start, _) in zip(bands, bands[1:]))
    cuts.append(sheet.height)
    return [[0, top, sheet.width, bottom] for top, bottom in zip(cuts, cuts[1:])]


def prepare(output, sheets):
    if output.exists():
        raise FileExistsError(f"Page manifest already exists: {output}")
    lines = []
    for filename, count in sheets:
        path = Path(filename).resolve()
        try:
            stored_path = Path(os.path.relpath(path, output.parent))
        except ValueError:  # Windows paths on different drives have no relative form.
            stored_path = path
        for crop in line_crops(path, int(count)):
            lines.append({"row": len(lines) + 1, "file": stored_path.as_posix(), "crop": crop})
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8", newline="\n") as dest:
        json.dump({"lines": lines}, dest, ensure_ascii=False, indent=2)
        dest.write("\n")
    return len(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--sheet", nargs=2, action="append", required=True,
                        metavar=("PNG", "LINES"), help="ink file and expected line count, in reading order")
    args = parser.parse_args()
    try:
        count = prepare(args.output, args.sheet)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{args.output}: {count} lines")
