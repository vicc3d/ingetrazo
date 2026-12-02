#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Victor Crespo.
"""
"By-Hand" icon generator (architect's sketch style) for IngeTrazo.
Built on the icon catalog in generate_icons.py (24px and 16px) and the graphic
language of the freehand sketch extension:
1. Architect's strokes whose lines cross / run past the corners (overshoot)
   at every real intersection between solid lines and vertices.
2. NO dashed lines: every previous, hidden, virtual or construction state is
   drawn as round DOTS (<circle>), evenly spaced, keeping clean margins from
   solid lines and click points.
3. Two strict inks: #000000 (structure) and #FF0000 (accent/click/active face).
"""

import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
# Output goes to build/hand_icons/icons-by-hand/ (git-ignored), never into the repo.
OUT_DIR = ROOT_DIR.parents[1] / "build" / "hand_icons" / "icons-by-hand"
DIR_24 = OUT_DIR / "24px"
DIR_16 = OUT_DIR / "16px"
DIR_EXPORT_24 = OUT_DIR / "exported" / "24px"
DIR_EXPORT_16 = OUT_DIR / "exported" / "16px"

sys.path.insert(0, str(ROOT_DIR))
import generate_icons as base_gen  # noqa: E402

TEMPLATE_24 = base_gen.TEMPLATE_24
TEMPLATE_16 = base_gen.TEMPLATE_16

