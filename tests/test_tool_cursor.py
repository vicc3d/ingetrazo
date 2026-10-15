# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Marco Sumari Tellez and IngeTrazo contributors.
"""Tool cursors: activating a tool turns the mouse pointer
into the tool's icon (aim cross at the hotspot); Select keeps the arrow."""
from __future__ import annotations

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

if QApplication.instance() is None:
    QApplication(sys.argv[:1])


def _drawn_hotspot(key):
    """Where a drawn icon's cursor clicks (views/icons.py svg_hotspot), on
    the 32 px canvas the icon sits on at (0, 8); a key with no drawing
    keeps Marco's programmatic one and its hotspot table."""
    from views import icons
    path = icons._svg_dir() / f"{key}.svg"
    sx, sy = icons.svg_hotspot(path)
    k = icons._SVG_CURSOR_PX / 24.0
    ox, oy = icons._SVG_CURSOR_AT
    return (max(0, min(31, round(ox + sx * k))), max(0, min(31, round(oy + sy * k))))


def test_tool_cursor_builds_bitmap_with_hotspot():
    from views.icons import tool_cursor
    # Line and Move have a drawn icon (the contest proposal): the hotspot is
    # its first accent dot — where the click lands — at (0, 8) on the canvas.
    cur = tool_cursor("line")                  # dot (4.47, 19.53)
    assert cur is not None
    assert not cur.pixmap().isNull()
    hs = cur.hotSpot()
    assert (hs.x(), hs.y()) == (4, 28)
    ers = tool_cursor("eraser").hotSpot()
    assert (ers.x(), ers.y()) == _drawn_hotspot("eraser")   # its red dot
    mv = tool_cursor("move").hotSpot()
    assert (mv.x(), mv.y()) == (8, 24)         # the grab dot (7.5, 16.5)
    pp = tool_cursor("pushpull").hotSpot()
    assert (pp.x(), pp.y()) == (12, 16)        # middle of the active face
    assert tool_cursor("select") is None       # Select keeps the arrow
    assert tool_cursor("no_such_tool") is None
    assert tool_cursor(None) is None
    assert tool_cursor("line") is cur          # cached
    orb = tool_cursor("orbit")                 # wheel-drag shows it
    assert orb is not None and (orb.hotSpot().x(), orb.hotSpot().y()) == _drawn_hotspot("orbit")
    assert tool_cursor("pan") is not None
    zoom = tool_cursor("zoom")                 # Z shows the magnifier, not a cross
    assert zoom is not None
    assert (zoom.hotSpot().x(), zoom.hotSpot().y()) == _drawn_hotspot("zoom")
    assert tool_cursor("zoom_window") is not None


def test_activating_tools_swaps_the_viewport_cursor():
    from views.main_window import MainWindow
    win = MainWindow()
    try:
        vp = win.viewport
        assert vp.cursor().shape() != Qt.BitmapCursor   # select at startup
        win._activate_tool("line")
        assert vp.cursor().shape() == Qt.BitmapCursor
        win._activate_tool("pushpull")
        assert vp.cursor().shape() == Qt.BitmapCursor
        win._activate_tool("select")
        assert vp.cursor().shape() != Qt.BitmapCursor   # back to the arrow
    finally:
        win._saved_version = win.viewport.scene.version
        win.close()


def test_every_tool_cursor_is_a_drawn_icon():
    """No tool falls back to the old code-drawn pencil: every icon a tool
    can show (Rectangle «From the centre» switches to rectangle_center,
    Victor, 15-10) has its SVG. A tool with its own Qt cursor (Position
    Texture: the hand) needs none."""
    from views import icons
    from views.main_window import MainWindow
    win = MainWindow()
    try:
        keys = set()
        for tool in win._tools.values():
            if getattr(tool, "qt_cursor", None) is not None:
                continue
            key = getattr(tool, "icon", None)
            if key and key != "select":
                keys.add(key)
        rect = win._tools["rectangle"]
        rect._set_from_center(win.viewport, True)
        keys.add(rect.icon)
        rect._set_from_center(win.viewport, False)
        # the Walk family: drawn in the pack but not installed until Victor
        # redraws them (10-inventario-iconos.md, «por ajustar»)
        pending = {"walk", "first_person", "look_around", "position_camera"}
        missing = sorted(k for k in keys - pending if icons._svg_icon(k) is None)
        assert not missing, missing
        assert "rectangle_center" in keys
        sx, sy = icons.svg_hotspot(icons._svg_dir() / "rectangle_center.svg")
        assert (sx, sy) == (12.0, 12.0)              # the first click: the centre
    finally:
        win._saved_version = win.viewport.scene.version
        win.close()
