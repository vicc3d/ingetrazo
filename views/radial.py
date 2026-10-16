"""Radial menus: point, release — the command is chosen by direction.

Felipe Silva's proposal in the interface contest (#299), built into the
contest's interface proposal: a ring of eight sectors around the pointer
(option B of its design study), the one pointed at lights up, its name
shows in the ring's hole and its description in the status bar.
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
decorative: no transparency, no animation; only a soft shadow under the ring
so it reads over the model (drawn once, measured: views/shadow.py). A tap of
V leaves it open; Esc, the centre or a click closes it. Layout and content:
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

# A ring of eight sectors (option B of the design study, 12-10: the pill
# labels of the first version collided, and a ring cannot). The pointed
# sector's name sits in the hole; its description goes to the status bar.
_CENTRE_R = 20          # dead zone: release here = nothing
_R_IN, _R_OUT = 46, 106 # the ring
_GAP_DEG = 2.4          # the line between two sectors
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
        mx = my = _R_OUT + 6                    # keep the whole ring on screen
        cx = min(max(pos.x(), mx), max(mx, r.width() - mx))
        cy = min(max(pos.y(), my), max(my, r.height() - my))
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
            self._tell(None)

    def _tell(self, item) -> None:
        """The pointed sector's description, in the status bar (no box over
        the model)."""
        bar = getattr(self._viewport.window(), "statusBar", None)
        if bar is None:
            return
        if item is not None and item.description:
            bar().showMessage(f"{item.label} — {item.description}")
        else:
            bar().clearMessage()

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

    def _sector_centre(self, i: int) -> QPointF:
        a = math.radians(i * 45)
        rm = (_R_IN + _R_OUT) / 2
        return QPointF(self._centre) + QPointF(math.sin(a) * rm, -math.cos(a) * rm)

    # ---- events ---------------------------------------------------------------
    def mouseMoveEvent(self, ev) -> None:
        self._mouse = ev.position().toPoint()
        hot = self._sector()
        if hot != getattr(self, "_told", -1):
            self._told = hot
            self._tell(self.items[hot] if hot is not None else None)
        self.update()

    def mousePressEvent(self, ev) -> None:
        self._mouse = ev.position().toPoint()
        if ev.button() == Qt.LeftButton:
            self._choose()
        else:
            self.close_menu()

    # ---- painting ---------------------------------------------------------------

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

    def _title(self) -> str:
        return ""

    def paintEvent(self, _ev) -> None:
        from PySide6.QtGui import QPainterPath
        from views.icons import tool_icon
        c = self._colours()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        o = QPointF(self._centre)
        hot = self._sector()
        outer = QRectF(o.x() - _R_OUT, o.y() - _R_OUT, 2 * _R_OUT, 2 * _R_OUT)
        inner = QRectF(o.x() - _R_IN, o.y() - _R_IN, 2 * _R_IN, 2 * _R_IN)
        small = QFont(self.font())
        small.setPixelSize(max(9, self.font().pixelSize() - 2) if self.font().pixelSize() > 0 else 10)
        # a soft shadow under the ring and the hub: it floats over the model
        # (drawn once, then only copied: views/shadow.py)
        from PySide6.QtCore import QSize
        from views import shadow
        half = _R_OUT + shadow.REACH + 4
        pm = shadow.pixmap(("radial", _R_IN, _R_OUT), QSize(2 * half, 2 * half),
                           lambda q: _ring_shadow(q, QPointF(half, half)))
        p.drawPixmap(QPointF(o.x() - half, o.y() - half), pm)
        for i, item in enumerate(self.items):
            start = 90 - i * 45 - 22.5 + _GAP_DEG / 2      # Qt: degrees, counter-clockwise
            span = 45 - _GAP_DEG
            path = QPainterPath()
            path.arcMoveTo(outer, start)
            path.arcTo(outer, start, span)
            path.arcTo(inner, start + span, -span)
            path.closeSubpath()
            on = i == hot and item is not None and item.enabled
            if item is None:                 # an empty sector keeps the ring whole:
                p.setPen(QPen(c["borde"], 1))  # the ring's own surface, faded, so it
                off = QColor(c["superficie"])  # reads as "off" (unfilled, the model
                off.setAlpha(150)              # showed through as a white hole)
                p.setBrush(off)
                p.drawPath(path)
                continue
            p.setPen(QPen(c["acento"] if on else c["borde"], 1))
            p.setBrush(c["acento_suave"] if on else c["superficie"])
            p.drawPath(path)
            sc = self._sector_centre(i)
            icon = tool_icon(item.icon_key) if item.icon_key else None
            if icon is not None and not icon.isNull():
                mode = icon.Mode.Normal if item.enabled else icon.Mode.Disabled
                icon.paint(p, int(sc.x() - 12), int(sc.y() - 12), 24, 24, Qt.AlignCenter, mode)
            else:                            # no drawn icon yet: its name, small
                p.setFont(small)
                p.setPen(c["texto"] if item.enabled else c["desactivado"])
                box = QRectF(sc.x() - 30, sc.y() - 16, 60, 32)
                text = QFontMetrics(small).elidedText(item.label, Qt.ElideRight, 118)
                p.drawText(box, Qt.AlignCenter | Qt.TextWordWrap, text)
                p.setFont(self.font())
        # the hole: the pointed sector's name, or what this radial is
        p.setPen(QPen(c["borde"], 1))
        p.setBrush(c["superficie"])
        p.drawEllipse(o, _R_IN - 6, _R_IN - 6)
        hot_item = self.items[hot] if hot is not None else None
        if hot_item is not None:
            bold = QFont(self.font())
            bold.setBold(True)
            p.setFont(bold)
            p.setPen(c["texto"])
            # two words → two lines («Crear / grupo»); only one long word is cut
            name = hot_item.label.replace(" / ", "/ ")
            text = (name if " " in name
                    else QFontMetrics(bold).elidedText(name, Qt.ElideRight, 2 * (_R_IN - 10)))
            p.drawText(QRectF(o.x() - (_R_IN - 8), o.y() - (_R_IN - 8), 2 * (_R_IN - 8), 2 * (_R_IN - 8)),
                       Qt.AlignCenter | Qt.TextWordWrap, text)
        else:
            p.setFont(small)
            p.setPen(c["texto_2"])
            p.drawText(QRectF(o.x() - (_R_IN - 8), o.y() - 20, 2 * (_R_IN - 8), 40),
                       Qt.AlignCenter | Qt.TextWordWrap, self._title())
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

    def _title(self) -> str:
        from core.i18n import tr
        return tr("Tools")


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

    def _title(self) -> str:
        from core.i18n import tr
        return tr("Actions")


def _ring_shadow(p, o: QPointF) -> None:
    """The ring's and the hub's shadow around centre ``o``, only where it
    falls outside them — not through the gaps between the sectors."""
    from PySide6.QtGui import QPainterPath
    from views import shadow
    outer = QRectF(o.x() - _R_OUT, o.y() - _R_OUT, 2 * _R_OUT, 2 * _R_OUT)
    inner = QRectF(o.x() - _R_IN, o.y() - _R_IN, 2 * _R_IN, 2 * _R_IN)
    ring = QPainterPath()
    ring.addEllipse(outer)
    ring.addEllipse(o, _R_IN - 6, _R_IN - 6)              # the hub
    out = QPainterPath()
    out.addRect(QRectF(0, 0, 2 * o.x(), 2 * o.y()))
    disk, hole, hub = QPainterPath(), QPainterPath(), QPainterPath()
    disk.addEllipse(outer)
    hole.addEllipse(inner)
    hub.addEllipse(o, _R_IN - 6, _R_IN - 6)
    p.setClipPath(out.subtracted(disk).united(hole.subtracted(hub)))
    shadow.paint(p, ring)
