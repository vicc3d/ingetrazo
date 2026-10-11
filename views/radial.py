"""Radial menus: point, release — the command is chosen by direction.

Felipe Silva's proposal in the interface contest (#299), built into the
contest's interface proposal: eight sectors around the pointer, the one
pointed at lights up, and its name and one line of description show below.
Muscle memory does the rest: the same direction is always the same command.

Two of them, one drawing (RadialMenu):

- ToolRadial — hold V over the model, point, release: that tool. A quick
  tap of V leaves it open until a click. Fixed anchors: N = Select,
  S = Search (F3), so there is always a way out.
- ContextRadial — HOLD the right button (a short right-click still opens
  the usual menu, so nobody loses what they know), point, release: an
  action on the selection. Built from the right-click menu's own handlers
  (MainWindow.context_radial_items); S = Delete and NW = Hide whenever
  there is a selection.

Release on the centre (or Esc): nothing. Nothing moves while it is open
(a learned direction must not become a moving target) and nothing is
decorative: no shadow, no transparency, no animation. Layout and content:
03-menu-radial.md of the proposal.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass
from typing import Callable

from PySide6.QtCore import QPoint, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import QWidget

# Modelar's factory content, clockwise from N: key of the tool action, or
# "search" for the command search (F3).
MODEL_SECTORS = ["select", "line", "rectangle", "pushpull",
                 "search", "move", "rotate", "tape"]

_CENTRE_R = 20          # dead zone / centre ring
_RX, _RY = 128, 104     # where the pills sit (an ellipse: labels are wide)
_PILL_H = 30
_TAP_S = 0.25           # a press shorter than this, without moving, is a tap


@dataclass
class RadialItem:
    label: str
    run: Callable[[], None]
    description: str = ""
    icon_key: str = ""          # views.icons.tool_icon key; "" = text only
    enabled: bool = True


class RadialMenu(QWidget):
    """Eight sectors around a centre, clockwise from N. ``items`` holds a
    RadialItem or None (an empty sector) for each."""

    def __init__(self, viewport) -> None:
        super().__init__(viewport)
        self._viewport = viewport
        self.items: list = [None] * 8
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.NoFocus)
        self.hide()
        # Off in «Toolbar only» (Window ▸ Ctrl+2): the viewport then never
        # opens it, and the right button is a plain right-click again.
        self.active = True
        self._centre = QPoint()
        self._mouse = QPoint()
        self._pressed_at = QPoint()
        self._opened_at = 0.0
        self._sticky = False

    # ---- open / close ---------------------------------------------------------
    @property
    def is_open(self) -> bool:
        return self.isVisible()

    def _open(self, pos: QPoint) -> None:
        r = self._viewport.rect()
        mx, my = _RX + 90, _RY + _PILL_H        # keep every pill on screen
        cx = min(max(pos.x(), mx), max(mx, r.width() - mx))
        cy = min(max(pos.y(), my), max(my, r.height() - my - 60))   # room for the description
        self._centre = QPoint(cx, cy)      # moved inward near the edges
        self._mouse = QPoint(pos)
        self._pressed_at = QPoint(pos)     # a tap is measured from HERE
        self._opened_at = time.monotonic()
        self._sticky = False
        self.setGeometry(r)
        self.show()
        self.raise_()
        self.grabMouse()
        self.update()

    def close_menu(self) -> None:
        if self.isVisible():
            self.releaseMouse()
            self.hide()

    def _choose(self) -> None:
        i = self._sector()
        self.close_menu()
        item = self.items[i] if i is not None else None
        if item is not None and item.enabled:
            item.run()

    # ---- geometry -------------------------------------------------------------
    def _sector(self):
        d = self._mouse - self._centre
        if math.hypot(d.x(), d.y()) < _CENTRE_R + 4:
            return None
        ang = math.degrees(math.atan2(d.x(), -d.y())) % 360    # 0 = N, clockwise
        return int(((ang + 22.5) % 360) // 45)

    def _pill_centre(self, i: int) -> QPointF:
        a = math.radians(i * 45)
        return QPointF(self._centre) + QPointF(math.sin(a) * _RX, -math.cos(a) * _RY)

    # ---- events ---------------------------------------------------------------
    def mouseMoveEvent(self, ev) -> None:
        self._mouse = ev.position().toPoint()
        self.update()

    def mousePressEvent(self, ev) -> None:
        self._mouse = ev.position().toPoint()
        if ev.button() == Qt.LeftButton:
            self._choose()
        else:
            self.close_menu()

    # ---- painting ---------------------------------------------------------------
    def _hint(self) -> str:
        return ""

    def _colours(self) -> dict:
        from views.theme import tokens
        t = tokens()
        if "superficie" in t:
            return {k: QColor(t[k]) for k in
                    ("superficie", "borde", "texto", "texto_2", "desactivado",
                     "acento", "acento_suave")}
        pal = self.palette()      # classic palettes: the palette's own roles
        hi = pal.highlight().color()
        soft = QColor(pal.window().color())
        soft = QColor((soft.red() + hi.red()) // 2, (soft.green() + hi.green()) // 2,
                      (soft.blue() + hi.blue()) // 2)
        return {"superficie": pal.window().color(), "borde": pal.mid().color(),
                "texto": pal.windowText().color(), "texto_2": pal.placeholderText().color(),
                "desactivado": pal.placeholderText().color(),
                "acento": QColor(243, 115, 41), "acento_suave": soft}

    def paintEvent(self, _ev) -> None:
        from views.icons import tool_icon
        c = self._colours()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        o = QPointF(self._centre)
        hot = self._sector()
        hot_item = self.items[hot] if hot is not None else None
        # centre ring, and the direction pointed at as a short accent arc
        p.setPen(QPen(c["borde"], 1))
        p.setBrush(c["superficie"])
        p.drawEllipse(o, _CENTRE_R, _CENTRE_R)
        if hot is not None:
            p.setPen(QPen(c["acento"], 4, Qt.SolidLine, Qt.FlatCap))
            p.setBrush(Qt.NoBrush)
            p.drawArc(QRectF(o.x() - _CENTRE_R, o.y() - _CENTRE_R, 2 * _CENTRE_R, 2 * _CENTRE_R),
                      int((90 - hot * 45 - 20) * 16), int(40 * 16))
        fm = QFontMetrics(self.font())
        radius = 4
        try:
            from views.theme import tokens
            radius = int(tokens().get("r_control", 3)) + 2
        except (TypeError, ValueError):
            pass
        for i, item in enumerate(self.items):
            if item is None:
                continue
            icon = tool_icon(item.icon_key) if item.icon_key else None
            has_icon = icon is not None and not icon.isNull()
            pad = 30 if has_icon else 12
            w = fm.horizontalAdvance(item.label) + pad + 12
            pc = self._pill_centre(i)
            r = QRectF(pc.x() - w / 2, pc.y() - _PILL_H / 2, w, _PILL_H)
            on = i == hot and item.enabled
            p.setPen(QPen(c["acento"] if on else c["borde"], 1))
            p.setBrush(c["acento_suave"] if on else c["superficie"])
            p.drawRoundedRect(r, radius, radius)
            if has_icon:
                icon.paint(p, int(r.x() + 8), int(r.y() + (_PILL_H - 16) / 2), 16, 16)
            p.setPen(c["texto"] if item.enabled else c["desactivado"])
            p.drawText(QRectF(r.x() + pad, r.y(), w - pad - 4, _PILL_H), Qt.AlignVCenter, item.label)
        # what the pointed sector is (Felipe's «Move — Move selected
        # entities»), or how to use it while nothing is pointed at
        if hot_item is not None:
            title, line = hot_item.label, hot_item.description
        else:
            title, line = "", self._hint()
        # below the whole radial (under the S pill): right under the centre
        # it covered the SW and SE pills
        y = o.y() + _RY + _PILL_H / 2 + 10
        bold = QFont(self.font())
        bold.setBold(True)
        texts = [t for t in ((bold, title, c["texto"]), (self.font(), line, c["texto_2"])) if t[1]]
        if texts:
            widths = [QFontMetrics(f).horizontalAdvance(s) for f, s, _ in texts]
            bw = max(widths) + 20
            bh = 8 + sum(QFontMetrics(f).height() for f, _, _ in texts) + 4
            box = QRectF(o.x() - bw / 2, y, bw, bh)
            p.setPen(QPen(c["borde"], 1))
            p.setBrush(c["superficie"])
            p.drawRoundedRect(box, radius, radius)
            ty = y + 4
            for f, s, col in texts:
                p.setFont(f)
                p.setPen(col)
                h = QFontMetrics(f).height()
                p.drawText(QRectF(box.x(), ty, bw, h), Qt.AlignHCenter | Qt.AlignVCenter, s)
                ty += h
        p.end()


class ToolRadial(RadialMenu):
    """Hold V: the tools. The sectors fire the toolbar's own QActions, so
    names, translations, icons and the tool switch are the program's."""

    def __init__(self, viewport, window) -> None:
        super().__init__(viewport)
        self._window = window
        self.sectors = list(MODEL_SECTORS)

    def _item(self, key):
        from core.i18n import tr
        if not key:
            return None
        if key == "search":
            from views.icons import tool_icon
            icon = "search" if not tool_icon("search").isNull() else "zoom"
            return RadialItem(tr("Search") + " (F3)", self._window._on_command_search,
                              tr("Find any command by its name"), icon)
        act = getattr(self._window, "_tool_actions", {}).get(key)
        if act is None:
            return None
        return RadialItem(act.text().replace("&", ""), act.trigger, act.statusTip(),
                          key, act.isEnabled())

    def open_at(self, pos: QPoint) -> None:
        self.items = [self._item(k) for k in self.sectors]
        self._open(pos)

    def key_released(self) -> None:
        """V went up: a tap leaves the radial open; a hold picks or cancels."""
        moved = (self._mouse - self._pressed_at).manhattanLength()
        if time.monotonic() - self._opened_at < _TAP_S and moved < 8:
            self._sticky = True
            self.update()
            return
        self._choose()

    def _hint(self) -> str:
        from core.i18n import tr
        return (tr("Click a tool, or Esc") if self._sticky
                else tr("Point at a tool and release V"))


class ContextRadial(RadialMenu):
    """Hold the right button: actions on the selection. Opened by the
    viewport once the button has been held (a short click keeps the usual
    menu); released, it acts."""

    def open_with(self, items: list, pos: QPoint) -> None:
        self.items = (list(items) + [None] * 8)[:8]
        self._open(pos)

    def mouseReleaseEvent(self, ev) -> None:
        if ev.button() == Qt.RightButton:
            self._mouse = ev.position().toPoint()
            self._choose()

    def mousePressEvent(self, ev) -> None:
        self._mouse = ev.position().toPoint()
        if ev.button() == Qt.LeftButton:
            self._choose()

    def _hint(self) -> str:
        from core.i18n import tr
        return tr("Point at an action and release")