CLEAN_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}" fill="none">
{content}
</svg>
"""


def clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def fmt(val: float) -> str:
    r = round(val, 2)
    if r == int(r):
        return str(int(r))
    return f"{r:.2f}".rstrip("0").rstrip(".")


def parse_points(pts_str: str) -> list[tuple[float, float]]:
    nums = [float(x) for x in re.findall(r"[-+]?\d*\.\d+|\d+", pts_str)]
    return [(nums[i], nums[i + 1]) for i in range(0, len(nums) - 1, 2)]


def parse_simple_subpaths(d_str: str):
    """
    Parses a path 'd' attribute if it consists purely of M, L, H, V, Z commands.
    Returns a list of (points_list, is_closed) or None if it contains curves/arcs (A, C, Q, S, T).
    """
    if re.search(r"[ACQSTacqst]", d_str):
        return None
    tokens = re.findall(r"[MLHVZmlhvz]|[-+]?\d*\.\d+|\d+", d_str)
    subpaths = []
    curr_pts = []
    curr_x, curr_y = 0.0, 0.0
    cmd = None
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if re.match(r"[MLHVZmlhvz]", t):
            cmd = t
            if cmd in ("Z", "z"):
                if curr_pts:
                    subpaths.append((curr_pts, True))
                    curr_pts = []
                cmd = None
            i += 1
            continue
        if cmd == "M":
            if curr_pts:
                subpaths.append((curr_pts, False))
            curr_x, curr_y = float(tokens[i]), float(tokens[i + 1])
            curr_pts = [(curr_x, curr_y)]
            cmd = "L"
            i += 2
        elif cmd == "L":
            curr_x, curr_y = float(tokens[i]), float(tokens[i + 1])
            curr_pts.append((curr_x, curr_y))
            i += 2
        elif cmd == "H":
            curr_x = float(tokens[i])
            curr_pts.append((curr_x, curr_y))
            i += 1
        elif cmd == "V":
            curr_y = float(tokens[i])
            curr_pts.append((curr_x, curr_y))
            i += 1
        else:
            return None
    if curr_pts:
        subpaths.append((curr_pts, False))
    return subpaths


def dist_point_to_seg(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    if l2 < 1e-6:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return math.hypot(px - proj_x, py - proj_y)


def edge_key(p1: tuple[float, float], p2: tuple[float, float]):
    a = (round(p1[0], 1), round(p1[1], 1))
    b = (round(p2[0], 1), round(p2[1], 1))
    return (a, b) if a <= b else (b, a)


def extend_segment_d(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    ov1: float,
    ov2: float,
    lo: float,
    hi: float,
) -> str:
    dx = x2 - x1
    dy = y2 - y1
    length = math.hypot(dx, dy)
    if length < 1e-4:
        return f"M {fmt(x1)} {fmt(y1)} L {fmt(x2)} {fmt(y2)}"
    ux = dx / length
    uy = dy / length
    sx1 = clamp(x1 - ux * ov1, lo, hi)
    sy1 = clamp(y1 - uy * ov1, lo, hi)
    sx2 = clamp(x2 + ux * ov2, lo, hi)
    sy2 = clamp(y2 + uy * ov2, lo, hi)
    return f"M {fmt(sx1)} {fmt(sy1)} L {fmt(sx2)} {fmt(sy2)}"


def sample_segment_dots_clean(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    spacing: float,
    inset1: float = 0.0,
    inset2: float = 0.0,
) -> list[tuple[float, float]]:
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy)
    if length < 1e-4:
        return []
    ux, uy = dx / length, dy / length
    eff_len = length - inset1 - inset2
    if eff_len <= 0.4:
        return [((x1 + x2) * 0.5, (y1 + y2) * 0.5)]
    sx1, sy1 = x1 + ux * inset1, y1 + uy * inset1
    sx2, sy2 = x2 - ux * inset2, y2 - uy * inset2
    n = max(1, round(eff_len / spacing))
    return [(sx1 + (sx2 - sx1) * (k / n), sy1 + (sy2 - sy1) * (k / n)) for k in range(n + 1)]


def sample_arc_dots_clean(
    d_str: str,
    spacing: float,
    inset1: float = 0.0,
    inset2: float = 0.0,
) -> list[tuple[float, float]]:
    m = re.match(
        r"\s*M\s*([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)\s+A\s*([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)\s+(\d)\s+(\d)\s+([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)",
        d_str,
    )
    if not m:
        return []
    x1, y1 = float(m.group(1)), float(m.group(2))
    rx, ry = float(m.group(3)), float(m.group(4))
    large_arc = int(m.group(6))
    sweep = int(m.group(7))
    x2, y2 = float(m.group(8)), float(m.group(9))
    r = (rx + ry) * 0.5
    chord = math.hypot(x2 - x1, y2 - y1)
    if r < 1e-4 or chord < 1e-4:
        return [(x1, y1), (x2, y2)]
    r = max(r, chord * 0.5)
    mx, my = (x1 + x2) * 0.5, (y1 + y2) * 0.5
    h = math.sqrt(max(0.0, r * r - (chord * 0.5) ** 2))
    ux, uy = (x2 - x1) / chord, (y2 - y1) / chord
    nx, ny = -uy, ux
    sign = 1.0 if (large_arc != sweep) else -1.0
    cx = mx + sign * h * nx
    cy = my + sign * h * ny
    a1 = math.atan2(y1 - cy, x1 - cx)
    a2 = math.atan2(y2 - cy, x2 - cx)
    da = a2 - a1
    if sweep == 1 and da < 0:
        da += 2 * math.pi
    elif sweep == 0 and da > 0:
        da -= 2 * math.pi
    arc_len = abs(da) * r
    eff_len = max(0.5, arc_len - inset1 - inset2)
    dir_sign = 1.0 if da >= 0 else -1.0
    sa1 = a1 + dir_sign * (inset1 / r)
    sa2 = a2 - dir_sign * (inset2 / r)
    sda = sa2 - sa1
    n = max(2, round(eff_len / spacing))
    return [
        (cx + r * math.cos(sa1 + sda * (k / n)), cy + r * math.sin(sa1 + sda * (k / n)))
        for k in range(n + 1)
    ]


def circle_sketch_d(cx: float, cy: float, r: float, lo: float, hi: float) -> str:
    """
    Hand-drawn architectural compass circle that sweeps 360° and overshoots by ~24°
    with a subtle tangent flare so the start and end lines visibly cross.
    """
    max_r = min(r, cx - lo, hi - cx, cy - lo, hi - cy)
    a_start = math.radians(-68)
    a_mid1 = math.radians(30)
    a_mid2 = math.radians(125)
    a_mid3 = math.radians(215)
    a_end = math.radians(320)

    r_start = max_r * 1.04
    r_end = max_r * 1.05
    sx = clamp(cx + r_start * math.cos(a_start), lo, hi)
    sy = clamp(cy + r_start * math.sin(a_start), lo, hi)
    p1x = clamp(cx + max_r * math.cos(a_mid1), lo, hi)
    p1y = clamp(cy + max_r * math.sin(a_mid1), lo, hi)
    p2x = clamp(cx + max_r * math.cos(a_mid2), lo, hi)
    p2y = clamp(cy + max_r * math.sin(a_mid2), lo, hi)
    p3x = clamp(cx + max_r * math.cos(a_mid3), lo, hi)
    p3y = clamp(cy + max_r * math.sin(a_mid3), lo, hi)
    ex = clamp(cx + r_end * math.cos(a_end), lo, hi)
    ey = clamp(cy + r_end * math.sin(a_end), lo, hi)

    rm = fmt(max_r)
    return (
        f"M {fmt(sx)} {fmt(sy)} "
        f"A {rm} {rm} 0 0 1 {fmt(p1x)} {fmt(p1y)} "
        f"A {rm} {rm} 0 0 1 {fmt(p2x)} {fmt(p2y)} "
        f"A {rm} {rm} 0 0 1 {fmt(p3x)} {fmt(p3y)} "
        f"A {rm} {rm} 0 0 1 {fmt(ex)} {fmt(ey)}"
    )


def convert_svg_to_by_hand(svg_content: str, size: int, icon_name: str) -> str:
    if icon_name in BESPOKE_OVERRIDES and size in BESPOKE_OVERRIDES[icon_name]:
        return BESPOKE_OVERRIDES[icon_name][size]

    lo = 2.15 if size == 24 else 1.35
    hi = 21.85 if size == 24 else 14.65
    base_ov = 1.15 if size == 24 else 0.72
    dot_ov = 2.05 if size == 24 else 1.35
    dot_r = 0.75 if size == 24 else 0.52
    dot_spacing = 2.55 if size == 24 else 1.8
    snap_r = 1.4 if size == 24 else 0.95

    wrapped = f"<g>{svg_content}</g>"
    root = ET.fromstring(wrapped)

    # Pass 1: Collect all solid segments, solid circles/arcs, snap dots, and arrow tips
    snap_centers: list[tuple[float, float]] = []
    arrow_tips: set[tuple[float, float]] = set()
    solid_segments: list[tuple[float, float, float, float]] = []
    solid_circles: list[tuple[float, float, float]] = []
    arc_endpoints: list[tuple[float, float]] = []

    for elem in root:
        tag = elem.tag
        attrib = elem.attrib
        if tag == "circle":
            cx, cy, r = float(attrib["cx"]), float(attrib["cy"]), float(attrib["r"])
            if r <= (2.1 if size == 24 else 1.5) and attrib.get("stroke", "none") == "none":
                snap_centers.append((cx, cy))
            elif "stroke-dasharray" not in attrib and attrib.get("stroke", "none") != "none":
                solid_circles.append((cx, cy, r))

        if "stroke-dasharray" in attrib:
            continue
        if attrib.get("stroke", "none") == "none":
            continue

        if tag == "rect":
            x, y = float(attrib["x"]), float(attrib["y"])
            w, h = float(attrib["width"]), float(attrib["height"])
            corners = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
            for i in range(4):
                p1, p2 = corners[i], corners[(i + 1) % 4]
                solid_segments.append((p1[0], p1[1], p2[0], p2[1]))
        elif tag == "polygon":
            pts = parse_points(attrib["points"])
            n = len(pts)
            for i in range(n):
                p1, p2 = pts[i], pts[(i + 1) % n]
                solid_segments.append((p1[0], p1[1], p2[0], p2[1]))
        elif tag == "line":
            solid_segments.append((
                float(attrib["x1"]),
                float(attrib["y1"]),
                float(attrib["x2"]),
                float(attrib["y2"]),
            ))
        elif tag == "path":
            d = attrib["d"]
            subs = parse_simple_subpaths(d)
            if subs is not None:
                for pts, is_closed in subs:
                    n = len(pts)
                    if n >= 2:
                        num_edges = n if is_closed else n - 1
                        total_len = sum(
                            math.hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1])
                            for i in range(num_edges)
                        )
                        if (
                            (not is_closed)
                            and num_edges == 2
                            and total_len <= (10.5 if size == 24 else 7.5)
                            and icon_name not in ("chevron_down", "chevron_right", "overflow_h", "overflow_v", "side_collapse", "side_expand", "search")
                        ):
                            arrow_tips.add((round(pts[1][0], 1), round(pts[1][1], 1)))
                        for i in range(num_edges):
                            p1, p2 = pts[i], pts[(i + 1) % n]
                            solid_segments.append((p1[0], p1[1], p2[0], p2[1]))
            else:
                # Extract start and end coordinates of curve/arc path
                nums = [float(x) for x in re.findall(r"[-+]?\d*\.\d+|\d+", d)]
                if len(nums) >= 4:
                    arc_endpoints.append((nums[0], nums[1]))
                    arc_endpoints.append((nums[-2], nums[-1]))

    def has_snap_dot(px: float, py: float) -> bool:
        return any(math.hypot(px - sx, py - sy) < 0.65 for sx, sy in snap_centers)

    def is_arrow_tip(px: float, py: float) -> bool:
        return (round(px, 1), round(py, 1)) in arrow_tips

    def touches_other_solid(px: float, py: float, self_seg: tuple[float, float, float, float]) -> bool:
        ek_self = edge_key((self_seg[0], self_seg[1]), (self_seg[2], self_seg[3]))
        for sx1, sy1, sx2, sy2 in solid_segments:
            if edge_key((sx1, sy1), (sx2, sy2)) == ek_self:
                continue
            if dist_point_to_seg(px, py, sx1, sy1, sx2, sy2) < 0.65:
                return True
        for cx, cy, r in solid_circles:
            if abs(math.hypot(px - cx, py - cy) - r) < 0.75:
                return True
        for ax, ay in arc_endpoints:
            if math.hypot(px - ax, py - ay) < 0.75:
                return True
        return False

    def touches_any_solid(px: float, py: float) -> bool:
        for sx1, sy1, sx2, sy2 in solid_segments:
            if dist_point_to_seg(px, py, sx1, sy1, sx2, sy2) < 0.75:
                return True
        for cx, cy, r in solid_circles:
            if abs(math.hypot(px - cx, py - cy) - r) < 0.75:
                return True
        for ax, ay in arc_endpoints:
            if math.hypot(px - ax, py - ay) < 0.75:
                return True
        return False

    def endpoint_overshoot(
        px: float,
        py: float,
        seg: tuple[float, float, float, float],
    ) -> float:
        if is_arrow_tip(px, py):
            return 0.2 if size == 24 else 0.12
        if has_snap_dot(px, py):
            return dot_ov
        seg_len = math.hypot(seg[2] - seg[0], seg[3] - seg[1])
        if touches_other_solid(px, py, seg):
            return clamp(seg_len * 0.18, 0.55 if size == 24 else 0.38, base_ov)
        return 0.0

    fill_Layer: list[str] = []
    dots_Layer: list[str] = []
    stroke_Layer: list[str] = []
    snap_Layer: list[str] = []

    placed_dots: list[tuple[float, float]] = []
    drawn_edges: set = set()

    def dot_inset_for_point(px: float, py: float) -> float:
        if has_snap_dot(px, py):
            return 2.25 if size == 24 else 1.5
        if touches_any_solid(px, py):
            return 1.75 if size == 24 else 1.2
        return 0.0

    def add_dots(pts_list: list[tuple[float, float]], color: str):
        for dx, dy in pts_list:
            # Skip if inside a snap dot
            if any(math.hypot(dx - sx, dy - sy) < (snap_r + 0.35) for sx, sy in snap_centers):
                continue
            # Skip if lying directly on a solid segment (e.g. shared edge in scale)
            if any(dist_point_to_seg(dx, dy, sx1, sy1, sx2, sy2) < (0.85 if size == 24 else 0.6) for sx1, sy1, sx2, sy2 in solid_segments):
                continue
            # Deduplicate close dots
            if any(math.hypot(dx - px, dy - py) < (dot_r * 1.45) for px, py in placed_dots):
                continue
            placed_dots.append((dx, dy))
            dots_Layer.append(
                f'    <circle cx="{fmt(dx)}" cy="{fmt(dy)}" r="{fmt(dot_r)}" fill="{color}" />'
            )

    for elem in root:
        tag = elem.tag
        attrib = dict(elem.attrib)
        is_dotted = "stroke-dasharray" in attrib
        stroke = attrib.get("stroke", "none")
        fill = attrib.get("fill", "none")
        sw = attrib.get("stroke-width", "1.5" if size == 24 else "1")

        # ------------------------------------------------------------------
        # 1. DOTTED ELEMENTS -> EXPLICIT UNIFORM ROUND DOTS (<circle>)
        # ------------------------------------------------------------------
        if is_dotted:
            color = stroke if stroke != "none" else "#000000"
            if tag == "line":
                x1, y1 = float(attrib["x1"]), float(attrib["y1"])
                x2, y2 = float(attrib["x2"]), float(attrib["y2"])
                in1 = dot_inset_for_point(x1, y1)
                in2 = dot_inset_for_point(x2, y2)
                add_dots(sample_segment_dots_clean(x1, y1, x2, y2, dot_spacing, in1, in2), color)
            elif tag == "rect":
                x, y = float(attrib["x"]), float(attrib["y"])
                w, h = float(attrib["width"]), float(attrib["height"])
                corners = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
                for i in range(4):
                    p1, p2 = corners[i], corners[(i + 1) % 4]
                    in1 = dot_inset_for_point(p1[0], p1[1])
                    in2 = dot_inset_for_point(p2[0], p2[1])
                    add_dots(sample_segment_dots_clean(p1[0], p1[1], p2[0], p2[1], dot_spacing, in1, in2), color)
            elif tag == "polygon":
                pts = parse_points(attrib["points"])
                n = len(pts)
                for i in range(n):
                    p1, p2 = pts[i], pts[(i + 1) % n]
                    in1 = dot_inset_for_point(p1[0], p1[1])
                    in2 = dot_inset_for_point(p2[0], p2[1])
                    add_dots(sample_segment_dots_clean(p1[0], p1[1], p2[0], p2[1], dot_spacing, in1, in2), color)
            elif tag == "path":
                d = attrib["d"]
                subs = parse_simple_subpaths(d)
                if subs is not None:
                    for pts, is_closed in subs:
                        n = len(pts)
                        num_edges = n if is_closed else n - 1
                        for i in range(num_edges):
                            p1, p2 = pts[i], pts[(i + 1) % n]
                            in1 = dot_inset_for_point(p1[0], p1[1])
                            in2 = dot_inset_for_point(p2[0], p2[1])
                            add_dots(sample_segment_dots_clean(p1[0], p1[1], p2[0], p2[1], dot_spacing, in1, in2), color)
                else:
                    nums = [float(x) for x in re.findall(r"[-+]?\d*\.\d+|\d+", d)]
                    in1 = dot_inset_for_point(nums[0], nums[1]) if len(nums) >= 2 else 0.0
                    in2 = dot_inset_for_point(nums[-2], nums[-1]) if len(nums) >= 4 else 0.0
                    arc_dots = sample_arc_dots_clean(d, dot_spacing, in1, in2)
                    if arc_dots:
                        add_dots(arc_dots, color)
            continue

        # ------------------------------------------------------------------
        # 2. SOLID <rect> -> FILL + ARCHITECTURAL CROSSED CORNERS
        # ------------------------------------------------------------------
        if tag == "rect":
            x, y = float(attrib["x"]), float(attrib["y"])
            w, h = float(attrib["width"]), float(attrib["height"])
            if fill != "none":
                fill_Layer.append(
                    f'    <rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="{fill}" stroke="none" />'
                )
            if stroke != "none":
                corners = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
                edges = [
                    (corners[0], corners[1]),
                    (corners[1], corners[2]),
                    (corners[2], corners[3]),
                    (corners[3], corners[0]),
                ]
                d_segs = []
                for p1, p2 in edges:
                    ek = edge_key(p1, p2)
                    if ek in drawn_edges and stroke == "#000000":
                        continue
                    drawn_edges.add(ek)
                    seg = (p1[0], p1[1], p2[0], p2[1])
                    ov1 = endpoint_overshoot(p1[0], p1[1], seg)
                    ov2 = endpoint_overshoot(p2[0], p2[1], seg)
                    d_segs.append(extend_segment_d(p1[0], p1[1], p2[0], p2[1], ov1, ov2, lo, hi))
                if d_segs:
                    stroke_Layer.append(
                        f'    <path d="{" ".join(d_segs)}" fill="none" stroke="{stroke}" '
                        f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" />'
                    )
            continue

        # ------------------------------------------------------------------
        # 3. SOLID <polygon> -> FILL + ARCHITECTURAL CROSSED EDGES
        # ------------------------------------------------------------------
        if tag == "polygon":
            pts = parse_points(attrib["points"])
            if fill != "none":
                if stroke == "none" or stroke == fill:
                    fill_Layer.append(
                        f'    <polygon points="{attrib["points"]}" fill="{fill}" stroke="{stroke}" '
                        f'stroke-width="{sw}" stroke-linejoin="round" />'
                    )
                    continue
                else:
                    fill_Layer.append(
                        f'    <polygon points="{attrib["points"]}" fill="{fill}" stroke="none" />'
                    )

            if stroke != "none":
                d_segs = []
                n = len(pts)
                for i in range(n):
                    p1, p2 = pts[i], pts[(i + 1) % n]
                    ek = edge_key(p1, p2)
                    if ek in drawn_edges and stroke == "#000000":
                        continue
                    drawn_edges.add(ek)
                    seg = (p1[0], p1[1], p2[0], p2[1])
                    ov1 = endpoint_overshoot(p1[0], p1[1], seg)
                    ov2 = endpoint_overshoot(p2[0], p2[1], seg)
                    d_segs.append(extend_segment_d(p1[0], p1[1], p2[0], p2[1], ov1, ov2, lo, hi))
                if d_segs:
                    stroke_Layer.append(
                        f'    <path d="{" ".join(d_segs)}" fill="none" stroke="{stroke}" '
                        f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" />'
                    )
            continue

        # ------------------------------------------------------------------
        # 4. SOLID <path> -> ARCHITECTURAL CROSSED CORNERS OR CURVES
        # ------------------------------------------------------------------
        if tag == "path":
            d = attrib["d"]
            if fill != "none" and stroke == "none":
                fill_Layer.append(f'    <path d="{d}" fill="{fill}" />')
                continue

            subs = parse_simple_subpaths(d)
            if subs is not None:
                d_segs = []
                for pts, is_closed in subs:
                    n = len(pts)
                    if n < 2:
                        continue
                    num_edges = n if is_closed else n - 1
                    total_len = sum(
                        math.hypot(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1])
                        for i in range(num_edges)
                    )
                    is_small_arrow = (
                        (not is_closed)
                        and (num_edges == 2)
                        and (total_len <= (10.5 if size == 24 else 7.5))
                        and icon_name not in ("chevron_down", "chevron_right", "overflow_h", "overflow_v", "side_collapse", "side_expand", "search")
                    )

                    for i in range(num_edges):
                        p1, p2 = pts[i], pts[(i + 1) % n]
                        ek = edge_key(p1, p2)
                        if ek in drawn_edges and stroke == "#000000":
                            continue
                        drawn_edges.add(ek)
                        seg = (p1[0], p1[1], p2[0], p2[1])
                        if is_small_arrow:
                            ov1 = 0.0 if i == 0 else (0.35 if size == 24 else 0.22)
                            ov2 = (0.35 if size == 24 else 0.22) if i == 0 else 0.0
                            d_segs.append(extend_segment_d(p1[0], p1[1], p2[0], p2[1], ov1, ov2, lo, hi))
                        else:
                            ov1 = endpoint_overshoot(p1[0], p1[1], seg)
                            ov2 = endpoint_overshoot(p2[0], p2[1], seg)
                            d_segs.append(extend_segment_d(p1[0], p1[1], p2[0], p2[1], ov1, ov2, lo, hi))
                if d_segs:
                    stroke_Layer.append(
                        f'    <path d="{" ".join(d_segs)}" fill="none" stroke="{stroke}" '
                        f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" />'
                    )
            else:
                stroke_Layer.append(
                    f'    <path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                    f'stroke-linecap="round" stroke-linejoin="round" />'
                )
            continue

        # ------------------------------------------------------------------
        # 5. SOLID <line> -> EXTENDED ARCHITECTURAL STROKE
        # ------------------------------------------------------------------
        if tag == "line":
            x1, y1 = float(attrib["x1"]), float(attrib["y1"])
            x2, y2 = float(attrib["x2"]), float(attrib["y2"])
            ek = edge_key((x1, y1), (x2, y2))
            if ek in drawn_edges and stroke == "#000000":
                continue
            drawn_edges.add(ek)
            seg = (x1, y1, x2, y2)
            ov1 = endpoint_overshoot(x1, y1, seg)
            ov2 = endpoint_overshoot(x2, y2, seg)
            d_seg = extend_segment_d(x1, y1, x2, y2, ov1, ov2, lo, hi)
            stroke_Layer.append(
                f'    <path d="{d_seg}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" />'
            )
            continue

        # ------------------------------------------------------------------
        # 6. <circle> -> SNAP DOT OR HAND-DRAWN COMPASS CIRCLE
        # ------------------------------------------------------------------
        if tag == "circle":
            cx, cy, r = float(attrib["cx"]), float(attrib["cy"]), float(attrib["r"])
            if r <= (2.1 if size == 24 else 1.5) or stroke == "none":
                r_use = snap_r if (r in (1.5, 1.0) and stroke == "none") else r
                if stroke == "none":
                    snap_Layer.append(
                        f'    <circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r_use)}" fill="{fill}" />'
                    )
                else:
                    snap_Layer.append(
                        f'    <circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r_use)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" />'
                    )
            else:
                d_circ = circle_sketch_d(cx, cy, r, lo, hi)
                stroke_Layer.append(
                    f'    <path d="{d_circ}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" />'
                )
            continue

        # ------------------------------------------------------------------
        # 7. <ellipse>
        # ------------------------------------------------------------------
        if tag == "ellipse":
            cx, cy = attrib["cx"], attrib["cy"]
            rx, ry = attrib["rx"], attrib["ry"]
            tf = f' transform="{attrib["transform"]}"' if "transform" in attrib else ""
            if fill != "none":
                fill_Layer.append(
                    f'    <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="none"{tf} />'
                )
            if stroke != "none":
                stroke_Layer.append(
                    f'    <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{stroke}" stroke-width="{sw}"{tf} />'
                )
            continue

    return "\n".join(fill_Layer + dots_Layer + stroke_Layer + snap_Layer)


def make_dots_svg(pts: list[tuple[float, float]], r: float, color: str = "#000000") -> str:
    return "\n".join(f'    <circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(r)}" fill="{color}" />' for x, y in pts)


# ==============================================================================
# BESPOKE ARCHITECTURAL OVERRIDES FOR SIGNATURE TOOLS
# ==============================================================================
BESPOKE_OVERRIDES = {
    "select": {
        24: """    <polygon points="4.5,3.5 4.5,17.2 8.5,13.5 12.3,20.5 14.6,19.3 10.8,12.5 16.2,12.5" fill="#000000" />
    <path d="M 4.5 2.4 L 4.5 18.3 M 3.5 2.7 L 17.3 13.3 M 3.7 17.9 L 9.3 12.7 M 7.8 12.5 L 12.8 21.2 M 14.8 20.1 L 10.1 11.5 M 9.7 12.5 L 17.3 12.5" fill="none" stroke="#000000" stroke-width="1.3" stroke-linecap="round" />
    <circle cx="4.5" cy="3.5" r="1.5" fill="#FF0000" />""",
        16: """    <polygon points="3,2.2 3,11.8 6,9.2 8.8,14.2 10.5,13.3 7.6,8.5 11.4,8.5" fill="#000000" />
    <path d="M 3 1.5 L 3 12.6 M 2.3 1.7 L 12.2 9.1 M 2.4 12.3 L 6.6 8.6 M 6.8 8.5 L 12.2 8.5" fill="none" stroke="#000000" stroke-width="0.9" stroke-linecap="round" />
    <circle cx="3" cy="2.2" r="1" fill="#FF0000" />""",
    },
    "line": {
        24: """    <path d="M 3.2 20.8 L 20.8 3.2" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 3.8 17.2 L 6.8 20.2 M 17.2 3.8 L 20.2 6.8" fill="none" stroke="#000000" stroke-width="1.2" stroke-linecap="round" />
    <circle cx="5.3" cy="18.7" r="1.4" fill="#FF0000" />
    <circle cx="18.7" cy="5.3" r="1.4" fill="#FF0000" />""",
        16: """    <path d="M 1.9 14.1 L 14.1 1.9" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 2.4 11.6 L 4.4 13.6 M 11.6 2.4 L 13.6 4.4" fill="none" stroke="#000000" stroke-width="0.85" stroke-linecap="round" />
    <circle cx="3.4" cy="12.6" r="0.95" fill="#FF0000" />
    <circle cx="12.6" cy="3.4" r="0.95" fill="#FF0000" />""",
    },
    "rectangle": {
        24: "\n".join([
            make_dots_svg(sample_segment_dots_clean(5, 6, 19, 18, 2.55, 2.5, 2.5), 0.75, "#000000"),
            """    <path d="M 3 6 H 21 M 3 18 H 21 M 5 4 V 20 M 19 4 V 20" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="5" cy="6" r="1.4" fill="#FF0000" />
    <circle cx="19" cy="18" r="1.4" fill="#FF0000" />""",
        ]),
        16: "\n".join([
            make_dots_svg(sample_segment_dots_clean(3.2, 4, 12.8, 12, 1.8, 1.7, 1.7), 0.52, "#000000"),
            """    <path d="M 1.8 4 H 14.2 M 1.8 12 H 14.2 M 3.2 2.5 V 13.5 M 12.8 2.5 V 13.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <circle cx="3.2" cy="4" r="0.95" fill="#FF0000" />
    <circle cx="12.8" cy="12" r="0.95" fill="#FF0000" />""",
        ]),
    },
    "rotate": {
        24: "\n".join([
            make_dots_svg(
                sample_segment_dots_clean(7, 7, 17, 7, 2.5)[:-1]
                + sample_segment_dots_clean(17, 7, 17, 17, 2.5)[:-1]
                + sample_segment_dots_clean(17, 17, 7, 17, 2.5)[:-1]
                + sample_segment_dots_clean(7, 17, 7, 7, 2.5)[:-1],
                0.75,
                "#000000",
            ),
            """    <path d="M 9.3 4.6 L 20.1 10.8 M 18.8 9.3 L 12.6 20.1 M 14.7 19.4 L 3.9 13.2 M 5.2 14.7 L 11.4 3.9" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 18 7.5 A 8.5 8.5 0 0 1 20 13 M 18.3 14.2 L 20.2 12.8 M 20.6 10.8 L 19.9 13.3" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="12" cy="12" r="1.4" fill="#FF0000" />""",
        ]),
        16: "\n".join([
            make_dots_svg(
                sample_segment_dots_clean(4.5, 4.5, 11.5, 4.5, 1.75)[:-1]
                + sample_segment_dots_clean(11.5, 4.5, 11.5, 11.5, 1.75)[:-1]
                + sample_segment_dots_clean(11.5, 11.5, 4.5, 11.5, 1.75)[:-1]
                + sample_segment_dots_clean(4.5, 11.5, 4.5, 4.5, 1.75)[:-1],
                0.52,
                "#000000",
            ),
            """    <path d="M 6.1 2.9 L 13.6 7.2 M 12.7 6.1 L 8.4 13.6 M 9.9 13.1 L 2.4 8.8 M 3.3 9.9 L 7.6 2.4" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 12.5 5 A 6 6 0 0 1 14 9 M 12.5 9.6 L 14.1 8.8 M 14.4 7.4 L 13.9 9.2" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" />
    <circle cx="8" cy="8" r="0.95" fill="#FF0000" />""",
        ]),
    },
    "center_arc": {
        24: "\n".join([
            make_dots_svg(
                sample_segment_dots_clean(5, 19, 5, 6, 2.5, 2.4, 1.8)
                + sample_segment_dots_clean(5, 19, 18, 19, 2.5, 2.4, 1.8),
                0.75,
                "#000000",
            ),
            """    <path d="M 3.6 6.2 A 13 13 0 0 1 18.2 20.4" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="5" cy="19" r="1.4" fill="#FF0000" />""",
        ]),
        16: "\n".join([
            make_dots_svg(
                sample_segment_dots_clean(3.5, 13, 3.5, 4, 1.8, 1.6, 1.2)
                + sample_segment_dots_clean(3.5, 13, 12.5, 13, 1.8, 1.6, 1.2),
                0.52,
                "#000000",
            ),
            """    <path d="M 2.4 4.1 A 9 9 0 0 1 12.6 14.1" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <circle cx="3.5" cy="13" r="0.95" fill="#FF0000" />""",
        ]),
    },
    "pie": {
        24: """    <path d="M 6 20.2 V 4.4 M 3.8 18 H 19.6" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 4.6 6.1 A 12 12 0 0 1 18.1 19.4" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="6" cy="18" r="1.4" fill="#FF0000" />""",
        16: """    <path d="M 4 14.3 V 3.3 M 2.5 13 H 13.7" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 3.1 4.6 A 8.5 8.5 0 0 1 12.6 13.9" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <circle cx="4" cy="13" r="0.95" fill="#FF0000" />""",
    },
    "fillet": {
        24: "\n".join([
            make_dots_svg(
                sample_segment_dots_clean(4, 9.8, 4, 4, 2.4)[:-1]
                + sample_segment_dots_clean(4, 4, 9.8, 4, 2.4),
                0.75,
                "#000000",
            ),
            """    <path d="M 4 20.5 L 4 12 A 8 8 0 0 1 12 4 L 20.5 4" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 2.8 12 H 5.2 M 12 2.8 V 5.2" stroke="#000000" stroke-width="1.2" stroke-linecap="round" />
    <path d="M 13.5 13.5 L 5.6 5.6" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="12" cy="12" r="1.4" fill="#FF0000" />""",
        ]),
        16: "\n".join([
            make_dots_svg(
                sample_segment_dots_clean(3, 6.5, 3, 3, 1.75)[:-1]
                + sample_segment_dots_clean(3, 3, 6.5, 3, 1.75),
                0.52,
                "#000000",
            ),
            """    <path d="M 3 13.8 L 3 8 A 5 5 0 0 1 8 3 L 13.8 3" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 2.1 8 H 3.9 M 8 2.1 V 3.9" stroke="#000000" stroke-width="0.85" stroke-linecap="round" />
    <path d="M 9 9 L 3.8 3.8" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <circle cx="8" cy="8" r="0.95" fill="#FF0000" />""",
        ]),
    },
    "rectangle_center": {
        24: "\n".join([
            make_dots_svg(sample_segment_dots_clean(12, 12, 19.5, 6.5, 2.3, 2.2, 2.2), 0.75, "#000000"),
            """    <path d="M 3.2 6.5 H 20.8 M 3.2 17.5 H 20.8 M 4.5 5.2 V 18.8 M 19.5 4.5 V 18.8" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 9.8 12 H 14.2 M 12 9.8 V 14.2" fill="none" stroke="#000000" stroke-width="1.2" stroke-linecap="round" />
    <circle cx="12" cy="12" r="1.4" fill="#FF0000" />
    <circle cx="19.5" cy="6.5" r="1.4" fill="#FF0000" />""",
        ]),
        16: "\n".join([
            make_dots_svg(sample_segment_dots_clean(8, 8, 13, 4.2, 1.65, 1.5, 1.5), 0.52, "#000000"),
            """    <path d="M 2 4.2 H 14 M 2 11.8 H 14 M 3 3.2 V 12.8 M 13 2.9 V 12.8" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 6.5 8 H 9.5 M 8 6.5 V 9.5" fill="none" stroke="#000000" stroke-width="0.85" stroke-linecap="round" />
    <circle cx="8" cy="8" r="0.95" fill="#FF0000" />
    <circle cx="13" cy="4.2" r="0.95" fill="#FF0000" />""",
        ]),
    },
    "change_axes": {
        24: "\n".join([
            make_dots_svg(
                sample_segment_dots_clean(7, 17, 7, 5.5, 2.4, 2.3, 0.5)
                + sample_segment_dots_clean(7, 17, 18.5, 17, 2.4, 2.3, 0.5),
                0.75,
                "#000000",
            ),
            """    <path d="M 6.3 18.2 L 12.5 5.5 M 10 6.8 L 12.7 5.2 M 13.5 8.2 L 12.3 5.2 M 8.1 17.8 L 3.8 12.2" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 5.8 17.7 L 19.5 11.5 M 17.8 9.8 L 19.8 11.4 M 18.2 13.8 L 19.8 11.6 M 7 10.5 A 6.5 6.5 0 0 1 10.2 11.3" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <circle cx="7" cy="17" r="1.4" fill="#FF0000" />""",
        ]),
        16: "\n".join([
            make_dots_svg(
                sample_segment_dots_clean(4.5, 11.5, 4.5, 3.5, 1.75, 1.6, 0.4)
                + sample_segment_dots_clean(4.5, 11.5, 12.5, 11.5, 1.75, 1.6, 0.4),
                0.52,
                "#000000",
            ),
            """    <path d="M 4 12.3 L 8.5 3.5 M 6.7 4.4 L 8.6 3.3 M 9.1 5.4 L 8.4 3.3 M 5.2 12 L 2.3 8.2" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 3.7 12 L 13.2 7.5 M 11.9 6.4 L 13.4 7.4 M 12.2 9.1 L 13.4 7.6" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <circle cx="4.5" cy="11.5" r="0.95" fill="#FF0000" />""",
        ]),
    },
    "layers": {
        24: """    <polygon points="12,3.8 20.2,7.8 12,11.8 3.8,7.8" fill="#FF0000" />
    <path d="M 11 3.3 L 21.2 8.3 M 21.2 7.3 L 11 12.3 M 13 12.3 L 2.8 7.3 M 2.8 8.3 L 13 3.3" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 3 11.6 L 12.9 16.4 M 11.1 16.4 L 21 11.6 M 3 15.8 L 12.9 20.6 M 11.1 20.6 L 21 15.8" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        16: """    <polygon points="8,2.5 13.5,5.2 8,7.9 2.5,5.2" fill="#FF0000" />
    <path d="M 7.3 2.2 L 14.2 5.5 M 14.2 4.9 L 7.3 8.2 M 8.7 8.2 L 1.8 4.9 M 1.8 5.5 L 8.7 2.2" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />
    <path d="M 2 7.7 L 8.6 10.9 M 7.4 10.9 L 14 7.7 M 2 10.5 L 8.6 13.7 M 7.4 13.7 L 14 10.5" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />""",
    },
    "sidebar": {
        24: """    <rect x="3.5" y="4.5" width="5.5" height="15" fill="#FF0000" stroke="none" />
    <path d="M 2.3 4.5 H 21.7 M 2.3 19.5 H 21.7 M 3.5 3.3 V 20.7 M 20.5 3.3 V 20.7 M 9 3.3 V 20.7 M 15.8 9.5 L 12.9 12.4 M 12.9 11.6 L 15.8 14.5" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />""",
        16: """    <rect x="2.2" y="3" width="3.8" height="10" fill="#FF0000" stroke="none" />
    <path d="M 1.4 3 H 14.6 M 1.4 13 H 14.6 M 2.2 2.2 V 13.8 M 13.8 2.2 V 13.8 M 6 2.2 V 13.8 M 10.6 6.2 L 8.5 8.3 M 8.5 7.7 L 10.6 9.8" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />""",
    },
    "sidebar-closed": {
        24: "\n".join([
            make_dots_svg(sample_segment_dots_clean(9, 4.5, 9, 19.5, 2.5, 2.0, 2.0), 0.75, "#000000"),
            """    <path d="M 2.3 4.5 H 21.7 M 2.3 19.5 H 21.7 M 20.5 3.3 V 20.7" fill="none" stroke="#000000" stroke-width="1.5" stroke-linecap="round" />
    <path d="M 3.5 3.3 V 20.7" fill="none" stroke="#FF0000" stroke-width="1.8" stroke-linecap="round" />
    <path d="M 13.2 9.5 L 16.1 12.4 M 16.1 11.6 L 13.2 14.5" fill="none" stroke="#FF0000" stroke-width="1.5" stroke-linecap="round" />""",
        ]),
        16: "\n".join([
            make_dots_svg(sample_segment_dots_clean(6, 3, 6, 13, 1.8, 1.4, 1.4), 0.52, "#000000"),
            """    <path d="M 1.4 3 H 14.6 M 1.4 13 H 14.6 M 13.8 2.2 V 13.8" fill="none" stroke="#000000" stroke-width="1" stroke-linecap="round" />
    <path d="M 2.2 2.2 V 13.8" fill="none" stroke="#FF0000" stroke-width="1.2" stroke-linecap="round" />
    <path d="M 8.8 6.2 L 10.9 8.3 M 10.9 7.7 L 8.8 9.8" fill="none" stroke="#FF0000" stroke-width="1" stroke-linecap="round" />""",
        ]),
    },
}


def generate_preview(icons_list: list[dict]):
    categories = {}
    for icon in icons_list:
        cat = icon["category"]
        categories.setdefault(cat, []).append(icon)

    sections_html = []
    for cat, icons in categories.items():
        cards_html = []
        for icon in icons:
            name = icon["name"]
            desc = (
                icon["desc"]
                .replace("dashed", "dotted")
            )
            cards_html.append(f"""
        <div class="card">
          <div class="card-header">
            <span>{name}</span>
            <span class="card-key">{name}.svg</span>
          </div>
          <p class="card-desc">{desc}</p>
          <div class="preview-row">
            <div class="icon-box">
              <div class="icon-wrapper" style="width:36px; height:36px;">
                <img src="24px/{name}.svg" width="24" height="24" alt="{name} 24" />
              </div>
              <span class="icon-label">24px (1x)</span>
            </div>
            <div class="icon-box">
              <div class="icon-wrapper" style="width:56px; height:56px;">
                <img src="24px/{name}.svg" width="48" height="48" alt="{name} 24 2x" />
              </div>
              <span class="icon-label">24px (2x)</span>
            </div>
            <div class="icon-box">
              <div class="icon-wrapper" style="width:36px; height:36px;">
                <img src="16px/{name}.svg" width="16" height="16" alt="{name} 16" />
              </div>
              <span class="icon-label">16px (1x)</span>
            </div>
            <div class="icon-box">
              <div class="icon-wrapper" style="width:56px; height:56px;">
                <img src="16px/{name}.svg" width="32" height="32" alt="{name} 16 2x" />
              </div>
              <span class="icon-label">16px (2x)</span>
            </div>
          </div>
        </div>""")

        sections_html.append(f"""
    <div class="category">
      <div class="category-title">{cat} ({len(icons)})</div>
      <div class="grid">
        {''.join(cards_html)}
      </div>
    </div>""")

    html = base_gen.HTML_TEMPLATE.format(total=len(icons_list), sections="".join(sections_html))
    html = html.replace(
        "IngeTrazo - Icon Catalog (24px and 16px)",
        "IngeTrazo By-Hand (Architect's Sketch · Dots) - 24px and 16px",
    ).replace(
        "IngeTrazo 3D CAD",
        "IngeTrazo 3D · By-Hand (Architect's Stroke + Dots)",
    )
    (OUT_DIR / "preview.html").write_text(html, encoding="utf-8")
    print(f"Wrote {OUT_DIR / 'preview.html'} with {len(icons_list)} icons.")


def main():
    for d in [DIR_24, DIR_16, DIR_EXPORT_24, DIR_EXPORT_16]:
        d.mkdir(parents=True, exist_ok=True)

    icons_list = base_gen.ICONS
    print(f"Generating {len(icons_list)} 'By-Hand' icons at 24px and 16px in {OUT_DIR}...")

    for icon in icons_list:
        name = icon["name"]
        svg24_hand = convert_svg_to_by_hand(icon["svg24"], 24, name)
        svg16_hand = convert_svg_to_by_hand(icon["svg16"], 16, name)

        # With the Inkscape template
        (DIR_24 / f"{name}.svg").write_text(
            TEMPLATE_24.format(name=name, content=svg24_hand), encoding="utf-8"
        )
        (DIR_16 / f"{name}.svg").write_text(
            TEMPLATE_16.format(name=name, content=svg16_hand), encoding="utf-8"
        )

        # Clean SVGs in exported/
        (DIR_EXPORT_24 / f"{name}.svg").write_text(
            CLEAN_SVG.format(size=24, content=svg24_hand), encoding="utf-8"
        )
        (DIR_EXPORT_16 / f"{name}.svg").write_text(
            CLEAN_SVG.format(size=16, content=svg16_hand), encoding="utf-8"
        )

    print(f"Done: {len(icons_list) * 2} SVG files with the template and {len(icons_list) * 2} clean exported ones.")
    generate_preview(icons_list)


if __name__ == "__main__":
    main()
