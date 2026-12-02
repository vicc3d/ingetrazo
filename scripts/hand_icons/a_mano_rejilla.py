#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Victor Crespo.
"""The hand-drawn icon set, regenerated on the pixel grid.

Runs Victor's generator (generate_by_hand_icons.py) without editing it: it
reads its source, swaps a few constants and executes it with the output in
build/hand_icons/rejilla/. Then it snaps the dots to the pixel grid.

| What                     | Generator (24 / 16) | Here (24 / 16)          |
|--------------------------|---------------------|-------------------------|
| Dot in a dotted line     | r 0.75 / 0.52       | r 1 (2 px) / 0.5 (1 px) |
| Spacing between dots     | 2.55 / 1.8          | at least 3 / 2          |
| Click dot                | r 1.4 / 0.95        | r 1.5 (3 px) / 1 (2 px) |
| Corner overshoot at 16px | 0.38 - 1.35 px      | none                    |

At 24 px the corner overshoot stays: it is the gesture of the sketch.
A dot is crisp when it covers whole pixels: even diameter -> integer centre,
odd -> centre on .5. Dots on a horizontal or vertical line are snapped; dots
on a diagonal or an arc are not (they would turn into a staircase). When two
dots touch after snapping, the first one stays.

The 12 icons the generator draws by hand (BESPOKE_OVERRIDES) skip those
constants: their dots are snapped too, but their 16 px corner overshoot stays
as drawn.

    python scripts/hand_icons/a_mano_rejilla.py            # build only
    python scripts/hand_icons/a_mano_rejilla.py --install  # and copy into resources/icons

--install writes each icon where the program looks for it: tool icons as
resources/icons/tools/<name>.svg (24 px) and <name>-16.svg (16 px); the
interface icons already in resources/icons/ui/ as <name>.svg (16 px only).
"""

import argparse
import math
import pathlib
import re
import shutil

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
GENERATOR = HERE / "generate_by_hand_icons.py"
OUTPUT = REPO / "build" / "hand_icons" / "rejilla"
ICONS = REPO / "resources" / "icons"

OUT_DIR_LINE = 'OUT_DIR = ROOT_DIR.parents[1] / "build" / "hand_icons" / "icons-by-hand"'

CHANGES = [
    ("dot_r = 0.75 if size == 24 else 0.52", "dot_r = 1.0 if size == 24 else 0.5"),
    ("dot_spacing = 2.55 if size == 24 else 1.8", "dot_spacing = 3.0 if size == 24 else 2.0"),
    ("snap_r = 1.4 if size == 24 else 0.95", "snap_r = 1.5 if size == 24 else 1.0"),
    ("base_ov = 1.15 if size == 24 else 0.72", "base_ov = 1.15 if size == 24 else 0.0"),
    ("dot_ov = 2.05 if size == 24 else 1.35", "dot_ov = 2.05 if size == 24 else 0.0"),
    ("0.55 if size == 24 else 0.38, base_ov", "0.55 if size == 24 else 0.0, base_ov"),
    ("return 0.2 if size == 24 else 0.12", "return 0.2 if size == 24 else 0.0"),
    ("< (dot_r * 1.45) for px, py in placed_dots", "< (dot_r * 2.0) for px, py in placed_dots"),
    ("n = max(1, round(eff_len / spacing))", "n = max(1, int(eff_len / spacing))"),
    ("n = max(2, round(eff_len / spacing))", "n = max(2, int(eff_len / spacing))"),
    (OUT_DIR_LINE, f"OUT_DIR = __import__('pathlib').Path({str(OUTPUT)!r})"),
]


def generate():
    src = GENERATOR.read_text(encoding="utf-8")
    for old, new in CHANGES:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    exec(compile(src, str(GENERATOR), "exec"), {"__name__": "__main__", "__file__": str(GENERATOR)})


def radius(size, r):
    """The crisp radius for a dot (None: a shape, left alone)."""
    if size == 24:
        return 1.0 if r < 1.2 else 1.5 if r <= 1.8 else None
    return 0.5 if r < 0.8 else 1.0 if r < 1.2 else 1.5 if r <= 1.8 else None


def snap(v, r):
    base = 0.5 if round(2 * r) % 2 == 1 else 0.0
    return math.floor(v - base + 0.5) + base


CIRCLE = re.compile(r'<circle cx="([-\d.]+)" cy="([-\d.]+)" r="([-\d.]+)" fill="(#[0-9A-Fa-f]{6})" />')


def to_grid(text, size):
    dots = [(m, float(m.group(1)), float(m.group(2)), float(m.group(3)), m.group(4).upper())
            for m in CIRCLE.finditer(text)]
    small_r = 1.2 if size == 24 else 0.8
    small = [(x, y, c) for _, x, y, r, c in dots if r < small_r]
    step = 3.0 if size == 24 else 2.0

    def on_straight_line(x, y, c):
        """Is it part of a horizontal or vertical dotted line?"""
        return any(c2 == c and (x2, y2) != (x, y) and math.hypot(x2 - x, y2 - y) < step * 1.7
                   and (abs(x2 - x) < 0.05 or abs(y2 - y) < 0.05) for x2, y2, c2 in small)

    replaced, placed = {}, []
    for m, x, y, r, c in dots:
        rn = radius(size, r)
        if rn is None:
            continue
        is_small = r < small_r
        if not is_small or on_straight_line(x, y, c):
            x, y = snap(x, rn), snap(y, rn)
        if is_small and any(c2 == c and math.hypot(x - x2, y - y2) < 2 * rn + 0.5 for x2, y2, c2 in placed):
            replaced[m.group(0)] = ""            # it would touch the previous one
            continue
        placed.append((x, y, c))
        replaced[m.group(0)] = f'<circle cx="{x:g}" cy="{y:g}" r="{rn:g}" fill="{c}" />'
    for old, new in replaced.items():
        text = text.replace(old, new, 1)
    return re.sub(r"\n\s*\n", "\n", text)


def install(exported):
    """Copy the exported set into resources/icons, in the program's layout."""
    ui_names = {p.stem for p in (ICONS / "ui").glob("*.svg")}
    for icon in sorted((exported / "24px").glob("*.svg")):
        name = icon.stem
        small = exported / "16px" / icon.name
        if name in ui_names:
            shutil.copyfile(small, ICONS / "ui" / f"{name}.svg")
        else:
            shutil.copyfile(icon, ICONS / "tools" / f"{name}.svg")
            shutil.copyfile(small, ICONS / "tools" / f"{name}-16.svg")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--install", action="store_true",
                        help="copy the result into resources/icons/tools and resources/icons/ui")
    args = parser.parse_args()

    generate()
    exported = OUTPUT / "exported"
    for size in (24, 16):
        for f in sorted((exported / f"{size}px").glob("*.svg")):
            f.write_text(to_grid(f.read_text(encoding="utf-8"), size), encoding="utf-8")
    if args.install:
        install(exported)
        print(f"Installed into {ICONS}")
    else:
        print(exported)


if __name__ == "__main__":
    main()
